"""Batched particle fluids: ``particles.py batch <spec>`` (``particles.batch``).

The builder in ``ops_tools.py`` starts it as ``<python> -I particles.py batch <spec>`` in the GPU image's simulation
interpreter, with ``cwd`` the call's scratch folder (inputs at their names, ``out/`` made); ``spec`` is
``{params, inputs, room}``. NumPy and the shared pieces of ``physics.py`` (rows' hashes, the kernel cache blob, the
image's baked caches, the refusal notes) are imported at the top; Warp and Newton by the engine that needs them, so the
contract tests drive this file with a fake engine.

One call steps N rows (envs) of one block of fluid particles for S steps and samples every row's particle positions
every ``stride`` steps. Each row is the same block (``block`` particles a side, ``spacing`` apart, starting
``height`` above the floor, moving at ``velocity``) with its own seeded jitter of the start positions (row 0 jittered by
``seed`` too: a lattice with no jitter is a degenerate start for both solvers). Two engines:

- ``mpm``: Newton 1.8's ``SolverImplicitMPM`` (Apache-2.0), water as its dam-break example sets it (no friction, yield
  ratio 1, no viscosity unless ``viscosity`` is named), every row a separate world of one model
  (``separate_worlds``), metres and seconds, ``dt`` default 1/120 s. Measured on a G4 (8 Dec 2026) with 10,000
  particles a row: 2.1 / 2.9 / 6.6 s of wall time per simulated second at 1 / 10 / 100 rows. The sparse grid is
  allocated every step (``max_active_cell_count`` -1, as measured), so there is no cell buffer to overflow.
- ``sph``: the smoothed-particle kernels of Warp's own ``example_sph.py`` (Apache-2.0, NVIDIA) with one change that
  makes them batch: the rows sit side by side along x, a gap wider than the smoothing length apart, and each particle
  is held in its own row's box, so a neighbour query never crosses rows. Its units are the example's (gravity -0.1,
  smoothing length = ``spacing``, ``dt`` default 0.01 x spacing), not SI. Measured: 0.02 / 0.04 / 0.33 s per unit of
  example time at 1 / 10 / 100 rows. The hash grid is a fixed 128^3 table whose cells wrap, so it has no buffer to
  overflow either.

Warp compiles both engines' kernels on first use and loads them from its kernel cache after that. The cache is a blob
the caller keeps, as ``physics.batch``'s is: a call that compiled anything writes ``out/kernel_cache.tar`` keyed by the
engine and its settings that reach a kernel, the GPU architecture and the Warp and Newton versions, and the next call
names it as ``kernel_cache``. A cache can only make a call faster, never change its result.

Measures, per row (``measures.json``): the centre of mass at the start and end and its lowest and highest height, the
highest particle seen (a splash), the horizontal spread (the 5th to 95th percentile extent at the end), the mean
squared speed at the end, the share of particles below the floor at the end, and ``diverged`` (a non-finite position).
Outputs: ``out/rows.npz`` (``row_id``, ``t``, ``positions`` as [row, sample, particle, xyz] float32, ``final_velocities``,
``diverged``), ``out/measures.json``, ``out/report.json`` (engine, versions, device, settings, cache, timings,
``state_hash`` over the final positions and velocities, ``output_hash`` over every array and ``measures.json``), and
``out/kernel_cache.tar`` when the call compiled. A verb that cannot finish prints ``TOOL_FAILED`` and exits 1; a
refusal by name goes through ``op/notes.json`` as ``physics.py``'s do.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

ENGINES = ("mpm", "sph")
ROWS_MAX = 256
PARTICLES_MAX = 4_000_000          # every row's particles together
WORK_MAX = 2_000_000_000           # particles x steps a call
STEPS_MAX = 20_000
BLOCK_MAX = 100                    # particles a side
MPM_DT, MPM_SPACING, DENSITY = 1.0 / 120.0, 0.025, 1000.0
SPH_SPACING = 0.8
SPH = {"iso": 20.0, "base": 1.0, "visc": 0.025, "damp": -0.95, "gravity": -0.1}
GRID_DIM = 128


def settings(params: Mapping[str, Any]) -> dict[str, Any]:
    """The call's scene: everything a row shares."""
    engine = params.get("engine", "mpm")
    if engine not in ENGINES:
        P.fail(f"params.engine is one of {', '.join(ENGINES)}")
    block = [int(v) for v in params.get("block") or (25, 20, 20)]
    if len(block) != 3 or not all(1 <= v <= BLOCK_MAX for v in block):
        P.fail(f"params.block is three counts of 1 to {BLOCK_MAX} particles a side")
    spacing = float(params.get("spacing") or (MPM_SPACING if engine == "mpm" else SPH_SPACING))
    dt = float(params.get("dt") or (MPM_DT if engine == "mpm" else 0.01 * spacing))
    velocity = [float(v) for v in params.get("velocity") or (0.0, 0.0, 0.0)]
    if len(velocity) != 3:
        P.fail("params.velocity is three numbers")
    return {"engine": engine, "block": block, "spacing": spacing, "dt": dt, "velocity": velocity,
            "height": float(params.get("height", 0.0)), "jitter": float(params.get("jitter", 0.25)),
            "viscosity": float(params.get("viscosity", 0.0)), "seed": int(params.get("seed", 0)),
            "voxel_size": float(params.get("voxel_size") or 2.0 * spacing),
            "max_iterations": int(params.get("max_iterations", 50))}


