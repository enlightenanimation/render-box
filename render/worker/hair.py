"""``hair.batch``: rows of a head of hair as strands, stepped at once with XPBD on Warp.

    python hair.py batch <spec json>

Each strand is a chain of ``segments`` + 1 particles rooted on a sphere (the head). Every step integrates gravity, wind
and damping, then projects XPBD constraints (Macklin, Müller and Chentanez 2016): stretch between neighbours (stiff),
bending between every other particle (``bend_compliance``), the root pinned to the head, and particles pushed out of
the head and above the floor. One Warp thread steps one strand, constraints in order along it (Gauss-Seidel), so a row
repeats to the bit on the same GPU and device: no atomics, no shared writes.

Rows differ by ``seed``: each row draws its own roots on the head's cap and its own gust phase. The head moves by
``head_sway`` ([amplitude m, frequency Hz] along x) or stays still. Warp runs the kernel on the GPU (``cuda:0``), or on
the CPU when the machine has none.

Outputs, in ``physics.batch``'s form: ``out/rows.npz`` (``row_id``, ``t``, ``positions`` [row, sample, particle, xyz]
float32, ``roots``, ``diverged``), ``out/measures.json`` (per row ``stretch_max`` (a segment's largest stretch over its
rest length), ``head_penetration_max_m``, ``root_drift_max_m``, ``tip_sway_m`` (the tips' mean path length),
``below_floor_share``, ``diverged``), ``out/report.json`` (``state_hash``, ``output_hash``, the cache), and for
``export_row`` ``out/cache/hair.obj`` (the strands as polylines) and ``out/cache/hair.pc2`` (every sample). A call that
compiled kernels writes ``out/kernel_cache.tar``. Bounds past rows, particles or work fail before any step;
``PHYSICS_OVERFLOW`` when the rows do not fit in GPU memory.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402
import sim_cache as SC  # noqa: E402

ROWS_MAX = 256
STRANDS_MAX = 20_000
SEGMENTS_MAX = 32
#: Particles over all rows, and particle steps a call (rows x strands x (segments + 1) x steps).
PARTICLES_MAX = 4_000_000
WORK_MAX = 4_000_000_000
STEPS_MAX = 20_000
ITERATIONS_MAX = 32
DEFAULTS = {"strands": 2000, "segments": 12, "length": 0.25, "radius": 0.1, "center": [0.0, 0.0, 1.6], "cap_deg": 75.0,
            "dt": 1.0 / 240.0, "iterations": 6, "bend_compliance": 1e-6, "damping": 0.02, "gravity": [0.0, 0.0, -9.81],
            "wind": [0.0, 0.0, 0.0], "gust": 0.0, "head_sway": [0.0, 0.0], "jitter": 0.1, "margin": 0.003}


def settings(params: Mapping[str, Any]) -> dict[str, Any]:
    s = {k: params.get(k, v) for k, v in DEFAULTS.items()}
    for key in ("center", "gravity", "wind"):
        s[key] = [float(v) for v in s[key]]
    s["head_sway"] = [float(v) for v in s["head_sway"]]
    s["strands"], s["segments"], s["iterations"] = int(s["strands"]), int(s["segments"]), int(s["iterations"])
    if not 1 <= s["strands"] <= STRANDS_MAX or not 2 <= s["segments"] <= SEGMENTS_MAX:
        P.fail(f"params.strands is 1 to {STRANDS_MAX:,} and params.segments 2 to {SEGMENTS_MAX}")
    if not 1 <= s["iterations"] <= ITERATIONS_MAX:
        P.fail(f"params.iterations is 1 to {ITERATIONS_MAX}")
    if not (0 < float(s["length"]) <= 2 and 0 < float(s["radius"]) <= 1 and 0 < float(s["dt"]) <= 0.05
            and 0 < float(s["cap_deg"]) <= 180 and 0 <= float(s["damping"]) < 1 and float(s["bend_compliance"]) >= 0):
        P.fail("params: length 0 to 2 m, radius 0 to 1 m, dt 0 to 0.05 s, cap_deg 0 to 180, damping 0 to 1, "
               "bend_compliance at least 0")
    return s


def roots(s: Mapping[str, Any], seed: int, row: int) -> np.ndarray:
    """Root directions on the head's cap (unit vectors, z up), a Fibonacci spiral turned and jittered by the row."""
    rng = np.random.default_rng([int(seed), int(row)])
    n = s["strands"]
    k = np.arange(n) + 0.5
    cos_cap = np.cos(np.radians(float(s["cap_deg"])))
    z = 1.0 - (1.0 - cos_cap) * k / n
    phi = k * np.pi * (3.0 - np.sqrt(5.0)) + rng.uniform(0, 2 * np.pi)
    jitter = float(s["jitter"]) * rng.uniform(-1, 1, (n, 2)) * np.sqrt((1 - cos_cap) / n) * 2
    z = np.clip(z + jitter[:, 0], cos_cap, 1.0)
    phi = phi + jitter[:, 1] * 3
    r = np.sqrt(np.maximum(0.0, 1 - z * z))
    return np.stack([r * np.cos(phi), r * np.sin(phi), z], axis=1)


