"""Policy-driven multi-backend router for render compute tiers.

Routes calls across ``home_gpu``, ``cloudflare``, ``azure_medium`` (``Standard_F16ads_v7``),
``azure_large`` (``Standard_F32ads_v7``), and ``azure_aca`` using hardware kind (GPU/CPU),
proved ops and image labels, workspace scope allowlists, observed ``peak_memory_gb`` / wall /
disk fit, relative cost-per-core-hour, and cached circuit-breaker backoff.

Switched OFF by default: ``RouterPolicy.from_env(env)`` returns ``enabled=False`` unless
``RENDER_ROUTER_POLICY`` is explicitly set. When off, ``MultiBackendRouter`` passes all
calls directly to its default backend (``azure_aca``) with zero policy overrides.

Pure and cloud-free: imports only stdlib plus ``light``, ``ops``, and ``pool.RESERVE_GIB``.
Backends are injected as objects implementing ``has_room``, ``prefers_vm_over_idle``, and
either ``submit`` or ``begin_create_sandbox``; ``has_room()``, ``prefers_vm_over_idle()``,
and ``health()`` never trigger network calls.
"""

from __future__ import annotations

import inspect
import json
import math
import re
import threading
import time
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
from types import SimpleNamespace
from typing import Any

from .. import light, ops
from .pool import ASKS, RESERVE_GIB

#: Environment variable that enables and configures ``MultiBackendRouter``.
POLICY_ENV = "RENDER_ROUTER_POLICY"

BACKEND_HOME_GPU = "home_gpu"
BACKEND_CLOUDFLARE = "cloudflare"
BACKEND_AZURE_MEDIUM = "azure_medium"
BACKEND_AZURE_LARGE = "azure_large"
BACKEND_AZURE_ACA = "azure_aca"
BACKEND_NAMES = (
    BACKEND_HOME_GPU,
    BACKEND_CLOUDFLARE,
    BACKEND_AZURE_MEDIUM,
    BACKEND_AZURE_LARGE,
    BACKEND_AZURE_ACA,
)

#: Shared labels matching the existing tier adapters without importing cloud modules.
NAME_LABEL = "sandbox"
PROVISIONING_LABEL = "provisioning"
WORK_LABEL = "work_s"
SIZE_LABEL = "vm_size"
PLACE_LABEL = "place"
CLOUDFLARE_PLACE = "cloudflare"
MACHINE_LABEL = "machine"
GPU_ONLY_LABEL = "gpu_only"
PEAK_MEMORY_LABEL = "peak_memory_gb"
INPUT_BYTES_LABEL = "input_bytes"
WALL_LABEL = "wall_s"
VRAM_LABEL = "vram_gib"

#: Operations and worker names that stay on backends declaring ``allow_film`` / ``allow_steady``.
FILM_OPS = ("kernel.", "reference.read", "footage.measure", "scene.frame", "verify.replay")
STEADY_NAMES = ("host-", "session-rs_", "warm-", "verify-")
MODEL_LABELS: Mapping[str, tuple[str, str]] = {
    name: spec.image_label for name, spec in ops.OPS.items() if spec.image_label
}

#: Box id prefixes for forwarding client/status/delete calls to the owning backend.
VM_PREFIX = "render-vm-"
CLOUDFLARE_PREFIX = "render-cf-"
HOME_GPU_PREFIXES = ("render-hg-", "render-home-", "render-gpu-")

#: Baseline dimensions matching the repo's tier definitions.
MEASURED_VCPU = ops.CPU_SEAT_UNITS
MEASURED_GIB = 32
DEFAULT_INPUT_ROOM = 3
DEFAULT_HEAVY_S = 150.0
DEFAULT_BREAKER_THRESHOLD = 3
DEFAULT_BREAKER_BASE_S = 30.0
DEFAULT_BREAKER_MAX_S = 300.0
DEFAULT_BREAKER_DECAY_S = 300.0

_PLAIN_HOST_RE = re.compile(r"^[a-z0-9.-]+$")
_SCOPE_RE = re.compile(r"^(?:\*|ws-[A-Za-z0-9_-]+|[A-Za-z0-9][A-Za-z0-9_.:-]*)$")
_DISABLED_VALUES = frozenset({"", "0", "false", "off", "no", "none"})
_RETRYABLE_TOKENS = (
    "QuotaExceeded",
    "TooManyRequests",
    "Too Many Requests",
    "AllocationFailed",
    "OverconstrainedZonalAllocation",
    "OverconstrainedAllocation",
    "SkuNotAvailable",
    "SpotVMNotAvailable",
    "NotAvailableForSubscription",
    "ZonalAllocationFailed",
    "Unavailable",
    "HOME_GPU_UNAVAILABLE",
)
_RETRYABLE_CLASSES = frozenset({
    "CreateRefused",
    "CloudflareFull",
    "HomeGpuUnavailable",
    "GceFull",
    "CodeUnusable",
    "UnknownStart",
})


class RouterExhausted(RuntimeError):
    """Raised when no eligible backend can accept a call; carries status 429 for line retry."""

    status_code = 429
    no_answer = True

    def __init__(
        self,
        message: str,
        *,
        attempts: Iterable[tuple[str, str]] = (),
        rejected: Mapping[str, str] | None = None,
    ) -> None:
        super().__init__(message)
        self.attempts = tuple(attempts)
        self.rejected = dict(rejected or {})


