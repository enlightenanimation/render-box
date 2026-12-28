"""Truthful multi-tier utilization metering and efficiency observability for the render engine.

This module is pure standard library and cloud-free. It holds the single source of truth for:
- resolving actual provisioned vCPUs from cloud machine types (e.g. ``g4-standard-48`` -> ``48``,
  ``g2-standard-16`` -> ``16``, ``t2d-standard-16`` -> ``16``) instead of falling back to a fixed class
  size;
- classifying machines into canonical compute tiers (``cpu``, ``l4``, ``g4``, ``batch_gpu``, ``unknown``);
- aggregating live and offline per-tier scorecards (1h, 24h, or arbitrary windows) with explicit fleet
  separation between CPU tiers and GPU tiers;
- honest telemetry semantics: unmeasured GPU utilization stays ``None`` (never fabricated as ``0`` or
  ``1.0``), zero-work VMs remain in the CPU utilization denominator, and billing/settlement meters are
  never modified.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping

UTILIZATION_SCHEMA = "render.utilization.v2"
WINDOW_1H_S = 3600
WINDOW_24H_S = 86400
DEFAULT_RETENTION_S = WINDOW_24H_S + 3600
PRIMARY_TIERS = ("cpu", "l4", "g4")
GPU_TIERS = frozenset({"l4", "g4", "batch_gpu"})
TERMINAL_STATES = frozenset({"succeeded", "failed", "timed_out", "cancelled"})
FAILED_STATES = frozenset({"failed", "timed_out"})

#: Explicit vCPU counts for common GCE render machine types.
KNOWN_MACHINE_VCPUS: dict[str, int] = {
    "t2d-standard-1": 1,
    "t2d-standard-2": 2,
    "t2d-standard-4": 4,
    "t2d-standard-8": 8,
    "t2d-standard-16": 16,
    "t2d-standard-32": 32,
    "t2d-standard-48": 48,
    "t2d-standard-60": 60,
    "t2a-standard-1": 1,
    "t2a-standard-2": 2,
    "t2a-standard-4": 4,
    "t2a-standard-8": 8,
    "t2a-standard-16": 16,
    "t2a-standard-32": 32,
    "t2a-standard-48": 48,
    "g2-standard-4": 4,
    "g2-standard-8": 8,
    "g2-standard-12": 12,
    "g2-standard-16": 16,
    "g2-standard-24": 24,
    "g2-standard-32": 32,
    "g2-standard-48": 48,
    "g2-standard-96": 96,
    "g4-standard-48": 48,
    "g4-standard-96": 96,
    "g4-standard-192": 192,
    "g4-standard-384": 384,
    "c3-standard-4": 4,
    "c3-standard-8": 8,
    "c3-standard-22": 22,
    "c3-standard-44": 44,
    "c3-standard-88": 88,
    "c3-standard-176": 176,
    "n2-standard-2": 2,
    "n2-standard-4": 4,
    "n2-standard-8": 8,
    "n2-standard-16": 16,
    "n2-standard-32": 32,
    "n2-standard-48": 48,
    "n2-standard-64": 64,
    "n2-standard-80": 80,
    "n2-standard-96": 96,
    "n2-standard-128": 128,
    "e2-standard-2": 2,
    "e2-standard-4": 4,
    "e2-standard-8": 8,
    "e2-standard-16": 16,
    "e2-standard-32": 32,
    "standard_f16ads_v7": 16,
    "standard_f32ads_v7": 32,
    "standard_f64ads_v7": 64,
    "standard_f16alds_v7": 16,
    "standard_f32alds_v7": 32,
    "standard_f16als_v7": 16,
    "standard_f32als_v7": 32,
    "f16ads_v7": 16,
    "f32ads_v7": 32,
    "f64ads_v7": 64,
    "f16alds_v7": 16,
    "f32alds_v7": 32,
    "f16als_v7": 16,
    "f32als_v7": 32,
}

#: Fallback vCPU counts for engine class SKUs (used only when no cloud machine type is known).
KNOWN_SKU_VCPUS: dict[str, int] = {
    "L": 2,
    "XL": 4,
    "2XL": 8,
    "3XL": 16,
    "GPU-A10": 6,
    "GPU-H100": 40,
}

_CPU_FAMILY_PREFIXES = (
    "t2d-", "t2a-", "n1-", "n2-", "n2d-", "n4-", "c2-", "c2d-", "c3-", "c3d-",
    "c4-", "e2-", "m1-", "m2-", "m3-", "h3-", "custom-", "standard_f",
    "f16ads", "f32ads", "f64ads", "f16alds", "f32alds", "f16als", "f32als",
)
_MACHINE_FAMILY_RE = re.compile(
    r"^[a-z][a-z0-9]{1,3}-(?:standard|highcpu|highmem|megamem|ultramem|balanced)-(\d+)(?:-[a-z0-9]+)*$"
)
_MACHINE_CUSTOM_RE = re.compile(r"^(?:[a-z][a-z0-9]{1,3}-)?custom-(\d+)-\d+(?:-ext)?$")
_MACHINE_TOKEN_RE = re.compile(r"^[a-z][a-z0-9]*-[a-z0-9-]+$")


def _positive_int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, int) and value > 0:
        return value
    if isinstance(value, float) and math.isfinite(value) and value >= 1 and value.is_integer():
        return int(value)
    return None


def _finite_float(value: Any) -> float | None:
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        out = float(value)
        return out if math.isfinite(out) else None
    return None


def parse_timestamp(value: Any) -> float | None:
    """Parse a Unix epoch number or ISO-8601 UTC timestamp to float seconds, or None."""
    if value is None or isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        out = float(value)
        return out if math.isfinite(out) else None
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        try:
            if text.endswith("Z"):
                text = text[:-1] + "+00:00"
            return dt.datetime.fromisoformat(text).timestamp()
        except ValueError:
            return None
    return None


def normalize_machine_type(raw: Any) -> str | None:
    """Normalize a cloud machine type string (stripping resource paths and provisioning suffixes).

    Examples:
    - ``"g4-standard-48"`` -> ``"g4-standard-48"``
    - ``"g4-standard-48 spot"`` -> ``"g4-standard-48"``
    - ``"zones/us-east5-b/machineTypes/g4-standard-48"`` -> ``"g4-standard-48"``
    - ``"3XL"`` -> ``None`` (engine class SKU, not a cloud machine type)
    """
    if not isinstance(raw, str):
        return None
    text = raw.strip()
    if not text:
        return None
    if "/" in text:
        text = text.rsplit("/", 1)[-1].strip()
    token = text.split()[0].lower() if text.split() else ""
    if not token or token in ("gpu-a10", "gpu-h100"):
        return None
    if not _MACHINE_TOKEN_RE.fullmatch(token) and token not in KNOWN_MACHINE_VCPUS:   # Azure's sizes use underscores
        return None
    return token


def _provisioning_from_text(raw: Any) -> str | None:
    if not isinstance(raw, str):
        return None
    parts = raw.strip().lower().split()
    if len(parts) >= 2 and parts[1] in ("spot", "standard", "preemptible"):
        return parts[1]
    return None


def _machine_and_provisioning_from_ran_on(ran_on: Any) -> tuple[str | None, str | None]:
    if isinstance(ran_on, str):
        return normalize_machine_type(ran_on), _provisioning_from_text(ran_on)
    if isinstance(ran_on, (list, tuple)):
        for item in ran_on:
            mtype = normalize_machine_type(item)
            if mtype is not None:
                return mtype, _provisioning_from_text(item)
    return None, None


def _vcpus_from_machine_type(machine_type: str | None) -> int | None:
    if not machine_type:
        return None
    known = KNOWN_MACHINE_VCPUS.get(machine_type)
    if known is not None:
        return known
    match = _MACHINE_FAMILY_RE.fullmatch(machine_type) or _MACHINE_CUSTOM_RE.fullmatch(machine_type)
    if match is None:
        return None
    parsed = int(match.group(1))
    return parsed if 1 <= parsed <= 4096 else None


def resolve_vcpus(
    machine_type: str | None = None,
    *,
    placed: Mapping[str, Any] | None = None,
    ran_on: Any = None,
    sku: str | None = None,
    fallback_vcpus: int | None = None,
) -> int | None:
    """Resolve actual provisioned vCPU count from cloud placement metadata, with safe fallback.

    Resolution order:
    1. Explicit ``machine_type`` (table lookup + generic GCP machine-type regex).
    2. ``placed["type"]`` (GCE placement dict).
    3. ``ran_on`` (e.g. ``["gce", "g4-standard-48 spot"]``).
    4. ``sku`` if it names a cloud machine type (e.g. ``"g4-standard-48 spot"``).
    5. ``placed["vcpu"]`` or ``placed["cores"]`` if a positive integer.
    6. ``fallback_vcpus`` (e.g. ``tier.size(spec_cls).get("vcpu")``).
    7. ``KNOWN_SKU_VCPUS[sku]`` for ACA / Batch SKUs (``L``, ``XL``, ``2XL``, ``3XL``, ...).
    """
    candidates: list[Any] = [machine_type]
    if isinstance(placed, Mapping):
        candidates.append(placed.get("type"))
    ran_mtype, _ = _machine_and_provisioning_from_ran_on(ran_on)
    if ran_mtype:
        candidates.append(ran_mtype)
    if isinstance(sku, str):
        candidates.append(sku)

    for raw in candidates:
        mtype = normalize_machine_type(raw)
        resolved = _vcpus_from_machine_type(mtype)
        if resolved is not None:
            return resolved

    if isinstance(placed, Mapping):
        for key in ("vcpu", "cores"):
            val = _positive_int(placed.get(key))
            if val is not None:
                return val

    fb = _positive_int(fallback_vcpus)
    if fb is not None:
        return fb

    if isinstance(sku, str):
        direct = KNOWN_SKU_VCPUS.get(sku.strip())
        if direct is not None:
            return direct
    return None


def _handle_parts(handle: Any) -> tuple[str | None, str | None, str | None, float | None, float | None, Mapping[str, Any]]:
    if isinstance(handle, Mapping):
        data = handle.get("data") if isinstance(handle.get("data"), Mapping) else {}
        return (
            handle.get("tier"),
            handle.get("ref") or handle.get("sandbox_id"),
            handle.get("cls") or handle.get("class") or handle.get("sku"),
            parse_timestamp(handle.get("created_at")),
            parse_timestamp(handle.get("deleted_at")),
            data,
        )
    data = getattr(handle, "data", None)
    return (
        getattr(handle, "tier", None),
        getattr(handle, "ref", None),
        getattr(handle, "cls", None),
        parse_timestamp(getattr(handle, "created_at", None)),
        parse_timestamp(getattr(handle, "deleted_at", None)),
        data if isinstance(data, Mapping) else {},
    )


def resolve_vcpus_from_handle(handle: Any, fallback_vcpus: int | None = None) -> int | None:
    """Resolve real provisioned vCPUs from a ``TierHandle`` or serialized handle dict."""
    if handle is None:
        return _positive_int(fallback_vcpus)
    _, _, sku, _, _, data = _handle_parts(handle)
    placed = data.get("placed") if isinstance(data.get("placed"), Mapping) else None
    ran_on = data.get("ran_on")
    return resolve_vcpus(placed=placed, ran_on=ran_on, sku=sku, fallback_vcpus=fallback_vcpus)


def extract_placed_info(
    machine_type: str | None = None,
    *,
    placed: Mapping[str, Any] | None = None,
    ran_on: Any = None,
    sku: str | None = None,
    tier: str | None = None,
) -> tuple[str, str | None, str | None]:
    """Return ``(canonical_tier, normalized_machine_type, provisioning)``."""
    placed_map = placed if isinstance(placed, Mapping) else {}
    ran_mtype, ran_prov = _machine_and_provisioning_from_ran_on(ran_on)
    mtype = (
        normalize_machine_type(machine_type)
        or normalize_machine_type(placed_map.get("type"))
        or ran_mtype
        or normalize_machine_type(sku)
    )
    prov_raw = placed_map.get("provisioning")
    provisioning = (
        prov_raw.strip().lower()
        if isinstance(prov_raw, str) and prov_raw.strip()
        else ran_prov or _provisioning_from_text(sku)
    )

    kind_raw = placed_map.get("kind")
    if isinstance(kind_raw, str):
        kind_lc = kind_raw.strip().lower()
        if kind_lc in ("cpu", "l4", "g4", "batch_gpu"):
            return kind_lc, mtype, provisioning

    if mtype is not None:
        if mtype.startswith("g4-"):
            return "g4", mtype, provisioning
        if mtype.startswith("g2-"):
            return "l4", mtype, provisioning
        if any(mtype.startswith(prefix) for prefix in _CPU_FAMILY_PREFIXES):
            return "cpu", mtype, provisioning

    tier_lc = tier.strip().lower() if isinstance(tier, str) else ""
    sku_str = sku.strip() if isinstance(sku, str) else ""
    if tier_lc in ("cpu", "l4", "g4", "batch_gpu"):
        return tier_lc, mtype, provisioning
    if tier_lc == "batch" or sku_str.upper().startswith("GPU"):
        return "batch_gpu", mtype, provisioning
    if sku_str in ("L", "XL", "2XL", "3XL") or tier_lc in ("aca", "local", "fake"):
        return "cpu", mtype, provisioning
    return "unknown", mtype, provisioning


def resolve_machine_tier(
    machine_type: str | None = None,
    *,
    placed: Mapping[str, Any] | None = None,
    ran_on: Any = None,
    sku: str | None = None,
    tier: str | None = None,
) -> str:
    """Resolve canonical compute tier: ``cpu``, ``l4``, ``g4``, ``batch_gpu``, or ``unknown``."""
    resolved, _, _ = extract_placed_info(machine_type, placed=placed, ran_on=ran_on, sku=sku, tier=tier)
    return resolved


def is_gpu_tier(tier_name: str) -> bool:
    return tier_name in GPU_TIERS


def normalize_gpu_metrics(raw: Any) -> dict[str, Any] | None:
    """Normalize worker GPU sampler telemetry. Returns None when unmeasured or invalid.

    Accepts either structured ``GpuMetrics.to_json()`` dicts or flat ``worker.notes`` dicts
    containing ``gpu_sm_util_pct`` / ``gpu_samples``. Never fabricates 0 or 100 when absent.
    """
    if not isinstance(raw, Mapping):
        return None
    samples_raw = raw.get("samples") if "samples" in raw else raw.get("gpu_samples")
    if samples_raw is not None:
        if isinstance(samples_raw, bool) or not isinstance(samples_raw, (int, float)) or int(samples_raw) <= 0:
            return None
        samples = int(samples_raw)
    else:
        samples = None

    mean_pct = _finite_float(raw.get("gpu_sm_util_pct"))
    if mean_pct is None or mean_pct < 0.0 or mean_pct > 100.5:
        return None
    mean_pct = min(100.0, max(0.0, mean_pct))

    p95_pct = _finite_float(raw.get("gpu_sm_util_p95_pct"))
    if p95_pct is not None:
        if p95_pct < 0.0 or p95_pct > 100.5:
            p95_pct = None
        else:
            p95_pct = round(min(100.0, max(0.0, p95_pct)), 3)

    mem_peak = _finite_float(raw.get("gpu_mem_peak_mib"))
    if mem_peak is not None:
        mem_peak = round(mem_peak, 3) if mem_peak >= 0.0 else None

    backend_raw = raw.get("backend") if "backend" in raw else raw.get("gpu_sampler_backend")
    backend = str(backend_raw) if isinstance(backend_raw, str) and backend_raw.strip() else None

    return {
        "gpu_sm_util_pct": round(mean_pct, 3),
        "gpu_sm_util_p95_pct": p95_pct,
        "gpu_mem_peak_mib": mem_peak,
        "samples": samples if samples is not None else 1,
        "backend": backend,
    }


def extract_gpu_metrics(doc: Any) -> dict[str, Any] | None:
    """Extract normalized GPU sampler metrics from a call row, result dict, worker dict, or notes."""
    if not isinstance(doc, Mapping):
        return None
    direct = normalize_gpu_metrics(doc)
    if direct is not None:
        return direct

    candidates: list[Any] = [doc.get("gpu_metrics")]
    result = doc.get("result") if isinstance(doc.get("result"), Mapping) else doc
    if isinstance(result, Mapping):
        candidates.append(result.get("gpu_metrics"))
        worker = result.get("worker")
        if isinstance(worker, Mapping):
            candidates.append(worker.get("gpu_metrics"))
            notes = worker.get("notes")
            if isinstance(notes, Mapping):
                candidates.append(notes.get("gpu_metrics"))
                candidates.append(notes)
        rr = result.get("run_record")
        if isinstance(rr, Mapping):
            metrics = rr.get("metrics")
            if isinstance(metrics, Mapping):
                candidates.append(metrics.get("gpu_metrics"))
                candidates.append(metrics)

    for candidate in candidates:
        parsed = normalize_gpu_metrics(candidate)
        if parsed is not None:
            return parsed
    return None


def build_usage_row(
    handle: Any,
    busy_core_s: float | None,
    fallback_vcpus: int | None = None,
    *,
    op_s: float | None = None,
    run_s: float | None = None,
    idle_s: float | None = None,
    calls: int | None = None,
    gpu_metrics: Mapping[str, Any] | None = None,
) -> dict[str, Any] | None:
    """Build a truthful worker ``usage`` dict for a deleted VM, resolving real provisioned vCPUs.

    Preserves all legacy keys (``sandbox_id``, ``cores``, ``on_s``, ``busy_core_s``) while fixing
    the ``cores`` denominator from ``handle.data["placed"]["type"]`` and stamping self-describing
    tier/machine metadata so ledger rows and live health agree without guesswork.
    """
    if handle is None:
        return None
    handle_tier, ref, sku, created_at, deleted_at, data = _handle_parts(handle)
    if handle_tier == "batch" or deleted_at is None or created_at is None or not ref:
        return None

    placed = data.get("placed") if isinstance(data.get("placed"), Mapping) else None
    ran_on = data.get("ran_on")
    cores = resolve_vcpus(placed=placed, ran_on=ran_on, sku=sku, fallback_vcpus=fallback_vcpus)
    if not cores:
        return None

    tier_name, machine_type, provisioning = extract_placed_info(
        placed=placed, ran_on=ran_on, sku=sku, tier=handle_tier
    )
    start_s = max(0.0, created_at - (_finite_float(data.get("asked_at")) or created_at))
    on_s = max(0.0, deleted_at - created_at) + start_s   # paid from the ask: a big VM's start is on the bill too
    busy_val = _finite_float(busy_core_s)
    op_val = _finite_float(op_s)

    if busy_val is not None:
        cpu_measured = True
        busy_clean = max(0.0, busy_val)
    elif (calls is not None and calls == 0) or (op_val is not None and op_val <= 0.0):
        # Zero-work VMs genuinely performed 0.0s of op CPU and stay in the utilization denominator.
        cpu_measured = True
        busy_clean = 0.0
    else:
        cpu_measured = False
        busy_clean = 0.0

    row: dict[str, Any] = {
        "sandbox_id": str(ref),
        "cores": int(cores),
        "on_s": round(on_s, 3),
        "busy_core_s": round(busy_clean, 3),
        "cpu_measured": cpu_measured,
        "tier": tier_name,
    }
    if start_s:
        row["start_s"] = round(start_s, 3)
    if machine_type:
        row["machine_type"] = machine_type
    if provisioning:
        row["provisioning"] = provisioning
    if op_val is not None:
        row["op_s"] = round(max(0.0, op_val), 3)
    run_val = _finite_float(run_s)
    if run_val is not None:
        row["run_s"] = round(max(0.0, run_val), 3)
    idle_val = _finite_float(idle_s)
    if idle_val is not None:
        row["idle_s"] = round(max(0.0, idle_val), 3)
    if calls is not None and not isinstance(calls, bool):
        row["calls"] = max(0, int(calls))
    mem_gib = _finite_float(data.get("memory_peak_gib"))
    if mem_gib is not None and mem_gib > 0.0:
        row["memory_peak_gib"] = round(mem_gib, 3)
        row["peak_memory_gb"] = round(mem_gib * 2**30 / 1_000_000_000, 4)
    parsed_gpu = normalize_gpu_metrics(gpu_metrics)
    if parsed_gpu is not None and is_gpu_tier(tier_name):
        row["gpu_metrics"] = parsed_gpu
    return row


def unused_machine_row(machine_id: str, machine_type: str, *, asked_at: float, ended_at: float, reason: str,
                       provisioning: str | None = None) -> dict[str, Any] | None:
    """The ledger's ``worker`` row of a machine that was asked for and deleted before any call reached it: Azure bills it
    from its create all the same, and until 25 Dec 2026 no record named it (63 of 208 creates on 23 Dec never answered)."""
    tier, mtype, prov = extract_placed_info(machine_type, tier="cpu")
    cores = resolve_vcpus(mtype)
    if not cores:
        return None
    on_s = round(max(0.0, float(ended_at) - float(asked_at)), 3)
    return {"kind": "worker", "name": machine_id, "sandbox_id": machine_id, "created_at": asked_at, "deleted_at": ended_at,
            "usage": {"sandbox_id": machine_id, "cores": cores, "on_s": on_s, "busy_core_s": 0.0, "cpu_measured": True,
                      "tier": tier, "machine_type": mtype, "provisioning": provisioning or prov, "start_s": on_s,
                      "op_s": 0.0, "calls": 0, "unused": reason}}


#: Compact operational worker fields safe to project onto batched REST ``items[]`` rows.
#: Explicitly excludes bulky payloads such as ``image`` (~100 KB manifests) and ``lscpu``.
COMPACT_WORKER_KEYS: tuple[str, ...] = (
    "kind",
    "name",
    "sandbox_id",
    "image_id",
    "class",
    "attempt",
    "item",
    "created_at",
    "deleted_at",
    "held_until",
    "reused",
    "phases",
    "notes",
    "settle_error",
)
_PLACED_KEYS: tuple[str, ...] = ("kind", "type", "image", "provisioning")


def _compact_placed(raw: Any) -> dict[str, Any] | None:
    if not isinstance(raw, Mapping):
        return None
    out = {k: raw[k] for k in _PLACED_KEYS if raw.get(k) is not None}
    return out or None


def _extract_placed_mapping(result: Any, handle: Any = None) -> dict[str, Any] | None:
    if handle is not None:
        _, _, _, _, _, hdata = _handle_parts(handle)
        placed = _compact_placed(hdata.get("placed"))
        if placed is not None:
            return placed
    wobj = result.get("worker") if isinstance(result, Mapping) else getattr(result, "worker", None)
    if isinstance(wobj, Mapping):
        placed = _compact_placed(wobj.get("placed"))
        if placed is not None:
            return placed
    rr = result.get("run_record") if isinstance(result, Mapping) else getattr(result, "run_record", None)
    if isinstance(rr, Mapping):
        rcall = rr.get("call")
        if isinstance(rcall, Mapping):
            mach = rcall.get("machine")
            img = rcall.get("image")
            if isinstance(mach, Mapping) and (mach.get("class") is not None or mach.get("type") is not None):
                candidate: dict[str, Any] = {}
                if mach.get("class") is not None:
                    candidate["kind"] = mach["class"]
                if mach.get("type") is not None:
                    candidate["type"] = mach["type"]
                if isinstance(img, Mapping) and img.get("name") is not None:
                    candidate["image"] = img["name"]
                return candidate or None
    return None


def phase_durations(
    created_at: Any,
    phases: Mapping[str, Any] | None,
) -> tuple[float | None, float | None, float | None, float | None]:
    """Compute ``(boot_s, stage_in_s, stage_out_s, stage_io_s)`` from call creation and worker phases.

    Returns ``None`` for any unmeasured phase (never fabricates ``0.0``).
    """
    pmap = phases if isinstance(phases, Mapping) else {}
    c_ts = parse_timestamp(created_at)
    p_st = parse_timestamp(pmap.get("started_at"))
    p_ost = parse_timestamp(pmap.get("op_started_at"))
    p_ofn = parse_timestamp(pmap.get("op_finished_at"))
    p_fn = parse_timestamp(pmap.get("finished_at"))
    boot_s = (p_st - c_ts) if (c_ts is not None and p_st is not None and p_st >= c_ts) else None
    stage_in_s = max(0.0, p_ost - p_st) if (p_st is not None and p_ost is not None) else None
    stage_out_s = max(0.0, p_fn - p_ofn) if (p_ofn is not None and p_fn is not None) else None
    stage_io_s = (
        max(0.0, (p_ost - p_st) + (p_fn - p_ofn))
        if (p_st is not None and p_ost is not None and p_ofn is not None and p_fn is not None)
        else None
    )
    return boot_s, stage_in_s, stage_out_s, stage_io_s


def compute_phase_timing(
    created_at: Any,
    phases: Mapping[str, Any] | None,
    meters: Mapping[str, Any] | None = None,
) -> dict[str, float | None]:
    """Build a compact JSON-ready timing summary dict with explicit ``None`` for unmeasured phases."""
    pmap = phases if isinstance(phases, Mapping) else {}
    mmap = meters if isinstance(meters, Mapping) else {}
    boot_s, stage_in_s, stage_out_s, stage_io_s = phase_durations(created_at, pmap)

    op_s = _finite_float(mmap.get("op_s"))
    if op_s is None:
        p_ost = parse_timestamp(pmap.get("op_started_at"))
        p_ofn = parse_timestamp(pmap.get("op_finished_at"))
        if p_ost is not None and p_ofn is not None and p_ofn >= p_ost:
            op_s = p_ofn - p_ost
    if op_s is not None:
        op_s = max(0.0, op_s)

    run_s = _finite_float(mmap.get("running_s"))
    if run_s is None:
        p_st = parse_timestamp(pmap.get("started_at"))
        p_fn = parse_timestamp(pmap.get("finished_at"))
        if p_st is not None and p_fn is not None and p_fn >= p_st:
            run_s = p_fn - p_st
    if run_s is not None:
        run_s = max(0.0, run_s)

    wait_s = _finite_float(mmap.get("wait_s"))
    if wait_s is None:
        wait_s = _finite_float(mmap.get("wall_s"))
    if wait_s is not None:
        wait_s = max(0.0, wait_s)

    return {
        "boot_s": _round_opt(boot_s, 3),
        "stage_in_s": _round_opt(stage_in_s, 3),
        "op_s": _round_opt(op_s, 3),
        "stage_out_s": _round_opt(stage_out_s, 3),
        "stage_io_s": _round_opt(stage_io_s, 3),
        "run_s": _round_opt(run_s, 3),
        "wait_s": _round_opt(wait_s, 3),
    }


def compact_worker_summary(
    worker: Mapping[str, Any] | None,
    *,
    placed: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Copy bounded operational fields from a worker dict, excluding bulky ``image`` and ``lscpu``."""
    wmap = worker if isinstance(worker, Mapping) else {}
    out: dict[str, Any] = {}
    for key in COMPACT_WORKER_KEYS:
        if key not in wmap:
            continue
        val = wmap[key]
        if key in ("phases", "notes"):
            if isinstance(val, Mapping):
                out[key] = dict(val)
        else:
            out[key] = val
    compact_pl = _compact_placed(placed) or _compact_placed(wmap.get("placed"))
    if compact_pl is not None:
        out["placed"] = compact_pl
    return out