def start_positions(s: Mapping[str, Any], dirs: np.ndarray) -> np.ndarray:
    """[strand, particle, 3]: each strand straight out of its root along the head's normal."""
    seg = float(s["length"]) / s["segments"]
    along = np.arange(s["segments"] + 1) * seg
    centre = np.asarray(s["center"])
    return centre + dirs[:, None, :] * (float(s["radius"]) + float(s["margin"]) + along[None, :, None])


def reduce_rows(t: np.ndarray, pos: np.ndarray, s: Mapping[str, Any], anchors: np.ndarray, dirs: np.ndarray
                ) -> list[dict[str, Any]]:
    """Per row from positions [row, sample, strand, particle, 3] and the head centre a sample [sample, 3]."""
    seg = float(s["length"]) / s["segments"]
    out = []
    for i in range(pos.shape[0]):
        p = pos[i].astype(np.float64)
        if not np.isfinite(p).all():
            out.append({"diverged": True})
            continue
        stretch = np.linalg.norm(np.diff(p, axis=2), axis=3) / seg - 1.0
        centre = anchors[:, None, None, :]
        dist = np.linalg.norm(p - centre, axis=3)
        inside = np.maximum(0.0, float(s["radius"]) - dist[:, :, 1:])
        root_at = anchors[:, None, :] + dirs[i][None] * (float(s["radius"]) + float(s["margin"]))
        drift = np.linalg.norm(p[:, :, 0] - root_at, axis=2)
        tips = p[:, :, -1]
        out.append({"stretch_max": P._f(stretch.max()), "head_penetration_max_m": P._f(inside.max()),
                    "root_drift_max_m": P._f(drift.max()),
                    "tip_sway_m": P._f(np.linalg.norm(np.diff(tips, axis=0), axis=2).sum(axis=0).mean()),
                    "below_floor_share": P._f(float((p[-1, :, :, 2] < 0).mean())), "diverged": False})
    return out


class WarpHair:
    """The XPBD strand kernel on Warp."""

    name = "warp"

    def __init__(self, device: str | None = None) -> None:
        try:
            import warp as wp  # noqa: PLC0415
        except ImportError as e:
            P.fail(f"this image has no Warp ({e.name}): hair.batch runs in the GPU image", P.NOT_IN_IMAGE)
        self.wp = wp
        wp.config.quiet = True
        wp.init()
        self.device = device or ("cuda:0" if wp.is_cuda_available() else "cpu")
        self.kernel = _kernel(wp)

    def versions(self) -> dict[str, Any]:
        return {"warp": self.wp.__version__, "numpy": np.__version__}

    def arch(self) -> str:
        if self.device.startswith("cuda"):
            return f"sm_{self.wp.get_device(self.device).arch}"
        return "cpu"

    def run_rows(self, s: Mapping[str, Any], start: np.ndarray, dirs: np.ndarray, phases: np.ndarray, steps: int,
                 stride: int) -> dict[str, Any]:
        wp = self.wp
        n, strands, parts = start.shape[0], start.shape[1], start.shape[2]
        nsample = steps // stride + 1
        out = np.zeros((n, nsample, strands, parts, 3), dtype=np.float32)
        out[:, 0] = start
        t0 = time.perf_counter()
        try:
            with wp.ScopedDevice(self.device):
                x = wp.array(start.reshape(-1, 3).astype(np.float32), dtype=wp.vec3)
                v = wp.zeros(n * strands * parts, dtype=wp.vec3)
                lam = wp.zeros(n * strands * parts * 2, dtype=float)
                offs = wp.array((dirs * (float(s["radius"]) + float(s["margin"]))).reshape(-1, 3).astype(np.float32),
                                dtype=wp.vec3)
                phase = wp.array(phases.astype(np.float32), dtype=float)
                seg = float(s["length"]) / s["segments"]
                for k in range(1, nsample):
                    wp.launch(self.kernel, dim=n * strands, inputs=[
                        x, v, lam, offs, phase, strands, parts, (k - 1) * stride, stride, float(s["dt"]),
                        int(s["iterations"]), seg, float(s["bend_compliance"]), float(s["damping"]),
                        wp.vec3(*s["gravity"]), wp.vec3(*s["wind"]), float(s["gust"]), wp.vec3(*s["center"]),
                        float(s["head_sway"][0]), float(s["head_sway"][1]), float(s["radius"]), float(s["margin"])])
                    out[:, k] = x.numpy().reshape(n, strands, parts, 3)
                wp.synchronize()
        except Exception as e:  # noqa: BLE001 - Warp raises RuntimeError for an allocation that does not fit
            if "out of memory" in str(e).lower() or "alloc" in str(e).lower():
                raise P.PhysicsFailure(f"{n} rows of {strands} strands did not fit in GPU memory: send fewer rows a "
                                       f"call ({str(e)[:120]})", P.OVERFLOW) from e
            raise
        return {"positions": out, "device": {"name": self.device, "arch": self.arch()},
                "timings": {"s_steps": round(time.perf_counter() - t0, 4)}}