@dataclass(frozen=True)
class BackendSpec:
    """Routing rules and resource limits for one backend tier.

    ``cost_per_core_hour`` is a relative routing weight (lower is preferred among
    equally eligible candidates), not a billing tariff.
    """

    name: str
    kind: str = "cpu"
    enabled: bool = True
    vm_size: str | None = None
    vcpu: int = 16
    gib: float = 32.0
    disk_gb: float = 256.0
    image_gb: float = 0.0
    memory_reserve_gb: float = RESERVE_GIB
    vram_gib: float = 0.0
    cost_per_core_hour: float = 0.10
    priority: int = 100
    scopes: frozenset[str] = frozenset({"*"})
    proved_ops: frozenset[str] = frozenset({"*"})
    proved_labels: Mapping[str, str] = field(default_factory=dict)
    hosts: frozenset[str] = frozenset({"*"})
    plain_hosts_only: bool = False
    max_wall_s: float | None = None
    disk_multiplier: int = DEFAULT_INPUT_ROOM
    allow_film: bool = False
    allow_steady: bool = False
    allow_spot: bool = True
    heavy_s: float = DEFAULT_HEAVY_S
    min_work_s: float = 0.0
    light_only: bool = False

    def __post_init__(self) -> None:
        if self.name not in BACKEND_NAMES:
            raise ValueError(f"unknown backend {self.name!r}; expected one of {BACKEND_NAMES}")
        if self.kind not in ("cpu", "gpu"):
            raise ValueError(f"{self.name}: kind must be 'cpu' or 'gpu'")
        if isinstance(self.vcpu, bool) or self.vcpu <= 0:
            raise ValueError(f"{self.name}: vcpu must be a positive integer")
        if not (math.isfinite(self.gib) and self.gib > 0):
            raise ValueError(f"{self.name}: gib must be finite and > 0")
        if not (math.isfinite(self.disk_gb) and self.disk_gb > 0):
            raise ValueError(f"{self.name}: disk_gb must be finite and > 0")
        if not (math.isfinite(self.image_gb) and 0 <= self.image_gb < self.disk_gb):
            raise ValueError(f"{self.name}: image_gb must be >= 0 and < disk_gb")
        if not (math.isfinite(self.memory_reserve_gb) and 0 <= self.memory_reserve_gb < self.gib):
            raise ValueError(f"{self.name}: memory_reserve_gb must be >= 0 and < gib")
        if not (math.isfinite(self.vram_gib) and self.vram_gib >= 0):
            raise ValueError(f"{self.name}: vram_gib must be finite and >= 0")
        if not (math.isfinite(self.cost_per_core_hour) and self.cost_per_core_hour >= 0):
            raise ValueError(f"{self.name}: cost_per_core_hour must be finite and >= 0")
        if self.max_wall_s is not None and not (math.isfinite(self.max_wall_s) and self.max_wall_s > 0):
            raise ValueError(f"{self.name}: max_wall_s must be finite and > 0")
        if self.disk_multiplier < 1:
            raise ValueError(f"{self.name}: disk_multiplier must be >= 1")
        if not (math.isfinite(self.heavy_s) and self.heavy_s >= 0):
            raise ValueError(f"{self.name}: heavy_s must be finite and >= 0")
        if not (math.isfinite(self.min_work_s) and self.min_work_s >= 0):
            raise ValueError(f"{self.name}: min_work_s must be finite and >= 0")

    @property
    def usable_gib(self) -> float:
        return max(0.0, self.gib - self.memory_reserve_gb)

    @property
    def usable_disk_bytes(self) -> float:
        return max(0.0, (self.disk_gb - self.image_gb) * 1e9)


def default_backends() -> dict[str, BackendSpec]:
    """Default specs for the five canonical backends."""
    return {
        BACKEND_HOME_GPU: BackendSpec(
            name=BACKEND_HOME_GPU,
            kind="gpu",
            enabled=False,
            vcpu=16,
            gib=64.0,
            disk_gb=200.0,
            image_gb=0.0,
            memory_reserve_gb=RESERVE_GIB,
            vram_gib=12.0,
            cost_per_core_hour=0.0,
            priority=10,
            scopes=frozenset(),
            proved_ops=frozenset(),
            allow_spot=False,
            heavy_s=0.0,
        ),
        BACKEND_CLOUDFLARE: BackendSpec(
            name=BACKEND_CLOUDFLARE,
            kind="cpu",
            enabled=False,
            vcpu=8,
            gib=24.0,
            disk_gb=40.0,
            image_gb=0.0,
            memory_reserve_gb=light.MEMORY_RESERVE_GB,
            cost_per_core_hour=0.04,
            priority=20,
            scopes=frozenset(),
            proved_ops=frozenset(),
            plain_hosts_only=True,
            max_wall_s=light.OP_MAX_S * 3,
            allow_spot=False,
            heavy_s=0.0,
        ),
        BACKEND_AZURE_MEDIUM: BackendSpec(
            name=BACKEND_AZURE_MEDIUM,
            kind="cpu",
            enabled=True,
            vm_size="Standard_F16ads_v7",
            vcpu=16,
            gib=64.0,
            disk_gb=256.0,
            memory_reserve_gb=RESERVE_GIB,
            cost_per_core_hour=0.05,
            priority=30,
            scopes=frozenset({"*"}),
            proved_ops=frozenset({"*"}),
            allow_spot=True,
            heavy_s=DEFAULT_HEAVY_S,
        ),
        BACKEND_AZURE_LARGE: BackendSpec(
            name=BACKEND_AZURE_LARGE,
            kind="cpu",
            enabled=True,
            vm_size="Standard_F32ads_v7",
            vcpu=32,
            gib=128.0,
            disk_gb=256.0,
            memory_reserve_gb=RESERVE_GIB,
            cost_per_core_hour=0.05,
            priority=40,
            scopes=frozenset({"*"}),
            proved_ops=frozenset({"*"}),
            allow_spot=True,
            heavy_s=DEFAULT_HEAVY_S,
        ),
        BACKEND_AZURE_ACA: BackendSpec(
            name=BACKEND_AZURE_ACA,
            kind="cpu",
            enabled=True,
            vcpu=16,
            gib=32.0,
            disk_gb=320.0,
            memory_reserve_gb=RESERVE_GIB,
            cost_per_core_hour=0.10,
            priority=50,
            scopes=frozenset({"*"}),
            proved_ops=frozenset({"*"}),
            allow_film=True,
            allow_steady=True,
            allow_spot=True,
            heavy_s=0.0,
        ),
    }


def _parse_str_set(value: Any, field_name: str, *, validate_scope: bool = False) -> frozenset[str]:
    if isinstance(value, str):
        items = [part.strip() for part in value.split(",") if part.strip()]
    elif isinstance(value, Iterable) and not isinstance(value, Mapping):
        items = list(value)
    else:
        raise ValueError(f"{field_name} must be a list of strings")
    out: set[str] = set()
    for item in items:
        if not isinstance(item, str) or not item:
            raise ValueError(f"{field_name} entries must be non-empty strings")
        if validate_scope and not _SCOPE_RE.match(item):
            raise ValueError(f"{field_name} contains invalid scope {item!r}")
        out.add(item)
    return frozenset(out)