def start_positions(s: Mapping[str, Any], n: int) -> np.ndarray:
    """[row, particle, xyz] in each row's own frame: the block's lattice plus the row's seeded jitter."""
    nx, ny, nz = s["block"]
    h = s["spacing"]
    g = np.stack(np.meshgrid(np.arange(nx), np.arange(ny), np.arange(nz), indexing="ij"), -1).reshape(-1, 3)
    lattice = (g + 0.5) * h
    up = 2 if s["engine"] == "mpm" else 1         # Newton is z-up; the SPH example is y-up
    lattice[:, up] += s["height"]
    rows = np.empty((n, len(lattice), 3), dtype=np.float32)
    for i in range(n):
        rng = np.random.default_rng([s["seed"], i])
        rows[i] = lattice + (rng.uniform(-0.5, 0.5, lattice.shape) * s["jitter"] * h)
    return rows


def structure_key(s: Mapping[str, Any], n: int) -> str:
    """What reaches a kernel: the engine, its solver settings and the world count. Positions, velocity and seed don't."""
    shape = {k: s[k] for k in ("engine", "voxel_size", "max_iterations")} if s["engine"] == "mpm" else {"engine": "sph"}
    return P.hashlib.sha256(json.dumps({**shape, "rows": n if s["engine"] == "mpm" else 1}, sort_keys=True).encode()).hexdigest()


def reduce_rows(t: np.ndarray, positions: np.ndarray, final_v: np.ndarray, up: int) -> list[dict[str, Any]]:
    out = []
    flat = [a for a in range(3) if a != up]
    for i in range(positions.shape[0]):
        x = positions[i].astype(np.float64)
        if not np.isfinite(x).all() or not np.isfinite(final_v[i]).all():
            out.append({"diverged": True})
            continue
        com = x.mean(axis=1)
        top = x[:, :, up].max(axis=1)
        end = x[-1]
        spread = [P._f(np.percentile(end[:, a], 95) - np.percentile(end[:, a], 5)) for a in flat]
        out.append({"diverged": False, "com_start": [P._f(v) for v in com[0]], "com_final": [P._f(v) for v in com[-1]],
                    "com_height_min": P._f(com[:, up].min()), "com_height_max": P._f(com[:, up].max()),
                    "top_height": P._f(top.max()), "top_height_t": P._f(t[int(top.argmax())]),
                    "spread_final": spread, "speed2_final": P._f((final_v[i].astype(np.float64) ** 2).sum(axis=1).mean()),
                    "below_floor_share": P._f((end[:, up] < -1e-6).mean())})
    return out