def build_item_telemetry(
    result: Any,
    *,
    handle: Any = None,
) -> dict[str, Any]:
    """Build compact, truthful child telemetry fields for batched REST ``items[]`` rows.

    Preserves strict telemetry honesty: ``gpu_metrics`` is ``None`` for CPU tiers or unmeasured GPU
    calls, unmeasured timing phases are ``None``, and bulky worker fields (``image``, ``lscpu``)
    are never copied into parent ``items[]`` rows.
    """
    if isinstance(result, Mapping):
        created_at = result.get("created_at")
        started_at = result.get("started_at")
        finished_at = result.get("finished_at")
        wobj = result.get("worker") if isinstance(result.get("worker"), Mapping) else {}
        warm = result.get("warm") if isinstance(result.get("warm"), Mapping) else None
        meters = result.get("meters") if isinstance(result.get("meters"), Mapping) else {}
        run_record = result.get("run_record") if isinstance(result.get("run_record"), Mapping) else None
    else:
        created_at = getattr(result, "created_at", None)
        started_at = getattr(result, "started_at", None)
        finished_at = getattr(result, "finished_at", None)
        raw_w = getattr(result, "worker", None)
        wobj = raw_w if isinstance(raw_w, Mapping) else {}
        raw_warm = getattr(result, "warm", None)
        warm = raw_warm if isinstance(raw_warm, Mapping) else None
        raw_m = getattr(result, "meters", None)
        meters = raw_m if isinstance(raw_m, Mapping) else {}
        raw_rr = getattr(result, "run_record", None)
        run_record = raw_rr if isinstance(raw_rr, Mapping) else None

    handle_tier: str | None = None
    handle_cls: str | None = None
    ran_on: Any = None
    if handle is not None:
        handle_tier, _, handle_cls, _, _, hdata = _handle_parts(handle)
        ran_on = hdata.get("ran_on")

    placed = _extract_placed_mapping(result, handle=handle)
    compact_worker = compact_worker_summary(wobj, placed=placed)
    phases = compact_worker.get("phases") if isinstance(compact_worker.get("phases"), Mapping) else {}
    timing = compute_phase_timing(created_at, phases, meters)

    resolved_tier, _, _ = extract_placed_info(
        placed=placed,
        ran_on=ran_on,
        sku=meters.get("sku") or handle_cls or compact_worker.get("class"),
        tier=meters.get("tier") or handle_tier or compact_worker.get("kind"),
    )
    raw_gpu = extract_gpu_metrics({"result": {"worker": wobj, "run_record": run_record}})
    gpu_metrics = raw_gpu if (raw_gpu is not None and is_gpu_tier(resolved_tier)) else None

    return {
        "created_at": created_at,
        "started_at": started_at,
        "finished_at": finished_at,
        "worker": compact_worker,
        "warm": dict(warm) if warm is not None else None,
        "gpu_metrics": gpu_metrics,
        "timing": timing,
    }