def _backend_from_doc(base: BackendSpec, doc: Mapping[str, Any]) -> BackendSpec:
    if not isinstance(doc, Mapping):
        raise ValueError(f"backend {base.name} config must be an object")
    given = dict(doc)
    updates: dict[str, Any] = {}
    for key in ("kind", "vm_size"):
        if key in given:
            val = given.pop(key)
            if val is not None and not isinstance(val, str):
                raise ValueError(f"{base.name}.{key} must be a string")
            updates[key] = val
    for key in ("enabled", "plain_hosts_only", "allow_film", "allow_steady", "allow_spot", "light_only"):
        if key in given:
            val = given.pop(key)
            if not isinstance(val, bool):
                raise ValueError(f"{base.name}.{key} must be a boolean")
            updates[key] = val
    for key in ("vcpu", "priority", "disk_multiplier"):
        if key in given:
            val = given.pop(key)
            if isinstance(val, bool) or not isinstance(val, int):
                raise ValueError(f"{base.name}.{key} must be an integer")
            updates[key] = val
    for key in ("gib", "disk_gb", "image_gb", "memory_reserve_gb", "vram_gib", "cost_per_core_hour", "heavy_s", "min_work_s"):
        if key in given:
            val = given.pop(key)
            if isinstance(val, bool) or not isinstance(val, (int, float)):
                raise ValueError(f"{base.name}.{key} must be a number")
            updates[key] = float(val)
    if "max_wall_s" in given:
        val = given.pop("max_wall_s")
        if val is not None and (isinstance(val, bool) or not isinstance(val, (int, float))):
            raise ValueError(f"{base.name}.max_wall_s must be a number or null")
        updates["max_wall_s"] = None if val is None else float(val)
    if "scopes" in given:
        updates["scopes"] = _parse_str_set(given.pop("scopes"), f"{base.name}.scopes", validate_scope=True)
    if "proved_ops" in given:
        updates["proved_ops"] = _parse_str_set(given.pop("proved_ops"), f"{base.name}.proved_ops")
    if "hosts" in given:
        updates["hosts"] = _parse_str_set(given.pop("hosts"), f"{base.name}.hosts")
    if "proved_labels" in given:
        val = given.pop("proved_labels")
        if not isinstance(val, Mapping) or not all(isinstance(k, str) and isinstance(v, str) for k, v in val.items()):
            raise ValueError(f"{base.name}.proved_labels must be a string->string map")
        updates["proved_labels"] = dict(val)
    if given:
        raise ValueError(f"unknown fields for backend {base.name}: {', '.join(sorted(given))}")
    return replace(base, **updates)


@dataclass(frozen=True)
class RouterPolicy:
    """Routing policy parsed from ``RENDER_ROUTER_POLICY``. Off unless explicitly enabled."""

    enabled: bool = False
    backends: Mapping[str, BackendSpec] = field(default_factory=default_backends)
    breaker_threshold: int = DEFAULT_BREAKER_THRESHOLD
    breaker_base_s: float = DEFAULT_BREAKER_BASE_S
    breaker_max_s: float = DEFAULT_BREAKER_MAX_S
    breaker_decay_s: float = DEFAULT_BREAKER_DECAY_S
    allow_gpu_to_cpu_fallback: bool = False

    def __post_init__(self) -> None:
        unknown = sorted(set(self.backends) - set(BACKEND_NAMES))
        if unknown:
            raise ValueError(f"unknown backends in policy: {', '.join(unknown)}")
        if isinstance(self.breaker_threshold, bool) or self.breaker_threshold < 1:
            raise ValueError("breaker_threshold must be >= 1")
        if not (math.isfinite(self.breaker_base_s) and self.breaker_base_s >= 0):
            raise ValueError("breaker_base_s must be finite and >= 0")
        if not (math.isfinite(self.breaker_max_s) and self.breaker_max_s >= self.breaker_base_s):
            raise ValueError("breaker_max_s must be finite and >= breaker_base_s")
        if not (math.isfinite(self.breaker_decay_s) and self.breaker_decay_s >= 0):
            raise ValueError("breaker_decay_s must be finite and >= 0")

    @classmethod
    def from_dict(cls, doc: Mapping[str, Any], *, default_enabled: bool = True) -> RouterPolicy:
        if not isinstance(doc, Mapping):
            raise ValueError(f"{POLICY_ENV} must be a JSON object")
        given = dict(doc)
        enabled = given.pop("enabled", default_enabled)
        if not isinstance(enabled, bool):
            raise ValueError("enabled must be a boolean")
        allow_fallback = given.pop("allow_gpu_to_cpu_fallback", False)
        if not isinstance(allow_fallback, bool):
            raise ValueError("allow_gpu_to_cpu_fallback must be a boolean")
        breaker_threshold = given.pop("breaker_threshold", DEFAULT_BREAKER_THRESHOLD)
        if isinstance(breaker_threshold, bool) or not isinstance(breaker_threshold, int):
            raise ValueError("breaker_threshold must be an integer")
        breaker_base_s = given.pop("breaker_base_s", DEFAULT_BREAKER_BASE_S)
        breaker_max_s = given.pop("breaker_max_s", DEFAULT_BREAKER_MAX_S)
        breaker_decay_s = given.pop("breaker_decay_s", DEFAULT_BREAKER_DECAY_S)
        for key, value in (
            ("breaker_base_s", breaker_base_s),
            ("breaker_max_s", breaker_max_s),
            ("breaker_decay_s", breaker_decay_s),
        ):
            if isinstance(value, bool) or not isinstance(value, (int, float)):
                raise ValueError(f"{key} must be a number")
        merged = default_backends()
        raw_backends = given.pop("backends", None)
        if raw_backends is not None:
            if not isinstance(raw_backends, Mapping):
                raise ValueError("backends must be an object keyed by backend name")
            for name, raw_spec in raw_backends.items():
                if name not in merged:
                    raise ValueError(f"unknown backend {name!r}; expected one of {BACKEND_NAMES}")
                merged[name] = _backend_from_doc(merged[name], raw_spec)
        if given:
            raise ValueError(f"unknown policy fields: {', '.join(sorted(given))}")
        return cls(
            enabled=enabled,
            backends=merged,
            breaker_threshold=breaker_threshold,
            breaker_base_s=float(breaker_base_s),
            breaker_max_s=float(breaker_max_s),
            breaker_decay_s=float(breaker_decay_s),
            allow_gpu_to_cpu_fallback=allow_fallback,
        )

    @classmethod
    def from_env(cls, env: Mapping[str, str]) -> RouterPolicy:
        raw = str(env.get(POLICY_ENV) or "").strip()
        if raw.lower() in _DISABLED_VALUES:
            return cls(enabled=False)
        try:
            doc = json.loads(raw)
        except ValueError as error:
            raise ValueError(f"{POLICY_ENV} must be valid JSON: {error}") from None
        return cls.from_dict(doc, default_enabled=True)


def router_policy_enabled(env: Mapping[str, str]) -> bool:
    """True only when ``RENDER_ROUTER_POLICY`` is set and enables routing."""
    return RouterPolicy.from_env(env).enabled