class NewtonMPM:
    name = "newton.SolverImplicitMPM"
    up = 2

    def __init__(self, device: str = "cuda:0") -> None:
        try:
            import warp as wp  # noqa: PLC0415
            wp.config.quiet = True
            wp.config.enable_backward = False
            import newton  # noqa: PLC0415
            from newton.solvers import SolverImplicitMPM  # noqa: PLC0415
        except ImportError as e:
            P.fail(f"this image has no Newton or Warp ({e.name}): particles.batch runs in the GPU image", P.NOT_IN_IMAGE)
        self.wp, self.newton, self.MPM = wp, newton, SolverImplicitMPM
        wp.init()
        self.device = device

    def versions(self) -> dict[str, Any]:
        return {"warp": self.wp.config.version, "newton": self.newton.__version__}

    def arch(self) -> str:
        dev = self.wp.get_device(self.device)
        return f"sm_{dev.arch}" if getattr(dev, "is_cuda", False) else "cpu"

    def run(self, s: Mapping[str, Any], start: np.ndarray, steps: int, stride: int) -> dict[str, Any]:
        wp, newton, MPM = self.wp, self.newton, self.MPM
        n, per = start.shape[0], start.shape[1]
        t0 = time.perf_counter()
        with wp.ScopedDevice(self.device):
            h = s["spacing"]
            # rows sit apart along x, as the measured case's replicate spacing set them, and are read back in their
            # own frames; separate_worlds keeps their grids apart whatever the gap
            offset = np.arange(n, dtype=np.float32) * (2.0 * s["block"][0] * h + 1.0)
            builder = newton.ModelBuilder()
            MPM.register_custom_attributes(builder)
            for i in range(n):
                builder.begin_world()
                pos = start[i] + np.array([offset[i], 0.0, 0.0], np.float32)
                builder.add_particles(pos=[wp.vec3(*map(float, p)) for p in pos], vel=[wp.vec3(*s["velocity"])] * per,
                                      mass=[h ** 3 * DENSITY] * per, radius=[0.5 * h] * per,
                                      flags=[int(newton.ParticleFlags.ACTIVE)] * per)
                builder.end_world()
            builder.add_ground_plane()
            model = builder.finalize()
            model.mpm.friction.fill_(0.0)
            model.mpm.tensile_yield_ratio.fill_(1.0)
            model.mpm.viscosity.fill_(s["viscosity"])
            cfg = MPM.Config()
            cfg.voxel_size, cfg.max_iterations, cfg.tolerance = s["voxel_size"], s["max_iterations"], 1.0e-3
            cfg.warmstart_mode, cfg.strain_basis, cfg.collider_basis, cfg.velocity_basis = "particles", "P0", "pic", "Q1"
            cfg.separate_worlds = n > 1
            solver = MPM(model, config=cfg)
            st = [model.state(), model.state()]
            st[0].mpm.particle_Jp.fill_(1.0)
            dt = s["dt"]
            solver.project_outside(st[0], st[0], dt)
            wp.synchronize_device()
            s_build = time.perf_counter() - t0
            def read() -> np.ndarray:
                got = st[0].particle_q.numpy().reshape(n, per, 3).copy()
                got[:, :, 0] -= offset[:, None]
                return got

            samples = [read()]
            t1 = time.perf_counter()
            for k in range(1, steps + 1):
                solver.step(st[0], st[1], None, None, dt)
                solver.project_outside(st[1], st[1], dt)
                st[0], st[1] = st[1], st[0]
                if k % stride == 0:
                    samples.append(read())
            wp.synchronize_device()
            final_v = st[0].particle_qd.numpy().reshape(n, per, 3).copy()
        return {"positions": np.stack(samples, axis=1).astype(np.float32), "final_velocities": final_v.astype(np.float32),
                "device": {"name": str(self.wp.get_device(self.device).name), "arch": self.arch()},
                "timings": {"s_build": round(s_build, 4), "s_steps": round(time.perf_counter() - t1, 4)}}


