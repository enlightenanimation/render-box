"""Which calls whose cost their op cannot say are small, by how their own code ran before (25 Dec 2026).

``sandbox.run`` runs the caller's own script, so its row declares a whole machine (``ops.CPU_OP_UNITS``). Of 146 such calls of
21 to 24 Dec, 36 used under 4 cores, 15 s each in the middle; the other 110 held 98 % of the scripts' machine time. Nothing in
a request tells the two apart, so a script counts as small only once the same file has run for the same caller and was measured
small each time. A script never seen is not small.

Pure and import-free: the engine (``dispatcher``, ``tiers/cloudflare.py``) and the Runtime's line both read it.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import math
from typing import Any

#: The ops judged so, and the param that names the input whose bytes are the caller's code.
MEASURED_OPS: Mapping[str, str] = {"sandbox.run": "entry"}
#: A small run used at most this share of the small machine's cores, so a run twice as busy as the last still fits.
CORES_SHARE = 0.5
#: Headroom left below a small machine's GiB rating for OS, agent, and allocator spikes (e.g. 10 GB on 12 GiB).
MEMORY_RESERVE_GB = 2.0
#: Its op took at most this long, and at most this share of the wall the new call asks, since a small machine may be slower.
OP_MAX_S, WALL_SHARE = 900.0, 1 / 3
#: What it wrote, in all. Chunked ``azure_append`` slots write 4 MiB blocks, well under Cloudflare's 100 MiB request cap.
OUT_MAX_BYTES = 500_000_000


@dataclass(frozen=True)
class Past:
    """The most one script has used over its measured runs."""

    cores: float
    op_s: float
    out_bytes: int
    peak_memory_gb: float | None = None
    runs: int = 1

    def with_run(self, run: "Past | None") -> "Past":
        if run is None:
            return self
        peaks = [v for v in (self.peak_memory_gb, run.peak_memory_gb) if v is not None]
        return Past(max(self.cores, run.cores), max(self.op_s, run.op_s),
                    max(self.out_bytes, run.out_bytes), max(peaks) if peaks else None,
                    self.runs + run.runs)


#: A script that proved too large for a small machine: never small again while it is remembered.
TOO_LARGE = Past(float("inf"), float("inf"), 0, float("inf"))


def code_sha256(op: str, params: Mapping[str, Any] | None, hashes: Mapping[str, str]) -> str | None:
    """The sha256 of the call's own code (``hashes`` is each input's, by name), or None when the op is not judged so."""
    name = (params or {}).get(MEASURED_OPS.get(op, ""))
    return hashes.get(name) if isinstance(name, str) else None


def past_of(meters: Mapping[str, Any] | None) -> Past | None:
    """One finished run as its meters say it, or None when they lack a part."""
    data = meters or {}
    found = [data.get(key) for key in ("cores", "op_s", "transfer_out_bytes")]
    if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) or v < 0 for v in found):
        return None
    peak = data.get("peak_memory_gb")
    if peak is not None:
        if isinstance(peak, bool) or not isinstance(peak, (int, float)) or not math.isfinite(peak) or peak < 0:
            return None
        peak = float(peak)
    return Past(float(found[0]), float(found[1]), int(found[2]), peak)


def small(past: Past | None, vcpu: int, wall_s: float | None, gib: float | None = None) -> bool:
    """Whether a script that has run so fits a machine of ``vcpu`` cores (and ``gib`` GiB) under ``wall_s``."""
    if not (past is not None and past.cores <= vcpu * CORES_SHARE and past.op_s <= OP_MAX_S
            and past.op_s <= float(wall_s or 0) * WALL_SHARE and past.out_bytes <= OUT_MAX_BYTES):
        return False
    if gib is not None and past.peak_memory_gb is not None:
        return past.peak_memory_gb <= max(1.0, float(gib) - MEMORY_RESERVE_GB)
    return True