@dataclass
class _BreakerState:
    consecutive_failures: int = 0
    trips: int = 0
    open_until: float = 0.0
    last_failure_at: float | None = None
    last_success_at: float | None = None
    last_error: str | None = None


class CircuitBreaker:
    """Per-backend in-memory circuit breaker with exponential backoff and quiet decay."""

    def __init__(
        self,
        *,
        threshold: int = DEFAULT_BREAKER_THRESHOLD,
        base_s: float = DEFAULT_BREAKER_BASE_S,
        max_s: float = DEFAULT_BREAKER_MAX_S,
        decay_s: float = DEFAULT_BREAKER_DECAY_S,
    ) -> None:
        self.threshold = threshold
        self.base_s = base_s
        self.max_s = max_s
        self.decay_s = decay_s
        self._lock = threading.Lock()
        self._states: dict[str, _BreakerState] = {}

    def _get(self, name: str) -> _BreakerState:
        state = self._states.get(name)
        if state is None:
            state = _BreakerState()
            self._states[name] = state
        return state

    def _apply_decay(self, state: _BreakerState, now: float) -> None:
        if (
            state.open_until <= now
            and state.consecutive_failures > 0
            and state.last_failure_at is not None
            and now - state.last_failure_at >= self.decay_s
        ):
            state.consecutive_failures = 0
            state.trips = 0

    def is_open(self, name: str, now: float) -> bool:
        """Pure cached check: True while the backend is resting under an open circuit."""
        with self._lock:
            state = self._states.get(name)
            if state is None:
                return False
            self._apply_decay(state, now)
            return now < state.open_until

    def record_success(self, name: str, now: float) -> None:
        with self._lock:
            state = self._get(name)
            state.consecutive_failures = 0
            state.trips = 0
            state.open_until = 0.0
            state.last_success_at = now
            state.last_error = None

    def record_failure(self, name: str, now: float, reason: str = "") -> float:
        """Record one failure; returns the new ``open_until`` timestamp (0.0 when still closed)."""
        with self._lock:
            state = self._get(name)
            self._apply_decay(state, now)
            state.last_failure_at = now
            state.last_error = reason[:200] if reason else None
            was_half_open = state.trips > 0 and now >= state.open_until
            state.consecutive_failures += 1
            if was_half_open or state.consecutive_failures >= self.threshold:
                state.trips += 1
                backoff = min(self.max_s, self.base_s * (2 ** (state.trips - 1)))
                state.open_until = now + backoff
            return state.open_until

    def snapshot(self, name: str, now: float) -> dict[str, Any]:
        with self._lock:
            state = self._states.get(name)
            if state is None:
                return {
                    "state": "closed",
                    "consecutive_failures": 0,
                    "trips": 0,
                    "retry_after_s": 0.0,
                    "last_error": None,
                }
            self._apply_decay(state, now)
            if now < state.open_until:
                status = "open"
                retry_after = round(state.open_until - now, 3)
            elif state.trips > 0:
                status = "half_open"
                retry_after = 0.0
            else:
                status = "closed"
                retry_after = 0.0
            return {
                "state": status,
                "consecutive_failures": state.consecutive_failures,
                "trips": state.trips,
                "retry_after_s": retry_after,
                "last_error": state.last_error,
            }


@dataclass(frozen=True)
class RouteRequest:
    """Normalized routing attributes extracted without performing any I/O."""

    op: str
    scope: str | None
    labels: Mapping[str, Any]
    spec: Any
    hosts: tuple[str, ...]
    past: light.Past | None
    peak_memory_gb: float | None
    wall_s: float | None
    input_bytes: int
    vram_gib: float | None
    work_s: float
    disk_id: str | None
    is_film: bool
    is_steady: bool
    wants_spot: bool
    gpu_only: bool
    gpu_preferred: bool


@dataclass(frozen=True)
class RouteDecision:
    """Ranked eligible backend names plus per-backend rejection reasons."""

    candidates: tuple[str, ...]
    rejected: Mapping[str, str]
    reason: str = "policy"


def _finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            parsed = float(text)
        except ValueError:
            return None
        return parsed if math.isfinite(parsed) else None
    return None


def _coerce_past(past: Any) -> light.Past | None:
    if past is None:
        return None
    if isinstance(past, light.Past):
        return past
    if isinstance(past, Mapping):
        return light.past_of(past)
    return None


def _extract_hosts(hosts: Iterable[str] | None, egress_policy: Any) -> tuple[str, ...]:
    if hosts:
        return tuple(str(h) for h in hosts if h)
    if egress_policy is not None:
        return tuple(str(rule.pattern) for rule in (getattr(egress_policy, "host_rules", None) or ()) if getattr(rule, "pattern", None))
    return ()


def _extract_input_bytes(call: Any, labels: Mapping[str, Any], explicit: int | None) -> int:
    if explicit is not None:
        return max(0, int(explicit))
    from_label = _finite_float(labels.get(INPUT_BYTES_LABEL))
    if from_label is not None:
        return max(0, int(from_label))
    inputs = getattr(call, "inputs", None) or ()
    total = 0
    for item in inputs:
        raw = item.get("bytes", 0) if isinstance(item, Mapping) else getattr(item, "bytes", 0)
        total += max(0, int(raw or 0))
    return total


def _extract_wall_s(call: Any, labels: Mapping[str, Any], explicit: float | None) -> float | None:
    if explicit is not None:
        return _finite_float(explicit)
    for source in (
        getattr(call, "wall_s", None),
        (getattr(call, "limits", None) or {}).get("wall_s") if isinstance(getattr(call, "limits", None), Mapping) else None,
        labels.get(WALL_LABEL),
    ):
        found = _finite_float(source)
        if found is not None:
            return found
    return None


def _is_retryable_error(error: BaseException) -> bool:
    if getattr(error, "status_code", None) == 429 or getattr(error, "no_answer", False) is True:
        return True
    if type(error).__name__ in _RETRYABLE_CLASSES:
        return True
    if isinstance(error, (TimeoutError, ConnectionError)):
        return True
    text = str(error)
    return any(token in text for token in _RETRYABLE_TOKENS)


def _cached_has_room(backend: Any, kw: Mapping[str, Any] | None) -> bool:
    """Call ``backend.has_room`` without ever raising or performing extra lookups."""
    fn = getattr(backend, "has_room", None)
    if not callable(fn):
        return False
    try:
        sig = inspect.signature(fn)
    except (TypeError, ValueError):
        return bool(fn(kw)) if kw is not None else bool(fn())
    params = list(sig.parameters.values())
    if not params:
        return bool(fn())
    accepts_var = any(p.kind is inspect.Parameter.VAR_POSITIONAL for p in params)
    if accepts_var or len(params) >= 1:
        return bool(fn(kw))
    return bool(fn())


