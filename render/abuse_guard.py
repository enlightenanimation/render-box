"""Shared-machine heavy-script abuse and quarantine guard for the render engine.

Pure standard library and cloud-free: tracks rolling per-scope ``(tenant, scope)`` and
per-script-hash heavy failures (``OP_FAILED``, ``WALL_EXCEEDED``, ``OP_OUT_OF_MEMORY``,
``WORKER_LOST``) with their core-second burn, and emits deterministic placement verdicts:

- ``ALLOW_SHARED``: eligible for shared machines as usual;
- ``ISOLATE_SOLO``: quarantine repeated heavy crashers off shared VMs onto single-tenant slots;
- ``THROTTLE``: pause sustained abuse bursts with an exact ``retry_after_s`` and reason code.

Also provides ``failed_heavy_charge_s``, a minimum-floor metering helper for heavy failed
scripts once customer machine sharing is active, so repeated intentional heavy failures cannot
burn shared compute for zero metered cost.

Public API: ``ALLOW_SHARED``, ``ISOLATE_SOLO``, ``THROTTLE``, ``VERDICTS``,
``HEAVY_FAILURE_CODES``, ``REASON_*``, ``AbusePolicy``, ``FailureEvent``, ``Verdict``,
``AbuseGuard``, ``is_heavy_failure``, ``failed_heavy_charge_s``.
"""

from __future__ import annotations

import math
import threading
import time
from collections import OrderedDict, deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from typing import Any

ALLOW_SHARED = "ALLOW_SHARED"
ISOLATE_SOLO = "ISOLATE_SOLO"
THROTTLE = "THROTTLE"
VERDICTS = frozenset({ALLOW_SHARED, ISOLATE_SOLO, THROTTLE})

#: Failure codes tracked for shared-machine abuse and quarantine decisions.
HEAVY_FAILURE_CODES = frozenset({
    "OP_FAILED",
    "WALL_EXCEEDED",
    "OP_OUT_OF_MEMORY",
    "WORKER_LOST",
})

REASON_CLEAN = "CLEAN"
REASON_SCRIPT_ISOLATED = "SCRIPT_HEAVY_FAILURES"
REASON_SCOPE_ISOLATED = "SCOPE_HEAVY_FAILURES"
REASON_SCRIPT_THROTTLED = "SCRIPT_ABUSE_BURST"
REASON_SCOPE_THROTTLED = "SCOPE_ABUSE_BURST"

#: Minimum number of heavy failures required before a cumulative core-second threshold fires,
#: so one large legitimate first-time failure does not quarantine or throttle a caller alone.
_MIN_EVENTS_FOR_CORE_RULE = 2