def _percentile(values: list[float], pct: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    n = len(ordered)
    if n == 1:
        return ordered[0]
    if pct == 50.0:
        mid = n // 2
        if n % 2 == 1:
            return ordered[mid]
        return (ordered[mid - 1] + ordered[mid]) / 2.0
    pos = (n - 1) * (pct / 100.0)
    lo = int(math.floor(pos))
    hi = min(n - 1, lo + 1)
    frac = pos - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * frac


def _round_opt(value: float | None, digits: int) -> float | None:
    if value is None or not math.isfinite(value):
        return None
    return round(value, digits)


@dataclass
class _WorkerEntry:
    sandbox_id: str
    at: float
    on_s: float
    cores: int | None
    busy_core_s: float
    cpu_measured: bool
    explicit_cpu_measured: bool
    tier: str
    machine_type: str | None
    provisioning: str | None
    idle_s: float
    machine_calls: int | None
    op_s: float | None
    run_s: float | None
    call_id: str | None
    start_s: float = 0.0


@dataclass
class _CallEntry:
    call_id: str
    at: float
    tier: str
    machine_type: str | None
    provisioning: str | None
    sandbox_id: str | None
    state: str
    op_s: float
    run_s: float
    wait_s: float
    compute_s: float
    cpu_s: float | None
    boot_s: float | None
    stage_io_s: float | None
    reused: bool
    gpu_metrics: dict[str, Any] | None


@dataclass
class _SandboxAgg:
    tier: str = "unknown"
    machine_type: str | None = None
    provisioning: str | None = None
    last_at: float = 0.0
    calls: int = 0
    op_s: float = 0.0
    run_s: float = 0.0
    cpu_s: float = 0.0
    cpu_measured_calls: int = 0
    cpu_unmeasured_calls: int = 0


@dataclass
class _HedgeEntry:
    at: float
    tier: str
    machine_type: str | None
    count: int
    discarded_s: float
    zone: str | None
    reason: str | None


def _empty_bucket() -> dict[str, Any]:
    return {
        "vms": 0,
        "zero_work_vms": 0,
        "vm_calls": 0,
        "calls": 0,
        "reused_calls": 0,
        "failed_calls": 0,
        "cancelled_calls": 0,
        "on_s": 0.0,
        "vm_op_s": 0.0,
        "vm_run_s": 0.0,
        "call_op_s": 0.0,
        "call_run_s": 0.0,
        "call_compute_s": 0.0,
        "wait_s": 0.0,
        "idle_s": 0.0,
        "start_s": 0.0,
        "prov_core_s": 0.0,
        "cpu_measured_prov_core_s": 0.0,
        "busy_core_s": 0.0,
        "cpu_unmeasured_vms": 0,
        "boot_samples": [],
        "stage_io_samples": [],
        "gpu_weighted_util_s": 0.0,
        "gpu_weight_s": 0.0,
        "gpu_p95_samples": [],
        "gpu_mem_peak_mib": None,
        "gpu_sampled_calls": 0,
        "hedge_discarded_vms": 0,
        "hedge_discarded_s": 0.0,
    }


def _finalize_bucket(bucket: Mapping[str, Any], *, allow_gpu: bool) -> dict[str, Any]:
    vms = int(bucket["vms"])
    calls = int(bucket["calls"])
    on_s = float(bucket["on_s"])
    vm_op_s = float(bucket["vm_op_s"])
    vm_run_s = float(bucket["vm_run_s"])
    call_op_s = float(bucket["call_op_s"])
    call_run_s = float(bucket["call_run_s"])
    call_compute_s = float(bucket["call_compute_s"])
    wait_s = float(bucket["wait_s"])
    idle_s = float(bucket["idle_s"])
    prov_core_s = float(bucket["prov_core_s"])
    measured_prov = float(bucket["cpu_measured_prov_core_s"])
    busy_core_s = float(bucket["busy_core_s"])
    hedge_vms = int(bucket["hedge_discarded_vms"])
    hedge_s = float(bucket["hedge_discarded_s"])
    failed_calls = int(bucket["failed_calls"])
    cancelled_calls = int(bucket["cancelled_calls"])

    # When VMs finished in the window, report VM-matched op_s / run_s for apples-to-apples op_wall_ratio;
    # if only still-warm VMs executed calls so far (vms == 0), still expose call op_s / run_s transparently.
    op_s = vm_op_s if vms > 0 else call_op_s
    run_s = vm_run_s if vms > 0 else call_run_s

    calls_per_vm = round(float(bucket["vm_calls"]) / vms, 3) if vms > 0 else None
    op_wall_ratio = round(vm_op_s / on_s, 4) if on_s > 0.0 else None
    compute_wait_ratio = round(call_compute_s / wait_s, 4) if wait_s > 0.0 else None
    cpu_core_util = round(busy_core_s / measured_prov, 4) if measured_prov > 0.0 else None

    if allow_gpu and bucket["gpu_sampled_calls"] > 0 and bucket["gpu_weight_s"] > 0.0:
        gpu_busy_util: float | None = round(bucket["gpu_weighted_util_s"] / bucket["gpu_weight_s"], 4)
        gpu_busy_p95: float | None = _round_opt(_percentile(bucket["gpu_p95_samples"], 95.0), 4)
        gpu_mem_peak: float | None = _round_opt(bucket["gpu_mem_peak_mib"], 2)
        gpu_sampled_calls = int(bucket["gpu_sampled_calls"])
    else:
        gpu_busy_util = None
        gpu_busy_p95 = None
        gpu_mem_peak = None
        gpu_sampled_calls = 0

    hedge_denom = on_s + hedge_s
    hedge_waste_ratio = round(hedge_s / hedge_denom, 4) if hedge_denom > 0.0 else None
    failure_rate = round(failed_calls / calls, 4) if calls > 0 else None

    return {
        "vms": vms,
        "zero_work_vms": int(bucket["zero_work_vms"]),
        "calls": calls,
        "reused_calls": int(bucket["reused_calls"]),
        "calls_per_vm": calls_per_vm,
        "on_s": round(on_s, 3),
        "op_s": round(op_s, 3),
        "run_s": round(run_s, 3),
        "idle_s": round(idle_s, 3),
        "start_s": round(float(bucket["start_s"]), 3),
        "wait_s": round(wait_s, 3),
        "boot_s_p50": _round_opt(_percentile(bucket["boot_samples"], 50.0), 3),
        "boot_s_p95": _round_opt(_percentile(bucket["boot_samples"], 95.0), 3),
        "stage_io_s_p50": _round_opt(_percentile(bucket["stage_io_samples"], 50.0), 3),
        "stage_io_s_p95": _round_opt(_percentile(bucket["stage_io_samples"], 95.0), 3),
        "op_wall_ratio": op_wall_ratio,
        "compute_wait_ratio": compute_wait_ratio,
        "prov_core_s": round(prov_core_s, 3),
        "busy_core_s": round(busy_core_s, 3),
        "cpu_core_util": cpu_core_util,
        "cpu_unmeasured_vms": int(bucket["cpu_unmeasured_vms"]),
        "gpu_busy_util": gpu_busy_util,
        "gpu_busy_p95_util": gpu_busy_p95,
        "gpu_mem_peak_mib": gpu_mem_peak,
        "gpu_sampled_calls": gpu_sampled_calls,
        "hedge_discarded_vms": hedge_vms,
        "hedge_discarded_s": round(hedge_s, 3),
        "hedge_waste_ratio": hedge_waste_ratio,
        "failed_calls": failed_calls,
        "cancelled_calls": cancelled_calls,
        "failure_rate": failure_rate,
    }


def _merge_bucket(dest: dict[str, Any], src: Mapping[str, Any], *, include_gpu: bool) -> None:
    for key in (
        "vms", "zero_work_vms", "vm_calls", "calls", "reused_calls",
        "failed_calls", "cancelled_calls", "cpu_unmeasured_vms", "hedge_discarded_vms",
    ):
        dest[key] += int(src[key])
    for key in (
        "on_s", "vm_op_s", "vm_run_s", "call_op_s", "call_run_s", "call_compute_s",
        "wait_s", "idle_s", "start_s", "prov_core_s", "cpu_measured_prov_core_s", "busy_core_s",
        "hedge_discarded_s",
    ):
        dest[key] += float(src[key])
    dest["boot_samples"].extend(src["boot_samples"])
    dest["stage_io_samples"].extend(src["stage_io_samples"])
    if include_gpu:
        dest["gpu_weighted_util_s"] += float(src["gpu_weighted_util_s"])
        dest["gpu_weight_s"] += float(src["gpu_weight_s"])
        dest["gpu_p95_samples"].extend(src["gpu_p95_samples"])
        dest["gpu_sampled_calls"] += int(src["gpu_sampled_calls"])
        src_peak = src["gpu_mem_peak_mib"]
        if src_peak is not None:
            dest["gpu_mem_peak_mib"] = (
                src_peak if dest["gpu_mem_peak_mib"] is None else max(dest["gpu_mem_peak_mib"], src_peak)
            )


class UtilizationTracker:
    """Thread-safe, bounded rolling utilization tracker used both live (gateway) and offline (ledger).

    Worker rows and leaf call rows may arrive in any order (for example, one-use settles append the
    ``worker`` row immediately before the ``render_call`` row). Sandbox/call joins are resolved when
    summarizing so live and offline analyses produce identical numbers.
    """

    def __init__(
        self,
        *,
        clock: Callable[[], float] = time.time,
        retention_s: float | None = DEFAULT_RETENTION_S,
        max_entries: int | None = 50_000,
    ) -> None:
        self._clock = clock
        self._retention_s = retention_s
        self._max_entries = max_entries
        self._lock = threading.RLock()
        self._workers: dict[str, _WorkerEntry] = {}
        self._calls: dict[str, _CallEntry] = {}
        self._call_fold: dict[str, dict[str, Any]] = {}
        self._worker_fold: dict[str, dict[str, Any]] = {}
        self._sandboxes: dict[str, _SandboxAgg] = {}
        self._call_meta: dict[str, tuple[str, str | None, str | None, float]] = {}
        self._hedges: list[_HedgeEntry] = []
        self._max_seen_ts: float = 0.0
        self._ingest_count: int = 0
        #: Called with the row of each machine that ended before a call reached it (``record_unused_machine``): the
        #: gateway writes it in its ledger, so a restart and the offline analyzer count it too.
        self.on_unused: Callable[[dict[str, Any]], Any] | None = None

    def _note_ts(self, ts: float | None) -> None:
        if ts is not None and ts > self._max_seen_ts:
            self._max_seen_ts = ts

    def _prune(self, now: float | None = None) -> None:
        if self._retention_s is None:
            return
        ref = now if now is not None else max(self._max_seen_ts, 0.0)
        if ref <= 0.0:
            return
        cutoff = ref - self._retention_s
        self._workers = {k: v for k, v in self._workers.items() if v.at >= cutoff}
        self._calls = {k: v for k, v in self._calls.items() if v.at >= cutoff}
        self._call_fold = {k: v for k, v in self._call_fold.items() if float(v.get("_at") or 0.0) >= cutoff}
        self._worker_fold = {k: v for k, v in self._worker_fold.items() if float(v.get("_at") or 0.0) >= cutoff}
        self._call_meta = {k: v for k, v in self._call_meta.items() if v[3] >= cutoff}
        self._hedges = [h for h in self._hedges if h.at >= cutoff]
        active_sids = set(self._workers) | {c.sandbox_id for c in self._calls.values() if c.sandbox_id}
        self._sandboxes = {
            k: v for k, v in self._sandboxes.items() if v.last_at >= cutoff or k in active_sids
        }
        if self._max_entries is not None:
            if len(self._workers) > self._max_entries:
                keep = sorted(self._workers.items(), key=lambda item: item[1].at)[-self._max_entries:]
                self._workers = dict(keep)
            if len(self._calls) > self._max_entries:
                keep = sorted(self._calls.items(), key=lambda item: item[1].at)[-self._max_entries:]
                self._calls = dict(keep)
            if len(self._hedges) > self._max_entries:
                self._hedges = self._hedges[-self._max_entries:]

    def _maybe_prune(self) -> None:
        self._ingest_count += 1
        if self._retention_s is not None and self._ingest_count % 1024 == 0:
            self._prune()

    def _update_sandbox(self, entry: _CallEntry, prev: _CallEntry | None) -> None:
        if prev is not None and prev.sandbox_id and prev.sandbox_id in self._sandboxes:
            old = self._sandboxes[prev.sandbox_id]
            old.calls = max(0, old.calls - 1)
            old.op_s = max(0.0, old.op_s - prev.op_s)
            old.run_s = max(0.0, old.run_s - prev.run_s)
            if prev.cpu_s is not None:
                old.cpu_s = max(0.0, old.cpu_s - prev.cpu_s)
                old.cpu_measured_calls = max(0, old.cpu_measured_calls - 1)
            elif prev.op_s > 0.0:
                old.cpu_unmeasured_calls = max(0, old.cpu_unmeasured_calls - 1)

        if not entry.sandbox_id:
            return
        agg = self._sandboxes.setdefault(entry.sandbox_id, _SandboxAgg())
        if entry.tier != "unknown" and agg.tier == "unknown":
            agg.tier = entry.tier
        if entry.machine_type and not agg.machine_type:
            agg.machine_type = entry.machine_type
        if entry.provisioning and not agg.provisioning:
            agg.provisioning = entry.provisioning
        if entry.at > agg.last_at:
            agg.last_at = entry.at
        agg.calls += 1
        agg.op_s += entry.op_s
        agg.run_s += entry.run_s
        if entry.cpu_s is not None:
            agg.cpu_s += entry.cpu_s
            agg.cpu_measured_calls += 1
        elif entry.op_s > 0.0:
            agg.cpu_unmeasured_calls += 1

    def has_worker(self, sandbox_id: str | None) -> bool:
        """Whether ``sandbox_id`` already has a recorded deleted-worker usage entry."""
        if not isinstance(sandbox_id, str) or not sandbox_id:
            return False
        with self._lock:
            return sandbox_id in self._workers

    def record_worker(
        self,
        usage: Mapping[str, Any],
        *,
        at: float | None = None,
        idle_s: float = 0.0,
        calls: int | None = None,
        call_id: str | None = None,
        tier: str | None = None,
        machine_type: str | None = None,
        provisioning: str | None = None,
    ) -> None:
        """Record a deleted worker's ``usage`` row."""
        sid = usage.get("sandbox_id")
        if not isinstance(sid, str) or not sid:
            return
        ts = parse_timestamp(at)
        if ts is None:
            ts = float(self._clock())
        on_s = max(0.0, _finite_float(usage.get("on_s")) or 0.0)
        busy_val = _finite_float(usage.get("busy_core_s"))
        busy_clean = max(0.0, busy_val or 0.0)
        explicit_measured = "cpu_measured" in usage and isinstance(usage.get("cpu_measured"), bool)
        cpu_measured = bool(usage["cpu_measured"]) if explicit_measured else True

        u_mtype = normalize_machine_type(machine_type or usage.get("machine_type"))
        u_tier, resolved_mtype, resolved_prov = extract_placed_info(
            u_mtype,
            tier=tier or usage.get("tier"),
        )
        final_prov = provisioning or usage.get("provisioning") or resolved_prov
        cores = resolve_vcpus(resolved_mtype, fallback_vcpus=_positive_int(usage.get("cores")))

        op_s_val = _finite_float(usage.get("op_s"))
        run_s_val = _finite_float(usage.get("run_s"))
        idle_val = _finite_float(idle_s)
        if idle_val is None or idle_val == 0.0:
            u_idle = _finite_float(usage.get("idle_s"))
            if u_idle is not None and u_idle > 0.0:
                idle_val = u_idle
        final_idle = max(0.0, idle_val or 0.0)

        m_calls: int | None = None
        if calls is not None and not isinstance(calls, bool):
            m_calls = max(0, int(calls))
        elif usage.get("calls") is not None and not isinstance(usage.get("calls"), bool):
            m_calls = max(0, int(usage["calls"]))

        with self._lock:
            self._note_ts(ts)
            prev = self._workers.get(sid)
            if prev is not None:
                # Preserve richer metadata when a warm delete supplements an earlier record.
                if u_tier == "unknown":
                    u_tier = prev.tier
                if resolved_mtype is None:
                    resolved_mtype = prev.machine_type
                if final_prov is None:
                    final_prov = prev.provisioning
                if final_idle == 0.0 and prev.idle_s > 0.0:
                    final_idle = prev.idle_s
                if m_calls is None and prev.machine_calls is not None:
                    m_calls = prev.machine_calls
                if call_id is None:
                    call_id = prev.call_id
                if op_s_val is None:
                    op_s_val = prev.op_s
                if run_s_val is None:
                    run_s_val = prev.run_s
            self._workers[sid] = _WorkerEntry(
                sandbox_id=sid,
                at=ts,
                on_s=on_s,
                cores=cores,
                busy_core_s=busy_clean,
                cpu_measured=cpu_measured,
                explicit_cpu_measured=explicit_measured,
                tier=u_tier,
                machine_type=resolved_mtype,
                provisioning=final_prov if isinstance(final_prov, str) else None,
                idle_s=final_idle,
                machine_calls=m_calls,
                op_s=max(0.0, op_s_val) if op_s_val is not None else None,
                run_s=max(0.0, run_s_val) if run_s_val is not None else None,
                call_id=call_id if isinstance(call_id, str) and call_id else None,
                start_s=max(0.0, _finite_float(usage.get("start_s")) or 0.0),
            )
            self._maybe_prune()

    def update_worker_warm_stats(self, sandbox_id: str, *, idle_s: float | None = None, calls: int | None = None) -> None:
        """Attach warm/shared machine idle seconds and call count to an already-recorded worker."""
        if not sandbox_id:
            return
        with self._lock:
            entry = self._workers.get(sandbox_id)
            if entry is None:
                return
            if idle_s is not None:
                val = _finite_float(idle_s)
                if val is not None and val >= 0.0:
                    entry.idle_s = val
            if calls is not None and not isinstance(calls, bool):
                entry.machine_calls = max(0, int(calls))

    def record_call(
        self,
        call_id: str,
        *,
        state: str,
        at: float | None = None,
        placed: Mapping[str, Any] | None = None,
        ran_on: Any = None,
        sku: str | None = None,
        tier: str | None = None,
        machine_type: str | None = None,
        sandbox_id: str | None = None,
        op_s: float | None = None,
        run_s: float | None = None,
        wait_s: float | None = None,
        compute_s: float | None = None,
        cpu_s: float | None = None,
        boot_s: float | None = None,
        stage_io_s: float | None = None,
        reused: bool = False,
        gpu_metrics: Mapping[str, Any] | None = None,
    ) -> None:
        """Record a settled leaf render call."""
        if not call_id:
            return
        ts = parse_timestamp(at)
        if ts is None:
            ts = float(self._clock())
        resolved_tier, resolved_mtype, resolved_prov = extract_placed_info(
            machine_type, placed=placed, ran_on=ran_on, sku=sku, tier=tier
        )
        op_clean = max(0.0, _finite_float(op_s) or 0.0)
        run_clean = max(0.0, _finite_float(run_s) or 0.0)
        wait_clean = max(0.0, _finite_float(wait_s) or 0.0)
        comp_val = _finite_float(compute_s)
        comp_clean = max(0.0, comp_val if comp_val is not None else op_clean)
        cpu_val = _finite_float(cpu_s)
        cpu_clean = max(0.0, cpu_val) if cpu_val is not None else None
        boot_val = _finite_float(boot_s)
        boot_clean = boot_val if boot_val is not None and boot_val >= 0.0 else None
        stage_val = _finite_float(stage_io_s)
        stage_clean = stage_val if stage_val is not None and stage_val >= 0.0 else None
        parsed_gpu = normalize_gpu_metrics(gpu_metrics) if is_gpu_tier(resolved_tier) else None

        entry = _CallEntry(
            call_id=str(call_id),
            at=ts,
            tier=resolved_tier,
            machine_type=resolved_mtype,
            provisioning=resolved_prov,
            sandbox_id=str(sandbox_id) if isinstance(sandbox_id, str) and sandbox_id else None,
            state=str(state or "unknown"),
            op_s=op_clean,
            run_s=run_clean,
            wait_s=wait_clean,
            compute_s=comp_clean,
            cpu_s=cpu_clean,
            boot_s=boot_clean,
            stage_io_s=stage_clean,
            reused=bool(reused),
            gpu_metrics=parsed_gpu,
        )

        with self._lock:
            self._note_ts(ts)
            prev = self._calls.get(entry.call_id)
            self._calls[entry.call_id] = entry
            self._call_meta[entry.call_id] = (entry.tier, entry.machine_type, entry.provisioning, ts)
            self._update_sandbox(entry, prev)
            self._maybe_prune()

    def record_hedge_discard(
        self,
        tier: str,
        *,
        machine_type: str | None = None,
        discarded_s: float = 0.0,
        count: int = 1,
        at: float | None = None,
        zone: str | None = None,
        reason: str | None = None,
    ) -> dict[str, Any]:
        """Record one or more hedged/speculative VM creates discarded after losing a race."""
        ts = parse_timestamp(at)
        if ts is None:
            ts = float(self._clock())
        resolved_tier, resolved_mtype, _ = extract_placed_info(machine_type, tier=tier)
        cnt = max(0, int(count)) if not isinstance(count, bool) else 0
        disc_s = max(0.0, _finite_float(discarded_s) or 0.0)
        entry = _HedgeEntry(
            at=ts,
            tier=resolved_tier,
            machine_type=resolved_mtype,
            count=cnt,
            discarded_s=disc_s,
            zone=str(zone) if isinstance(zone, str) and zone else None,
            reason=str(reason) if isinstance(reason, str) and reason else None,
        )
        with self._lock:
            self._note_ts(ts)
            if cnt > 0 or disc_s > 0.0:
                self._hedges.append(entry)
            self._maybe_prune()
        return {
            "kind": "hedge_discard",
            "at": ts,
            "tier": entry.tier,
            "machine_type": entry.machine_type,
            "count": entry.count,
            "discarded_s": round(entry.discarded_s, 3),
            "zone": entry.zone,
            "reason": entry.reason,
        }

    def ingest_ledger_row(self, row: Mapping[str, Any]) -> None:
        """Stream-ingest one raw ledger JSON row (``render_call``, ``worker``, or ``hedge_discard``).

        Extracts only compact telemetry metadata (never request payloads, grants, logs, or outputs),
        so startup seeding and offline ledger scanning stay O(window) in memory.
        """
        if not isinstance(row, Mapping):
            return
        kind = row.get("kind")
        if kind == "render_call":
            self._ingest_call_row(row)
        elif kind == "worker":
            self._ingest_worker_row(row)
        elif kind == "hedge_discard":
            self.record_hedge_discard(
                str(row.get("tier") or "unknown"),
                machine_type=row.get("machine_type"),
                discarded_s=_finite_float(row.get("discarded_s")) or 0.0,
                count=int(row.get("count") or 1),
                at=row.get("at"),
                zone=row.get("zone"),
                reason=row.get("reason"),
            )

    def _ingest_call_row(self, row: Mapping[str, Any]) -> None:
        call_id = row.get("call_id")
        if not isinstance(call_id, str) or not call_id:
            return
        result = row.get("result") if isinstance(row.get("result"), Mapping) else {}
        handle = row.get("handle") if isinstance(row.get("handle"), Mapping) else {}
        hdata = handle.get("data") if isinstance(handle.get("data"), Mapping) else {}
        wobj = result.get("worker") if isinstance(result.get("worker"), Mapping) else {}
        meters = result.get("meters") if isinstance(result.get("meters"), Mapping) else {}

        ts = (
            parse_timestamp(result.get("finished_at"))
            or parse_timestamp(result.get("started_at"))
            or parse_timestamp(result.get("created_at"))
            or parse_timestamp(row.get("at"))
        )
        if ts is None:
            ts = float(self._clock())

        with self._lock:
            self._note_ts(ts)
            fold = self._call_fold.setdefault(call_id, {"_at": ts})
            fold["_at"] = max(float(fold.get("_at") or 0.0), ts)
            if row.get("children") or result.get("items"):
                fold["is_parent"] = True
            placed = hdata.get("placed")
            if not (isinstance(placed, Mapping) and placed):
                placed = _extract_placed_mapping(result, handle=None)
            if isinstance(placed, Mapping) and placed:
                fold["placed"] = dict(placed)
            ran_on = hdata.get("ran_on")
            if ran_on:
                fold["ran_on"] = list(ran_on) if isinstance(ran_on, (list, tuple)) else ran_on
            if handle.get("tier"):
                fold["handle_tier"] = handle["tier"]
            if handle.get("cls"):
                fold["handle_cls"] = handle["cls"]
            sref = wobj.get("sandbox_id") or handle.get("ref") or row.get("machine_ref")
            if isinstance(sref, str) and sref:
                fold["sandbox_id"] = sref
            if result.get("created_at") is not None:
                fold["created_at"] = result.get("created_at")
            if result.get("finished_at") is not None:
                fold["finished_at"] = result.get("finished_at")
            if result.get("state") is not None:
                fold["state"] = result.get("state")
            if meters:
                merged_m = dict(fold.get("meters") or {})
                merged_m.update(meters)
                fold["meters"] = merged_m
            phases = wobj.get("phases")
            if isinstance(phases, Mapping) and phases:
                fold["phases"] = dict(phases)
            warm = result.get("warm") if isinstance(result.get("warm"), Mapping) else {}
            if wobj.get("reused") is True or warm.get("reused") is True:
                fold["reused"] = True
            gpu_m = extract_gpu_metrics(row)
            if gpu_m is not None:
                fold["gpu_metrics"] = gpu_m

            resolved_tier, resolved_mtype, resolved_prov = extract_placed_info(
                placed=fold.get("placed"),
                ran_on=fold.get("ran_on"),
                sku=(fold.get("meters") or {}).get("sku") or fold.get("handle_cls"),
                tier=(fold.get("meters") or {}).get("tier") or fold.get("handle_tier"),
            )
            self._call_meta[call_id] = (resolved_tier, resolved_mtype, resolved_prov, ts)
            sid = fold.get("sandbox_id")
            if isinstance(sid, str) and sid and resolved_tier != "unknown":
                agg = self._sandboxes.setdefault(sid, _SandboxAgg())
                if agg.tier == "unknown":
                    agg.tier = resolved_tier
                if resolved_mtype and not agg.machine_type:
                    agg.machine_type = resolved_mtype
                if resolved_prov and not agg.provisioning:
                    agg.provisioning = resolved_prov
                if ts > agg.last_at:
                    agg.last_at = ts

            state = str(fold.get("state") or "")
            if fold.get("is_parent") or state not in TERMINAL_STATES:
                self._maybe_prune()
                return

            f_meters = fold.get("meters") or {}
            f_phases = fold.get("phases") or {}
            boot_s, _, _, stage_io_s = phase_durations(fold.get("created_at"), f_phases)
            op_s = _finite_float(f_meters.get("op_s"))
            run_s = _finite_float(f_meters.get("running_s"))
            wall_s = _finite_float(f_meters.get("wall_s"))
            wait_s = _finite_float(f_meters.get("wait_s"))
            if wait_s is None:
                wait_s = wall_s
            compute_s = _finite_float(f_meters.get("compute_s"))
            cpu_s = _finite_float(f_meters.get("cpu_s"))
            call_ts = parse_timestamp(fold.get("finished_at")) or ts

            self.record_call(
                call_id,
                state=state,
                at=call_ts,
                placed=fold.get("placed"),
                ran_on=fold.get("ran_on"),
                sku=f_meters.get("sku") or fold.get("handle_cls"),
                tier=f_meters.get("tier") or fold.get("handle_tier"),
                sandbox_id=sid,
                op_s=op_s,
                run_s=run_s,
                wait_s=wait_s,
                compute_s=compute_s,
                cpu_s=cpu_s,
                boot_s=boot_s,
                stage_io_s=stage_io_s,
                reused=bool(fold.get("reused")),
                gpu_metrics=fold.get("gpu_metrics"),
            )

    def _ingest_worker_row(self, row: Mapping[str, Any]) -> None:
        usage = row.get("usage") if isinstance(row.get("usage"), Mapping) else None
        sid = row.get("sandbox_id") or (usage.get("sandbox_id") if usage else None) or row.get("name")
        if not isinstance(sid, str) or not sid:
            return
        ts = (
            parse_timestamp(row.get("deleted_at"))
            or parse_timestamp(row.get("at"))
            or parse_timestamp(row.get("created_at"))
        )
        if ts is None:
            ts = float(self._clock())

        with self._lock:
            self._note_ts(ts)
            fold = self._worker_fold.setdefault(sid, {"_at": ts})
            fold["_at"] = max(float(fold.get("_at") or 0.0), ts)
            if row.get("call"):
                fold["call"] = row["call"]
            if row.get("deleted_at") is not None:
                fold["deleted_at"] = row["deleted_at"]
            mrec = row.get("machine") if isinstance(row.get("machine"), Mapping) else None
            srec = row.get("state") if isinstance(row.get("state"), Mapping) else None
            if mrec is not None:
                fold["mrec"] = dict(mrec)
            elif srec is not None:
                fold["mrec"] = dict(srec)
            if usage is not None:
                fold["usage"] = dict(usage)

            cur_usage = fold.get("usage")
            if not isinstance(cur_usage, Mapping):
                self._maybe_prune()
                return

            final_mrec = fold.get("mrec") if isinstance(fold.get("mrec"), Mapping) else {}
            idle_s = _finite_float(final_mrec.get("idle_s")) or 0.0
            m_calls = final_mrec.get("calls")
            calls_int = int(m_calls) if m_calls is not None and not isinstance(m_calls, bool) else None
            w_ts = parse_timestamp(fold.get("deleted_at")) or ts
            self.record_worker(
                cur_usage,
                at=w_ts,
                idle_s=idle_s,
                calls=calls_int,
                call_id=fold.get("call"),
            )

    def seed_from(self, other: "UtilizationTracker") -> None:
        """Copy retained records from a startup-seeded tracker into this tracker."""
        if other is self:
            return
        with other._lock, self._lock:
            self._workers.update(other._workers)
            self._calls.update(other._calls)
            self._sandboxes.update(other._sandboxes)
            self._call_meta.update(other._call_meta)
            self._hedges.extend(other._hedges)
            if other._max_seen_ts > self._max_seen_ts:
                self._max_seen_ts = other._max_seen_ts
            self._prune()

    def _resolve_worker(self, entry: _WorkerEntry) -> tuple[str, str | None, int | None, float, float, int, bool]:
        """Resolve a worker's final tier, machine_type, real vCPUs, op_s, run_s, calls, and cpu_measured."""
        sandbox = self._sandboxes.get(entry.sandbox_id)
        call_meta = self._call_meta.get(entry.call_id) if entry.call_id else None

        tier = entry.tier
        mtype = entry.machine_type
        if tier == "unknown" and sandbox is not None and sandbox.tier != "unknown":
            tier = sandbox.tier
        if mtype is None and sandbox is not None and sandbox.machine_type is not None:
            mtype = sandbox.machine_type
        if tier == "unknown" and call_meta is not None and call_meta[0] != "unknown":
            tier = call_meta[0]
        if mtype is None and call_meta is not None and call_meta[1] is not None:
            mtype = call_meta[1]

        real_cores = resolve_vcpus(mtype, fallback_vcpus=entry.cores)
        op_s = entry.op_s if entry.op_s is not None else (sandbox.op_s if sandbox is not None else 0.0)
        run_s = entry.run_s if entry.run_s is not None else (sandbox.run_s if sandbox is not None else 0.0)

        joined_calls = sandbox.calls if sandbox is not None else 0
        if entry.machine_calls is not None:
            vm_calls = max(entry.machine_calls, joined_calls)
        elif joined_calls > 0:
            vm_calls = joined_calls
        elif entry.busy_core_s > 0.0 or op_s > 0.0:
            vm_calls = 1
        else:
            vm_calls = 0

        if entry.explicit_cpu_measured:
            cpu_measured = entry.cpu_measured
        elif sandbox is not None and sandbox.cpu_unmeasured_calls > 0 and sandbox.cpu_measured_calls == 0 and entry.busy_core_s == 0.0:
            cpu_measured = False
        else:
            cpu_measured = entry.cpu_measured

        return tier, mtype, real_cores, op_s, run_s, vm_calls, cpu_measured

    def summarize(self, since: float | None = None, until: float | None = None) -> dict[str, Any]:
        """Compute truthful per-tier and fleet-separated utilization scorecard over ``[since, until]``."""
        with self._lock:
            now = float(self._clock()) if until is None else float(until)
            lo = float("-inf") if since is None else float(since)
            hi = float("inf") if until is None else float(until)

            buckets: dict[str, dict[str, Any]] = {t: _empty_bucket() for t in PRIMARY_TIERS}

            def bucket_of(tier_name: str) -> dict[str, Any]:
                if tier_name not in buckets:
                    buckets[tier_name] = _empty_bucket()
                return buckets[tier_name]

            for worker in self._workers.values():
                if not (lo <= worker.at <= hi):
                    continue
                tier, _, real_cores, op_s, run_s, vm_calls, cpu_measured = self._resolve_worker(worker)
                b = bucket_of(tier)
                b["vms"] += 1
                if worker.busy_core_s == 0.0 and op_s == 0.0 and (worker.machine_calls or 0) == 0:
                    b["zero_work_vms"] += 1
                b["vm_calls"] += vm_calls
                b["on_s"] += worker.on_s
                b["vm_op_s"] += op_s
                b["vm_run_s"] += run_s
                b["idle_s"] += worker.idle_s
                b["start_s"] += worker.start_s
                prov = worker.on_s * real_cores if real_cores else 0.0
                b["prov_core_s"] += prov
                if cpu_measured:
                    b["cpu_measured_prov_core_s"] += prov
                    b["busy_core_s"] += worker.busy_core_s
                else:
                    b["cpu_unmeasured_vms"] += 1

            for call in self._calls.values():
                if not (lo <= call.at <= hi):
                    continue
                b = bucket_of(call.tier)
                b["calls"] += 1
                if call.reused:
                    b["reused_calls"] += 1
                if call.state in FAILED_STATES:
                    b["failed_calls"] += 1
                elif call.state == "cancelled":
                    b["cancelled_calls"] += 1
                b["call_op_s"] += call.op_s
                b["call_run_s"] += call.run_s
                b["call_compute_s"] += call.compute_s
                b["wait_s"] += call.wait_s
                if call.boot_s is not None:
                    b["boot_samples"].append(call.boot_s)
                if call.stage_io_s is not None:
                    b["stage_io_samples"].append(call.stage_io_s)
                if is_gpu_tier(call.tier) and call.gpu_metrics is not None:
                    weight = call.op_s if call.op_s > 0.0 else 1.0
                    b["gpu_weighted_util_s"] += (call.gpu_metrics["gpu_sm_util_pct"] / 100.0) * weight
                    b["gpu_weight_s"] += weight
                    b["gpu_sampled_calls"] += 1
                    p95 = call.gpu_metrics.get("gpu_sm_util_p95_pct")
                    if p95 is not None:
                        b["gpu_p95_samples"].append(p95 / 100.0)
                    peak = call.gpu_metrics.get("gpu_mem_peak_mib")
                    if peak is not None:
                        b["gpu_mem_peak_mib"] = (
                            peak if b["gpu_mem_peak_mib"] is None else max(b["gpu_mem_peak_mib"], peak)
                        )

            for hedge in self._hedges:
                if not (lo <= hedge.at <= hi):
                    continue
                b = bucket_of(hedge.tier)
                b["hedge_discarded_vms"] += hedge.count
                b["hedge_discarded_s"] += hedge.discarded_s

            by_tier: dict[str, dict[str, Any]] = {}
            cpu_fleet = _empty_bucket()
            gpu_fleet = _empty_bucket()
            all_fleet = _empty_bucket()

            ordered_tiers = [*PRIMARY_TIERS, *(sorted(t for t in buckets if t not in PRIMARY_TIERS))]
            for tier_name in ordered_tiers:
                raw_b = buckets[tier_name]
                if tier_name not in PRIMARY_TIERS and raw_b["vms"] == 0 and raw_b["calls"] == 0 and raw_b["hedge_discarded_vms"] == 0:
                    continue
                gpu_allowed = is_gpu_tier(tier_name)
                by_tier[tier_name] = _finalize_bucket(raw_b, allow_gpu=gpu_allowed)
                _merge_bucket(all_fleet, raw_b, include_gpu=gpu_allowed)
                if gpu_allowed:
                    _merge_bucket(gpu_fleet, raw_b, include_gpu=True)
                elif tier_name == "cpu":
                    _merge_bucket(cpu_fleet, raw_b, include_gpu=False)

            window_s = round(max(0.0, hi - lo), 3) if (since is not None and until is not None) else None
            return {
                "window_s": window_s,
                "since": round(since, 3) if since is not None else None,
                "until": round(until, 3) if until is not None else round(now, 3),
                "by_tier": by_tier,
                "fleet": {
                    "cpu_tiers": _finalize_bucket(cpu_fleet, allow_gpu=False),
                    "gpu_tiers": _finalize_bucket(gpu_fleet, allow_gpu=True),
                    "all": _finalize_bucket(all_fleet, allow_gpu=True),
                },
            }

    def legacy_utilization(self, since: float, until: float) -> dict[str, Any]:
        """Window utilization dict preserving all legacy ``Dispatcher.utilization`` keys with real vCPUs."""
        summary = self.summarize(since, until)
        fleet_all = summary["fleet"]["all"]
        return {
            "machines": fleet_all["vms"],
            "on_s": fleet_all["on_s"],
            "busy_core_s": fleet_all["busy_core_s"],
            "utilization": fleet_all["cpu_core_util"],
            "schema": UTILIZATION_SCHEMA,
            "prov_core_s": fleet_all["prov_core_s"],
            "by_tier": summary["by_tier"],
            "fleet": summary["fleet"],
        }

    def health_block(self, now: float | None = None) -> dict[str, Any]:
        """Rich admin ``/health`` utilization block (1h & 24h windows) with 100% legacy key parity."""
        t_now = float(self._clock()) if now is None else float(now)
        with self._lock:
            self._prune(t_now)
        win_1h = self.summarize(t_now - WINDOW_1H_S, t_now)
        win_24h = self.summarize(t_now - WINDOW_24H_S, t_now)
        all_1h = win_1h["fleet"]["all"]
        return {
            "machines": all_1h["vms"],
            "on_s": all_1h["on_s"],
            "busy_core_s": all_1h["busy_core_s"],
            "utilization": all_1h["cpu_core_util"],
            "schema": UTILIZATION_SCHEMA,
            "prov_core_s": all_1h["prov_core_s"],
            "by_tier": win_1h["by_tier"],
            "fleet": win_1h["fleet"],
            "windows": {
                "1h": win_1h,
                "24h": win_24h,
            },
        }


# -- Process-wide fail-safe hedge discard hook --------------------------------------------------------------

_ACTIVE_LOCK = threading.Lock()
_ACTIVE_TRACKER: UtilizationTracker | None = None


def set_active_tracker(tracker: UtilizationTracker | None) -> None:
    """Bind the active ``UtilizationTracker`` that receives process-wide ``record_hedge_discard`` calls."""
    global _ACTIVE_TRACKER
    with _ACTIVE_LOCK:
        _ACTIVE_TRACKER = tracker


def get_active_tracker() -> UtilizationTracker | None:
    with _ACTIVE_LOCK:
        return _ACTIVE_TRACKER


def record_hedge_discard(
    tier: str,
    *,
    machine_type: str | None = None,
    discarded_s: float = 0.0,
    count: int = 1,
    at: float | None = None,
    zone: str | None = None,
    reason: str | None = None,
    tracker: UtilizationTracker | None = None,
) -> dict[str, Any]:
    """Fail-safe hook for ``tiers/gce.py`` to count hedged/speculative VMs discarded after losing a race.

    Never raises and requires no circular imports. When ``tracker`` is omitted, forwards to the active
    gateway tracker if registered.
    """
    target = tracker if tracker is not None else get_active_tracker()
    if target is not None:
        try:
            return target.record_hedge_discard(
                tier,
                machine_type=machine_type,
                discarded_s=discarded_s,
                count=count,
                at=at,
                zone=zone,
                reason=reason,
            )
        except Exception:  # noqa: BLE001 - diagnostic telemetry must never fail a create
            pass
    resolved_tier, resolved_mtype, _ = extract_placed_info(machine_type, tier=tier)
    ts = parse_timestamp(at)
    return {
        "kind": "hedge_discard",
        "at": ts if ts is not None else time.time(),
        "tier": resolved_tier,
        "machine_type": resolved_mtype,
        "count": max(0, int(count)) if not isinstance(count, bool) else 0,
        "discarded_s": round(max(0.0, _finite_float(discarded_s) or 0.0), 3),
        "zone": str(zone) if isinstance(zone, str) and zone else None,
        "reason": str(reason) if isinstance(reason, str) and reason else None,
    }


def record_unused_machine(machine_id: str, machine_type: str, *, asked_at: float, ended_at: float, reason: str,
                          provisioning: str | None = None) -> None:
    """A machine that ended before any call reached it, on the active tracker and, through its ``on_unused``, in the
    ledger. From any thread; never raises: a count must not fail a create."""
    try:
        target = get_active_tracker()
        row = unused_machine_row(machine_id, machine_type, asked_at=asked_at, ended_at=ended_at, reason=reason,
                                 provisioning=provisioning)
        if target is None or row is None:
            return
        target.record_worker(row["usage"], at=ended_at, calls=0)
        if target.on_unused is not None:
            target.on_unused(row)
    except Exception:  # noqa: BLE001 - diagnostic telemetry must never fail a create
        pass


def record_shared_machine(machine_id: str, machine_type: str, *, asked_at: float, ready_at: float, ended_at: float,
                          busy_core_s: float | None, jobs: int, most: int, idle_s: float, provisioning: str | None = None) -> None:
    """A machine that carried several jobs (``tiers/berths.py``), once, at its end: its whole paid time from its ask and the core
    seconds its kernel counted, all jobs' and its own. ``most`` is how many jobs it had at once. As ``record_unused_machine``,
    from any thread, and it never raises."""
    try:
        target = get_active_tracker()
        row = unused_machine_row(machine_id, machine_type, asked_at=asked_at, ended_at=ended_at, reason="", provisioning=provisioning)
        if target is None or row is None:
            return
        usage = row["usage"]
        del usage["unused"]
        usage.update(busy_core_s=round(float(busy_core_s or 0.0), 3), cpu_measured=busy_core_s is not None, calls=int(jobs),
                     start_s=round(max(0.0, ready_at - asked_at), 3))
        row["machine"] = {"calls": int(jobs), "idle_s": round(float(idle_s), 3), "jobs_at_once": int(most)}
        target.record_worker(usage, at=ended_at, calls=int(jobs))
        if target.on_unused is not None:
            target.on_unused(row)
    except Exception:  # noqa: BLE001 - as above
        pass


# -- Offline ledger analyzer (100% parity with live UtilizationTracker) -------------------------------------

def analyze_ledger_rows(
    rows: Iterable[Mapping[str, Any]],
    *,
    since: float | None = None,
    until: float | None = None,
) -> dict[str, Any]:
    """Analyze an iterable of raw ledger rows using the exact same tracker logic as live ``/health``."""
    tracker = UtilizationTracker(retention_s=None, max_entries=None)
    for row in rows:
        tracker.ingest_ledger_row(row)
    return tracker.summarize(since=since, until=until)


def iter_ledger_files(path: str | Path) -> Iterable[dict[str, Any]]:
    """Stream JSONL rows from a single ledger file or a directory of ``*.jsonl`` segments."""
    root = Path(path)
    files = sorted(root.glob("*.jsonl")) if root.is_dir() else [root]
    for file_path in files:
        with file_path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                text = line.strip()
                if not text:
                    continue
                try:
                    doc = json.loads(text)
                except ValueError:
                    continue
                if isinstance(doc, dict):
                    yield doc


def analyze_ledger_dir(
    path: str | Path,
    *,
    window_s: float | None = None,
    now: float | None = None,
) -> dict[str, Any]:
    """Analyze a ledger file or segment directory offline with live-tracker parity."""
    tracker = UtilizationTracker(retention_s=None, max_entries=None)
    for row in iter_ledger_files(path):
        tracker.ingest_ledger_row(row)
    if window_s is None:
        return tracker.summarize(since=None, until=now)
    end_ts = float(now) if now is not None else (tracker._max_seen_ts or time.time())
    return tracker.summarize(since=end_ts - float(window_s), until=end_ts)


def _main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyze Render Box JSONL ledger utilization offline.")
    parser.add_argument("path", help="Ledger JSONL file or directory of *.jsonl segments")
    parser.add_argument("--window-hours", type=float, default=None, help="Trailing window in hours (default: all)")
    args = parser.parse_args(argv)
    window_s = args.window_hours * 3600.0 if args.window_hours is not None else None
    report = analyze_ledger_dir(args.path, window_s=window_s)
    print(json.dumps(report, indent=2, sort_keys=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