class WarpSPH(NewtonMPM):
    name = "warp.example_sph"
    up = 1

    def __init__(self, device: str = "cuda:0") -> None:
        try:
            import warp as wp  # noqa: PLC0415
            wp.config.quiet = True
            wp.config.enable_backward = False
        except ImportError as e:
            P.fail(f"this image has no Warp ({e.name}): particles.batch runs in the GPU image", P.NOT_IN_IMAGE)
        self.wp, self.newton = wp, None
        wp.init()
        self.device = device
        self.kernels = _sph_kernels(wp)

    def versions(self) -> dict[str, Any]:
        return {"warp": self.wp.config.version}

    def run(self, s: Mapping[str, Any], start: np.ndarray, steps: int, stride: int) -> dict[str, Any]:
        wp, k = self.wp, self.kernels
        n, per = start.shape[0], start.shape[1]
        h = s["spacing"]
        nx = s["block"][0]
        width = length = 4.0 * max(s["block"][0], s["block"][2]) * h
        stride_x = width + 4.0 * h
        shifted = start.copy()
        shifted[:, :, 0] += (np.arange(n, dtype=np.float32) * stride_x)[:, None]
        mass = 0.01 * h ** 3
        dn = (315.0 * mass) / (64.0 * np.pi * h ** 9)
        pn = -(45.0 * mass) / (np.pi * h ** 6)
        vn = (45.0 * SPH["visc"] * mass) / (np.pi * h ** 6)
        del nx
        t0 = time.perf_counter()
        with wp.ScopedDevice(self.device):
            total = n * per
            x = wp.array(shifted.reshape(total, 3), dtype=wp.vec3)
            v = wp.array(np.tile(np.asarray(s["velocity"], np.float32), (total, 1)), dtype=wp.vec3)
            rho = wp.zeros(total, dtype=float)
            a = wp.zeros(total, dtype=wp.vec3)
            grid = wp.HashGrid(GRID_DIM, GRID_DIM, GRID_DIM)
            dt = s["dt"]

            def step() -> None:
                grid.build(x, h)
                wp.launch(k["density"], dim=total, inputs=[grid.id, x, rho, dn, h])
                wp.launch(k["acceleration"], dim=total, inputs=[grid.id, x, v, rho, a, SPH["iso"], SPH["base"],
                                                                SPH["gravity"], pn, vn, h])
                wp.launch(k["bounds"], dim=total, inputs=[x, v, SPH["damp"], width, length, per, stride_x])
                wp.launch(k["kick"], dim=total, inputs=[v, a, dt])
                wp.launch(k["drift"], dim=total, inputs=[x, v, dt])

            def read() -> np.ndarray:
                got = x.numpy().reshape(n, per, 3).copy()
                got[:, :, 0] -= (np.arange(n, dtype=np.float32) * stride_x)[:, None]
                return got

            s_build = time.perf_counter() - t0
            samples = [read()]
            t1 = time.perf_counter()
            for i in range(1, steps + 1):
                step()
                if i % stride == 0:
                    samples.append(read())
            wp.synchronize_device()
            final_v = v.numpy().reshape(n, per, 3).copy()
        return {"positions": np.stack(samples, axis=1).astype(np.float32), "final_velocities": final_v.astype(np.float32),
                "device": {"name": str(self.wp.get_device(self.device).name), "arch": self.arch()},
                "timings": {"s_build": round(s_build, 4), "s_steps": round(time.perf_counter() - t1, 4)}}