def _kernel(wp: Any) -> Any:
    @wp.func
    def head_at(center: wp.vec3, sway_a: float, sway_f: float, t: float):
        return center + wp.vec3(sway_a * wp.sin(6.283185307 * sway_f * t), 0.0, 0.0)

    @wp.kernel
    def strand_steps(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), lam: wp.array(dtype=float),
                     offs: wp.array(dtype=wp.vec3), phase: wp.array(dtype=float), strands: int, parts: int,
                     step0: int, nstep: int, dt: float, iters: int, seg: float, bend_c: float, damping: float,
                     gravity: wp.vec3, wind: wp.vec3, gust: float, center: wp.vec3, sway_a: float, sway_f: float,
                     radius: float, margin: float):
        sid = wp.tid()
        row = sid // strands
        base = sid * parts
        alpha = bend_c / (dt * dt)
        for s in range(nstep):
            t = float(step0 + s + 1) * dt
            head = head_at(center, sway_a, sway_f, t)
            force = gravity + wind * (1.0 + gust * wp.sin(4.398229715 * t + phase[row]))
            prev0 = x[base]
            x[base] = head + offs[sid]
            v[base] = (x[base] - prev0) / dt
            for j in range(1, parts):
                i = base + j
                vel = (v[i] + force * dt) * (1.0 - damping)
                v[i] = x[i]                       # the step's start, kept in v until the velocity update
                x[i] = x[i] + vel * dt
            for j in range(parts * 2):
                lam[base * 2 + j] = 0.0
            for it in range(iters):
                for j in range(1, parts):
                    a = base + j - 1
                    b = base + j
                    d = x[b] - x[a]
                    length = wp.length(d)
                    if length > 1e-9:
                        n = d / length
                        c = length - seg
                        wa = 1.0
                        if j == 1:
                            wa = 0.0
                        corr = c / (wa + 1.0)
                        x[a] = x[a] + n * (corr * wa)
                        x[b] = x[b] - n * corr
                    if j >= 2:
                        a2 = base + j - 2
                        d2 = x[b] - x[a2]
                        l2 = wp.length(d2)
                        if l2 > 1e-9:
                            n2 = d2 / l2
                            c2 = l2 - 2.0 * seg
                            if c2 < 0.0:
                                wa2 = 1.0
                                if j == 2:
                                    wa2 = 0.0
                                li = base * 2 + j
                                dl = (-c2 - alpha * lam[li]) / (wa2 + 1.0 + alpha)
                                lam[li] = lam[li] + dl
                                x[a2] = x[a2] - n2 * (dl * wa2)
                                x[b] = x[b] + n2 * dl
                for j in range(1, parts):
                    i = base + j
                    r = x[i] - head
                    dist = wp.length(r)
                    if dist < radius + margin and dist > 1e-9:
                        x[i] = head + r * ((radius + margin) / dist)
                    if x[i][2] < 0.0:
                        x[i] = wp.vec3(x[i][0], x[i][1], 0.0)
            for j in range(1, parts):
                i = base + j
                v[i] = (x[i] - v[i]) / dt

    return strand_steps


