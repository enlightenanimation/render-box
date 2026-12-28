"""Opt-in v0.2.9 runtime hooks config and offline factory for Render Box.

Pure standard library and cloud-free: wires ``AbuseGuard``, ``StagingDedupCache``,
``ledger_snapshot`` cadence policy, ``TokenMetrics``, and optional
``V029_AUDIO_PACK`` / ``V029_ENGINEERING_PACK`` op-pack loading behind explicit
``RENDER_V029_*`` environment flags. Every flag defaults to OFF and this module
performs zero network or cloud calls.
"""

from __future__ import annotations

import importlib
import os
import time
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from . import ledger_snapshot, ops
from .abuse_guard import AbuseGuard, AbusePolicy
from .staging_cache import CachePolicy, StagingDedupCache
from .token_budget import TokenMetrics

SCHEMA = "render.v029_runtime_hooks.v1"

ENV_ABUSE_GUARD = "RENDER_V029_ABUSE_GUARD"
ENV_STAGING_CACHE = "RENDER_V029_STAGING_CACHE"
ENV_STAGING_CACHE_DIR = "RENDER_V029_STAGING_CACHE_DIR"
ENV_LEDGER_SNAPSHOT = "RENDER_V029_LEDGER_SNAPSHOT"
ENV_TOKEN_METRICS = "RENDER_V029_TOKEN_METRICS"
ENV_AUDIO_PACK = "RENDER_V029_AUDIO_PACK"
ENV_ENGINEERING_PACK = "RENDER_V029_ENGINEERING_PACK"

ENV_FLAGS: dict[str, str] = {
    "abuse_guard": ENV_ABUSE_GUARD,
    "staging_cache": ENV_STAGING_CACHE,
    "ledger_snapshot": ENV_LEDGER_SNAPSHOT,
    "token_metrics": ENV_TOKEN_METRICS,
    "audio_pack": ENV_AUDIO_PACK,
    "engineering_pack": ENV_ENGINEERING_PACK,
}
ALL_ENV_FLAGS: tuple[str, ...] = tuple(ENV_FLAGS.values())

_PACK_TARGETS: dict[str, tuple[str, str]] = {
    "audio": (".worker.ops_v029_audio", "V029_AUDIO_PACK"),
    "engineering": (".worker.ops_v029_engineering", "V029_ENGINEERING_PACK"),
}
_TRUTHY = frozenset({"1", "true", "yes", "on"})


def _is_truthy(raw: Any) -> bool:
    if raw is None:
        return False
    return str(raw).strip().lower() in _TRUTHY


@dataclass(frozen=True)
class V029RuntimeConfig:
    """Explicit opt-in configuration for v0.2.9 runtime hooks (all OFF by default)."""

    abuse_guard: bool = False
    staging_cache: bool = False
    staging_cache_dir: str | None = None
    ledger_snapshot: bool = False
    token_metrics: bool = False
    audio_pack: bool = False
    engineering_pack: bool = False

    def as_flag_dict(self) -> dict[str, dict[str, Any]]:
        return {
            "abuse_guard": {"env": ENV_ABUSE_GUARD, "enabled": self.abuse_guard},
            "staging_cache": {
                "env": ENV_STAGING_CACHE,
                "enabled": self.staging_cache,
                "dir_env": ENV_STAGING_CACHE_DIR,
                "dir_set": bool(self.staging_cache_dir),
            },
            "ledger_snapshot": {"env": ENV_LEDGER_SNAPSHOT, "enabled": self.ledger_snapshot},
            "token_metrics": {"env": ENV_TOKEN_METRICS, "enabled": self.token_metrics},
            "audio_pack": {"env": ENV_AUDIO_PACK, "enabled": self.audio_pack},
            "engineering_pack": {"env": ENV_ENGINEERING_PACK, "enabled": self.engineering_pack},
        }