def _sph_kernels(wp: Any) -> dict[str, Any]:
    """Warp's example_sph.py kernels (warp-lang 1.20.0, Apache-2.0, NVIDIA): density_kernel, diff_pressure_kernel,
    diff_viscous_kernel, compute_density, get_acceleration, kick and drift as there; apply_bounds holds each particle
    in its own row's box (x walls at its row's offset), the one change that batches the example."""

    @wp.func
    def cube(x: float):
        return x * x * x

    @wp.func
    def density_kernel(xyz: wp.vec3, smoothing_length: float):
        distance = wp.dot(xyz, xyz)
        return wp.max(cube(smoothing_length * smoothing_length - distance), 0.0)

    @wp.func
    def diff_pressure_kernel(xyz: wp.vec3, pressure: float, neighbor_pressure: float, neighbor_rho: float,
                             smoothing_length: float):
        distance = wp.sqrt(wp.dot(xyz, xyz))
        if distance < smoothing_length:
            term_1 = -xyz / distance
            term_2 = (neighbor_pressure + pressure) / (2.0 * neighbor_rho)
            term_3 = (smoothing_length - distance) * (smoothing_length - distance)
            return term_1 * term_2 * term_3
        return wp.vec3()

    @wp.func
    def diff_viscous_kernel(xyz: wp.vec3, v: wp.vec3, neighbor_v: wp.vec3, neighbor_rho: float, smoothing_length: float):
        distance = wp.sqrt(wp.dot(xyz, xyz))
        if distance < smoothing_length:
            return (neighbor_v - v) / neighbor_rho * (smoothing_length - distance)
        return wp.vec3()

    @wp.kernel
    def compute_density(grid: wp.uint64, particle_x: wp.array(dtype=wp.vec3), particle_rho: wp.array(dtype=float),
                        density_normalization: float, smoothing_length: float):
        tid = wp.tid()
        i = wp.hash_grid_point_id(grid, tid)
        x = particle_x[i]
        rho = float(0.0)
        for index in wp.hash_grid_query(grid, x, smoothing_length):
            rho += density_kernel(x - particle_x[index], smoothing_length)
        particle_rho[i] = density_normalization * rho

    @wp.kernel
    def get_acceleration(grid: wp.uint64, particle_x: wp.array(dtype=wp.vec3), particle_v: wp.array(dtype=wp.vec3),
                         particle_rho: wp.array(dtype=float), particle_a: wp.array(dtype=wp.vec3), isotropic_exp: float,
                         base_density: float, gravity: float, pressure_normalization: float,
                         viscous_normalization: float, smoothing_length: float):
        tid = wp.tid()
        i = wp.hash_grid_point_id(grid, tid)
        x = particle_x[i]
        v = particle_v[i]
        rho = particle_rho[i]
        pressure = isotropic_exp * (rho - base_density)
        pressure_force = wp.vec3()
        viscous_force = wp.vec3()
        for index in wp.hash_grid_query(grid, x, smoothing_length):
            if index != i:
                neighbor_v = particle_v[index]
                neighbor_rho = particle_rho[index]
                neighbor_pressure = isotropic_exp * (neighbor_rho - base_density)
                relative_position = particle_x[index] - x
                pressure_force += diff_pressure_kernel(relative_position, pressure, neighbor_pressure, neighbor_rho,
                                                       smoothing_length)
                viscous_force += diff_viscous_kernel(relative_position, v, neighbor_v, neighbor_rho, smoothing_length)
        force = pressure_normalization * pressure_force + viscous_normalization * viscous_force
        particle_a[i] = force / rho + wp.vec3(0.0, gravity, 0.0)

    @wp.kernel
    def apply_bounds(particle_x: wp.array(dtype=wp.vec3), particle_v: wp.array(dtype=wp.vec3), damping_coef: float,
                     width: float, length: float, n_per_row: int, row_stride: float):
        tid = wp.tid()
        x = particle_x[tid]
        v = particle_v[tid]
        x0 = float(tid // n_per_row) * row_stride
        if x[0] < x0:
            x = wp.vec3(x0, x[1], x[2])
            v = wp.vec3(v[0] * damping_coef, v[1], v[2])
        if x[0] > x0 + width:
            x = wp.vec3(x0 + width, x[1], x[2])
            v = wp.vec3(v[0] * damping_coef, v[1], v[2])
        if x[1] < 0.0:
            x = wp.vec3(x[0], 0.0, x[2])
            v = wp.vec3(v[0], v[1] * damping_coef, v[2])
        if x[2] < 0.0:
            x = wp.vec3(x[0], x[1], 0.0)
            v = wp.vec3(v[0], v[1], v[2] * damping_coef)
        if x[2] > length:
            x = wp.vec3(x[0], x[1], length)
            v = wp.vec3(v[0], v[1], v[2] * damping_coef)
        particle_x[tid] = x
        particle_v[tid] = v

    @wp.kernel
    def kick(particle_v: wp.array(dtype=wp.vec3), particle_a: wp.array(dtype=wp.vec3), dt: float):
        tid = wp.tid()
        particle_v[tid] = particle_v[tid] + particle_a[tid] * dt

    @wp.kernel
    def drift(particle_x: wp.array(dtype=wp.vec3), particle_v: wp.array(dtype=wp.vec3), dt: float):
        tid = wp.tid()
        particle_x[tid] = particle_x[tid] + particle_v[tid] * dt

    return {"density": compute_density, "acceleration": get_acceleration, "bounds": apply_bounds, "kick": kick,
            "drift": drift}


def simulate(spec: Mapping[str, Any], engine: Any, *, kernel_dir: Path | None = None,
             seed: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """One ``particles.batch`` call with ``engine``; writes the outputs, returns the report."""
    started = time.perf_counter()
    params = spec["params"]
    s = settings(params)
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 20)))
    if not 1 <= stride <= steps or steps > STEPS_MAX:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,} and params.stride 1 to params.steps")
    n = int(params.get("count", 1))
    per = s["block"][0] * s["block"][1] * s["block"][2]
    if not 1 <= n <= ROWS_MAX or n * per > PARTICLES_MAX or n * per * steps > WORK_MAX:
        P.fail(f"{n} rows of {per:,} particles for {steps:,} steps: a call takes at most {ROWS_MAX} rows, "
               f"{PARTICLES_MAX:,} particles and {WORK_MAX:,} particle steps; split the rows over calls")
    nsample = steps // stride + 1
    if n * nsample * per * 12 > P.TRACE_MAX_BYTES:
        P.fail(f"the sampled positions would take {n * nsample * per * 12} bytes, past {P.TRACE_MAX_BYTES}: raise params.stride")
    start = start_positions(s, n)
    cache: dict[str, Any] = {}
    if kernel_dir is not None:
        v = engine.versions()
        cache["key"] = P.cache_key(structure_key(s, n), engine.arch(), v["warp"], v.get("newton", ""), s["engine"])
        cache.update(seed or {})
        cache.update(P.restore_cache(Path(params["kernel_cache"]) if params.get("kernel_cache") else None,
                                     kernel_dir, cache["key"]))
        before = P.cache_files(kernel_dir)
    ran = engine.run(s, start, steps, stride)
    t = np.arange(nsample, dtype=np.float64) * stride * s["dt"]
    positions, final_v = ran["positions"], ran["final_velocities"]
    diverged = ~(np.isfinite(positions[:, -1]).all(axis=(1, 2)) & np.isfinite(final_v).all(axis=(1, 2)))
    rows = reduce_rows(t, positions, final_v, engine.up)
    ids = [f"r{i}" for i in range(n)]
    arrays = {"row_id": np.asarray(ids), "t": t, "positions": positions, "final_velocities": final_v, "diverged": diverged}
    names = ["fluid"]
    doc = P.measures_bytes(names, ids, rows)
    P.OUT.mkdir(exist_ok=True)
    P.write_trace(arrays, P.OUT / "rows.npz")
    (P.OUT / "measures.json").write_bytes(doc)
    output = P.arrays_hash(arrays)
    output.update(doc)
    if kernel_dir is not None:
        compiled = P.cache_files(kernel_dir) - before
        cache["compiled_files"], cache["saved"] = len(compiled), bool(compiled)
        if compiled:
            cache["bytes"] = P.save_cache(kernel_dir, P.OUT / "kernel_cache.tar", cache["key"], compiled)
    report = {"op": "particles.batch", "engine": engine.name, "versions": engine.versions(), "device": ran.get("device", {}),
              "settings": s, "rows": n, "particles_per_row": per, "steps": steps, "stride": stride, "samples": nsample,
              "units": "metres and seconds, z up" if s["engine"] == "mpm" else "the SPH example's own units, y up",
              "diverged_rows": int(diverged.sum()), "cache": cache,
              "timings": {**(ran.get("timings") or {}), "s_call": round(time.perf_counter() - started, 4)},
              "state_hash": P.state_hash(positions[:, -1], final_v), "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def verb_batch(spec: Mapping[str, Any]) -> dict[str, Any]:
    env = dict(os.environ)
    warp, _cuda, seed = P.kernel_dirs(env, Path("kcache").resolve())
    os.environ.update(env)
    engine = NewtonMPM() if spec["params"].get("engine", "mpm") == "mpm" else WarpSPH()
    return simulate(spec, engine, kernel_dir=warp, seed=seed)


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2 or argv[0] != "batch":
        print("usage: particles.py batch <spec json>", file=sys.stderr)
        return 2
    return P.run_verb(lambda: verb_batch(json.loads(argv[1])))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