def _check_finite_non_negative(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be a finite non-negative number")
    number = float(value)
    if not math.isfinite(number) or number < 0.0:
        raise ValueError(f"{name} must be a finite non-negative number")
    return number


def _check_positive_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ValueError(f"{name} must be a positive integer")
    return value


def _normalize_scope_key(tenant: str, scope: str | None) -> tuple[str, str]:
    if not isinstance(tenant, str) or not tenant.strip():
        raise ValueError("tenant must be a non-empty string")
    if scope is None:
        normalized_scope = ""
    elif isinstance(scope, str):
        normalized_scope = scope.strip()
    else:
        raise ValueError("scope must be a string or None")
    return (tenant.strip(), normalized_scope)


def _normalize_script_hash(script_hash: str | None) -> str | None:
    if script_hash is None:
        return None
    if not isinstance(script_hash, str):
        raise ValueError("script_hash must be a string or None")
    normalized = script_hash.strip().lower()
    return normalized or None


@dataclass(frozen=True)
class AbusePolicy:
    """Thresholds and sliding windows for shared-machine quarantine and throttling."""

    #: Rolling window (seconds) for ``ISOLATE_SOLO`` quarantine decisions.
    window_s: float = 3600.0
    #: Shorter rolling burst window (seconds) for ``THROTTLE`` decisions.
    throttle_window_s: float = 900.0
    #: Core-seconds at or above which ``OP_FAILED``, ``WALL_EXCEEDED``, or ``WORKER_LOST`` is heavy.
    heavy_core_s: float = 120.0
    #: Wall seconds at or above which ``OP_FAILED``, ``WALL_EXCEEDED``, or ``WORKER_LOST`` is heavy
    #: (matches the engine's ``HEAVY_S`` threshold of 150 s).
    heavy_wall_s: float = 150.0
    #: Minimum core-seconds for ``OP_OUT_OF_MEMORY`` to count as heavy (0.0 flags fast OOM kills too).
    oom_min_core_s: float = 0.0
    #: Heavy failures of the same script hash within ``window_s`` that trigger ``ISOLATE_SOLO``.
    script_isolate_failures: int = 2
    #: Heavy failures of the same script hash within ``throttle_window_s`` that trigger ``THROTTLE``.
    script_throttle_failures: int = 4
    #: Cumulative heavy-failure core-seconds for one script hash within ``throttle_window_s``
    #: (with at least two events) that trigger ``THROTTLE``.
    script_throttle_core_s: float = 1800.0
    #: Heavy failures across one ``(tenant, scope)`` within ``window_s`` that trigger ``ISOLATE_SOLO``.
    scope_isolate_failures: int = 3
    #: Cumulative heavy-failure core-seconds across one ``(tenant, scope)`` within ``window_s``
    #: (with at least two events) that trigger ``ISOLATE_SOLO``.
    scope_isolate_core_s: float = 900.0
    #: Heavy failures across one ``(tenant, scope)`` within ``throttle_window_s`` that trigger ``THROTTLE``.
    scope_throttle_failures: int = 6
    #: Cumulative heavy-failure core-seconds across one ``(tenant, scope)`` within ``throttle_window_s``
    #: (with at least two events) that trigger ``THROTTLE``.
    scope_throttle_core_s: float = 3600.0
    #: Minimum positive ``retry_after_s`` reported while throttled.
    min_retry_after_s: float = 1.0
    #: Maximum ``retry_after_s`` reported while throttled.
    max_retry_after_s: float = 900.0
    #: Minimum billable core-second floor applied by ``failed_heavy_charge_s``.
    heavy_fail_min_core_s: float = 60.0
    #: Optional fraction of ``limit_core_s`` used as a floor when positive (0.0 disables).
    heavy_fail_floor_fraction: float = 0.0
    #: Bounded event history retained per scope/script bucket.
    max_events_per_bucket: int = 256
    #: Bounded LRU bucket count per table (scope table and script table independently).
    max_buckets: int = 10_000

    def __post_init__(self) -> None:
        window_s = _check_finite_non_negative(self.window_s, "window_s")
        throttle_window_s = _check_finite_non_negative(self.throttle_window_s, "throttle_window_s")
        if window_s <= 0.0:
            raise ValueError("window_s must be > 0")
        if throttle_window_s <= 0.0:
            raise ValueError("throttle_window_s must be > 0")
        if throttle_window_s > window_s:
            raise ValueError("throttle_window_s must be <= window_s")
        _check_finite_non_negative(self.heavy_core_s, "heavy_core_s")
        _check_finite_non_negative(self.heavy_wall_s, "heavy_wall_s")
        _check_finite_non_negative(self.oom_min_core_s, "oom_min_core_s")
        _check_finite_non_negative(self.script_throttle_core_s, "script_throttle_core_s")
        _check_finite_non_negative(self.scope_isolate_core_s, "scope_isolate_core_s")
        _check_finite_non_negative(self.scope_throttle_core_s, "scope_throttle_core_s")
        min_retry = _check_finite_non_negative(self.min_retry_after_s, "min_retry_after_s")
        max_retry = _check_finite_non_negative(self.max_retry_after_s, "max_retry_after_s")
        if min_retry <= 0.0 or max_retry < min_retry:
            raise ValueError("retry_after_s bounds must satisfy 0 < min_retry_after_s <= max_retry_after_s")
        _check_finite_non_negative(self.heavy_fail_min_core_s, "heavy_fail_min_core_s")
        fraction = _check_finite_non_negative(self.heavy_fail_floor_fraction, "heavy_fail_floor_fraction")
        if fraction > 1.0:
            raise ValueError("heavy_fail_floor_fraction must be <= 1.0")
        _check_positive_int(self.script_isolate_failures, "script_isolate_failures")
        _check_positive_int(self.script_throttle_failures, "script_throttle_failures")
        _check_positive_int(self.scope_isolate_failures, "scope_isolate_failures")
        _check_positive_int(self.scope_throttle_failures, "scope_throttle_failures")
        _check_positive_int(self.max_events_per_bucket, "max_events_per_bucket")
        _check_positive_int(self.max_buckets, "max_buckets")


DEFAULT_POLICY = AbusePolicy()


@dataclass(frozen=True)
class FailureEvent:
    """One recorded heavy failure inside a sliding window."""

    at: float
    error_code: str
    core_s: float
    wall_s: float | None = None
    script_hash: str | None = None


@dataclass(frozen=True)
class Verdict:
    """Deterministic placement decision for a ``(tenant, scope, script_hash)``."""

    decision: str
    reason: str
    retry_after_s: float = 0.0
    scope_key: tuple[str, str] = ("", "")
    script_hash: str | None = None
    scope_failures: int = 0
    scope_core_s: float = 0.0
    script_failures: int = 0
    script_core_s: float = 0.0
    burst_scope_failures: int = 0
    burst_scope_core_s: float = 0.0
    burst_script_failures: int = 0
    burst_script_core_s: float = 0.0
    expires_at: float | None = None

    @property
    def allow_shared(self) -> bool:
        return self.decision == ALLOW_SHARED

    @property
    def isolate_solo(self) -> bool:
        return self.decision == ISOLATE_SOLO

    @property
    def throttled(self) -> bool:
        return self.decision == THROTTLE

    def as_dict(self) -> dict[str, Any]:
        return {
            "decision": self.decision,
            "reason": self.reason,
            "retry_after_s": self.retry_after_s,
            "tenant": self.scope_key[0],
            "scope": self.scope_key[1],
            "script_hash": self.script_hash,
            "scope_failures": self.scope_failures,
            "scope_core_s": round(self.scope_core_s, 3),
            "script_failures": self.script_failures,
            "script_core_s": round(self.script_core_s, 3),
            "burst_scope_failures": self.burst_scope_failures,
            "burst_scope_core_s": round(self.burst_scope_core_s, 3),
            "burst_script_failures": self.burst_script_failures,
            "burst_script_core_s": round(self.burst_script_core_s, 3),
            "expires_at": round(self.expires_at, 3) if self.expires_at is not None else None,
        }


def is_heavy_failure(
    error_code: str | None,
    core_s: float | None,
    *,
    wall_s: float | None = None,
    policy: AbusePolicy | None = None,
) -> bool:
    """Return True when a failure event counts as a heavy shared-machine failure."""
    if not isinstance(error_code, str) or error_code not in HEAVY_FAILURE_CODES:
        return False
    cfg = DEFAULT_POLICY if policy is None else policy
    burn = 0.0 if core_s is None else _check_finite_non_negative(core_s, "core_s")
    elapsed = None if wall_s is None else _check_finite_non_negative(wall_s, "wall_s")
    if error_code == "OP_OUT_OF_MEMORY":
        return burn >= cfg.oom_min_core_s
    if burn >= cfg.heavy_core_s:
        return True
    return elapsed is not None and elapsed >= cfg.heavy_wall_s


def failed_heavy_charge_s(
    error_code: str | None,
    observed_core_s: float | None,
    *,
    wall_s: float | None = None,
    sharing_enabled: bool = True,
    script_quarantined: bool = False,
    limit_core_s: float | None = None,
    policy: AbusePolicy | None = None,
) -> float:
    """Minimum-floor billable core-seconds for a failed heavy script under machine sharing.

    Returns ``0.0`` when machine sharing is off, when ``error_code`` is not a tracked heavy
    failure code, or when the failure is neither heavy nor from a quarantined script. Otherwise
    returns ``max(observed_core_s, floor)``, where ``floor`` is ``policy.heavy_fail_min_core_s``
    (or ``limit_core_s * policy.heavy_fail_floor_fraction`` when larger).
    """
    if not sharing_enabled:
        return 0.0
    if not isinstance(error_code, str) or error_code not in HEAVY_FAILURE_CODES:
        return 0.0
    cfg = DEFAULT_POLICY if policy is None else policy
    burn = 0.0 if observed_core_s is None else _check_finite_non_negative(observed_core_s, "observed_core_s")
    elapsed = None if wall_s is None else _check_finite_non_negative(wall_s, "wall_s")
    if not script_quarantined and not is_heavy_failure(error_code, burn, wall_s=elapsed, policy=cfg):
        return 0.0
    floor = cfg.heavy_fail_min_core_s
    if limit_core_s is not None and cfg.heavy_fail_floor_fraction > 0.0:
        limit = _check_finite_non_negative(limit_core_s, "limit_core_s")
        floor = max(floor, limit * cfg.heavy_fail_floor_fraction)
    return round(max(burn, floor), 3)


def _window_slice(events: Sequence[FailureEvent], window_s: float, now: float) -> list[FailureEvent]:
    return [ev for ev in events if now - ev.at < window_s]


def _rule_clear_at(
    events: Sequence[FailureEvent],
    window_s: float,
    *,
    count_limit: int,
    core_limit: float,
    min_count_for_core: int = _MIN_EVENTS_FOR_CORE_RULE,
) -> float | None:
    """Exact timestamp when both count and cumulative core-second rules clear, or None if inactive."""
    count = len(events)
    if count == 0:
        return None
    clear_times: list[float] = []
    if count >= count_limit:
        # Dropping index (count - count_limit) leaves (count_limit - 1) active events.
        clear_times.append(events[count - count_limit].at + window_s)
    total_core_s = sum(ev.core_s for ev in events)
    if count >= min_count_for_core and total_core_s >= core_limit:
        remaining_count = count
        remaining_core_s = total_core_s
        for ev in events:
            remaining_count -= 1
            remaining_core_s -= ev.core_s
            if remaining_count < min_count_for_core or remaining_core_s < core_limit:
                clear_times.append(ev.at + window_s)
                break
    return max(clear_times) if clear_times else None


def _insert_sorted(bucket: deque[FailureEvent], event: FailureEvent, max_events: int) -> None:
    if not bucket or event.at >= bucket[-1].at:
        bucket.append(event)
    else:
        items = list(bucket)
        pos = len(items)
        while pos > 0 and items[pos - 1].at > event.at:
            pos -= 1
        items.insert(pos, event)
        bucket.clear()
        bucket.extend(items)
    while len(bucket) > max_events:
        bucket.popleft()


class AbuseGuard:
    """Thread-safe rolling-window guard isolating and throttling abusive heavy scripts."""

    def __init__(
        self,
        policy: AbusePolicy | None = None,
        *,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self.policy = DEFAULT_POLICY if policy is None else policy
        self._clock = clock
        self._lock = threading.Lock()
        self._scopes: OrderedDict[tuple[str, str], deque[FailureEvent]] = OrderedDict()
        self._scripts: OrderedDict[tuple[str, str, str], deque[FailureEvent]] = OrderedDict()

    def _now(self, at: float | None) -> float:
        raw = self._clock() if at is None else at
        return _check_finite_non_negative(raw, "at")

    def _prune_bucket(
        self,
        table: OrderedDict[Any, deque[FailureEvent]],
        key: Any,
        now: float,
    ) -> tuple[FailureEvent, ...]:
        bucket = table.get(key)
        if bucket is None:
            return ()
        window_s = self.policy.window_s
        while bucket and now - bucket[0].at >= window_s:
            bucket.popleft()
        if not bucket:
            del table[key]
            return ()
        table.move_to_end(key)
        return tuple(bucket)

    def _append_bucket(
        self,
        table: OrderedDict[Any, deque[FailureEvent]],
        key: Any,
        event: FailureEvent,
        now: float,
    ) -> None:
        bucket = table.get(key)
        if bucket is None:
            bucket = deque()
            table[key] = bucket
        window_s = self.policy.window_s
        while bucket and now - bucket[0].at >= window_s:
            bucket.popleft()
        _insert_sorted(bucket, event, self.policy.max_events_per_bucket)
        table.move_to_end(key)
        while len(table) > self.policy.max_buckets:
            table.popitem(last=False)

    def _evaluate_locked(
        self,
        scope_key: tuple[str, str],
        script_hash: str | None,
        now: float,
    ) -> Verdict:
        cfg = self.policy
        scope_events = self._prune_bucket(self._scopes, scope_key, now)
        script_events = (
            self._prune_bucket(self._scripts, (*scope_key, script_hash), now)
            if script_hash is not None
            else ()
        )
        burst_scope = _window_slice(scope_events, cfg.throttle_window_s, now)
        burst_script = _window_slice(script_events, cfg.throttle_window_s, now)

        scope_core_s = sum(ev.core_s for ev in scope_events)
        script_core_s = sum(ev.core_s for ev in script_events)
        burst_scope_core_s = sum(ev.core_s for ev in burst_scope)
        burst_script_core_s = sum(ev.core_s for ev in burst_script)

        counts = {
            "scope_key": scope_key,
            "script_hash": script_hash,
            "scope_failures": len(scope_events),
            "scope_core_s": scope_core_s,
            "script_failures": len(script_events),
            "script_core_s": script_core_s,
            "burst_scope_failures": len(burst_scope),
            "burst_scope_core_s": burst_scope_core_s,
            "burst_script_failures": len(burst_script),
            "burst_script_core_s": burst_script_core_s,
        }

        scope_throttle_until = _rule_clear_at(
            burst_scope,
            cfg.throttle_window_s,
            count_limit=cfg.scope_throttle_failures,
            core_limit=cfg.scope_throttle_core_s,
        )
        script_throttle_until = _rule_clear_at(
            burst_script,
            cfg.throttle_window_s,
            count_limit=cfg.script_throttle_failures,
            core_limit=cfg.script_throttle_core_s,
        )
        if scope_throttle_until is not None or script_throttle_until is not None:
            if scope_throttle_until is not None and (
                script_throttle_until is None or scope_throttle_until >= script_throttle_until
            ):
                reason = REASON_SCOPE_THROTTLED
                until = scope_throttle_until
            else:
                reason = REASON_SCRIPT_THROTTLED
                until = float(script_throttle_until)
            raw_wait = max(0.0, until - now)
            retry_after_s = round(min(cfg.max_retry_after_s, max(cfg.min_retry_after_s, raw_wait)), 3)
            return Verdict(
                decision=THROTTLE,
                reason=reason,
                retry_after_s=retry_after_s,
                expires_at=until,
                **counts,
            )

        script_iso_until = _rule_clear_at(
            script_events,
            cfg.window_s,
            count_limit=cfg.script_isolate_failures,
            core_limit=float("inf"),
        )
        scope_iso_until = _rule_clear_at(
            scope_events,
            cfg.window_s,
            count_limit=cfg.scope_isolate_failures,
            core_limit=cfg.scope_isolate_core_s,
        )
        if script_iso_until is not None or scope_iso_until is not None:
            if scope_iso_until is not None and (
                script_iso_until is None or scope_iso_until >= script_iso_until
            ):
                reason = REASON_SCOPE_ISOLATED
                until = scope_iso_until
            else:
                reason = REASON_SCRIPT_ISOLATED
                until = float(script_iso_until)
            return Verdict(
                decision=ISOLATE_SOLO,
                reason=reason,
                expires_at=until,
                **counts,
            )

        return Verdict(decision=ALLOW_SHARED, reason=REASON_CLEAN, **counts)

    def record_failure(
        self,
        tenant: str,
        scope: str | None,
        error_code: str,
        *,
        core_s: float = 0.0,
        wall_s: float | None = None,
        script_hash: str | None = None,
        at: float | None = None,
    ) -> Verdict:
        """Record a call failure if it qualifies as heavy, and return the updated verdict."""
        scope_key = _normalize_scope_key(tenant, scope)
        norm_hash = _normalize_script_hash(script_hash)
        burn = _check_finite_non_negative(core_s, "core_s")
        elapsed = None if wall_s is None else _check_finite_non_negative(wall_s, "wall_s")
        heavy = is_heavy_failure(error_code, burn, wall_s=elapsed, policy=self.policy)
        with self._lock:
            now = self._now(at)
            if heavy:
                event = FailureEvent(
                    at=now,
                    error_code=error_code,
                    core_s=burn,
                    wall_s=elapsed,
                    script_hash=norm_hash,
                )
                self._append_bucket(self._scopes, scope_key, event, now)
                if norm_hash is not None:
                    self._append_bucket(self._scripts, (*scope_key, norm_hash), event, now)
            return self._evaluate_locked(scope_key, norm_hash, now)

    def check(
        self,
        tenant: str,
        scope: str | None = None,
        *,
        script_hash: str | None = None,
        at: float | None = None,
    ) -> Verdict:
        """Return the current deterministic verdict without mutating failure history."""
        scope_key = _normalize_scope_key(tenant, scope)
        norm_hash = _normalize_script_hash(script_hash)
        with self._lock:
            now = self._now(at)
            return self._evaluate_locked(scope_key, norm_hash, now)

    def prune(self, *, at: float | None = None) -> int:
        """Drop expired events and empty buckets across all scopes and scripts."""
        dropped = 0
        with self._lock:
            now = self._now(at)
            window_s = self.policy.window_s
            for table in (self._scopes, self._scripts):
                empty_keys: list[Any] = []
                for key, bucket in table.items():
                    while bucket and now - bucket[0].at >= window_s:
                        bucket.popleft()
                        dropped += 1
                    if not bucket:
                        empty_keys.append(key)
                for key in empty_keys:
                    del table[key]
        return dropped

    def reset(self, tenant: str | None = None, scope: str | None = None) -> None:
        """Clear recorded history globally, for one tenant, or for one ``(tenant, scope)``."""
        with self._lock:
            if tenant is None:
                self._scopes.clear()
                self._scripts.clear()
                return
            if not isinstance(tenant, str) or not tenant.strip():
                raise ValueError("tenant must be a non-empty string")
            norm_tenant = tenant.strip()
            if scope is None:
                for key in [k for k in self._scopes if k[0] == norm_tenant]:
                    del self._scopes[key]
                for key in [k for k in self._scripts if k[0] == norm_tenant]:
                    del self._scripts[key]
                return
            scope_key = _normalize_scope_key(norm_tenant, scope)
            self._scopes.pop(scope_key, None)
            for key in [k for k in self._scripts if k[:2] == scope_key]:
                del self._scripts[key]

    def stats(self) -> dict[str, int]:
        """Snapshot of tracked buckets and events."""
        with self._lock:
            return {
                "scope_buckets": len(self._scopes),
                "script_buckets": len(self._scripts),
                "scope_events": sum(len(dq) for dq in self._scopes.values()),
                "script_events": sum(len(dq) for dq in self._scripts.values()),
            }