def config_from_env(env: Mapping[str, str] | None = None) -> V029RuntimeConfig:
    """Read opt-in ``RENDER_V029_*`` flags from ``env`` (defaults to ``os.environ``; all OFF when unset)."""
    source = os.environ if env is None else env
    raw_dir = source.get(ENV_STAGING_CACHE_DIR)
    cache_dir = raw_dir.strip() if isinstance(raw_dir, str) and raw_dir.strip() else None
    return V029RuntimeConfig(
        abuse_guard=_is_truthy(source.get(ENV_ABUSE_GUARD)),
        staging_cache=_is_truthy(source.get(ENV_STAGING_CACHE)),
        staging_cache_dir=cache_dir,
        ledger_snapshot=_is_truthy(source.get(ENV_LEDGER_SNAPSHOT)),
        token_metrics=_is_truthy(source.get(ENV_TOKEN_METRICS)),
        audio_pack=_is_truthy(source.get(ENV_AUDIO_PACK)),
        engineering_pack=_is_truthy(source.get(ENV_ENGINEERING_PACK)),
    )


@dataclass(frozen=True)
class SnapshotCadencePolicy:
    """Opt-in cadence wrapper around ``ledger_snapshot.should_snapshot``."""

    enabled: bool = False
    min_ledger_bytes: int = ledger_snapshot.DEFAULT_MIN_LEDGER_BYTES
    min_tail_bytes: int = ledger_snapshot.DEFAULT_MIN_TAIL_BYTES
    min_tail_lines: int = ledger_snapshot.DEFAULT_MIN_TAIL_LINES
    max_age_s: float = ledger_snapshot.DEFAULT_MAX_AGE_S
    min_interval_s: float = ledger_snapshot.DEFAULT_MIN_INTERVAL_S
    max_tail_ratio: float = ledger_snapshot.DEFAULT_MAX_TAIL_RATIO

    def should_snapshot(
        self,
        meta: ledger_snapshot.SnapshotMeta | None,
        ledger_bytes: int,
        *,
        tail_lines: int | None = None,
        now: float | None = None,
    ) -> bool:
        """Return ``False`` when disabled; otherwise delegate to ``ledger_snapshot.should_snapshot``."""
        if not self.enabled:
            return False
        return ledger_snapshot.should_snapshot(
            meta,
            ledger_bytes,
            tail_lines=tail_lines,
            now=now,
            min_ledger_bytes=self.min_ledger_bytes,
            min_tail_bytes=self.min_tail_bytes,
            min_tail_lines=self.min_tail_lines,
            max_age_s=self.max_age_s,
            min_interval_s=self.min_interval_s,
            max_tail_ratio=self.max_tail_ratio,
        )

    def as_dict(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "min_ledger_bytes": self.min_ledger_bytes,
            "min_tail_bytes": self.min_tail_bytes,
            "min_tail_lines": self.min_tail_lines,
            "max_age_s": self.max_age_s,
            "min_interval_s": self.min_interval_s,
            "max_tail_ratio": self.max_tail_ratio,
        }


def _load_pack_object(name: str) -> tuple[ops.Pack | None, str | None]:
    target = _PACK_TARGETS.get(name)
    if target is None:
        return None, f"unknown pack {name!r}"
    rel_mod, attr = target
    pkg = __package__
    if not pkg:
        return None, "package context missing for relative pack import"
    try:
        mod = importlib.import_module(rel_mod, package=pkg)
    except ModuleNotFoundError as exc:
        return None, f"pack module unavailable: {exc.name or rel_mod}"
    except Exception as exc:
        return None, f"pack import failed: {type(exc).__name__}: {exc}"
    pack = getattr(mod, attr, None)
    if not isinstance(pack, ops.Pack):
        return None, f"{rel_mod}.{attr} is missing or not an ops.Pack"
    return pack, None