def _backend_proved_info(backend: Any) -> tuple[frozenset[str] | None, Mapping[str, str] | None, frozenset[str] | None]:
    """Read optional cached settings from a backend object with zero network calls."""
    settings = getattr(backend, "settings", None)
    if settings is None:
        return None, None, None
    raw_ops = getattr(settings, "proved_ops", None)
    proved_ops = frozenset(str(o) for o in raw_ops) if raw_ops is not None else None
    raw_labels = getattr(settings, "proved", None)
    proved_labels = {str(k): str(v) for k, v in raw_labels.items()} if isinstance(raw_labels, Mapping) else None
    raw_scopes = getattr(settings, "scopes", None)
    scopes = frozenset(str(s) for s in raw_scopes) if raw_scopes is not None else None
    return proved_ops, proved_labels, scopes


def _backend_allows_spot(backend: Any, spec: BackendSpec) -> bool:
    if not spec.allow_spot:
        return False
    settings = getattr(backend, "settings", None)
    if settings is not None and hasattr(settings, "spot"):
        return bool(settings.spot)
    return True


def _backend_hosts(backend: Any, spec: BackendSpec) -> frozenset[str]:
    if spec.hosts != {"*"}:
        return spec.hosts
    settings = getattr(backend, "settings", None)
    raw = getattr(settings, "hosts", None) if settings is not None else None
    if raw:
        return frozenset(str(h) for h in raw)
    return spec.hosts


def _accepts_kw(fn: Callable[..., Any], key: str) -> bool:
    try:
        params = inspect.signature(fn).parameters.values()
    except (TypeError, ValueError):
        return False
    return any(p.kind is inspect.Parameter.VAR_KEYWORD or p.name == key for p in params)


