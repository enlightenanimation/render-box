"""Batched molecular dynamics: ``chem.py batch <spec>`` (``chem.batch``).

The builder in ``ops_tools.py`` starts it as ``<python> -I chem.py batch <spec>`` in the engine's own GPU interpreter
(OpenMM's or MACE's), with ``cwd`` the call's scratch folder (inputs at their names, ``out/`` made); ``spec`` is
``{params, inputs, room}``. NumPy and the shared pieces of ``physics.py`` (hashes, the kernel cache blob, the image's
baked caches, refusal notes) are imported at the top; OpenMM, PyTorch, TorchSim and MACE by the engine that needs them,
so the contract tests drive this file with a fake engine.

One call runs N rows (replicas) of one molecular system for S steps and samples every row's energies and positions
every ``stride`` steps. A row is the call's start positions with velocities drawn at ``temperature_k`` from the row's
own seed (``seed`` + row index), so rows are independent samples of the same start. Two engines:

- ``openmm``: OpenMM 8.6.1 (MIT, with its CUDA and OpenCL platforms under LGPL) on its CUDA platform, from a serialized
  ``System`` and ``State`` (``openmm.XmlSerializer``: the caller builds the force field, solvent and box), a
  ``LangevinMiddleIntegrator`` at ``temperature_k`` with ``friction_per_ps`` and ``timestep_fs``. Every row is its own
  process and context, at most ``PACK`` at once: on a G4 with MPS (measured 8 Dec 2026) eight 1,000-atom runs gave
  3.8x the throughput of one, where without MPS they gave none. ``deterministic`` (default on) sets OpenMM's
  ``DeterministicForces``, which made two runs of the same seed bit-identical on the G4; without it they were 0.013
  kJ/mol apart after 100 steps. A row whose coordinates become NaN stops there and is a diverged row (a result).
- ``mace``: MACE-MPA-0 medium (MIT weights, ``MACE_WEIGHTS`` in the image) through TorchSim's NVE integrator, every row
  a system of one batched state, from a ``structure`` ASE reads (.xyz, .extxyz, .cif, .pdb, .vasp). cuEquivariance's
  Apache-2.0 layer is on by default (``cueq``): measured 1.8x for one 1,000-atom system and 9.3x for eight, and 32 fit
  in 30 GiB where 8 used 44 GiB without it. NVIDIA's proprietary cuEquivariance kernels are not in the image, so the
  model is converted here with ``conv_fusion=False`` (``Mace.module``) and handed to TorchSim with its own conversion
  off: asked for cuEquivariance, mace-torch 0.3.16+ fuses the convolution, which MACE-MPA-0's irreps refuse without
  those kernels, and falls back to OpenEquivariance, which the image does not carry (the 9 Dec 2026 L4 warm). MACE on
  the GPU is not bit-identical between runs (0.003 eV apart after 100 steps, measured): its report says so and its
  hashes name this run's bytes only. Rows that do not fit in GPU memory fail the call ``PHYSICS_OVERFLOW``.

Kernel caches are the caller's blob as ``physics.batch``'s are: a call that compiled writes ``out/kernel_cache.tar``
(OpenMM: the CUDA driver's JIT cache of its kernels; MACE: Triton's cache), keyed by the system's structure (OpenMM:
every element of the ``System`` and the settings of the system and of each force, not per-particle or per-term
values or the box;
MACE: the elements and their counts), the GPU architecture, the engine's versions and its precision. OpenMM writes some
settings (cutoffs, atom counts) into its kernel source, so a key that matches can still compile some kernels: a cache
only saves time, never changes a result.

Measures, per row (``measures.json``, energies in kJ/mol and lengths in nm for OpenMM, eV and Angstrom for MACE):
potential and total energy at the start and end, the total's drift and largest deviation (a Langevin thermostat moves
it on purpose), the mean and final temperature, the root-mean-square displacement of the atoms from the start, and
``diverged``. Outputs: ``out/rows.npz`` (``row_id``, ``t`` in ps, ``potential`` and ``kinetic`` as [row, sample],
``positions`` as [row, sample, atom, xyz] float32, ``final_positions``, ``final_velocities``, ``diverged``),
``out/measures.json``, ``out/report.json`` and, when the call compiled, ``out/kernel_cache.tar``.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import subprocess
import sys
import sysconfig
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import physics as P  # noqa: E402

ENGINES = ("openmm", "mace")
PACK = 8                                   # OpenMM rows at once (the MPS measurement's eight)
ROWS_MAX = {"openmm": 64, "mace": 64}
WORK_MAX = {"openmm": 400_000_000, "mace": 5_000_000}   # atoms x rows x steps a call
STEPS_MAX = 1_000_000
PRECISIONS = ("single", "mixed", "double")
MACE_WEIGHTS = Path("/opt/tools/models/mace-mpa-0-medium.model")
MACE_WEIGHTS_SHA256 = "75428afe3a1d7d8062e19bcaabd5c433623cabf308242ec9fb493e38604fb638"
STRUCTURES = (".xyz", ".extxyz", ".cif", ".pdb", ".vasp")
R_KJ = 0.0083144626                        # kJ/mol/K
KB_EV = 8.617333262e-5                     # eV/K
UNITS = {"openmm": {"energy": "kJ/mol", "length": "nm", "time": "ps"},
         "mace": {"energy": "eV", "length": "Angstrom", "time": "ps"}}


def rows_of(params: Mapping[str, Any], engine: str) -> list[dict[str, Any]]:
    n = int(params.get("count", 1))
    if not 1 <= n <= ROWS_MAX[engine]:
        P.fail(f"params.count is 1 to {ROWS_MAX[engine]} on {engine}")
    seed = int(params.get("seed", 0))
    return [{"id": f"r{i}", "seed": seed + i} for i in range(n)]


def openmm_structure(system_xml: str) -> str:
    """The System's element tree, every element's tag and attribute names, and the attribute values of the System and
    of each force (a ``Force`` under ``Forces``): per-particle and per-term values (masses, charges, lengths) and the
    box are left out."""
    root = ET.fromstring(system_xml)
    parts: list[Any] = []

    def walk(node: ET.Element, parent: str | None, depth: int) -> None:
        settings = parent is None or parent == "Forces"
        parts.append([depth, node.tag, sorted(node.attrib.items()) if settings else sorted(node.attrib)])
        for child in node:
            walk(child, node.tag, depth + 1)

    walk(root, None, 0)
    return P.hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def reduce_rows(t: np.ndarray, potential: np.ndarray, kinetic: np.ndarray, positions: np.ndarray,
                diverged: np.ndarray, dof: float, kb: float) -> list[dict[str, Any]]:
    out = []
    for i in range(potential.shape[0]):
        if diverged[i]:
            good = int(np.isfinite(potential[i]).sum())
            out.append({"diverged": True, "samples_before": good,
                        "t_diverged": P._f(t[good]) if good < len(t) else None})
            continue
        total = potential[i].astype(np.float64) + kinetic[i]
        temp = 2.0 * kinetic[i].astype(np.float64) / (dof * kb) if dof > 0 else np.full_like(total, np.nan)
        disp = positions[i, -1].astype(np.float64) - positions[i, 0]
        start = abs(total[0]) or 1.0
        out.append({"diverged": False, "potential_start": P._f(potential[i, 0]), "potential_final": P._f(potential[i, -1]),
                    "energy_start": P._f(total[0]), "energy_final": P._f(total[-1]),
                    "energy_drift": P._f(total[-1] - total[0]), "energy_drift_share": P._f((total[-1] - total[0]) / start),
                    "energy_max_deviation": P._f(np.abs(total - total[0]).max()),
                    "temperature_mean_k": P._f(temp.mean()), "temperature_final_k": P._f(temp[-1]),
                    "displacement_rms": P._f(np.sqrt((disp ** 2).sum(axis=1).mean()))})
    return out


def _gpu_arch() -> str:
    try:
        cc = subprocess.run(["nvidia-smi", "--query-gpu=compute_cap", "--format=csv,noheader"], capture_output=True,
                            text=True, timeout=20).stdout.split()[0]
        return "sm_" + cc.replace(".", "")
    except (OSError, IndexError, subprocess.SubprocessError):
        return "unknown"


class OpenMM:
    """OpenMM on CUDA; each row a ``chem.py replica`` process (``replica``), at most ``PACK`` at once."""
    name = "openmm"
    platform = "CUDA"

    def __init__(self) -> None:
        try:
            import openmm  # noqa: PLC0415
        except ImportError:
            P.fail("this image has no OpenMM: chem.batch with engine openmm runs in the GPU image", P.NOT_IN_IMAGE)
        self.openmm = openmm

    def versions(self) -> dict[str, Any]:
        return {"openmm": self.openmm.__version__}

    def arch(self) -> str:
        return _gpu_arch()

    def load(self, params: Mapping[str, Any]) -> dict[str, Any]:
        system_xml = Path(params["system"]).read_text()
        mm = self.openmm
        try:
            system = mm.XmlSerializer.deserialize(system_xml)
            state = mm.XmlSerializer.deserialize(Path(params["state"]).read_text())
        except Exception as e:  # noqa: BLE001 - OpenMM raises its own exception types for a bad document
            P.fail(f"system and state are an OpenMM System and State in XmlSerializer's form: {str(e)[:200]}")
        atoms = system.getNumParticles()
        if len(state.getPositions()) != atoms:
            P.fail(f"the state holds {len(state.getPositions())} positions for a system of {atoms} particles")
        moving = sum(1 for i in range(atoms) if system.getParticleMass(i)._value > 0)
        removes_com = any(type(f).__name__ == "CMMotionRemover" for f in system.getForces())
        return {"atoms": atoms, "dof": 3 * moving - system.getNumConstraints() - (3 if removes_com else 0),
                "structure": openmm_structure(system_xml), "periodic": bool(system.usesPeriodicBoundaryConditions()),
                "forces": sorted({type(f).__name__ for f in system.getForces()}), "kb": R_KJ}

    def run_rows(self, params: Mapping[str, Any], rows: Sequence[Mapping[str, Any]], steps: int, stride: int,
                 facts: Mapping[str, Any]) -> dict[str, Any]:
        common = {"system": str(Path(params["system"]).resolve()), "state": str(Path(params["state"]).resolve()),
                  "steps": steps, "stride": stride, "temperature_k": float(params.get("temperature_k", 300.0)),
                  "friction_per_ps": float(params.get("friction_per_ps", 1.0)),
                  "timestep_fs": float(params.get("timestep_fs", 2.0)), "precision": params.get("precision", "single"),
                  "deterministic": bool(params.get("deterministic", True)), "platform": self.platform}
        folder = Path("replicas").resolve()
        folder.mkdir(exist_ok=True)
        started = time.perf_counter()

        def one(row: Mapping[str, Any]) -> dict[str, Any]:
            job = {**common, "seed": row["seed"], "out": str(folder / f"{row['id']}.npz")}
            done = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), "replica", json.dumps(job)],
                                  capture_output=True, text=True)
            if done.returncode != 0 or not Path(job["out"]).is_file():
                P.fail(f"row {row['id']}'s OpenMM process stopped: {done.stderr.strip()[-300:]}")
            with np.load(job["out"], allow_pickle=False) as z:
                return {k: z[k] for k in z.files}

        with concurrent.futures.ThreadPoolExecutor(max_workers=min(PACK, len(rows))) as pool:
            got = list(pool.map(one, rows))
        stack = {k: np.stack([g[k] for g in got]) for k in ("potential", "kinetic", "positions", "final_positions",
                                                            "final_velocities")}
        stack["diverged"] = np.array([bool(g["diverged"]) for g in got])
        stack["device"] = {"platform": self.platform, "arch": self.arch(), "processes_at_once": min(PACK, len(rows)),
                           "mps": bool(os.environ.get("CUDA_MPS_PIPE_DIRECTORY")) or Path("/tmp/nvidia-mps").exists()}
        stack["timings"] = {"s_rows": round(time.perf_counter() - started, 4),
                            "s_replica_max": max(float(g["s_steps"]) for g in got)}
        return stack


def replica(job: Mapping[str, Any]) -> None:
    """One OpenMM row in its own process: samples every ``stride`` steps into ``job["out"]``."""
    import openmm as mm  # noqa: PLC0415
    import openmm.unit as u  # noqa: PLC0415

    system = mm.XmlSerializer.deserialize(Path(job["system"]).read_text())
    state = mm.XmlSerializer.deserialize(Path(job["state"]).read_text())
    integ = mm.LangevinMiddleIntegrator(job["temperature_k"] * u.kelvin, job["friction_per_ps"] / u.picosecond,
                                        job["timestep_fs"] * u.femtoseconds)
    integ.setRandomNumberSeed(int(job["seed"]))
    platform = mm.Platform.getPlatformByName(job["platform"])
    wanted = {"Precision": job["precision"], "DeterministicForces": "true" if job["deterministic"] else "false"}
    props = {k: v for k, v in wanted.items() if k in platform.getPropertyNames()}
    ctx = mm.Context(system, integ, platform, props)
    if system.usesPeriodicBoundaryConditions():
        ctx.setPeriodicBoxVectors(*state.getPeriodicBoxVectors())
    ctx.setPositions(state.getPositions())
    ctx.setVelocitiesToTemperature(job["temperature_k"] * u.kelvin, int(job["seed"]))
    n, nsample, atoms = 1, int(job["steps"]) // int(job["stride"]) + 1, system.getNumParticles()
    del n
    pot = np.full(nsample, np.nan)
    kin = np.full(nsample, np.nan)
    pos = np.full((nsample, atoms, 3), np.nan, dtype=np.float32)

    def sample(k: int) -> None:
        s = ctx.getState(positions=True, energy=True)
        pot[k] = s.getPotentialEnergy().value_in_unit(u.kilojoule_per_mole)
        kin[k] = s.getKineticEnergy().value_in_unit(u.kilojoule_per_mole)
        pos[k] = s.getPositions(asNumpy=True).value_in_unit(u.nanometer)

    started, diverged = time.perf_counter(), False
    sample(0)
    for k in range(1, nsample):
        try:
            integ.step(int(job["stride"]))
            sample(k)
        except mm.OpenMMException:
            diverged = True
            break
        if not (np.isfinite(pot[k]) and np.isfinite(pos[k]).all()):
            diverged = True
            break
    final = ctx.getState(positions=True, velocities=True)
    fpos = final.getPositions(asNumpy=True).value_in_unit(u.nanometer)
    fvel = final.getVelocities(asNumpy=True).value_in_unit(u.nanometer / u.picosecond)
    np.savez(job["out"], potential=pot, kinetic=kin, positions=pos, final_positions=np.asarray(fpos, np.float64),
             final_velocities=np.asarray(fvel, np.float64), diverged=np.array(diverged),
             s_steps=np.array(time.perf_counter() - started))


class Mace:
    """MACE-MPA-0 through TorchSim, every row a system of one batched state, on the GPU."""
    name = "mace"
    device = "cuda"

    def __init__(self) -> None:
        include = sysconfig.get_paths().get("include") or ""
        if include and Path(include, "Python.h").is_file():
            # Triton compiles a CUDA helper that includes Python.h (the G4 run failed without it on the search path)
            os.environ.setdefault("C_INCLUDE_PATH", include)
        try:
            import torch  # noqa: PLC0415
            import torch_sim  # noqa: PLC0415
            from ase import io as ase_io  # noqa: PLC0415
            from torch_sim.models.mace import MaceModel  # noqa: PLC0415
        except ImportError as e:
            P.fail(f"this image has no MACE set ({e.name}): chem.batch with engine mace runs in the GPU image",
                   P.NOT_IN_IMAGE)
        if not MACE_WEIGHTS.is_file():
            P.fail(f"this image has no MACE-MPA-0 weights at {MACE_WEIGHTS}", P.NOT_IN_IMAGE)
        self.torch, self.ts, self.read, self.MaceModel = torch, torch_sim, ase_io.read, MaceModel

    def versions(self) -> dict[str, Any]:
        from importlib import metadata  # noqa: PLC0415

        found = {}
        for dist in ("torch", "mace-torch", "torch-sim-atomistic", "cuequivariance", "cuequivariance-torch"):
            try:
                found[dist] = metadata.version(dist)
            except metadata.PackageNotFoundError:
                found[dist] = None
        return found

    def arch(self) -> str:
        major, minor = self.torch.cuda.get_device_capability(0)
        return f"sm_{major}{minor}"

    def load(self, params: Mapping[str, Any]) -> dict[str, Any]:
        try:
            atoms = self.read(params["structure"])
        except Exception as e:  # noqa: BLE001 - ASE raises many types for a file it cannot read
            P.fail(f"ASE could not read the structure: {type(e).__name__}: {str(e)[:200]}")
        symbols = atoms.get_chemical_symbols()
        counts = {s: symbols.count(s) for s in sorted(set(symbols))}
        return {"atoms": len(atoms), "dof": 3 * len(atoms), "kb": KB_EV, "ase_atoms": atoms,
                "structure": P.hashlib.sha256(json.dumps([counts, [bool(p) for p in atoms.pbc]]).encode()).hexdigest(),
                "periodic": bool(atoms.pbc.any()), "elements": counts}

    def module(self, device: Any, cueq: bool, dtype: Any) -> Any:
        """The MACE-MPA-0 module TorchSim runs, in the run's ``dtype``: with ``cueq``, cast to it first and then
        converted to cuEquivariance's non-fused Apache layer, MACE's own order (``mace_torchsim``). The weights load as
        float64, and the converter builds every layer's ``math_dtype`` from the source's dtype; its float64 constants
        keep their dtype only through a patch on each tensor, which a copy to the GPU drops, so a later cast to float32
        left float32 constants meeting float64 segments in ``tensordot`` (10 Dec 2026 L4 warm)."""
        model = self.torch.load(str(MACE_WEIGHTS), map_location=device, weights_only=False)
        if not cueq:
            return model
        from mace.cli.convert_e3nn_cueq import run as to_cueq  # noqa: PLC0415

        return to_cueq(model.to(dtype), device=device.type, conv_fusion=False)

    def run_rows(self, params: Mapping[str, Any], rows: Sequence[Mapping[str, Any]], steps: int, stride: int,
                 facts: Mapping[str, Any]) -> dict[str, Any]:
        torch, ts = self.torch, self.ts
        from torch_sim.units import MetalUnits  # noqa: PLC0415

        n, na = len(rows), facts["atoms"]
        dtype = getattr(torch, params.get("dtype", "float32"))
        device = torch.device(self.device)
        t0 = time.perf_counter()
        try:
            model = self.MaceModel(model=self.module(device, bool(params.get("cueq", True)), dtype), device=device,
                                   dtype=dtype, compute_forces=True, compute_stress=False, enable_cueq=False)
            s_model = time.perf_counter() - t0
            state = ts.io.atoms_to_state([facts["ase_atoms"]] * n, device=device, dtype=dtype)
            state.rng = int(rows[0]["seed"])
            md = ts.nve_init(state, model, kT=float(params.get("temperature_k", 300.0)) * MetalUnits.temperature)
            dt = float(params.get("timestep_fs", 1.0)) * 1e-3 * MetalUnits.time
            nsample = steps // stride + 1
            pot, kin = np.full((n, nsample), np.nan), np.full((n, nsample), np.nan)
            pos = np.full((n, nsample, na, 3), np.nan, dtype=np.float32)

            def sample(k: int) -> None:
                pot[:, k] = md.energy.detach().double().cpu().numpy()
                ke = (md.momenta.double() ** 2).sum(-1) / (2.0 * md.masses.double())
                kin[:, k] = ke.reshape(n, na).sum(1).cpu().numpy()
                pos[:, k] = md.positions.detach().reshape(n, na, 3).float().cpu().numpy()

            sample(0)
            t1 = time.perf_counter()
            for k in range(1, nsample):
                for _ in range(stride):
                    md = ts.nve_step(md, model, dt=dt)
                sample(k)
            torch.cuda.synchronize()
            s_steps = time.perf_counter() - t1
            final_v = (md.momenta / md.masses.unsqueeze(-1)).detach().reshape(n, na, 3).double().cpu().numpy()
        except torch.cuda.OutOfMemoryError as e:
            raise P.PhysicsFailure(f"{n} rows of {na} atoms did not fit in GPU memory: send fewer rows a call "
                                   f"({str(e)[:120]})", P.OVERFLOW) from e
        diverged = ~(np.isfinite(pot).all(axis=1) & np.isfinite(pos[:, -1]).all(axis=(1, 2)))
        return {"potential": pot, "kinetic": kin, "positions": pos, "final_positions": pos[:, -1].astype(np.float64),
                "final_velocities": final_v, "diverged": diverged,
                "device": {"name": torch.cuda.get_device_name(0), "arch": self.arch(),
                           "fell_back_to_oeq": bool(getattr(model, "_enable_oeq", False))},
                "timings": {"s_model": round(s_model, 4), "s_steps": round(s_steps, 4)}}


def simulate(spec: Mapping[str, Any], engine: Any, *, kernel_dir: Path | None = None,
             seed: Mapping[str, Any] | None = None) -> dict[str, Any]:
    """One ``chem.batch`` call with ``engine``; writes the outputs, returns the report."""
    started = time.perf_counter()
    params = spec["params"]
    which = params.get("engine", "openmm")
    if which not in ENGINES or engine.name != which:
        P.fail(f"params.engine is one of {', '.join(ENGINES)}")
    if params.get("precision", "single") not in PRECISIONS:
        P.fail(f"params.precision is one of {', '.join(PRECISIONS)}")
    steps = int(params["steps"])
    stride = int(params.get("stride", max(1, steps // 100)))
    if not 1 <= steps <= STEPS_MAX or not 1 <= stride <= steps:
        P.fail(f"params.steps is 1 to {STEPS_MAX:,} and params.stride 1 to params.steps")
    rows = rows_of(params, which)
    facts = engine.load(params)
    n, na, nsample = len(rows), facts["atoms"], steps // stride + 1
    if na * n * steps > WORK_MAX[which]:
        P.fail(f"{n} rows of {na:,} atoms for {steps:,} steps is past {WORK_MAX[which]:,} atom steps a call on "
               f"{which}: split the rows or the steps over calls")
    if n * nsample * na * 12 > P.TRACE_MAX_BYTES:
        P.fail(f"the sampled positions would take {n * nsample * na * 12} bytes, past {P.TRACE_MAX_BYTES}: raise params.stride")
    cache: dict[str, Any] = {}
    if kernel_dir is not None:
        v = engine.versions()
        mode = params.get("precision", "single") if which == "openmm" else params.get("dtype", "float32")
        cache["key"] = P.cache_key(facts["structure"], engine.arch(), json.dumps(v, sort_keys=True),
                                   str(bool(params.get("cueq", True))) if which == "mace" else "", mode)
        cache.update(seed or {})
        cache.update(P.restore_cache(Path(params["kernel_cache"]) if params.get("kernel_cache") else None,
                                     kernel_dir, cache["key"]))
        before = P.cache_files(kernel_dir)
    ran = engine.run_rows(params, rows, steps, stride, facts)
    dt_ps = float(params.get("timestep_fs", 2.0 if which == "openmm" else 1.0)) * 1e-3
    t = np.arange(nsample, dtype=np.float64) * stride * dt_ps
    diverged = np.asarray(ran["diverged"], dtype=bool)
    measured = reduce_rows(t, ran["potential"], ran["kinetic"], ran["positions"], diverged, facts["dof"], facts["kb"])
    ids = [r["id"] for r in rows]
    arrays = {"row_id": np.asarray(ids), "t": t, "potential": np.asarray(ran["potential"], np.float64),
              "kinetic": np.asarray(ran["kinetic"], np.float64), "positions": np.asarray(ran["positions"], np.float32),
              "final_positions": np.asarray(ran["final_positions"], np.float64),
              "final_velocities": np.asarray(ran["final_velocities"], np.float64), "diverged": diverged}
    doc = P.measures_bytes(["md"], ids, measured)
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
    deterministic = which == "openmm" and bool(params.get("deterministic", True))
    report = {"op": "chem.batch", "engine": engine.name, "versions": engine.versions(), "device": ran.get("device", {}),
              "units": UNITS[which], "system": {k: v for k, v in facts.items() if k not in ("ase_atoms", "kb")},
              "rows": n, "steps": steps, "stride": stride, "samples": nsample, "timestep_ps": dt_ps,
              "determinism": ("DeterministicForces: the same seed gives the same bits" if deterministic else
                              "none: rows of the same seed can differ in their last bits between runs"),
              "diverged_rows": int(diverged.sum()), "cache": cache,
              "timings": {**(ran.get("timings") or {}), "s_call": round(time.perf_counter() - started, 4)},
              "state_hash": P.state_hash(arrays["final_positions"], arrays["final_velocities"]),
              "output_hash": output.hexdigest()}
    (P.OUT / "report.json").write_text(json.dumps(report, sort_keys=True, indent=1, default=str))
    return report


def verb_batch(spec: Mapping[str, Any]) -> dict[str, Any]:
    env = dict(os.environ)
    _warp, cuda, seed = P.kernel_dirs(env, Path("kcache").resolve())
    triton = Path(env.get("TRITON_CACHE_DIR") or Path("kcache").resolve() / "triton")
    env["TRITON_CACHE_DIR"] = str(triton)
    triton.mkdir(parents=True, exist_ok=True)
    os.environ.update(env)
    mace = spec["params"].get("engine", "openmm") == "mace"
    engine = Mace() if mace else OpenMM()
    return simulate(spec, engine, kernel_dir=triton if mace else cuda, seed=seed)


def main(argv: Sequence[str]) -> int:
    if len(argv) == 2 and argv[0] == "replica":
        replica(json.loads(argv[1]))
        return 0
    if len(argv) != 2 or argv[0] != "batch":
        print("usage: chem.py batch <spec json>", file=sys.stderr)
        return 2
    return P.run_verb(lambda: verb_batch(json.loads(argv[1])))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