def probe_pack(name: str) -> dict[str, Any]:
    """Read-only probe describing whether an optional v0.2.9 op pack is present and valid."""
    target = _PACK_TARGETS.get(name)
    if target is None:
        return {"pack": name, "available": False, "op_count": 0, "ops": [], "error": f"unknown pack {name!r}"}
    pack, error = _load_pack_object(name)
    if pack is None:
        return {"pack": name, "available": False, "op_count": 0, "ops": [], "error": error}
    rows = [
        {
            "name": spec.name,
            "version": spec.version,
            "family": spec.family,
            "state": spec.state,
            "wall_s_max": spec.wall_s_max,
            "seats": spec.seats,
            "declared_outputs": list(spec.declared_outputs),
        }
        for spec in pack.rows
    ]
    return {
        "pack": pack.name,
        "available": True,
        "op_count": len(rows),
        "ops": rows,
        "error": None,
    }


@dataclass
class V029RuntimeHooks:
    """Bundle of explicitly opted-in v0.2.9 runtime utilities and optional op packs."""

    config: V029RuntimeConfig
    abuse_guard: AbuseGuard | None = None
    staging_cache: StagingDedupCache | None = None
    snapshot_policy: SnapshotCadencePolicy = field(default_factory=SnapshotCadencePolicy)
    token_metrics: TokenMetrics | None = None
    audio_pack: ops.Pack | None = None
    engineering_pack: ops.Pack | None = None
    pack_errors: dict[str, str] = field(default_factory=dict)

    def enabled_packs(self) -> tuple[ops.Pack, ...]:
        packs: list[ops.Pack] = []
        if self.audio_pack is not None:
            packs.append(self.audio_pack)
        if self.engineering_pack is not None:
            packs.append(self.engineering_pack)
        return tuple(packs)

    def build_op_table(self, base_pack: ops.Pack | None = None) -> dict[str, ops.OpSpec]:
        """Build an op table combining ``base_pack`` (default ``ops.CORE``) with enabled v0.2.9 packs."""
        base = ops.CORE if base_pack is None else base_pack
        return ops.build_table((base, *self.enabled_packs()))

    def status(self) -> dict[str, Any]:
        """Return a pure offline JSON-serializable status snapshot of configured hooks."""
        return {
            "schema": SCHEMA,
            "cloud_calls": False,
            "all_defaults_off": True,
            "flags": self.config.as_flag_dict(),
            "hooks": {
                "abuse_guard": {
                    "active": self.abuse_guard is not None,
                    "stats": self.abuse_guard.stats() if self.abuse_guard is not None else None,
                },
                "staging_cache": {
                    "active": self.staging_cache is not None,
                    "root": str(self.staging_cache.root) if self.staging_cache is not None else None,
                    "telemetry": self.staging_cache.telemetry() if self.staging_cache is not None else None,
                },
                "ledger_snapshot": self.snapshot_policy.as_dict(),
                "token_metrics": {
                    "active": self.token_metrics is not None,
                    "summary": self.token_metrics.summary() if self.token_metrics is not None else None,
                },
            },
            "packs": {
                "audio": {
                    "requested": self.config.audio_pack,
                    "loaded": self.audio_pack is not None,
                    "op_count": len(self.audio_pack.rows) if self.audio_pack is not None else 0,
                    "ops": [spec.name for spec in self.audio_pack.rows] if self.audio_pack is not None else [],
                    "error": self.pack_errors.get("audio"),
                },
                "engineering": {
                    "requested": self.config.engineering_pack,
                    "loaded": self.engineering_pack is not None,
                    "op_count": len(self.engineering_pack.rows) if self.engineering_pack is not None else 0,
                    "ops": [spec.name for spec in self.engineering_pack.rows] if self.engineering_pack is not None else [],
                    "error": self.pack_errors.get("engineering"),
                },
            },
        }


