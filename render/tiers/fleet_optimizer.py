"""Advisory multi-tier fleet right-sizer, warm-pool auto-tuner, and idle-burn analyzer.

Pure standard-library math plus read-only sibling helpers (``light``, ``utilization``,
and ``tiers/pool``). Performs zero network or cloud calls, mutates no live state, and
is switched OFF by default until ``RENDER_FLEET_OPTIMIZER`` is explicitly enabled.

All prices match the canonical Dec 2026 list tariffs used for compute estimates:
- ``cloudflare`` (``cf-8x24x40``): ``8 * 2e-5 + 24 * 2.5e-6 + 40 * 7e-8`` USD/s
  (``$0.8021/h`` upper bound when all cores stay busy).
- ``home_gpu``: ``$0.00/h`` marginal cloud spend (opt-in self-hosted node pool;
  disabled in ``default_catalog()`` until explicitly enabled).
- ``azure_medium`` (``Standard_F16ads_v7``): ``16`` vCPU / ``64`` GiB, ``$1.372/h``
  on-demand, ``$0.2536/h`` spot, median cold start ``94.0`` s.
- ``azure_large`` (``Standard_F32ads_v7``): ``32`` vCPU / ``128`` GiB, ``$2.744/h``
  on-demand, ``$0.5071/h`` spot, median cold start ``94.0`` s.
- ``azure_aca`` (``3XL`` sandbox): ``16`` vCPU / ``32`` GiB, ``$2.419/h`` on-demand,
  median cold start ``3.0`` s.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

from .. import light, utilization
from .pool import RESERVE_GIB, is_berth

#: Environment variable that opts in to advisory fleet optimization output.
OPTIMIZER_ENV = "RENDER_FLEET_OPTIMIZER"
FLEET_OPTIMIZER_SCHEMA = "render.fleet_optimizer.v1"

SKU_HOME_GPU = "home_gpu"
SKU_CLOUDFLARE = "cloudflare"
SKU_AZURE_MEDIUM = "azure_medium"
SKU_AZURE_LARGE = "azure_large"
SKU_AZURE_ACA = "azure_aca"
CANONICAL_SKUS = (
    SKU_HOME_GPU,
    SKU_CLOUDFLARE,
    SKU_AZURE_MEDIUM,
    SKU_AZURE_LARGE,
    SKU_AZURE_ACA,
)

#: Cloudflare container billing constants (USD per resource-second).
CLOUDFLARE_VCPU_USD_S = 0.000020
CLOUDFLARE_GIB_USD_S = 0.0000025
CLOUDFLARE_DISK_GB_USD_S = 0.00000007

#: Hourly list prices for Azure VM families and sandbox classes (USD/hour, Dec 2026).
AZURE_VM_USD_H: Mapping[str, float] = {
    "f16ads_v7": 1.372,
    "f32ads_v7": 2.744,
    "f64ads_v7": 5.488,
}
AZURE_VM_SPOT_USD_H: Mapping[str, float] = {
    "f16ads_v7": 0.2536,
    "f32ads_v7": 0.5071,
    "f64ads_v7": 1.0142,
}
SANDBOX_USD_H: Mapping[str, float] = {
    "3xl": 2.419,
    "2xl": 1.210,
    "xl": 0.605,
    "l": 0.302,
    "m": 0.151,
}
SANDBOX_CORE_USD_H = 2.419 / 16.0

#: Default conservative memory fallback (GiB) when a workload record has no memory sample.
UNMEASURED_MEMORY_GIB = 28.0
DEFAULT_MEM_HEADROOM = 1.25
DEFAULT_DISK_MULTIPLIER = 3
DEFAULT_MIN_IDLE_S = 300.0
DEFAULT_MAX_IDLE_RATIO = 0.35
DEFAULT_MIN_CPU_UTIL = 0.25
DEFAULT_MAX_HEDGE_WASTE_RATIO = 0.08
DEFAULT_MAX_SPOT_EVICTION_RATE = 0.15
DEFAULT_MIN_EVICTION_SAMPLES = 3
DEFAULT_TARGET_P95_WAIT_S = 15.0
DEFAULT_IDLE_COST_WEIGHT = 1.0
DEFAULT_WAIT_PENALTY_USD_PER_S = 0.01
DEFAULT_MAX_POOL_SIZE = 64

FILM_OP_PREFIXES = ("kernel.", "reference.read", "footage.measure", "scene.frame", "verify.replay")
STEADY_NAME_PREFIXES = ("host-", "session-rs_", "warm-", "verify-")
_ENABLED_VALUES = frozenset({"1", "true", "on", "yes", "advisory"})
_EVICTION_TOKENS = ("evict", "preempt", "reclaim", "spot_term", "spot_lost")
_BOOT_S_KEYS = (
    "optimized_boot_s",
    "hot_baked_boot_s",
    "warm_prepull_boot_s",
    "estimated_boot_s",
    "after_boot_s",
    "boot_s",
    "cold_boot_s",
    "baseline_boot_s",
)
_BYTES_PER_GIB = float(2**30)
_BYTES_PER_GB = 1_000_000_000.0
_DEFAULT_PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}


def fleet_optimizer_enabled(env: Mapping[str, str] | None = None) -> bool:
    """Return True only when ``RENDER_FLEET_OPTIMIZER`` is explicitly turned on.

    Advisory-only and OFF by default: omitting ``env`` or leaving the variable unset
    always returns ``False``.
    """
    if env is None:
        return False
    raw = str(env.get(OPTIMIZER_ENV) or "").strip().lower()
    return raw in _ENABLED_VALUES


def cloudflare_usd_per_hour(vcpu: int, gib: float, disk_gb: float) -> float:
    """Upper-bound hourly price of a Cloudflare container of size ``(vcpu, gib, disk_gb)``."""
    return round(
        (vcpu * CLOUDFLARE_VCPU_USD_S + gib * CLOUDFLARE_GIB_USD_S + disk_gb * CLOUDFLARE_DISK_GB_USD_S) * 3600.0,
        4,
    )


def _finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        out = float(value)
        return out if math.isfinite(out) else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            out = float(text)
        except ValueError:
            return None
        return out if math.isfinite(out) else None
    return None


def _percentile(values: Sequence[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    count = len(ordered)
    if count == 1:
        return ordered[0]
    pos = (count - 1) * (pct / 100.0)
    lo = int(math.floor(pos))
    hi = min(count - 1, lo + 1)
    frac = pos - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * frac


def _parse_cf_sku(raw: str) -> tuple[int, int, int] | None:
    token = raw.strip().lower().split()[0] if raw.strip() else ""
    if not token.startswith("cf-"):
        return None
    parts = token[3:].split("x")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        return None
    return int(parts[0]), int(parts[1]), int(parts[2])


@dataclass(frozen=True)
class SkuSpec:
    """Hardware capacity, cold-boot timing, and pricing parameters for one compute SKU."""

    name: str
    kind: str = "cpu"
    machine_type: str | None = None
    vcpu: int = 16
    ram_gib: float = 32.0
    disk_gb: float = 256.0
    image_gb: float = 0.0
    memory_reserve_gib: float = RESERVE_GIB
    usd_per_hour: float = 0.0
    spot_usd_per_hour: float | None = None
    spot_discount: float = 0.0
    boot_s: float = 3.0
    max_wall_s: float | None = None
    max_jobs_per_vm: int = 1
    vram_gib: float = 0.0
    allow_spot: bool = False
    allow_film: bool = False
    allow_steady: bool = False
    plain_hosts_only: bool = False
    cpu_fill_ratio: float = 1.0
    disk_multiplier: int = DEFAULT_DISK_MULTIPLIER
    priority: int = 100
    enabled: bool = True

    def __post_init__(self) -> None:
        if not self.name or not isinstance(self.name, str):
            raise ValueError("SkuSpec.name must be a non-empty string")
        if self.kind not in ("cpu", "gpu"):
            raise ValueError(f"{self.name}: kind must be 'cpu' or 'gpu'")
        if isinstance(self.vcpu, bool) or self.vcpu <= 0:
            raise ValueError(f"{self.name}: vcpu must be a positive integer")
        if not (math.isfinite(self.ram_gib) and self.ram_gib > 0.0):
            raise ValueError(f"{self.name}: ram_gib must be finite and > 0")
        if not (math.isfinite(self.disk_gb) and self.disk_gb > 0.0):
            raise ValueError(f"{self.name}: disk_gb must be finite and > 0")
        if not (math.isfinite(self.image_gb) and 0.0 <= self.image_gb < self.disk_gb):
            raise ValueError(f"{self.name}: image_gb must be >= 0 and < disk_gb")
        if not (math.isfinite(self.memory_reserve_gib) and 0.0 <= self.memory_reserve_gib < self.ram_gib):
            raise ValueError(f"{self.name}: memory_reserve_gib must be >= 0 and < ram_gib")
        if not (math.isfinite(self.usd_per_hour) and self.usd_per_hour >= 0.0):
            raise ValueError(f"{self.name}: usd_per_hour must be finite and >= 0")
        if self.spot_usd_per_hour is not None:
            if not (math.isfinite(self.spot_usd_per_hour) and 0.0 <= self.spot_usd_per_hour <= self.usd_per_hour):
                raise ValueError(f"{self.name}: spot_usd_per_hour must be in [0, usd_per_hour]")
            if self.spot_discount == 0.0 and self.usd_per_hour > 0.0:
                object.__setattr__(self, "spot_discount", round(1.0 - self.spot_usd_per_hour / self.usd_per_hour, 6))
        if not (math.isfinite(self.spot_discount) and 0.0 <= self.spot_discount < 1.0):
            raise ValueError(f"{self.name}: spot_discount must be in [0, 1)")
        if not (math.isfinite(self.boot_s) and self.boot_s >= 0.0):
            raise ValueError(f"{self.name}: boot_s must be finite and >= 0")
        if self.max_wall_s is not None and not (math.isfinite(self.max_wall_s) and self.max_wall_s > 0.0):
            raise ValueError(f"{self.name}: max_wall_s must be finite and > 0")
        if isinstance(self.max_jobs_per_vm, bool) or self.max_jobs_per_vm < 1:
            raise ValueError(f"{self.name}: max_jobs_per_vm must be >= 1")
        if not (math.isfinite(self.vram_gib) and self.vram_gib >= 0.0):
            raise ValueError(f"{self.name}: vram_gib must be finite and >= 0")
        if not (math.isfinite(self.cpu_fill_ratio) and self.cpu_fill_ratio >= 0.5):
            raise ValueError(f"{self.name}: cpu_fill_ratio must be finite and >= 0.5")
        if isinstance(self.disk_multiplier, bool) or self.disk_multiplier < 1:
            raise ValueError(f"{self.name}: disk_multiplier must be >= 1")

    @property
    def usable_gib(self) -> float:
        return max(0.0, self.ram_gib - self.memory_reserve_gib)

    @property
    def usable_disk_bytes(self) -> float:
        return max(0.0, (self.disk_gb - self.image_gb) * _BYTES_PER_GB)

    def effective_usd_per_hour(self, *, use_spot: bool = False) -> float:
        """Hourly cost under on-demand or spot provisioning."""
        if use_spot and self.allow_spot:
            if self.spot_usd_per_hour is not None:
                return self.spot_usd_per_hour
            return round(self.usd_per_hour * (1.0 - self.spot_discount), 6)
        return self.usd_per_hour

    def usd_per_core_hour(self, *, use_spot: bool = False) -> float:
        return self.effective_usd_per_hour(use_spot=use_spot) / self.vcpu

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "kind": self.kind,
            "machine_type": self.machine_type,
            "vcpu": self.vcpu,
            "ram_gib": self.ram_gib,
            "usable_gib": self.usable_gib,
            "disk_gb": self.disk_gb,
            "memory_reserve_gib": self.memory_reserve_gib,
            "usd_per_hour": self.usd_per_hour,
            "spot_usd_per_hour": self.spot_usd_per_hour,
            "spot_discount": self.spot_discount,
            "boot_s": self.boot_s,
            "max_wall_s": self.max_wall_s,
            "max_jobs_per_vm": self.max_jobs_per_vm,
            "vram_gib": self.vram_gib,
            "allow_spot": self.allow_spot,
            "allow_film": self.allow_film,
            "allow_steady": self.allow_steady,
            "cpu_fill_ratio": self.cpu_fill_ratio,
            "enabled": self.enabled,
        }


def default_catalog() -> dict[str, SkuSpec]:
    """Canonical five-tier SKU catalog aligned with router specs and Dec 2026 pricing."""
    return {
        SKU_HOME_GPU: SkuSpec(
            name=SKU_HOME_GPU,
            kind="gpu",
            machine_type="home_gpu",
            vcpu=16,
            ram_gib=64.0,
            disk_gb=200.0,
            memory_reserve_gib=RESERVE_GIB,
            usd_per_hour=0.0,
            spot_usd_per_hour=None,
            spot_discount=0.0,
            boot_s=5.0,
            max_jobs_per_vm=1,
            vram_gib=12.0,
            allow_spot=False,
            cpu_fill_ratio=1.0,
            priority=10,
            enabled=False,
        ),
        SKU_CLOUDFLARE: SkuSpec(
            name=SKU_CLOUDFLARE,
            kind="cpu",
            machine_type="cf-8x24x40",
            vcpu=8,
            ram_gib=24.0,
            disk_gb=40.0,
            memory_reserve_gib=light.MEMORY_RESERVE_GB,
            usd_per_hour=cloudflare_usd_per_hour(8, 24.0, 40.0),
            spot_usd_per_hour=None,
            spot_discount=0.0,
            boot_s=3.0,
            max_wall_s=light.OP_MAX_S * 3,
            max_jobs_per_vm=1,
            allow_spot=False,
            plain_hosts_only=True,
            cpu_fill_ratio=1.0,
            priority=20,
            enabled=True,
        ),
        SKU_AZURE_MEDIUM: SkuSpec(
            name=SKU_AZURE_MEDIUM,
            kind="cpu",
            machine_type="standard_f16ads_v7",
            vcpu=16,
            ram_gib=64.0,
            disk_gb=256.0,
            memory_reserve_gib=RESERVE_GIB,
            usd_per_hour=AZURE_VM_USD_H["f16ads_v7"],
            spot_usd_per_hour=AZURE_VM_SPOT_USD_H["f16ads_v7"],
            boot_s=94.0,
            max_jobs_per_vm=8,
            allow_spot=True,
            cpu_fill_ratio=1.6,
            priority=30,
            enabled=True,
        ),
        SKU_AZURE_LARGE: SkuSpec(
            name=SKU_AZURE_LARGE,
            kind="cpu",
            machine_type="standard_f32ads_v7",
            vcpu=32,
            ram_gib=128.0,
            disk_gb=256.0,
            memory_reserve_gib=RESERVE_GIB,
            usd_per_hour=AZURE_VM_USD_H["f32ads_v7"],
            spot_usd_per_hour=AZURE_VM_SPOT_USD_H["f32ads_v7"],
            boot_s=94.0,
            max_jobs_per_vm=16,
            allow_spot=True,
            cpu_fill_ratio=1.6,
            priority=40,
            enabled=True,
        ),
        SKU_AZURE_ACA: SkuSpec(
            name=SKU_AZURE_ACA,
            kind="cpu",
            machine_type="3xl",
            vcpu=16,
            ram_gib=32.0,
            disk_gb=320.0,
            memory_reserve_gib=RESERVE_GIB,
            usd_per_hour=SANDBOX_USD_H["3xl"],
            spot_usd_per_hour=None,
            spot_discount=0.0,
            boot_s=3.0,
            max_jobs_per_vm=1,
            allow_spot=False,
            allow_film=True,
            allow_steady=True,
            cpu_fill_ratio=1.0,
            priority=50,
            enabled=True,
        ),
    }


def _match_catalog_sku(
    *,
    sku: str | None = None,
    machine_type: str | None = None,
    tier: str | None = None,
    catalog: Mapping[str, SkuSpec],
) -> SkuSpec | None:
    sku_lc = str(sku or "").strip().lower()
    mtype_lc = str(machine_type or "").strip().lower().removeprefix("standard_")
    tier_lc = str(tier or "").strip().lower()
    if sku_lc in catalog:
        return catalog[sku_lc]
    if tier_lc in catalog:
        return catalog[tier_lc]
    for candidate in (mtype_lc, sku_lc):
        if not candidate:
            continue
        base = candidate.split()[0].removeprefix("standard_")
        if base in ("f16ads_v7",) and SKU_AZURE_MEDIUM in catalog:
            return catalog[SKU_AZURE_MEDIUM]
        if base in ("f32ads_v7",) and SKU_AZURE_LARGE in catalog:
            return catalog[SKU_AZURE_LARGE]
        if base.startswith("cf-") and SKU_CLOUDFLARE in catalog:
            return catalog[SKU_CLOUDFLARE]
        if base.startswith(("hg-", "home_gpu", "home-gpu")) and SKU_HOME_GPU in catalog:
            return catalog[SKU_HOME_GPU]
        if base in ("3xl", "aca") and SKU_AZURE_ACA in catalog:
            return catalog[SKU_AZURE_ACA]
    if tier_lc in ("aca", "sandbox") and SKU_AZURE_ACA in catalog:
        return catalog[SKU_AZURE_ACA]
    return None


def resolve_hourly_rate(
    machine_type: str | None = None,
    *,
    sku: str | None = None,
    tier: str | None = None,
    provisioning: str | None = None,
    cores: int | float | None = None,
    catalog: Mapping[str, SkuSpec] | None = None,
) -> float:
    """Resolve hourly list or spot price (USD/h) for a machine placement."""
    cat = catalog if catalog is not None else default_catalog()
    prov_lc = str(provisioning or "").strip().lower()
    use_spot = prov_lc in ("spot", "preemptible")
    raw_mt = str(machine_type or "").strip().lower()
    if not raw_mt and sku:
        raw_mt = str(sku).strip().lower()
    if not prov_lc and " spot" in raw_mt:
        use_spot = True
    tokens = raw_mt.split()
    base_mt = tokens[0].removeprefix("standard_") if tokens else ""

    if base_mt in AZURE_VM_USD_H:
        return AZURE_VM_SPOT_USD_H[base_mt] if use_spot else AZURE_VM_USD_H[base_mt]
    cf = _parse_cf_sku(base_mt)
    if cf is not None:
        return cloudflare_usd_per_hour(*cf)
    if base_mt in SANDBOX_USD_H:
        return SANDBOX_USD_H[base_mt]

    matched = _match_catalog_sku(sku=sku, machine_type=machine_type, tier=tier, catalog=cat)
    if matched is not None:
        return matched.effective_usd_per_hour(use_spot=use_spot)

    core_val = _finite_float(cores)
    if core_val is not None and core_val > 0.0:
        return SANDBOX_CORE_USD_H * core_val
    return SANDBOX_USD_H["3xl"]


# ---------------------------------------------------------------------------
# Part 1: Workload right-sizing & concurrency packing
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _WorkloadSample:
    op: str
    peak_mem_gib: float | None
    wall_s: float
    cpu_seats: float
    input_bytes: int
    vram_gib: float
    gpu_required: bool
    is_film: bool
    is_steady: bool
    current_sku_name: str | None
    current_rate_usd_h: float
    current_boot_s: float
    current_jobs_per_vm: int
    current_cost_usd: float
    at: float | None


def _extract_peak_mem_gib(doc: Mapping[str, Any], meters: Mapping[str, Any]) -> float | None:
    raw_bytes = _finite_float(doc.get("peak_memory_bytes"))
    if raw_bytes is None:
        raw_bytes = _finite_float(meters.get("peak_memory_bytes"))
    if raw_bytes is not None and raw_bytes >= 0.0:
        return raw_bytes / _BYTES_PER_GIB

    raw_gib = _finite_float(doc.get("memory_peak_gib"))
    if raw_gib is None:
        raw_gib = _finite_float(doc.get("peak_memory_gib"))
    if raw_gib is None:
        raw_gib = _finite_float(meters.get("memory_peak_gib"))
    if raw_gib is not None and raw_gib >= 0.0:
        return raw_gib

    raw_gb = _finite_float(doc.get("peak_memory_gb"))
    if raw_gb is None:
        raw_gb = _finite_float(meters.get("peak_memory_gb"))
    if raw_gb is not None and raw_gb >= 0.0:
        return raw_gb * _BYTES_PER_GB / _BYTES_PER_GIB
    return None


def _extract_sample(
    record: Mapping[str, Any],
    catalog: Mapping[str, SkuSpec],
) -> _WorkloadSample | None:
    if not isinstance(record, Mapping):
        return None

    is_ledger = record.get("kind") == "render_call" and isinstance(record.get("result"), Mapping)
    if is_ledger:
        result = record["result"]
        if record.get("children") or result.get("items"):
            return None
        meters = result.get("meters") if isinstance(result.get("meters"), Mapping) else {}
        handle = record.get("handle") if isinstance(record.get("handle"), Mapping) else {}
        hdata = handle.get("data") if isinstance(handle.get("data"), Mapping) else {}
        worker = result.get("worker") if isinstance(result.get("worker"), Mapping) else {}
        placed = hdata.get("placed") if isinstance(hdata.get("placed"), Mapping) else worker.get("placed")
        placed_map = placed if isinstance(placed, Mapping) else {}
        op_name = str(result.get("op") or record.get("op") or "unknown").strip() or "unknown"
        wall_s = (
            _finite_float(meters.get("wall_s"))
            or _finite_float(meters.get("op_s"))
            or _finite_float(meters.get("running_s"))
            or 0.0
        )
        seats = (
            _finite_float(meters.get("held_cores"))
            or _finite_float(meters.get("cores"))
            or _finite_float(record.get("cpu_seats"))
        )
        if seats is None:
            cpu_s = _finite_float(meters.get("cpu_s"))
            seats = (cpu_s / wall_s) if (cpu_s is not None and wall_s > 0.0) else 1.0
        raw_tier = meters.get("tier") or handle.get("tier") or placed_map.get("kind")
        raw_mtype = placed_map.get("type") or meters.get("machine_type")
        raw_sku = meters.get("sku") or handle.get("cls") or worker.get("class")
        raw_prov = placed_map.get("provisioning") or meters.get("provisioning")
        ran_on = hdata.get("ran_on")
        resolved_tier, norm_mtype, resolved_prov = utilization.extract_placed_info(
            raw_mtype, placed=placed_map, ran_on=ran_on, sku=raw_sku, tier=raw_tier
        )
        prov = raw_prov or resolved_prov
        at_ts = (
            utilization.parse_timestamp(result.get("finished_at"))
            or utilization.parse_timestamp(result.get("created_at"))
            or utilization.parse_timestamp(record.get("at"))
        )
        worker_name = str(worker.get("name") or "")
        is_steady = worker_name.startswith(STEADY_NAME_PREFIXES) or bool(result.get("warm"))
        boot_override = _finite_float(record.get("boot_s"))
        if boot_override is None:
            b_val, _, _, _ = utilization.phase_durations(
                result.get("created_at"),
                worker.get("phases") if isinstance(worker.get("phases"), Mapping) else None,
            )
            boot_override = b_val
        in_bytes = max(0, int(_finite_float(meters.get("transfer_in_bytes") or record.get("input_bytes")) or 0))
        vram = max(0.0, _finite_float(record.get("vram_gib") or meters.get("vram_gib")) or 0.0)
        gpu_req = bool(record.get("gpu_required")) or utilization.is_gpu_tier(resolved_tier)
        cur_jobs = max(1, int(_finite_float(record.get("current_jobs_per_vm") or record.get("jobs_per_vm")) or 1))
        peak_mem_gib = _extract_peak_mem_gib(record, meters)
    else:
        meters = record.get("meters") if isinstance(record.get("meters"), Mapping) else {}
        op_name = str(record.get("op") or "unknown").strip() or "unknown"
        wall_s = (
            _finite_float(record.get("wall_s"))
            or _finite_float(record.get("op_s"))
            or _finite_float(record.get("running_s"))
            or _finite_float(record.get("run_s"))
            or _finite_float(meters.get("wall_s"))
            or 0.0
        )
        seats = (
            _finite_float(record.get("cpu_seats"))
            or _finite_float(record.get("cores"))
            or _finite_float(record.get("held_cores"))
            or _finite_float(meters.get("held_cores"))
        )
        if seats is None:
            cpu_s = _finite_float(record.get("cpu_s")) or _finite_float(meters.get("cpu_s"))
            seats = (cpu_s / wall_s) if (cpu_s is not None and wall_s > 0.0) else 1.0
        raw_sku = record.get("current_sku") or record.get("sku")
        raw_mtype = record.get("machine_type")
        raw_tier = record.get("tier")
        prov = record.get("provisioning")
        resolved_tier, norm_mtype, resolved_prov = utilization.extract_placed_info(
            raw_mtype, sku=raw_sku, tier=raw_tier
        )
        prov = prov or resolved_prov
        at_ts = (
            utilization.parse_timestamp(record.get("at"))
            or utilization.parse_timestamp(record.get("finished_at"))
            or utilization.parse_timestamp(record.get("created_at"))
        )
        is_steady = bool(record.get("is_steady")) or str(record.get("worker_name") or "").startswith(
            STEADY_NAME_PREFIXES
        )
        boot_override = _finite_float(record.get("boot_s"))
        in_bytes = max(0, int(_finite_float(record.get("input_bytes")) or 0))
        vram = max(0.0, _finite_float(record.get("vram_gib")) or 0.0)
        gpu_req = bool(record.get("gpu_required")) or utilization.is_gpu_tier(resolved_tier)
        cur_jobs = max(1, int(_finite_float(record.get("current_jobs_per_vm") or record.get("jobs_per_vm")) or 1))
        peak_mem_gib = _extract_peak_mem_gib(record, meters)

    if wall_s <= 0.0:
        return None

    seats = max(0.25, float(seats))
    is_film = bool(record.get("is_film")) or op_name.startswith(FILM_OP_PREFIXES)
    matched = _match_catalog_sku(
        sku=str(raw_sku) if raw_sku else None,
        machine_type=norm_mtype or (str(raw_mtype) if raw_mtype else None),
        tier=resolved_tier if resolved_tier != "unknown" else (str(raw_tier) if raw_tier else None),
        catalog=catalog,
    )
    cores_hint = utilization.resolve_vcpus(norm_mtype, sku=str(raw_sku) if raw_sku else None)
    cur_rate = resolve_hourly_rate(
        norm_mtype or (str(raw_mtype) if raw_mtype else None),
        sku=str(raw_sku) if raw_sku else None,
        tier=str(raw_tier) if raw_tier else None,
        provisioning=str(prov) if prov else None,
        cores=cores_hint or (matched.vcpu if matched is not None else None),
        catalog=catalog,
    )
    cur_boot = max(0.0, boot_override) if boot_override is not None else (matched.boot_s if matched is not None else 0.0)
    cur_cost_usd = (cur_rate / 3600.0) * (wall_s + cur_boot) / cur_jobs

    return _WorkloadSample(
        op=op_name,
        peak_mem_gib=peak_mem_gib,
        wall_s=wall_s,
        cpu_seats=seats,
        input_bytes=in_bytes,
        vram_gib=vram,
        gpu_required=gpu_req,
        is_film=is_film,
        is_steady=is_steady,
        current_sku_name=matched.name if matched is not None else (str(raw_sku) if raw_sku else norm_mtype),
        current_rate_usd_h=cur_rate,
        current_boot_s=cur_boot,
        current_jobs_per_vm=cur_jobs,
        current_cost_usd=cur_cost_usd,
        at=at_ts,
    )


def _candidate_fit(
    sku: SkuSpec,
    *,
    required_mem_gib: float,
    required_cores: float,
    p95_wall_s: float,
    mean_wall_s: float,
    max_input_bytes: int,
    max_vram_gib: float,
    gpu_required: bool,
    is_film: bool,
    is_steady: bool,
    reserve_gib: float | None,
    prefer_spot: bool,
    include_home_gpu: bool,
) -> tuple[int, float, float] | None:
    """Return ``(jobs_per_vm, hourly_rate_usd, cost_per_job_usd)`` or ``None`` if ineligible."""
    if not sku.enabled and not (include_home_gpu and sku.name == SKU_HOME_GPU):
        return None
    if gpu_required and sku.kind != "gpu":
        return None
    if not gpu_required and sku.kind == "gpu":
        return None
    if is_film and not sku.allow_film:
        return None
    if is_steady and not sku.allow_steady:
        return None
    if sku.kind == "gpu" and max_vram_gib > sku.vram_gib:
        return None
    if sku.max_wall_s is not None and p95_wall_s > sku.max_wall_s:
        return None
    if max_input_bytes * sku.disk_multiplier > sku.usable_disk_bytes:
        return None

    eff_reserve = sku.memory_reserve_gib if reserve_gib is None else reserve_gib
    usable_gib = max(0.0, sku.ram_gib - eff_reserve)
    if required_mem_gib > usable_gib:
        return None
    if required_cores > sku.vcpu:
        return None

    mem_slots = int(math.floor(usable_gib / max(required_mem_gib, 0.25)))
    cpu_slots = int(math.floor((sku.vcpu * sku.cpu_fill_ratio) / max(required_cores, 0.25)))
    jobs_per_vm = max(1, min(sku.max_jobs_per_vm, mem_slots, cpu_slots))
    use_spot = bool(prefer_spot and sku.allow_spot)
    rate_usd_h = sku.effective_usd_per_hour(use_spot=use_spot)
    cost_per_job = (rate_usd_h / 3600.0) * (mean_wall_s + sku.boot_s) / jobs_per_vm
    return jobs_per_vm, rate_usd_h, cost_per_job


def right_size_workload(
    records: Iterable[Mapping[str, Any]],
    *,
    mem_headroom: float = DEFAULT_MEM_HEADROOM,
    reserve_gib: float | None = None,
    catalog: Mapping[str, SkuSpec] | None = None,
    window_days: float | None = None,
    prefer_spot: bool = False,
    include_home_gpu: bool = False,
) -> dict[str, Any]:
    """Compute optimal SKU and packing concurrency (``jobs_per_vm``) per op family.

    Reads observed ``peak_memory_bytes`` (or ``memory_peak_gib`` / ``peak_memory_gb``),
    ``wall_s``, ``cpu_seats``, and ``op`` from summary dicts or ledger ``render_call``
    rows. Flags oversized placements and reports exact ``$/day`` and ``%`` savings.
    """
    if not (math.isfinite(mem_headroom) and mem_headroom >= 1.0):
        raise ValueError("mem_headroom must be finite and >= 1.0")
    if reserve_gib is not None and not (math.isfinite(reserve_gib) and reserve_gib >= 0.0):
        raise ValueError("reserve_gib must be finite and >= 0.0")
    if window_days is not None and not (math.isfinite(window_days) and window_days > 0.0):
        raise ValueError("window_days must be finite and > 0.0")

    cat = catalog if catalog is not None else default_catalog()
    grouped: dict[str, list[_WorkloadSample]] = defaultdict(list)
    timestamps: list[float] = []
    skipped = 0
    total = 0

    for record in records:
        sample = _extract_sample(record, cat)
        if sample is None:
            skipped += 1
            continue
        total += 1
        grouped[sample.op].append(sample)
        if sample.at is not None:
            timestamps.append(sample.at)

    if window_days is not None:
        eff_days = float(window_days)
        days_source = "explicit"
    elif len(timestamps) >= 2 and max(timestamps) - min(timestamps) >= 3600.0:
        eff_days = (max(timestamps) - min(timestamps)) / 86400.0
        days_source = "timestamps"
    else:
        eff_days = 1.0
        days_source = "default_1d"

    by_op: dict[str, dict[str, Any]] = {}
    oversized_list: list[dict[str, Any]] = []
    total_current_day = 0.0
    total_recommended_day = 0.0

    for op_name in sorted(grouped):
        samples = grouped[op_name]
        count = len(samples)
        mem_vals = [s.peak_mem_gib for s in samples if s.peak_mem_gib is not None]
        wall_vals = [s.wall_s for s in samples]
        seat_vals = [s.cpu_seats for s in samples]
        memory_measured = bool(mem_vals)
        obs_max_mem = max(mem_vals) if mem_vals else UNMEASURED_MEMORY_GIB
        obs_p95_mem = _percentile(mem_vals, 95.0) if mem_vals else None
        req_mem_gib = obs_max_mem * mem_headroom
        req_cores = max(seat_vals)
        mean_wall_s = sum(wall_vals) / count
        p95_wall_s = _percentile(wall_vals, 95.0) or mean_wall_s
        max_input_bytes = max(s.input_bytes for s in samples)
        max_vram_gib = max(s.vram_gib for s in samples)
        gpu_required = any(s.gpu_required for s in samples)
        is_film = any(s.is_film for s in samples)
        is_steady = any(s.is_steady for s in samples)

        cur_total_usd = sum(s.current_cost_usd for s in samples)
        cur_daily_usd = cur_total_usd / eff_days

        sku_counts: dict[str, int] = defaultdict(int)
        packing_counts: dict[int, int] = defaultdict(int)
        for s in samples:
            if s.current_sku_name:
                sku_counts[s.current_sku_name] += 1
            packing_counts[s.current_jobs_per_vm] += 1
        dominant_sku = max(sku_counts.items(), key=lambda pair: (pair[1], pair[0]))[0] if sku_counts else None
        dominant_packing = max(packing_counts.items(), key=lambda pair: (pair[1], pair[0]))[0]

        best: tuple[tuple[Any, ...], SkuSpec, int, float, float] | None = None
        candidates_out: list[dict[str, Any]] = []
        for sku in cat.values():
            fit = _candidate_fit(
                sku,
                required_mem_gib=req_mem_gib,
                required_cores=req_cores,
                p95_wall_s=p95_wall_s,
                mean_wall_s=mean_wall_s,
                max_input_bytes=max_input_bytes,
                max_vram_gib=max_vram_gib,
                gpu_required=gpu_required,
                is_film=is_film,
                is_steady=is_steady,
                reserve_gib=reserve_gib,
                prefer_spot=prefer_spot,
                include_home_gpu=include_home_gpu,
            )
            if fit is None:
                continue
            jobs_per_vm, rate_h, cost_per_job = fit
            candidates_out.append({
                "sku": sku.name,
                "jobs_per_vm": jobs_per_vm,
                "hourly_rate_usd": round(rate_h, 4),
                "est_daily_usd": round((cost_per_job * count) / eff_days, 6),
            })
            rank = (cost_per_job, sku.boot_s, sku.vcpu, sku.priority, sku.name)
            if best is None or rank < best[0]:
                best = (rank, sku, jobs_per_vm, rate_h, cost_per_job)

        candidates_out.sort(key=lambda item: (item["est_daily_usd"], item["sku"]))
        if best is None:
            rec_sku_name: str | None = None
            rec_packing = dominant_packing
            rec_rate_h: float | None = None
            rec_daily_usd = cur_daily_usd
            savings_day = 0.0
            savings_pct = 0.0
            oversized = False
            is_upgrade = False
            reason = "no_eligible_sku"
        else:
            _, rec_sku, rec_packing, rec_rate_h, rec_cost_per_job = best
            rec_sku_name = rec_sku.name
            rec_daily_usd = (rec_cost_per_job * count) / eff_days
            raw_delta = cur_daily_usd - rec_daily_usd
            is_upgrade = raw_delta < -1e-6
            savings_day = raw_delta
            savings_pct = (100.0 * raw_delta / cur_daily_usd) if cur_daily_usd > 0.0 else 0.0
            sku_changed = dominant_sku is not None and rec_sku_name != dominant_sku
            pack_increased = rec_packing > dominant_packing
            oversized = bool(raw_delta > 1e-6 and (sku_changed or pack_increased or prefer_spot))
            if not oversized:
                reason = "upgrade_required" if is_upgrade else "already_optimal"
            elif sku_changed and pack_increased:
                reason = "smaller_sku_and_pack"
            elif sku_changed:
                reason = "optimal_sku"
            elif pack_increased:
                reason = "pack_concurrency"
            else:
                reason = "spot_tier"

        total_current_day += cur_daily_usd
        total_recommended_day += rec_daily_usd

        entry = {
            "op": op_name,
            "samples": count,
            "memory_measured": memory_measured,
            "observed_peak_mem_gib": round(obs_max_mem, 4) if memory_measured else None,
            "observed_p95_mem_gib": round(obs_p95_mem, 4) if obs_p95_mem is not None else None,
            "required_mem_gib": round(req_mem_gib, 4),
            "required_cores": round(req_cores, 3),
            "mean_wall_s": round(mean_wall_s, 3),
            "p95_wall_s": round(p95_wall_s, 3),
            "current_sku": dominant_sku,
            "current_jobs_per_vm": dominant_packing,
            "recommended_sku": rec_sku_name,
            "recommended_jobs_per_vm": rec_packing,
            "recommended_hourly_rate_usd": round(rec_rate_h, 4) if rec_rate_h is not None else None,
            "current_usd_per_day": round(cur_daily_usd, 6),
            "recommended_usd_per_day": round(rec_daily_usd, 6),
            "savings_usd_per_day": round(savings_day, 6),
            "savings_pct": round(savings_pct, 2),
            "oversized": oversized,
            "is_upgrade": is_upgrade,
            "reason": reason,
            "candidates": candidates_out,
        }
        by_op[op_name] = entry
        if oversized:
            oversized_list.append({
                "op": op_name,
                "current_sku": dominant_sku,
                "current_jobs_per_vm": dominant_packing,
                "recommended_sku": rec_sku_name,
                "recommended_jobs_per_vm": rec_packing,
                "savings_usd_per_day": entry["savings_usd_per_day"],
                "savings_pct": entry["savings_pct"],
                "reason": reason,
            })

    oversized_list.sort(key=lambda item: (-item["savings_usd_per_day"], item["op"]))
    total_savings_day = total_current_day - total_recommended_day
    total_savings_pct = (100.0 * total_savings_day / total_current_day) if total_current_day > 0.0 else 0.0

    return {
        "schema": FLEET_OPTIMIZER_SCHEMA,
        "advisory_only": True,
        "mutates_fleet": False,
        "window_days": round(eff_days, 4),
        "window_days_source": days_source,
        "mem_headroom": mem_headroom,
        "reserve_gib": reserve_gib,
        "prefer_spot": prefer_spot,
        "records_analyzed": total,
        "records_skipped": skipped,
        "current_usd_per_day": round(total_current_day, 6),
        "recommended_usd_per_day": round(total_recommended_day, 6),
        "savings_usd_per_day": round(total_savings_day, 6),
        "savings_pct": round(total_savings_pct, 2),
        "oversized_op_count": len(oversized_list),
        "by_op": by_op,
        "oversized": oversized_list,
    }


# ---------------------------------------------------------------------------
# Part 2: Queueing-theory warm-pool auto-tuner (Erlang-C + Poisson buffer)
# ---------------------------------------------------------------------------


def erlang_c(servers: int, offered_load: float) -> float:
    """Exact M/M/c Erlang-C delay probability ``P(wait > 0)``.

    Uses the iterative Erlang-B recurrence to avoid factorial/power overflow.
    """
    if offered_load <= 0.0:
        return 0.0
    if not math.isfinite(offered_load):
        return 1.0
    if servers <= 0:
        return 1.0
    rho = offered_load / servers
    if rho >= 1.0:
        return 1.0
    erlang_b = 1.0
    for k in range(1, servers + 1):
        erlang_b = (offered_load * erlang_b) / (k + offered_load * erlang_b)
    denom = 1.0 - rho * (1.0 - erlang_b)
    if denom <= 0.0:
        return 1.0
    return min(1.0, max(0.0, erlang_b / denom))


def _poisson_pmf(k: int, lam: float) -> float:
    if k < 0:
        return 0.0
    if lam <= 0.0:
        return 1.0 if k == 0 else 0.0
    log_p = k * math.log(lam) - lam - math.lgamma(k + 1)
    if log_p < -745.0:
        return 0.0
    return math.exp(log_p)


def poisson_cdf(k: int, lam: float) -> float:
    """Cumulative probability ``P(X <= k)`` for ``X ~ Poisson(lam)``."""
    if k < 0:
        return 0.0
    if lam <= 0.0:
        return 1.0
    total = 0.0
    if lam <= 50.0:
        term = math.exp(-lam)
        total = term
        for idx in range(1, k + 1):
            term *= lam / idx
            total += term
            if total >= 1.0 - 1e-15:
                return 1.0
        return min(1.0, max(0.0, total))
    # Log-space summation avoids underflow for large offered loads.
    for idx in range(0, k + 1):
        total += _poisson_pmf(idx, lam)
        if total >= 1.0 - 1e-15:
            return 1.0
    return min(1.0, max(0.0, total))


def _resolve_boot_s(boot_s: float | int | Mapping[str, Any], *, sku: str | None = None) -> float:
    if isinstance(boot_s, Mapping):
        current: Mapping[str, Any] = boot_s
        for _ in range(4):
            per_tier = current.get("boot_s_by_tier")
            if sku and isinstance(per_tier, Mapping) and sku in per_tier:
                val = _finite_float(per_tier[sku])
                if val is not None and val >= 0.0:
                    return val
            nested = current.get("boot_s")
            if isinstance(nested, Mapping):
                current = nested
                continue
            for key in _BOOT_S_KEYS:
                if key in current:
                    val = _finite_float(current[key])
                    if val is not None and val >= 0.0:
                        return val
            break
        raise ValueError(f"boot_s mapping contains none of {_BOOT_S_KEYS}")
    val = _finite_float(boot_s)
    if val is None or val < 0.0:
        raise ValueError("boot_s must be finite and >= 0")
    return val


def _wait_metrics(servers: int, offered_load: float, boot_s: float) -> tuple[float, float, float, float]:
    """Return ``(p_wait, p_cold, expected_wait_s, p95_wait_s)`` for ``servers`` warm slots."""
    if offered_load <= 0.0 or boot_s <= 0.0:
        return 0.0, 0.0, 0.0, 0.0
    if servers <= 0:
        return 1.0, 1.0, boot_s, boot_s
    p_cold = max(0.0, min(1.0, 1.0 - poisson_cdf(servers, offered_load)))
    p_wait = erlang_c(servers, offered_load)
    slack = servers - offered_load
    if slack <= 0.0:
        return 1.0, p_cold, boot_s, boot_s
    expected_wait_s = min(boot_s, (p_wait * boot_s) / slack)
    if p_wait <= 0.05:
        p95_wait_s = 0.0
    else:
        p95_wait_s = min(boot_s, (math.log(p_wait / 0.05) * boot_s) / slack)
    return p_wait, p_cold, expected_wait_s, p95_wait_s


def _poisson_quantile(target: float, lam: float, start: int, cap: int) -> int:
    if lam <= 0.0:
        return max(0, start)
    for k in range(max(0, start), max(start, cap) + 1):
        if poisson_cdf(k, lam) >= target:
            return k
    return max(start, cap)


def plan_warm_pool(
    hourly_arrival_rates: Sequence[float],
    boot_s: float | int | Mapping[str, Any],
    *,
    target_p95_wait_s: float = DEFAULT_TARGET_P95_WAIT_S,
    idle_cost_weight: float = DEFAULT_IDLE_COST_WEIGHT,
    wait_penalty_usd_per_s: float = DEFAULT_WAIT_PENALTY_USD_PER_S,
    instance_usd_per_hour: float | None = None,
    sku: str = SKU_AZURE_MEDIUM,
    service_s: float | None = None,
    max_pool_size: int = DEFAULT_MAX_POOL_SIZE,
    catalog: Mapping[str, SkuSpec] | None = None,
) -> dict[str, Any]:
    """Build an hour-by-hour warm-pool floor/ceiling schedule minimizing cost + wait penalty.

    ``hourly_arrival_rates`` holds expected arrivals per hour for each slot (typically 24
    hours). ``boot_s`` accepts a numeric cold-boot duration in seconds or a cold-start
    planner output mapping (flat or nested under ``boot_s``) carrying one of
    ``optimized_boot_s``, ``hot_baked_boot_s``, ``warm_prepull_boot_s``,
    ``estimated_boot_s``, ``after_boot_s``, ``boot_s``, ``cold_boot_s``, or
    ``baseline_boot_s``.
    """
    resolved_boot_s = _resolve_boot_s(boot_s, sku=sku)
    if not (math.isfinite(target_p95_wait_s) and target_p95_wait_s >= 0.0):
        raise ValueError("target_p95_wait_s must be finite and >= 0")
    if not (math.isfinite(idle_cost_weight) and idle_cost_weight >= 0.0):
        raise ValueError("idle_cost_weight must be finite and >= 0")
    if not (math.isfinite(wait_penalty_usd_per_s) and wait_penalty_usd_per_s >= 0.0):
        raise ValueError("wait_penalty_usd_per_s must be finite and >= 0")
    if service_s is not None and not (math.isfinite(service_s) and service_s >= 0.0):
        raise ValueError("service_s must be finite and >= 0")
    if isinstance(max_pool_size, bool) or max_pool_size < 0:
        raise ValueError("max_pool_size must be an integer >= 0")

    cat = catalog if catalog is not None else default_catalog()
    if instance_usd_per_hour is not None:
        if not (math.isfinite(instance_usd_per_hour) and instance_usd_per_hour >= 0.0):
            raise ValueError("instance_usd_per_hour must be finite and >= 0")
        rate_usd_h = float(instance_usd_per_hour)
    elif sku in cat:
        rate_usd_h = cat[sku].usd_per_hour
    else:
        rate_usd_h = AZURE_VM_USD_H["f16ads_v7"]

    schedule: list[dict[str, Any]] = []
    total_idle_burn = 0.0
    total_wait_penalty = 0.0
    peak_floor = 0
    peak_ceiling = 0

    for hour_idx, raw_rate in enumerate(hourly_arrival_rates):
        rate_val = _finite_float(raw_rate)
        if rate_val is None or rate_val <= 0.0:
            schedule.append({
                "hour": hour_idx,
                "arrival_rate_per_hour": 0.0,
                "offered_load": 0.0,
                "warm_floor": 0,
                "warm_ceiling": 0,
                "erlang_c_wait_prob": 0.0,
                "cold_start_prob": 0.0,
                "expected_wait_s": 0.0,
                "p95_wait_s": 0.0,
                "idle_burn_usd": 0.0,
                "cold_wait_penalty_usd": 0.0,
                "total_objective_usd": 0.0,
            })
            continue

        lam_per_s = rate_val / 3600.0
        offered_load = lam_per_s * resolved_boot_s
        active_load = lam_per_s * service_s if service_s is not None else offered_load

        if resolved_boot_s <= 0.0:
            best_n = 0
            best_metrics = (0.0, 0.0, 0.0, 0.0)
            best_idle = 0.0
            best_wait = 0.0
            best_obj = 0.0
            ceiling = _poisson_quantile(0.99, active_load, 0, max_pool_size) if active_load > 0.0 else 0
        else:
            best_n = 0
            best_obj = float("inf")
            best_idle = 0.0
            best_wait = 0.0
            best_metrics = (1.0, 1.0, resolved_boot_s, resolved_boot_s)

            for n in range(0, max_pool_size + 1):
                p_wait, p_cold, exp_wait_s, p95_wait_s = _wait_metrics(n, offered_load, resolved_boot_s)
                expected_idle = max(0.0, n - offered_load)
                idle_burn = idle_cost_weight * expected_idle * rate_usd_h
                sla_excess_s = max(0.0, p95_wait_s - target_p95_wait_s)
                wait_penalty = wait_penalty_usd_per_s * rate_val * (exp_wait_s + sla_excess_s)
                objective = idle_burn + wait_penalty
                if objective < best_obj - 1e-12:
                    best_obj = objective
                    best_n = n
                    best_idle = idle_burn
                    best_wait = wait_penalty
                    best_metrics = (p_wait, p_cold, exp_wait_s, p95_wait_s)

            burst_load = max(offered_load, active_load)
            ceiling = _poisson_quantile(0.99, burst_load, max(1, best_n), max_pool_size)

        p_wait, p_cold, exp_wait_s, p95_wait_s = best_metrics
        total_idle_burn += best_idle
        total_wait_penalty += best_wait
        peak_floor = max(peak_floor, best_n)
        peak_ceiling = max(peak_ceiling, ceiling)

        schedule.append({
            "hour": hour_idx,
            "arrival_rate_per_hour": round(rate_val, 4),
            "offered_load": round(offered_load, 4),
            "warm_floor": best_n,
            "warm_ceiling": ceiling,
            "erlang_c_wait_prob": round(p_wait, 6),
            "cold_start_prob": round(p_cold, 6),
            "expected_wait_s": round(exp_wait_s, 3),
            "p95_wait_s": round(p95_wait_s, 3),
            "idle_burn_usd": round(best_idle, 6),
            "cold_wait_penalty_usd": round(best_wait, 6),
            "total_objective_usd": round(best_obj, 6),
        })

    return {
        "schema": FLEET_OPTIMIZER_SCHEMA,
        "advisory_only": True,
        "mutates_fleet": False,
        "sku": sku,
        "boot_s": round(resolved_boot_s, 3),
        "target_p95_wait_s": target_p95_wait_s,
        "idle_cost_weight": idle_cost_weight,
        "wait_penalty_usd_per_s": wait_penalty_usd_per_s,
        "instance_usd_per_hour": round(rate_usd_h, 4),
        "max_pool_size": max_pool_size,
        "peak_warm_floor": peak_floor,
        "peak_warm_ceiling": peak_ceiling,
        "total_idle_burn_usd": round(total_idle_burn, 6),
        "total_cold_wait_penalty_usd": round(total_wait_penalty, 6),
        "total_objective_usd": round(total_idle_burn + total_wait_penalty, 6),
        "schedule": schedule,
    }


# ---------------------------------------------------------------------------
# Part 3: Idle-burn, zombie VM, hedge-discard & spot-eviction detector
# ---------------------------------------------------------------------------


def _is_eviction(row: Mapping[str, Any], usage: Mapping[str, Any]) -> bool:
    if row.get("evicted") is True or usage.get("evicted") is True:
        return True
    if row.get("spot_evicted") is True or usage.get("spot_evicted") is True:
        return True
    for src in (row, usage):
        for key in ("termination_reason", "eviction_reason", "unused", "reason", "reclaim_signal"):
            text = str(src.get(key) or "").strip().lower()
            if text and any(token in text for token in _EVICTION_TOKENS):
                return True
    return False


def _priority_for_waste(waste_usd: float, ratio: float, threshold: float) -> str:
    if waste_usd >= 5.0 or (threshold > 0.0 and ratio >= threshold * 1.5):
        return "high"
    if waste_usd >= 0.5 or ratio >= threshold:
        return "medium"
    return "low"


def detect_idle_burn(
    machine_rows: Iterable[Mapping[str, Any]],
    *,
    max_idle_ratio: float = DEFAULT_MAX_IDLE_RATIO,
    min_idle_s: float = DEFAULT_MIN_IDLE_S,
    min_cpu_util: float = DEFAULT_MIN_CPU_UTIL,
    max_hedge_waste_ratio: float = DEFAULT_MAX_HEDGE_WASTE_RATIO,
    max_spot_eviction_rate: float = DEFAULT_MAX_SPOT_EVICTION_RATE,
    min_eviction_samples: int = DEFAULT_MIN_EVICTION_SAMPLES,
    catalog: Mapping[str, SkuSpec] | None = None,
) -> dict[str, Any]:
    """Identify zombie/underutilized VMs, hedge-discard waste, and spot-eviction hotspots.

    Accepts raw ledger ``worker`` and ``hedge_discard`` rows as well as flat ``usage`` dicts.
    Shared-VM berth slices (``sandbox_id`` containing ``.``) are excluded so machine time is
    never double-counted.
    """
    if not (math.isfinite(max_idle_ratio) and 0.0 <= max_idle_ratio <= 1.0):
        raise ValueError("max_idle_ratio must be in [0, 1]")
    if not (math.isfinite(min_idle_s) and min_idle_s >= 0.0):
        raise ValueError("min_idle_s must be finite and >= 0")
    if not (math.isfinite(min_cpu_util) and 0.0 <= min_cpu_util <= 1.0):
        raise ValueError("min_cpu_util must be in [0, 1]")
    if not (math.isfinite(max_hedge_waste_ratio) and 0.0 <= max_hedge_waste_ratio <= 1.0):
        raise ValueError("max_hedge_waste_ratio must be in [0, 1]")
    if not (math.isfinite(max_spot_eviction_rate) and 0.0 <= max_spot_eviction_rate <= 1.0):
        raise ValueError("max_spot_eviction_rate must be in [0, 1]")

    cat = catalog if catalog is not None else default_catalog()
    workers: dict[str, tuple[Mapping[str, Any], Mapping[str, Any]]] = {}
    hedges: list[Mapping[str, Any]] = []

    for row in machine_rows:
        if not isinstance(row, Mapping):
            continue
        kind = row.get("kind")
        if kind == "hedge_discard":
            hedges.append(row)
            continue
        if kind == "render_call":
            continue
        row_usage = row.get("usage") if isinstance(row.get("usage"), Mapping) else None
        usage = row_usage if row_usage is not None else row
        sid = str(usage.get("sandbox_id") or row.get("sandbox_id") or row.get("name") or "").strip()
        if not sid or is_berth(sid):
            continue
        prev = workers.get(sid)
        if prev is not None:
            prev_row, prev_usage = prev
            merged_row = {**prev_row, **{k: v for k, v in row.items() if v is not None}}
            merged_usage = {**prev_usage, **{k: v for k, v in row_usage.items() if v is not None}} if row_usage is not None else prev_usage
            workers[sid] = (merged_row, merged_usage)
        else:
            workers[sid] = (row, usage)

    zombie_vms: list[dict[str, Any]] = []
    idle_vms: list[dict[str, Any]] = []
    underutilized_vms: list[dict[str, Any]] = []
    recommendations: list[dict[str, Any]] = []

    spot_stats: dict[tuple[str, str], dict[str, Any]] = defaultdict(
        lambda: {"total": 0, "evicted": 0, "evicted_s": 0.0, "evicted_usd": 0.0}
    )
    hedge_stats: dict[tuple[str, str, str], dict[str, Any]] = defaultdict(
        lambda: {"count": 0, "discarded_s": 0.0, "waste_usd": 0.0}
    )

    total_paid_usd = 0.0
    total_on_s = 0.0
    unique_waste_usd = 0.0
    unmeasured_vms = 0

    for sid, (row, usage) in sorted(workers.items()):
        on_s = max(0.0, _finite_float(usage.get("on_s")) or 0.0)
        start_s = min(on_s, max(0.0, _finite_float(usage.get("start_s")) or 0.0))
        machine = row.get("machine") if isinstance(row.get("machine"), Mapping) else None
        state = row.get("state") if isinstance(row.get("state"), Mapping) else None
        meta = machine if machine is not None else (state if state is not None else {})
        idle_s = min(on_s - start_s, max(0.0, _finite_float(meta.get("idle_s") or usage.get("idle_s")) or 0.0))
        raw_calls = meta.get("calls") if "calls" in meta else usage.get("calls")
        calls_int = int(raw_calls) if raw_calls is not None and not isinstance(raw_calls, bool) else None
        busy_core_s = max(0.0, _finite_float(usage.get("busy_core_s")) or 0.0)
        cpu_measured = usage.get("cpu_measured") is not False

        tier, mtype, prov = utilization.extract_placed_info(
            usage.get("machine_type") or row.get("machine_type"),
            sku=row.get("class") or usage.get("sku"),
            tier=usage.get("tier") or row.get("tier"),
        )
        final_prov = str(usage.get("provisioning") or row.get("provisioning") or prov or "").strip().lower() or None
        cores = utilization.resolve_vcpus(mtype, fallback_vcpus=int(_finite_float(usage.get("cores")) or 0) or None)
        cores_f = float(cores) if cores else 1.0
        rate_usd_h = resolve_hourly_rate(
            mtype,
            sku=str(row.get("class") or usage.get("sku") or "") or None,
            tier=tier if tier != "unknown" else None,
            provisioning=final_prov,
            cores=cores_f,
            catalog=cat,
        )
        rate_per_core_s = (rate_usd_h / cores_f) / 3600.0
        paid_usd = on_s * cores_f * rate_per_core_s
        total_paid_usd += paid_usd
        total_on_s += on_s

        zone = str(row.get("zone") or usage.get("zone") or "unknown").strip() or "unknown"
        mt_key = mtype or tier or "unknown"
        is_spot = final_prov in ("spot", "preemptible")
        if is_spot:
            bucket = spot_stats[(mt_key, zone)]
            bucket["total"] += 1
            if _is_eviction(row, usage):
                bucket["evicted"] += 1
                bucket["evicted_s"] += on_s
                bucket["evicted_usd"] += paid_usd

        unused_reason = usage.get("unused")
        is_zombie = bool(unused_reason) or (
            calls_int == 0 and busy_core_s == 0.0 and on_s > 0.0
        )
        if is_zombie:
            unique_waste_usd += paid_usd
            item = {
                "sandbox_id": sid,
                "tier": tier,
                "machine_type": mt_key,
                "provisioning": final_prov,
                "zone": zone,
                "on_s": round(on_s, 3),
                "reason": str(unused_reason or "zero_calls"),
                "waste_usd": round(paid_usd, 6),
            }
            zombie_vms.append(item)
            recommendations.append({
                "kind": "zombie_vm",
                "priority": _priority_for_waste(paid_usd, 1.0, max_idle_ratio),
                "target": sid,
                "machine_type": mt_key,
                "zone": zone,
                "estimated_waste_usd": round(paid_usd, 6),
                "action": "Investigate startup failure or unused create on this zone; apply backoff or hedge cap.",
            })
            continue

        if not cpu_measured:
            unmeasured_vms += 1

        machine_waste_usd = 0.0
        idle_ratio = (idle_s / on_s) if on_s > 0.0 else 0.0
        if on_s > 0.0 and idle_s >= min_idle_s and idle_ratio > max_idle_ratio:
            idle_waste_usd = idle_s * cores_f * rate_per_core_s
            machine_waste_usd += idle_waste_usd
            idle_vms.append({
                "sandbox_id": sid,
                "tier": tier,
                "machine_type": mt_key,
                "provisioning": final_prov,
                "zone": zone,
                "on_s": round(on_s, 3),
                "idle_s": round(idle_s, 3),
                "idle_ratio": round(idle_ratio, 4),
                "waste_usd": round(idle_waste_usd, 6),
            })
            recommendations.append({
                "kind": "idle_burn",
                "priority": _priority_for_waste(idle_waste_usd, idle_ratio, max_idle_ratio),
                "target": sid,
                "machine_type": mt_key,
                "zone": zone,
                "estimated_waste_usd": round(idle_waste_usd, 6),
                "action": "Reduce idle hold duration or lower warm-pool floor during low-arrival windows.",
            })

        if cpu_measured and on_s >= min_idle_s and on_s > 0.0:
            paid_core_s = cores_f * on_s
            cpu_util = busy_core_s / paid_core_s if paid_core_s > 0.0 else 0.0
            if cpu_util < min_cpu_util:
                remaining_unused_s = max(0.0, paid_core_s - busy_core_s - cores_f * (idle_s + start_s))
                util_waste_usd = remaining_unused_s * rate_per_core_s
                machine_waste_usd += util_waste_usd
                underutilized_vms.append({
                    "sandbox_id": sid,
                    "tier": tier,
                    "machine_type": mt_key,
                    "provisioning": final_prov,
                    "zone": zone,
                    "on_s": round(on_s, 3),
                    "cpu_util": round(cpu_util, 4),
                    "waste_usd": round(util_waste_usd, 6),
                })
                if util_waste_usd > 0.0:
                    recommendations.append({
                        "kind": "underutilized_vm",
                        "priority": _priority_for_waste(util_waste_usd, 1.0 - cpu_util, 1.0 - min_cpu_util),
                        "target": sid,
                        "machine_type": mt_key,
                        "zone": zone,
                        "estimated_waste_usd": round(util_waste_usd, 6),
                        "action": "Right-size to a smaller SKU or increase packing concurrency for jobs placed here.",
                    })

        unique_waste_usd += machine_waste_usd

    total_hedge_s = 0.0
    total_hedge_usd = 0.0
    for hedge in hedges:
        raw_count = _finite_float(hedge.get("count"))
        count = max(0, int(1 if raw_count is None else raw_count))
        disc_s = max(0.0, _finite_float(hedge.get("discarded_s")) or 0.0)
        tier, mtype, _ = utilization.extract_placed_info(hedge.get("machine_type"), tier=hedge.get("tier"))
        mt_key = mtype or tier or "unknown"
        zone = str(hedge.get("zone") or "unknown").strip() or "unknown"
        cores = utilization.resolve_vcpus(mtype)
        if cores is None:
            cores = 32 if "f32" in mt_key else (16 if "f16" in mt_key or tier == "cpu" else 16)
        rate_usd_h = resolve_hourly_rate(mtype, tier=tier if tier != "unknown" else None, cores=cores, catalog=cat)
        waste_usd = disc_s * (rate_usd_h / 3600.0)
        entry = hedge_stats[(tier, mt_key, zone)]
        entry["count"] += count
        entry["discarded_s"] += disc_s
        entry["waste_usd"] += waste_usd
        total_hedge_s += disc_s
        total_hedge_usd += waste_usd

    hedge_hotspots: list[dict[str, Any]] = []
    hedge_denom = total_on_s + total_hedge_s
    hedge_waste_ratio = (total_hedge_s / hedge_denom) if hedge_denom > 0.0 else 0.0
    for (tier, mt_key, zone), stats in sorted(hedge_stats.items()):
        bucket_ratio = (stats["discarded_s"] / hedge_denom) if hedge_denom > 0.0 else 0.0
        item = {
            "tier": tier,
            "machine_type": mt_key,
            "zone": zone,
            "discarded_vms": stats["count"],
            "discarded_s": round(stats["discarded_s"], 3),
            "waste_ratio": round(bucket_ratio, 4),
            "waste_usd": round(stats["waste_usd"], 6),
        }
        hedge_hotspots.append(item)
        if stats["waste_usd"] > 0.0 and (bucket_ratio >= max_hedge_waste_ratio or hedge_waste_ratio >= max_hedge_waste_ratio):
            recommendations.append({
                "kind": "hedge_discard",
                "priority": _priority_for_waste(stats["waste_usd"], bucket_ratio, max_hedge_waste_ratio),
                "target": f"{mt_key}@{zone}",
                "machine_type": mt_key,
                "zone": zone,
                "estimated_waste_usd": round(stats["waste_usd"], 6),
                "action": "Lengthen hedge delay or demote this slow zone to reduce discarded speculative creates.",
            })

    spot_hotspots: list[dict[str, Any]] = []
    for (mt_key, zone), stats in sorted(spot_stats.items()):
        total_spot = stats["total"]
        evicted = stats["evicted"]
        evict_rate = (evicted / total_spot) if total_spot > 0 else 0.0
        if total_spot >= min_eviction_samples and evict_rate >= max_spot_eviction_rate:
            item = {
                "machine_type": mt_key,
                "zone": zone,
                "spot_vms": total_spot,
                "evicted_vms": evicted,
                "eviction_rate": round(evict_rate, 4),
                "evicted_s": round(stats["evicted_s"], 3),
                "evicted_usd": round(stats["evicted_usd"], 6),
            }
            spot_hotspots.append(item)
            recommendations.append({
                "kind": "spot_eviction_hotspot",
                "priority": _priority_for_waste(stats["evicted_usd"], evict_rate, max_spot_eviction_rate),
                "target": f"{mt_key}@{zone}",
                "machine_type": mt_key,
                "zone": zone,
                "estimated_waste_usd": round(stats["evicted_usd"], 6),
                "action": "Route away from high-eviction spot zone or fall back to on-demand for long jobs.",
            })

    combined_waste_usd = unique_waste_usd + total_hedge_usd
    denom_usd = total_paid_usd + total_hedge_usd
    waste_ratio = (combined_waste_usd / denom_usd) if denom_usd > 0.0 else 0.0

    recommendations.sort(
        key=lambda rec: (
            _DEFAULT_PRIORITY_RANK.get(rec["priority"], 3),
            -rec["estimated_waste_usd"],
            rec["kind"],
            rec["target"],
        )
    )
    zombie_vms.sort(key=lambda item: (-item["waste_usd"], item["sandbox_id"]))
    idle_vms.sort(key=lambda item: (-item["waste_usd"], item["sandbox_id"]))
    underutilized_vms.sort(key=lambda item: (-item["waste_usd"], item["sandbox_id"]))
    hedge_hotspots.sort(key=lambda item: (-item["waste_usd"], item["machine_type"], item["zone"]))
    spot_hotspots.sort(key=lambda item: (-item["eviction_rate"], -item["evicted_usd"], item["machine_type"]))

    return {
        "schema": FLEET_OPTIMIZER_SCHEMA,
        "advisory_only": True,
        "mutates_fleet": False,
        "machines_analyzed": len(workers),
        "unmeasured_vms": unmeasured_vms,
        "total_paid_usd": round(total_paid_usd, 6),
        "total_waste_usd": round(combined_waste_usd, 6),
        "hedge_waste_usd": round(total_hedge_usd, 6),
        "hedge_waste_ratio": round(hedge_waste_ratio, 4),
        "waste_ratio": round(waste_ratio, 4),
        "zombie_vms": zombie_vms,
        "idle_vms": idle_vms,
        "underutilized_vms": underutilized_vms,
        "hedge_discards": hedge_hotspots,
        "spot_eviction_hotspots": spot_hotspots,
        "recommendations": recommendations,
    }


__all__ = [
    "AZURE_VM_SPOT_USD_H",
    "AZURE_VM_USD_H",
    "CANONICAL_SKUS",
    "CLOUDFLARE_DISK_GB_USD_S",
    "CLOUDFLARE_GIB_USD_S",
    "CLOUDFLARE_VCPU_USD_S",
    "FLEET_OPTIMIZER_SCHEMA",
    "OPTIMIZER_ENV",
    "SANDBOX_CORE_USD_H",
    "SANDBOX_USD_H",
    "SKU_AZURE_ACA",
    "SKU_AZURE_LARGE",
    "SKU_AZURE_MEDIUM",
    "SKU_CLOUDFLARE",
    "SKU_HOME_GPU",
    "SkuSpec",
    "cloudflare_usd_per_hour",
    "default_catalog",
    "detect_idle_burn",
    "erlang_c",
    "fleet_optimizer_enabled",
    "plan_warm_pool",
    "poisson_cdf",
    "resolve_hourly_rate",
    "right_size_workload",
]