class MultiBackendRouter:
    """Policy-driven router across ``home_gpu``, ``cloudflare``, ``azure_medium``, ``azure_large``, and ``azure_aca``."""

    def __init__(
        self,
        backends: Mapping[str, Any],
        policy: RouterPolicy | None = None,
        *,
        default_backend: str = BACKEND_AZURE_ACA,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self.policy = policy if policy is not None else RouterPolicy(enabled=False)
        self.default_backend = default_backend
        self.clock = clock
        self._backends: dict[str, Any] = dict(backends)
        self._lock = threading.Lock()
        self._owners: dict[str, str] = {}
        self._breakers = CircuitBreaker(
            threshold=self.policy.breaker_threshold,
            base_s=self.policy.breaker_base_s,
            max_s=self.policy.breaker_max_s,
            decay_s=self.policy.breaker_decay_s,
        )

    @classmethod
    def from_env(
        cls,
        backends: Mapping[str, Any],
        env: Mapping[str, str],
        *,
        default_backend: str = BACKEND_AZURE_ACA,
        clock: Callable[[], float] = time.time,
    ) -> MultiBackendRouter:
        return cls(backends, RouterPolicy.from_env(env), default_backend=default_backend, clock=clock)

    @property
    def enabled(self) -> bool:
        return self.policy.enabled

    # -- request normalization & selection -----------------------------------------------------------------------------

    def _normalize(
        self,
        call: Any = None,
        *,
        op: str = "",
        spec: Any = None,
        hosts: Iterable[str] | None = None,
        egress_policy: Any = None,
        labels: Mapping[str, Any] | None = None,
        past: Any = None,
        peak_memory_gb: float | None = None,
        wall_s: float | None = None,
        input_bytes: int | None = None,
        vram_gib: float | None = None,
        work_s: float = 0.0,
        disk_id: str | None = None,
        image_id: str | None = None,
        scope: str | None = None,
    ) -> RouteRequest:
        lbl = dict(labels or {})
        resolved_op = str(op or getattr(call, "op", "") or lbl.get("op") or "")
        if resolved_op:
            lbl.setdefault("op", resolved_op)
        resolved_spec = spec if spec is not None else ops.OPS.get(resolved_op)
        resolved_scope = (
            scope
            or getattr(call, "scope", None)
            or lbl.get(ASKS[3])
            or (lbl.get("scope") if "scope" in lbl else lbl.get("tenant"))
            or None
        )
        resolved_scope = str(resolved_scope) if resolved_scope else None
        resolved_past = _coerce_past(past if past is not None else lbl.get("past"))
        resolved_peak = _finite_float(peak_memory_gb)
        if resolved_peak is None:
            resolved_peak = _finite_float(getattr(call, "peak_memory_gb", None))
        if resolved_peak is None and resolved_past is not None:
            resolved_peak = resolved_past.peak_memory_gb
        if resolved_peak is None:
            resolved_peak = _finite_float(lbl.get(PEAK_MEMORY_LABEL))
        if resolved_peak is None:
            resolved_peak = _finite_float(lbl.get(ASKS[1]))
        resolved_wall = _extract_wall_s(call, lbl, wall_s)
        resolved_inputs = _extract_input_bytes(call, lbl, input_bytes)
        resolved_work = float(work_s) if work_s else (_finite_float(lbl.get(WORK_LABEL)) or 0.0)
        resolved_disk = disk_id if disk_id is not None else image_id
        params = getattr(call, "params", None) if call is not None else None
        spec_machines = tuple(getattr(resolved_spec, "machines", ()) or ())
        gpu_only = (
            (resolved_spec is not None and ops.gpu_bound(resolved_spec, params))
            or str(lbl.get(GPU_ONLY_LABEL) or "") == "1"
        )
        gpu_preferred = (
            gpu_only
            or any(m in ops.GPU_MACHINES for m in spec_machines)
            or str(lbl.get(MACHINE_LABEL) or "") == "gpu"
        )
        resolved_vram = _finite_float(vram_gib)
        if resolved_vram is None:
            resolved_vram = _finite_float(lbl.get(VRAM_LABEL))
        if resolved_vram is None and gpu_only and resolved_spec is not None:
            resolved_vram = float(ops.gpu_seat_vram_gib(resolved_spec))
        is_film = resolved_op.startswith(FILM_OPS)
        worker_name = str(lbl.get(NAME_LABEL) or "")
        is_steady = (
            worker_name.startswith(STEADY_NAMES)
            or bool(getattr(call, "session_id", None))
            or bool(getattr(call, "hold_s", 0))
            or bool(lbl.get("session_id"))
            or bool(lbl.get("hold_s"))
        )
        wants_spot = str(lbl.get(PROVISIONING_LABEL) or "") == "spot" or getattr(call, "provisioning", None) == "spot"
        return RouteRequest(
            op=resolved_op,
            scope=resolved_scope,
            labels=lbl,
            spec=resolved_spec,
            hosts=_extract_hosts(hosts, egress_policy),
            past=resolved_past,
            peak_memory_gb=resolved_peak,
            wall_s=resolved_wall,
            input_bytes=resolved_inputs,
            vram_gib=resolved_vram,
            work_s=resolved_work,
            disk_id=str(resolved_disk) if resolved_disk is not None else None,
            is_film=is_film,
            is_steady=is_steady,
            wants_spot=wants_spot,
            gpu_only=gpu_only,
            gpu_preferred=gpu_preferred,
        )

    def _ineligible_reason(self, name: str, bspec: BackendSpec, req: RouteRequest, now: float) -> str | None:
        backend = self._backends.get(name)
        if backend is None:
            return "unregistered"
        if not bspec.enabled:
            return "disabled"
        if self._breakers.is_open(name, now):
            return "circuit_open"
        if req.is_film and not bspec.allow_film:
            return "film_disallowed"
        if req.is_steady and not bspec.allow_steady:
            return "steady_disallowed"
        if req.gpu_only and not self.policy.allow_gpu_to_cpu_fallback and bspec.kind != "gpu":
            return "gpu_required"
        if req.wants_spot and not _backend_allows_spot(backend, bspec):
            return "spot_disallowed"
        if req.work_s < bspec.min_work_s:
            return "work_below_min"

        # Scope allowlists: policy and backend settings both restrict (never widen each other).
        backend_ops, backend_labels, backend_scopes = _backend_proved_info(backend)
        if bspec.scopes != {"*"} and (req.scope is None or req.scope not in bspec.scopes):
            return "scope_denied"
        if backend_scopes is not None and backend_scopes != {"*"} and (req.scope is None or req.scope not in backend_scopes):
            return "scope_denied"

        # Proved ops and image labels (zero network calls).
        if bspec.proved_ops != {"*"} and req.op not in bspec.proved_ops:
            return "op_unproved"
        if backend_ops is not None and backend_ops != {"*"} and req.op not in backend_ops:
            return "op_unproved"
        required_label = getattr(req.spec, "image_label", None) if req.spec is not None else MODEL_LABELS.get(req.op)
        if required_label is not None:
            label_key, label_val = required_label
            if bspec.proved_labels and bspec.proved_labels.get(label_key) != label_val:
                return "label_unproved"
            if backend_labels is not None and backend_labels.get(label_key) != label_val:
                return "label_unproved"
            if not bspec.proved_labels and backend_labels is None and bspec.proved_ops != {"*"}:
                return "label_unproved"
        cached_runs = getattr(backend, "cached_runs", None)
        if callable(cached_runs) and req.disk_id is not None and not cached_runs(req.op, req.disk_id):
            return "code_unproved"

        # Wall, disk, host, VRAM, and memory fit.
        if bspec.max_wall_s is not None and req.wall_s is not None and req.wall_s > bspec.max_wall_s:
            return "wall_exceeds_max"
        if req.input_bytes * bspec.disk_multiplier > bspec.usable_disk_bytes:
            return "disk_insufficient"
        if bspec.plain_hosts_only and any(not _PLAIN_HOST_RE.match(h) for h in req.hosts):
            return "host_invalid"
        allowed_hosts = _backend_hosts(backend, bspec)
        if allowed_hosts != {"*"} and any(h not in allowed_hosts for h in req.hosts):
            return "host_outside_wall"
        if bspec.kind == "gpu" and req.vram_gib is not None and req.vram_gib > bspec.vram_gib:
            return "vram_insufficient"
        if req.peak_memory_gb is not None and req.peak_memory_gb > bspec.usable_gib:
            return "memory_insufficient"

        # Light-op sizing matches ``cloudflare.Settings.fits`` rules.
        if bspec.name == BACKEND_CLOUDFLARE or bspec.light_only:
            if req.op in light.MEASURED_OPS:
                if not light.small(req.past, bspec.vcpu, req.wall_s, bspec.gib):
                    return "not_light"
            elif req.spec is not None:
                units = ops.cpu_seat_units(req.spec, MEASURED_GIB)
                if units * MEASURED_VCPU / ops.CPU_SEAT_UNITS > bspec.vcpu or units * MEASURED_GIB / ops.CPU_SEAT_UNITS > bspec.gib:
                    return "cpu_share_exceeds_backend"

        return None

    def select(
        self,
        call: Any = None,
        *,
        op: str = "",
        spec: Any = None,
        hosts: Iterable[str] | None = None,
        egress_policy: Any = None,
        labels: Mapping[str, Any] | None = None,
        past: Any = None,
        peak_memory_gb: float | None = None,
        wall_s: float | None = None,
        input_bytes: int | None = None,
        vram_gib: float | None = None,
        work_s: float = 0.0,
        disk_id: str | None = None,
        image_id: str | None = None,
        scope: str | None = None,
    ) -> RouteDecision:
        """Compute ranked eligible backends using policy rules and cached state only."""
        if not self.policy.enabled:
            if self.default_backend in self._backends:
                return RouteDecision((self.default_backend,), {}, reason="policy_disabled")
            return RouteDecision((), {self.default_backend: "unregistered"}, reason="policy_disabled")

        req = self._normalize(
            call,
            op=op,
            spec=spec,
            hosts=hosts,
            egress_policy=egress_policy,
            labels=labels,
            past=past,
            peak_memory_gb=peak_memory_gb,
            wall_s=wall_s,
            input_bytes=input_bytes,
            vram_gib=vram_gib,
            work_s=work_s,
            disk_id=disk_id,
            image_id=image_id,
            scope=scope,
        )
        now = self.clock()
        eligible: list[tuple[tuple[Any, ...], str]] = []
        rejected: dict[str, str] = {}
        for name, bspec in self.policy.backends.items():
            reason = self._ineligible_reason(name, bspec, req, now)
            if reason is not None:
                rejected[name] = reason
                continue
            rank = (
                0 if (req.gpu_preferred and bspec.kind == "gpu") else 1,
                bspec.cost_per_core_hour,
                bspec.cost_per_core_hour * bspec.vcpu,
                bspec.vcpu,
                bspec.priority,
                bspec.name,
            )
            eligible.append((rank, name))
        eligible.sort(key=lambda item: item[0])
        return RouteDecision(tuple(name for _, name in eligible), rejected)

    # -- router interface: submit, prefers_vm_over_idle, has_room, health ----------------------------------------------

    def _record_owner(self, result: Any, name: str) -> None:
        if isinstance(result, Mapping):
            box_id = result.get("sandbox_id") or result.get("id") or result.get("ref")
        else:
            box_id = getattr(result, "sandbox_id", None) or getattr(result, "id", None) or getattr(result, "ref", None)
        if isinstance(box_id, str) and box_id:
            with self._lock:
                self._owners[box_id] = name

    def _submit_one(
        self,
        name: str,
        bspec: BackendSpec,
        call: Any,
        worker: Any,
        call_json: Mapping[str, Any] | None,
        create_kw: dict[str, Any],
    ) -> Any:
        backend = self._backends[name]
        merged_labels = dict(create_kw.get("labels") or {})
        if bspec.vm_size:
            merged_labels[SIZE_LABEL] = bspec.vm_size
        if name == BACKEND_CLOUDFLARE:
            merged_labels[PLACE_LABEL] = CLOUDFLARE_PLACE
        call_kw = {**create_kw, "labels": merged_labels}

        submit_fn = getattr(backend, "submit", None)
        if callable(submit_fn):
            extra = {k: v for k, v in call_kw.items() if _accepts_kw(submit_fn, k)}
            result = submit_fn(call, worker, call_json, **extra)
            self._record_owner(result, name)
            return result
        create_fn = getattr(backend, "begin_create_sandbox", None)
        if callable(create_fn):
            result = create_fn(**call_kw).result()
            self._record_owner(result, name)
            return result
        raise RuntimeError(f"backend {name} implements neither submit nor begin_create_sandbox")

    def submit(
        self,
        call: Any = None,
        worker: Any = None,
        call_json: Mapping[str, Any] | None = None,
        *,
        spec: Any = None,
        hosts: Iterable[str] | None = None,
        past: Any = None,
        labels: Mapping[str, Any] | None = None,
        peak_memory_gb: float | None = None,
        wall_s: float | None = None,
        input_bytes: int | None = None,
        vram_gib: float | None = None,
        work_s: float = 0.0,
        egress_policy: Any = None,
        image_id: str | None = None,
        disk_id: str | None = None,
        scope: str | None = None,
        **extra_kw: Any,
    ) -> Any:
        """Route ``call`` across eligible backends in ranked fallback order."""
        create_kw: dict[str, Any] = dict(extra_kw)
        if labels is not None:
            create_kw["labels"] = dict(labels)
        if egress_policy is not None:
            create_kw["egress_policy"] = egress_policy
        if disk_id is not None:
            create_kw["disk_id"] = disk_id
        elif image_id is not None:
            create_kw["disk_id"] = image_id
        if hosts is not None:
            create_kw["hosts"] = tuple(hosts)
        if not self.policy.enabled:
            if self.default_backend not in self._backends:
                raise RouterExhausted(
                    f"default backend {self.default_backend!r} is not registered",
                    rejected={self.default_backend: "unregistered"},
                )
            bspec = self.policy.backends.get(self.default_backend) or default_backends()[BACKEND_AZURE_ACA]
            return self._submit_one(self.default_backend, bspec, call, worker, call_json, create_kw)

        decision = self.select(
            call,
            spec=spec,
            hosts=hosts,
            egress_policy=egress_policy,
            labels=labels,
            past=past,
            peak_memory_gb=peak_memory_gb,
            wall_s=wall_s,
            input_bytes=input_bytes,
            vram_gib=vram_gib,
            work_s=work_s,
            disk_id=disk_id,
            image_id=image_id,
            scope=scope,
        )
        if not decision.candidates:
            summary = ", ".join(f"{k}={v}" for k, v in sorted(decision.rejected.items()))
            raise RouterExhausted(
                f"no eligible backend for call: {summary}",
                rejected=decision.rejected,
            )

        attempts: list[tuple[str, str]] = []
        last_error: BaseException | None = None
        for name in decision.candidates:
            bspec = self.policy.backends[name]
            try:
                result = self._submit_one(name, bspec, call, worker, call_json, create_kw)
            except Exception as error:  # noqa: BLE001 - retryable refusals fall through to next backend
                if not _is_retryable_error(error):
                    raise
                now = self.clock()
                self._breakers.record_failure(name, now, f"{type(error).__name__}: {error}")
                attempts.append((name, f"{type(error).__name__}: {str(error)[:160]}"))
                last_error = error
                continue
            self._breakers.record_success(name, self.clock())
            return result

        summary = "; ".join(f"{name}: {msg}" for name, msg in attempts)
        raise RouterExhausted(
            f"all eligible backends failed: {summary}",
            attempts=attempts,
            rejected=decision.rejected,
        ) from last_error

    def prefers_vm_over_idle(
        self,
        *,
        op: str = "",
        image_id: Any = None,
        hosts: Iterable[str] = (),
        labels: Mapping[str, Any] | None = None,
        work_s: float = 0.0,
        tenant: str = "",
        sandbox_id: str = "",
        spec: Any = None,
        past: Any = None,
        peak_memory_gb: float | None = None,
        wall_s: float | None = None,
        input_bytes: int | None = None,
        vram_gib: float | None = None,
        scope: str | None = None,
    ) -> bool:
        """Cached-only check: True when an eligible non-default backend should bypass an idle sandbox.

        Never calls Azure, Cloudflare, Home GPU, or ``list_sandboxes()``.
        """
        if sandbox_id and (
            str(sandbox_id).startswith(VM_PREFIX)
            or str(sandbox_id).startswith(CLOUDFLARE_PREFIX)
            or any(str(sandbox_id).startswith(prefix) for prefix in HOME_GPU_PREFIXES)
        ):
            return False

        pass_kw = {
            "op": op,
            "image_id": image_id,
            "hosts": tuple(hosts),
            "labels": dict(labels or {}),
            "work_s": work_s,
            "tenant": tenant,
            "sandbox_id": sandbox_id,
        }
        if not self.policy.enabled:
            default = self._backends.get(self.default_backend)
            ask = getattr(default, "prefers_vm_over_idle", None)
            return bool(ask(**pass_kw)) if callable(ask) else False

        lbl = dict(labels or {})
        if op:
            lbl.setdefault("op", op)
        if tenant:
            lbl.setdefault("tenant", tenant)
        hosts_tuple = tuple(hosts)
        req = self._normalize(
            op=op,
            spec=spec,
            hosts=hosts_tuple,
            labels=lbl,
            past=past,
            peak_memory_gb=peak_memory_gb,
            wall_s=wall_s,
            input_bytes=input_bytes,
            vram_gib=vram_gib,
            work_s=work_s,
            image_id=str(image_id) if image_id is not None else None,
            scope=scope,
        )
        if req.is_film or req.is_steady:
            return False

        decision = self.select(
            op=op,
            spec=spec,
            hosts=hosts_tuple,
            labels=lbl,
            past=past,
            peak_memory_gb=peak_memory_gb,
            wall_s=wall_s,
            input_bytes=input_bytes,
            vram_gib=vram_gib,
            work_s=work_s,
            image_id=str(image_id) if image_id is not None else None,
            scope=scope,
        )
        room_kw: dict[str, Any] = {
            "image_id": image_id,
            "disk_id": image_id,
            "hosts": hosts_tuple,
            "egress_policy": SimpleNamespace(host_rules=[SimpleNamespace(pattern=h) for h in hosts_tuple]),
            "labels": lbl,
        }
        for name in decision.candidates:
            if name == self.default_backend:
                return False
            bspec = self.policy.backends[name]
            if req.work_s < bspec.heavy_s:
                continue
            backend = self._backends[name]
            ask = getattr(backend, "prefers_vm_over_idle", None)
            if callable(ask):
                if bool(ask(**pass_kw)):
                    return True
                continue
            if _cached_has_room(backend, room_kw):
                return True
        return False

    def has_room(self, kw: Mapping[str, Any] | None = None, *, backend: str | None = None) -> bool:
        """Cached-only capacity check across eligible backends. Never performs network calls."""
        if not self.policy.enabled:
            target_name = backend or self.default_backend
            target = self._backends.get(target_name)
            return False if target is None else _cached_has_room(target, kw)

        now = self.clock()
        if backend is not None:
            if backend not in self._backends or backend not in self.policy.backends:
                return False
            if not self.policy.backends[backend].enabled or self._breakers.is_open(backend, now):
                return False
            return _cached_has_room(self._backends[backend], kw)

        if kw is not None:
            labels = dict(kw.get("labels") or {})
            decision = self.select(
                op=str(labels.get("op") or kw.get("op") or ""),
                spec=kw.get("spec"),
                hosts=kw.get("hosts"),
                egress_policy=kw.get("egress_policy"),
                labels=labels,
                past=kw.get("past"),
                peak_memory_gb=kw.get("peak_memory_gb"),
                wall_s=kw.get("wall_s"),
                input_bytes=kw.get("input_bytes"),
                vram_gib=kw.get("vram_gib"),
                work_s=float(kw.get("work_s") or 0.0),
                disk_id=kw.get("disk_id"),
                image_id=kw.get("image_id"),
                scope=kw.get("scope"),
            )
            candidates = decision.candidates
        else:
            candidates = tuple(
                name
                for name, bspec in self.policy.backends.items()
                if bspec.enabled and name in self._backends and not self._breakers.is_open(name, now)
            )
        return any(_cached_has_room(self._backends[name], kw) for name in candidates)

    def health(self) -> dict[str, Any]:
        """Cached-only router status snapshot for operators. Never performs network calls."""
        now = self.clock()
        backends_health: dict[str, Any] = {}
        for name, bspec in self.policy.backends.items():
            registered = name in self._backends
            backends_health[name] = {
                "registered": registered,
                "enabled": bspec.enabled,
                "kind": bspec.kind,
                "vm_size": bspec.vm_size,
                "vcpu": bspec.vcpu,
                "gib": bspec.gib,
                "usable_gib": bspec.usable_gib,
                "disk_gb": bspec.disk_gb,
                "cost_per_core_hour": bspec.cost_per_core_hour,
                "scopes": sorted(bspec.scopes),
                "proved_ops": sorted(bspec.proved_ops),
                "has_room": _cached_has_room(self._backends[name], None) if registered else False,
                "breaker": self._breakers.snapshot(name, now),
            }
        return {
            "enabled": self.policy.enabled,
            "default_backend": self.default_backend,
            "backends": backends_health,
        }

    # -- sandbox-group compatibility methods ---------------------------------------------------------------------------

    def begin_create_sandbox(self, **kw: Any) -> Any:
        return SimpleNamespace(result=lambda: self.submit(
            labels=kw.get("labels"),
            egress_policy=kw.get("egress_policy"),
            disk_id=kw.get("disk_id"),
            hosts=kw.get("hosts"),
            spec=kw.get("spec"),
            past=kw.get("past"),
            peak_memory_gb=kw.get("peak_memory_gb"),
            wall_s=kw.get("wall_s"),
            input_bytes=kw.get("input_bytes"),
            vram_gib=kw.get("vram_gib"),
            work_s=float(kw.get("work_s") or 0.0),
            scope=kw.get("scope"),
            **{k: v for k, v in kw.items() if k not in {
                "labels", "egress_policy", "disk_id", "hosts", "spec", "past",
                "peak_memory_gb", "wall_s", "input_bytes", "vram_gib", "work_s", "scope",
            }},
        ))

    def _owner_of(self, box_id: str) -> Any:
        text = str(box_id)
        with self._lock:
            owned = self._owners.get(text)
        if owned is not None and owned in self._backends:
            return self._backends[owned]
        if text.startswith(CLOUDFLARE_PREFIX) and BACKEND_CLOUDFLARE in self._backends:
            return self._backends[BACKEND_CLOUDFLARE]
        if any(text.startswith(prefix) for prefix in HOME_GPU_PREFIXES) and BACKEND_HOME_GPU in self._backends:
            return self._backends[BACKEND_HOME_GPU]
        if text.startswith(VM_PREFIX):
            for name in (BACKEND_AZURE_MEDIUM, BACKEND_AZURE_LARGE):
                if name in self._backends:
                    return self._backends[name]
        return self._backends[self.default_backend]

    def get_sandbox_client(self, box_id: str) -> Any:
        return self._owner_of(box_id).get_sandbox_client(box_id)

    def get_sandbox(self, box_id: str) -> Any:
        return self._owner_of(box_id).get_sandbox(box_id)

    def begin_delete_sandbox(self, box_id: str) -> Any:
        owner = self._owner_of(box_id)
        op = owner.begin_delete_sandbox(box_id)
        with self._lock:
            self._owners.pop(str(box_id), None)
        return op

    def list_sandboxes(self, labels: Mapping[str, str] | None = None) -> list[Any]:
        seen_ids: set[int] = set()
        found: list[Any] = []
        for backend in self._backends.values():
            if id(backend) in seen_ids:
                continue
            seen_ids.add(id(backend))
            fn = getattr(backend, "list_sandboxes", None)
            if callable(fn):
                found.extend(fn(labels=labels) if labels else fn())
        return found