def build_runtime_hooks(
    env: Mapping[str, str] | None = None,
    *,
    cache_dir: str | os.PathLike[str] | None = None,
    abuse_policy: AbusePolicy | None = None,
    cache_policy: CachePolicy | None = None,
    snapshot_policy: SnapshotCadencePolicy | None = None,
    clock: Callable[[], float] = time.time,
    monotonic_clock: Callable[[], float] = time.monotonic,
) -> V029RuntimeHooks:
    """Construct opt-in v0.2.9 runtime hooks from explicit ``RENDER_V029_*`` env flags.

    Leaves every hook inactive (``None`` / ``enabled=False``) when unset. Performs
    zero network or cloud calls; only touches ``cache_dir`` when ``RENDER_V029_STAGING_CACHE``
    is explicitly enabled with a directory path.
    """
    cfg = config_from_env(env)
    guard = AbuseGuard(policy=abuse_policy, clock=monotonic_clock) if cfg.abuse_guard else None

    cache: StagingDedupCache | None = None
    if cfg.staging_cache:
        chosen_dir = str(cache_dir) if cache_dir is not None else cfg.staging_cache_dir
        if not chosen_dir:
            raise ValueError(f"{ENV_STAGING_CACHE} requires {ENV_STAGING_CACHE_DIR} or cache_dir")
        if cache_policy is None:
            resolved_cache_policy = CachePolicy(enabled=True)
        elif cache_policy.enabled:
            resolved_cache_policy = cache_policy
        else:
            resolved_cache_policy = CachePolicy(
                enabled=True,
                max_bytes=cache_policy.max_bytes,
                default_ttl_s=cache_policy.default_ttl_s,
                world_checkpoint_ttl_s=cache_policy.world_checkpoint_ttl_s,
                shared_asset_ttl_s=cache_policy.shared_asset_ttl_s,
                ttl_mode=cache_policy.ttl_mode,
                egress_cost_per_gib=cache_policy.egress_cost_per_gib,
                compression_codec=cache_policy.compression_codec,
                fsync=cache_policy.fsync,
                persist_index=cache_policy.persist_index,
            )
        cache = StagingDedupCache(Path(chosen_dir), policy=resolved_cache_policy, clock=clock)

    if snapshot_policy is not None:
        cadence = SnapshotCadencePolicy(
            enabled=cfg.ledger_snapshot and snapshot_policy.enabled,
            min_ledger_bytes=snapshot_policy.min_ledger_bytes,
            min_tail_bytes=snapshot_policy.min_tail_bytes,
            min_tail_lines=snapshot_policy.min_tail_lines,
            max_age_s=snapshot_policy.max_age_s,
            min_interval_s=snapshot_policy.min_interval_s,
            max_tail_ratio=snapshot_policy.max_tail_ratio,
        )
    else:
        cadence = SnapshotCadencePolicy(enabled=cfg.ledger_snapshot)

    metrics = TokenMetrics() if cfg.token_metrics else None

    audio_pack: ops.Pack | None = None
    engineering_pack: ops.Pack | None = None
    pack_errors: dict[str, str] = {}
    if cfg.audio_pack:
        audio_pack, err = _load_pack_object("audio")
        if err is not None:
            pack_errors["audio"] = err
    if cfg.engineering_pack:
        engineering_pack, err = _load_pack_object("engineering")
        if err is not None:
            pack_errors["engineering"] = err

    return V029RuntimeHooks(
        config=cfg,
        abuse_guard=guard,
        staging_cache=cache,
        snapshot_policy=cadence,
        token_metrics=metrics,
        audio_pack=audio_pack,
        engineering_pack=engineering_pack,
        pack_errors=pack_errors,
    )


__all__ = [
    "ALL_ENV_FLAGS",
    "ENV_ABUSE_GUARD",
    "ENV_AUDIO_PACK",
    "ENV_ENGINEERING_PACK",
    "ENV_FLAGS",
    "ENV_LEDGER_SNAPSHOT",
    "ENV_STAGING_CACHE",
    "ENV_STAGING_CACHE_DIR",
    "ENV_TOKEN_METRICS",
    "SCHEMA",
    "SnapshotCadencePolicy",
    "V029RuntimeConfig",
    "V029RuntimeHooks",
    "build_runtime_hooks",
    "config_from_env",
    "probe_pack",
]