def simulate(spec: Mapping[str, Any], engine: Any, *, kernel_dir: Path | None = None,
             seed: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """One ``hair.batch`` call; writes the outputs, returns the report."""
    started = time.perf_counter()
    params = spec["params"]
    s = settings(params)
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 20)))
    count = int(params.get("count", 1))
    if not 1 <= steps <= STEPS_MAX or not 1 <= stride <= steps or not 1 <= count <= ROWS_MAX:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,}, params.stride 1 to params.steps and params.count 1 to {ROWS_MAX}")
    parts = s["segments"] + 1
    total = count * s["strands"] * parts
    if total > PARTICLES_MAX or total * steps > WORK_MAX:
        P.fail(f"{count} rows of {s['strands']:,} strands of {parts} particles for {steps:,} steps is past "
               f"{PARTICLES_MAX:,} particles or {WORK_MAX:,} particle steps a call: split the rows over calls")
    nsample = steps // stride + 1
    if total * nsample * 12 > P.TRACE_MAX_BYTES:
        P.fail(f"the sampled positions would take {total * nsample * 12} bytes, past {P.TRACE_MAX_BYTES}: raise params.stride")
    base_seed = int(params.get("seed", 0))
    ids = [f"r{i}" for i in range(count)]
    dirs = np.stack([roots(s, base_seed, i) for i in range(count)])
    start = np.stack([start_positions(s, d) for d in dirs]).astype(np.float32)
    phases = np.random.default_rng([base_seed, 7919]).uniform(0, 2 * np.pi, count)
    cache: dict[str, Any] = {}
    if kernel_dir is not None:
        v = engine.versions()
        cache["key"] = P.cache_key("hair-xpbd-v1", engine.arch(), v["warp"], "", "")
        cache.update(seed or {})
        cache.update(P.restore_cache(Path(params["kernel_cache"]) if params.get("kernel_cache") else None,
                                     kernel_dir, cache["key"]))
        before = P.cache_files(kernel_dir)
    ran = engine.run_rows(s, start, dirs, phases, steps, stride)
    t = np.arange(nsample, dtype=np.float64) * stride * float(s["dt"])
    sway_a, sway_f = s["head_sway"]
    anchors = np.asarray(s["center"])[None, :] + np.c_[sway_a * np.sin(2 * np.pi * sway_f * t), np.zeros((nsample, 2))]
    pos = ran["positions"]
    measured = reduce_rows(t, pos, s, anchors, dirs)
    diverged = np.asarray([bool(r.get("diverged")) for r in measured])
    arrays = {"row_id": np.asarray(ids), "t": t, "positions": pos.reshape(count, nsample, -1, 3),
              "roots": dirs.astype(np.float32), "diverged": diverged}
    doc = P.measures_bytes(["hair"], ids, measured)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    exported = None
    row = params.get("export_row")
    if row is not None:
        if not isinstance(row, int) or isinstance(row, bool) or not 0 <= row < count:
            P.fail(f"params.export_row is a row index from 0 to {count - 1}")
        if diverged[row]:
            P.fail(f"row {row} diverged: export a row that did not")
        folder = P.OUT / "cache"
        folder.mkdir(exist_ok=True)
        lines = [list(range(k * parts, (k + 1) * parts)) for k in range(s["strands"])]
        SC.write_obj(folder / "hair.obj", pos[row, 0].reshape(-1, 3), lines=lines, name="hair")
        SC.write_pc2(folder / "hair.pc2", pos[row].reshape(nsample, -1, 3))
        exported = {"row": row, "id": ids[row], "fps": round(1.0 / (stride * float(s["dt"])), 6),
                    "files": [{"path": f"out/cache/{n}", "sha256": P._sha(folder / n)} for n in ("hair.obj", "hair.pc2")]}
    output = P.arrays_hash(arrays)
    output.update(doc)
    if kernel_dir is not None:
        compiled = P.cache_files(kernel_dir) - before
        cache["compiled_files"], cache["saved"] = len(compiled), bool(compiled)
        if compiled:
            cache["bytes"] = P.save_cache(kernel_dir, P.OUT / "kernel_cache.tar", cache["key"], compiled)
    final = pos[:, -1].reshape(count, -1).astype(np.float64)
    report = {"op": "hair.batch", "engine": engine.name, "versions": engine.versions(), "device": ran.get("device", {}),
              "units": {"length": "m", "time": "s"}, "settings": s, "rows": count, "steps": steps, "stride": stride,
              "samples": nsample, "particles_a_row": s["strands"] * parts, "diverged_rows": int(diverged.sum()),
              "determinism": "one thread a strand, constraints in order: the same seed repeats to the bit on one device",
              "cache": cache, "export": exported,
              "timings": {**ran.get("timings", {}), "s_call": round(time.perf_counter() - started, 4)},
              "state_hash": P.state_hash(final, np.zeros((count, 1))), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def verb_batch(spec: Mapping[str, Any]) -> dict[str, Any]:
    env = dict(os.environ)
    kernel_dir, _cuda, seed = P.kernel_dirs(env, Path("kcache").resolve())
    os.environ.update(env)
    return simulate(spec, WarpHair(), kernel_dir=kernel_dir, seed=seed)


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] != "batch":
        print("usage: hair.py batch <spec json>", file=sys.stderr)
        return 2
    spec = json.loads(argv[1])
    return P.run_verb(lambda: verb_batch(spec))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
