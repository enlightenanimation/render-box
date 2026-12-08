"""Chemistry on CPU: ``chem_run.py make <spec>`` (``chem.run``) and ``chem_run.py measure <spec>`` (``chem.measure``).

``tool_run.py``'s ``chem_run`` and ``chem_measure`` verbs start this file as ``<python.chem> -I chem_run.py <verb>
<spec>`` with ``cwd`` the call's scratch folder (inputs at their names, ``out/`` made); ``spec`` is ``{params, inputs,
room}``. The chemistry interpreter (``/opt/tools/chem``, ``images/render_cpu.sh``) carries RDKit (BSD-3-Clause),
SELFIES (Apache-2.0), ASE (LGPL-2.1+), tblite (LGPL-3.0+, GFN2-xTB; amd64 only, it has no arm64 wheel), PySCF
(Apache-2.0), Cantera (BSD-3-Clause), pymatgen (MIT), PoseBusters (BSD-3-Clause), spyrmsd (MIT) and MDAnalysis
(LGPL-3.0+), all imported as libraries. Each verb imports what it needs, so the contract tests load this file anywhere.

``make`` has two forms:

- Molecules by name: ``smiles`` or ``selfies`` (1 to ``ROWS_MAX`` strings, one row each) or a ``structure`` file. RDKit
  builds each (hydrogens added), ETKDGv3 embeds ``conformers`` from ``seed`` and MMFF94 keeps the lowest; then, in
  ASE, ``engine`` ``mmff`` (RDKit's MMFF94 as an ASE calculator, the default), ``uff`` or ``xtb`` (GFN2-xTB through
  tblite) relaxes it with BFGS to ``fmax`` (``optimize``, default true), and ``md_steps`` of molecular dynamics follow
  at ``temperature_k``: Langevin with ``friction_per_ps``, or NVE velocity Verlet when it is 0. Each row writes
  ``out/<id>/molecule.sdf`` (the final geometry), ``out/<id>/relax.extxyz`` (every optimiser step) and
  ``out/<id>/traj.extxyz`` (frame n is MD step n x ``stride``). Frames carry ``step``, ``e_pot_ev``, ``charge`` and,
  in MD, ``t_fs``, ``e_kin_ev``, ``temperature_k``, ``target_k`` and ``ensemble``; lengths are Angstrom, energies eV.
- A ``script`` (.py) the call brings, run in this interpreter with the call's inputs beside it, Python's and NumPy's
  global generators seeded from ``seed`` and ``RENDER_SEED`` set. It must write ``out/result.json`` (a JSON object;
  ``chem.measure`` reads ``converged``, ``scf_converged``, ``fmax``, ``energy_ev`` and ``charge`` from it) and may
  write ``out/traj.extxyz`` and any other file under ``out/``.

Both write ``out/result.json`` (``render.chem_result.v1`` for molecules by name) and ``out/report.json`` (the mode,
engine, seed, library versions, every output's sha256 and each trajectory's frames and atoms).

``measure`` grades a run (``chem.measure``) and writes ``out/metrics.json``, a ``studio.report.v1`` envelope whose
checks each carry a named ``code`` when they fail: ``sanitize`` (VALENCE_INVALID), ``posebusters.<test>``
(GEOMETRY_IMPLAUSIBLE: PoseBusters' ``mol`` checks), ``elements_conserved`` (ELEMENTS_NOT_CONSERVED),
``charge_conserved`` (CHARGE_NOT_CONSERVED), ``finite`` (DIVERGED), ``no_atom_clash`` (ATOM_CLASH), ``converged``
(NOT_CONVERGED), ``energy_drift`` (ENERGY_DRIFT), ``reference_rmsd`` (REFERENCE_RMSD_HIGH), ``frame_rmsd``
(RMSD_HIGH), ``structure_match`` (STRUCTURE_MISMATCH), ``spacegroup`` (SPACEGROUP_MISMATCH), and the warnings
``inchi_roundtrip`` (INCHI_MISMATCH), ``bonds_kept`` (BONDS_CHANGED), ``energy_monotonic`` (ENERGY_ROSE),
``temperature`` (TEMPERATURE_OFF) and ``oxidation_balanced`` (CHARGE_UNBALANCED). A check with nothing to read is
``not_applicable`` with its reason; one whose library raised is ``not_measured``, a fail.

A verb that cannot finish prints ``TOOL_FAILED <reason>`` on stderr and exits 1 (``OP_FAILED``).
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Mapping, Sequence

OUT = Path("out")
RESULT_SCHEMA = "render.chem_result.v1"
REPORT_SCHEMA = "render.chem_report.v1"
ENGINES = ("mmff", "uff", "xtb")
ROWS_MAX = 16
#: Atoms a row may hold by engine, and atoms x (optimiser steps + MD steps) a row may cost; the image's runner
#: holds both, because only it knows a SMILES row's atom count.
ATOMS_MAX = {"mmff": 2000, "uff": 2000, "xtb": 500}
WORK_MAX = {"mmff": 20_000_000, "uff": 20_000_000, "xtb": 1_000_000}
STRUCTURES = (".sdf", ".mol", ".xyz", ".extxyz", ".pdb", ".cif", ".vasp")
TRAJECTORIES = (".extxyz", ".xyz", ".dcd")
KCAL_TO_EV = 0.0433641043
PACKAGES = ("rdkit", "selfies", "ase", "tblite", "pyscf", "cantera", "pymatgen", "posebusters", "spyrmsd",
            "MDAnalysis", "numpy")
#: Every check ``measure`` may write, its kind and the code it carries when it fails.
CHECKS = {"sanitize": ("blocker", "VALENCE_INVALID"), "inchi_roundtrip": ("warning", "INCHI_MISMATCH"),
          "posebusters": ("blocker", "GEOMETRY_IMPLAUSIBLE"),
          "elements_conserved": ("blocker", "ELEMENTS_NOT_CONSERVED"),
          "charge_conserved": ("blocker", "CHARGE_NOT_CONSERVED"), "finite": ("blocker", "DIVERGED"),
          "no_atom_clash": ("blocker", "ATOM_CLASH"), "bonds_kept": ("warning", "BONDS_CHANGED"),
          "converged": ("blocker", "NOT_CONVERGED"), "energy_monotonic": ("warning", "ENERGY_ROSE"),
          "energy_drift": ("blocker", "ENERGY_DRIFT"), "temperature": ("warning", "TEMPERATURE_OFF"),
          "reference_rmsd": ("blocker", "REFERENCE_RMSD_HIGH"), "frame_rmsd": ("blocker", "RMSD_HIGH"),
          "structure_match": ("blocker", "STRUCTURE_MISMATCH"), "spacegroup": ("blocker", "SPACEGROUP_MISMATCH"),
          "oxidation_balanced": ("warning", "CHARGE_UNBALANCED")}
#: ``measure``'s thresholds when the call names none.
DEFAULTS = {"min_distance_a": 0.5, "fmax": 0.05, "max_drift_ev_per_atom": 0.01, "max_rmsd_a": 2.0,
            "temperature_tolerance_k": 50.0, "energy_rise_ev": 0.01}
FRAMES_READ_MAX = 2000
#: The neighbour search radius of the clash check in a periodic cell or a large system.
NEIGHBOUR_A = 2.0
SCRIPT_BOOT = ("import os, random, runpy, sys\n"
               "sys.path.insert(0, os.getcwd())\n"
               "seed = int(os.environ['RENDER_SEED'])\n"
               "random.seed(seed)\n"
               "try:\n    import numpy\n    numpy.random.seed(seed)\nexcept ImportError:\n    pass\n"
               "sys.argv = [sys.argv[1]]\n"
               "runpy.run_path(sys.argv[0], run_name='__main__')\n")


class ChemFailure(Exception):
    """The call cannot finish: ``OP_FAILED`` with the reason."""


def fail(reason: str) -> None:
    raise ChemFailure(reason)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def versions() -> dict[str, str | None]:
    import importlib.metadata as md
    found = {}
    for name in PACKAGES:
        try:
            found[name] = md.version(name)
        except md.PackageNotFoundError:
            found[name] = None
    return found


def _run_record() -> Any:
    path = Path(__file__).resolve().parents[1] / "run_record.py"
    spec = importlib.util.spec_from_file_location("run_record", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# -- molecules: RDKit, then ASE ----------------------------------------------------------------------------------

def molecules_of(params: Mapping[str, Any]) -> list[dict[str, Any]]:
    """The call's rows: ``{id, given, kind}`` for each SMILES or SELFIES string, or the one ``structure`` file."""
    named = [k for k in ("smiles", "selfies", "structure", "script") if k in params]
    if len(named) != 1:
        fail("name one of params.smiles, params.selfies, params.structure or params.script")
    key = named[0]
    if key == "script":
        return []
    if key == "structure":
        return [{"id": "r0", "given": params["structure"], "kind": "structure"}]
    values = params[key]
    if not isinstance(values, list) or not 1 <= len(values) <= ROWS_MAX:
        fail(f"params.{key} lists 1 to {ROWS_MAX} molecules")
    return [{"id": f"r{i}", "given": v, "kind": key} for i, v in enumerate(values)]


def rdkit_mol(row: Mapping[str, Any], charge: int | None) -> Any:
    """The row's RDKit molecule with explicit hydrogens, sanitised; a structure file's own geometry is its conformer."""
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds
    given = row["given"]
    if row["kind"] == "selfies":
        import selfies
        try:
            smiles = selfies.decoder(given)
        except Exception as error:  # selfies raises its own DecoderError
            fail(f"SELFIES {given[:80]!r} does not decode: {error}")
        mol = Chem.MolFromSmiles(smiles)
    elif row["kind"] == "smiles":
        mol = Chem.MolFromSmiles(given)
    else:
        suffix = Path(given).suffix.lower()
        if suffix in (".sdf", ".mol"):
            supplier = Chem.SDMolSupplier(given, removeHs=False)
            mol = next(iter(supplier), None)
        elif suffix == ".pdb":
            mol = Chem.MolFromPDBFile(given, removeHs=False)
        elif suffix in (".xyz", ".extxyz"):
            atoms = read_frames(Path(given))[-1]
            mol = Chem.MolFromXYZBlock(xyz_block(atoms))
            if mol is not None:
                try:
                    rdDetermineBonds.DetermineBonds(mol, charge=int(charge or 0))
                except Exception as error:  # RDKit raises ValueError when no bond orders fit the charge
                    fail(f"{given}: no bonds fit its atoms at charge {charge or 0}: {error}")
        else:
            fail(f"params.structure is one of {', '.join(STRUCTURES[:5])} for a molecule; a crystal (.cif, .vasp) "
                 "runs as a script with pymatgen and ASE")
        return mol if mol is not None else fail(f"{given} does not read as a molecule")
    if mol is None:
        fail(f"{row['kind'].upper()} {given[:80]!r} does not parse into a valid molecule (RDKit's message is above)")
    return Chem.AddHs(mol)


def xyz_block(atoms: Any) -> str:
    lines = [str(len(atoms)), ""]
    lines += [f"{s} {x:.8f} {y:.8f} {z:.8f}" for s, (x, y, z) in zip(atoms.get_chemical_symbols(), atoms.positions)]
    return "\n".join(lines) + "\n"


def embed(mol: Any, conformers: int, seed: int) -> int:
    """ETKDGv3 conformers from ``seed``, MMFF94 (UFF where MMFF has no parameters) on each; the lowest one's id."""
    from rdkit.Chem import AllChem
    if mol.GetNumConformers() and not any(c.Is3D() is False for c in mol.GetConformers()):
        return mol.GetConformer().GetId()
    params = AllChem.ETKDGv3()
    params.randomSeed = int(seed)
    ids = list(AllChem.EmbedMultipleConfs(mol, numConfs=int(conformers), params=params))
    if not ids:
        params.useRandomCoords = True
        ids = list(AllChem.EmbedMultipleConfs(mol, numConfs=int(conformers), params=params))
    if not ids:
        fail("RDKit could not embed the molecule in 3D (ETKDGv3, then from random coordinates)")
    if AllChem.MMFFHasAllMoleculeParams(mol):
        energies = [e for _, e in AllChem.MMFFOptimizeMoleculeConfs(mol, maxIters=2000)]
    else:
        energies = [e for _, e in AllChem.UFFOptimizeMoleculeConfs(mol, maxIters=2000)]
    return ids[min(range(len(ids)), key=lambda i: (energies[i], i))]


def force_field_calculator(mol: Any, engine: str) -> Any:
    """RDKit's MMFF94 or UFF for this molecule as an ASE calculator (eV and eV/Angstrom); atoms keep RDKit's order."""
    import numpy as np
    from ase.calculators.calculator import Calculator, all_changes
    from rdkit.Chem import AllChem
    if engine == "mmff":
        if not AllChem.MMFFHasAllMoleculeParams(mol):
            fail("MMFF94 has no parameters for every atom of this molecule: use engine uff or xtb")
        field = AllChem.MMFFGetMoleculeForceField(mol, AllChem.MMFFGetMoleculeProperties(mol))
    else:
        if not AllChem.UFFHasAllMoleculeParams(mol):
            fail("UFF has no parameters for every atom of this molecule: use engine xtb")
        field = AllChem.UFFGetMoleculeForceField(mol)

    class RDKitForceField(Calculator):
        implemented_properties = ["energy", "forces"]

        def calculate(self, atoms=None, properties=("energy",), system_changes=all_changes):
            Calculator.calculate(self, atoms, properties, system_changes)
            flat = [float(v) for v in self.atoms.positions.reshape(-1)]
            self.results = {"energy": field.CalcEnergy(flat) * KCAL_TO_EV,
                            "forces": -np.asarray(field.CalcGrad(flat)).reshape(-1, 3) * KCAL_TO_EV}

    return RDKitForceField()


def calculator(engine: str, mol: Any, charge: int) -> Any:
    if engine in ("mmff", "uff"):
        return force_field_calculator(mol, engine)
    try:
        from tblite.ase import TBLite
    except ImportError:
        fail("this image has no tblite (GFN2-xTB): engine xtb runs on amd64 images; use engine mmff or uff")
    return TBLite(method="GFN2-xTB", charge=float(charge), verbosity=0)


def frame(atoms: Any, **info: Any) -> Any:
    copy = atoms.copy()
    copy.calc = None
    copy.set_constraint()
    copy.info.update({k: v for k, v in info.items() if v is not None})
    return copy


def relax(atoms: Any, fmax: float, steps: int, charge: int) -> tuple[list[Any], dict[str, Any]]:
    """BFGS to ``fmax`` in at most ``steps``: every step's frame and the outcome."""
    import numpy as np
    from ase.optimize import BFGS
    frames: list[Any] = []

    def keep() -> None:
        forces = atoms.get_forces()
        frames.append(frame(atoms, step=len(frames), e_pot_ev=float(atoms.get_potential_energy()),
                            fmax=float(np.sqrt((forces ** 2).sum(axis=1)).max()), charge=charge))
    optimizer = BFGS(atoms, logfile=None)
    optimizer.attach(keep, interval=1)
    optimizer.run(fmax=fmax, steps=steps)
    reached = frames[-1].info["fmax"] if frames else float("nan")
    return frames, {"converged": bool(reached <= fmax), "steps": len(frames) - 1, "fmax": reached,
                    "fmax_target": fmax, "energy_first_ev": frames[0].info["e_pot_ev"] if frames else None,
                    "energy_ev": frames[-1].info["e_pot_ev"] if frames else None}


def dynamics(atoms: Any, params: Mapping[str, Any], seed: int, charge: int) -> tuple[list[Any], dict[str, Any]]:
    """``md_steps`` of Langevin (``friction_per_ps`` > 0) or NVE velocity Verlet, a frame every ``stride`` steps."""
    import numpy as np
    from ase import units
    from ase.md.langevin import Langevin
    from ase.constraints import FixCom
    from ase.md.velocitydistribution import Stationary, ZeroRotation, thermalize_momenta
    from ase.md.verlet import VelocityVerlet
    steps = int(params["md_steps"])
    stride = int(params.get("stride") or max(1, steps // 100))
    dt_fs = float(params.get("timestep_fs", 0.5))
    target = float(params.get("temperature_k", 300.0))
    friction = float(params.get("friction_per_ps", 1.0))
    rng = np.random.default_rng(seed)
    thermalize_momenta(atoms, temperature_K=target, rng=rng)
    Stationary(atoms)
    ZeroRotation(atoms)
    ensemble = "nvt" if friction > 0 else "nve"
    if ensemble == "nvt":
        atoms.set_constraint(FixCom())   # ASE 3.28's way to hold the centre of mass under Langevin
        md = Langevin(atoms, dt_fs * units.fs, temperature_K=target, friction=friction / (1000 * units.fs),
                      fixcm=False, rng=rng, logfile=None)
    else:
        md = VelocityVerlet(atoms, dt_fs * units.fs, logfile=None)
    frames: list[Any] = []

    def keep() -> None:
        step = md.nsteps
        frames.append(frame(atoms, step=step, t_fs=round(step * dt_fs, 6), e_pot_ev=float(atoms.get_potential_energy()),
                            e_kin_ev=float(atoms.get_kinetic_energy()), temperature_k=float(atoms.get_temperature()),
                            target_k=target, ensemble=ensemble, charge=charge))
    md.attach(keep, interval=stride)
    md.run(steps)
    totals = [f.info["e_pot_ev"] + f.info["e_kin_ev"] for f in frames]
    temps = [f.info["temperature_k"] for f in frames]
    return frames, {"steps": steps, "stride": stride, "timestep_fs": dt_fs, "ensemble": ensemble,
                    "temperature_k": target, "friction_per_ps": friction, "frames": len(frames),
                    "temperature_mean_k": float(np.mean(temps)), "temperature_std_k": float(np.std(temps)),
                    "total_drift_ev_per_atom": (totals[-1] - totals[0]) / len(atoms) if frames else None}


def write_extxyz(path: Path, frames: Sequence[Any]) -> None:
    from ase.io import write
    path.parent.mkdir(parents=True, exist_ok=True)
    write(str(path), list(frames), format="extxyz")


def run_row(row: dict[str, Any], params: Mapping[str, Any], seed: int) -> dict[str, Any]:
    from ase import Atoms
    from rdkit import Chem
    engine = params.get("engine", "mmff")
    mol = rdkit_mol(row, params.get("charge"))
    charge = int(params["charge"]) if "charge" in params else Chem.GetFormalCharge(mol)
    cid = embed(mol, int(params.get("conformers", 1)), seed)
    conf = mol.GetConformer(cid)
    atoms = Atoms([a.GetSymbol() for a in mol.GetAtoms()],
                  positions=[list(conf.GetAtomPosition(i)) for i in range(mol.GetNumAtoms())])
    if len(atoms) > ATOMS_MAX[engine]:
        fail(f"{row['id']} has {len(atoms)} atoms; engine {engine} takes at most {ATOMS_MAX[engine]}")
    work = len(atoms) * (int(params.get("md_steps", 0)) + int(params.get("max_steps", 500)))
    if work > WORK_MAX[engine]:
        fail(f"{row['id']}: {len(atoms)} atoms x {params.get('md_steps', 0)} MD and {params.get('max_steps', 500)} relax "
             f"steps is {work} atom-steps; engine {engine} takes at most {WORK_MAX[engine]} in one call")
    atoms.calc = calculator(engine, mol, charge)
    folder = OUT / row["id"]
    folder.mkdir(parents=True, exist_ok=True)
    out = {"id": row["id"], row["kind"]: row["given"], "engine": engine, "charge": charge, "atoms": len(atoms),
           "formula": atoms.get_chemical_formula(), "smiles": Chem.MolToSmiles(Chem.RemoveHs(mol)),
           "conformer": cid, "files": {}}
    if params.get("optimize", True):
        frames, out["relax"] = relax(atoms, float(params.get("fmax", 0.05)), int(params.get("max_steps", 500)), charge)
        write_extxyz(folder / "relax.extxyz", frames)
        out["files"]["relax"] = f"{row['id']}/relax.extxyz"
    else:
        out["energy_ev"] = float(atoms.get_potential_energy())
    if int(params.get("md_steps", 0)) > 0:
        frames, out["md"] = dynamics(atoms, params, seed, charge)
        write_extxyz(folder / "traj.extxyz", frames)
        out["files"]["trajectory"] = f"{row['id']}/traj.extxyz"
    for i in range(len(atoms)):
        conf.SetAtomPosition(i, [float(v) for v in atoms.positions[i]])
    writer = Chem.SDWriter(str(folder / "molecule.sdf"))
    mol.SetProp("_Name", row["id"])
    writer.write(mol, confId=cid)
    writer.close()
    out["files"]["structure"] = f"{row['id']}/molecule.sdf"
    return out


def run_script(params: Mapping[str, Any], seed: int) -> dict[str, Any]:
    """The call's script in this interpreter; its ``out/result.json`` must be a JSON object."""
    script = params["script"]
    env = {**os.environ, "RENDER_SEED": str(seed), "MPLBACKEND": "Agg",
           "PYSCF_TMPDIR": os.environ.get("TMPDIR", "/tmp")}
    print(f"$ {sys.executable} -I -c <seeded runpy> {script}", flush=True)
    done = subprocess.run([sys.executable, "-I", "-c", SCRIPT_BOOT, script], stdin=subprocess.DEVNULL, env=env)
    if done.returncode != 0:
        fail(f"the script exited {done.returncode} (its traceback is above)")
    result = OUT / "result.json"
    try:
        doc = json.loads(result.read_text())
    except (OSError, ValueError) as error:
        fail(f"the script wrote no out/result.json that reads as JSON: {error}")
    if not isinstance(doc, dict):
        fail("out/result.json is a JSON object")
    return doc


def verb_make(spec: Mapping[str, Any]) -> dict[str, Any]:
    params = dict(spec.get("params") or {})
    seed = int(params.get("seed", 0))
    started = time.monotonic()
    OUT.mkdir(exist_ok=True)
    if "script" in params:
        molecules_of(params)   # one form only
        mode, engine, result = "script", "script", run_script(params, seed)
    else:
        rows = molecules_of(params)
        engine = params.get("engine", "mmff")
        if engine not in ENGINES:
            fail(f"params.engine is one of {', '.join(ENGINES)}")
        result = {"schema": RESULT_SCHEMA, "engine": engine, "seed": seed,
                  "rows": [run_row(row, params, seed) for row in rows]}
        result["converged"] = all(r.get("relax", {}).get("converged", True) for r in result["rows"])
        (OUT / "result.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
        mode = "molecules"
    report = {"schema": REPORT_SCHEMA, "mode": mode, "engine": engine, "seed": seed, "versions": versions(),
              "seconds": round(time.monotonic() - started, 3), "outputs": {}, "trajectories": {}}
    for path in sorted(p for p in OUT.rglob("*") if p.is_file() and p.name != "report.json"):
        rel = path.relative_to(OUT).as_posix()
        report["outputs"][rel] = sha256(path)
        if path.suffix == ".extxyz":
            try:
                frames = read_frames(path)
            except ChemFailure as error:
                fail(f"out/{rel} does not read as extended XYZ: {error}")
            report["trajectories"][rel] = {"frames": len(frames), "atoms": len(frames[0]) if frames else 0}
    (OUT / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return report


# -- reading what a run wrote ----------------------------------------------------------------------------------

def read_frames(path: Path, topology: Path | None = None) -> list[Any]:
    """Every frame of an extended XYZ or XYZ file (ASE), or a DCD with its PDB topology (MDAnalysis), as ASE atoms;
    at most ``FRAMES_READ_MAX``, evenly spaced, the last always kept."""
    from ase import Atoms
    from ase.io import read
    try:
        if path.suffix.lower() == ".dcd":
            if topology is None:
                fail("a .dcd trajectory needs params.topology, its .pdb")
            import MDAnalysis
            universe = MDAnalysis.Universe(str(topology), str(path))
            symbols = [_element(a) for a in universe.atoms]
            frames = [Atoms(symbols, positions=ts.positions.copy()) for ts in universe.trajectory]
        else:
            frames = read(str(path), index=":")
    except ChemFailure:
        raise
    except Exception as error:  # ASE and MDAnalysis raise many kinds for a file they cannot read
        fail(f"{path.name}: {type(error).__name__}: {error}"[:400])
    if not frames:
        fail(f"{path.name} holds no frames")
    if len(frames) > FRAMES_READ_MAX:
        keep = sorted({round(i * (len(frames) - 1) / (FRAMES_READ_MAX - 1)) for i in range(FRAMES_READ_MAX)})
        frames = [frames[i] for i in keep]
    return frames


def _element(atom: Any) -> str:
    element = getattr(atom, "element", "") or re.sub(r"[^A-Za-z]", "", atom.name)[:1]
    return element.capitalize()


def info_number(atoms: Any, key: str) -> float | None:
    value = atoms.info.get(key)
    if value is None and key == "e_pot_ev" and atoms.calc is not None:
        value = atoms.calc.results.get("energy")
    try:
        return None if value is None else float(value)
    except (TypeError, ValueError):
        return None


def periodic(atoms: Any) -> bool:
    return bool(any(atoms.pbc)) and float(atoms.cell.volume) > 1e-6


def molecule_from_atoms(atoms: Any, charge: int) -> Any:
    """An RDKit molecule for ASE atoms, its bonds and orders found from geometry at ``charge``; ValueError when none
    fit."""
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds
    mol = Chem.MolFromXYZBlock(xyz_block(atoms))
    if mol is None:
        raise ValueError("the coordinates do not read as XYZ")
    rdDetermineBonds.DetermineBonds(mol, charge=int(charge))
    return mol


def connectivity(atoms: Any) -> set[tuple[int, int]]:
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds
    mol = Chem.MolFromXYZBlock(xyz_block(atoms))
    rdDetermineBonds.DetermineConnectivity(mol)
    return {tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in mol.GetBonds()}


# -- measure -----------------------------------------------------------------------------------------------------

class Report:
    """The checks of one measure, through ``run_record.check``, each carrying its ``code`` when it fails."""

    def __init__(self, rr: Any) -> None:
        self.rr, self.checks = rr, []

    def add(self, cid: str, ok: bool | None, value: Any, limit: Any, *, tool: str, reason: str | None = None,
            where: Sequence[Mapping] = ()) -> None:
        kind, code = CHECKS[cid.split(".")[0]]
        status = "not_applicable" if ok is None else ("pass" if ok else "fail")
        row = self.rr.check(cid, kind, status, value, limit, tool=tool, where=where, reason=reason)
        if status == "fail":
            row["code"] = code
        self.checks.append(row)

    def skip(self, cid: str, reason: str, tool: str) -> None:
        self.add(cid, None, None, None, tool=tool, reason=reason)

    def unmeasured(self, cid: str, error: Exception, tool: str, limit: Any = None) -> None:
        kind, code = CHECKS[cid.split(".")[0]]
        row = self.rr.not_measured(cid, kind, limit, tool=tool, reason=f"{type(error).__name__}: {error}"[:300])
        row["code"] = code
        self.checks.append(row)


def result_row(doc: Mapping[str, Any] | None, row: str | None) -> dict[str, Any]:
    """The part of a ``result.json`` the measure reads: the named row of a molecules run, or the script's whole
    object."""
    if not doc:
        return {}
    rows = doc.get("rows")
    if isinstance(rows, list) and rows:
        wanted = row or (rows[0].get("id") if len(rows) == 1 else None)
        if wanted is None:
            fail("the result names several rows: say which with params.row")
        found = [r for r in rows if isinstance(r, Mapping) and r.get("id") == wanted]
        if not found:
            fail(f"the result has no row {wanted}")
        return dict(found[0])
    return dict(doc)


def structure_frames(path: Path) -> list[Any]:
    """A structure file's atoms: ASE reads every form here, a crystal's cell and periodicity included."""
    if path.suffix.lower() in (".sdf", ".mol"):
        from ase import Atoms
        from rdkit import Chem
        mol = next(iter(Chem.SDMolSupplier(str(path), removeHs=False, sanitize=False)), None)
        if mol is None or not mol.GetNumConformers():
            fail(f"{path.name} does not read as a molecule with coordinates")
        conf = mol.GetConformer()
        return [Atoms([a.GetSymbol() for a in mol.GetAtoms()],
                      positions=[list(conf.GetAtomPosition(i)) for i in range(mol.GetNumAtoms())])]
    if path.suffix.lower() == ".vasp":
        from ase.io import read
        return [read(str(path), format="vasp")]
    return read_frames(path)


def verb_measure(spec: Mapping[str, Any]) -> dict[str, Any]:
    import numpy as np
    params = dict(spec.get("params") or {})
    rr = _run_record()
    report = Report(rr)
    thresholds = {k: float(params.get(k, v)) for k, v in DEFAULTS.items()}
    for k in ("charge", "spacegroup"):
        if k in params:
            thresholds[k] = params[k]
    inputs: dict[str, str] = {}
    for key in ("structure", "trajectory", "topology", "reference", "result"):
        if key in params:
            inputs[params[key]] = sha256(Path(params[key]))
    if "structure" not in params and "trajectory" not in params:
        fail("name params.structure or params.trajectory (or both)")
    result = {}
    if "result" in params:
        try:
            result = result_row(json.loads(Path(params["result"]).read_text()), params.get("row"))
        except ValueError as error:
            fail(f"params.result does not read as JSON: {error}")
    frames = read_frames(Path(params["trajectory"]), Path(params["topology"]) if "topology" in params else None) \
        if "trajectory" in params else []
    structure = structure_frames(Path(params["structure"]))[-1] if "structure" in params else frames[-1]
    sdf_mol = _sdf_molecule(Path(params["structure"])) if params.get("structure", "").lower().endswith((".sdf", ".mol")) \
        else None
    charge = params.get("charge", result.get("charge"))
    if charge is None and sdf_mol is not None:
        from rdkit import Chem
        charge = Chem.GetFormalCharge(sdf_mol)
    crystal = periodic(structure)
    readings: dict[str, Any] = {"atoms": len(structure), "formula": structure.get_chemical_formula(),
                                "frames": len(frames), "periodic": crystal, "charge": charge}
    all_frames = frames or [structure]

    # every frame: finite, the same elements, the same charge, no two atoms closer than min_distance_a
    finite = [i for i, f in enumerate(all_frames) if not np.isfinite(f.positions).all()]
    report.add("finite", not finite, len(finite), 0, tool="numpy",
               where=[{"frame": i} for i in finite[:20]], reason="a frame's coordinates are not finite" if finite else None)
    counts = [sorted(f.symbols.formula.count().items()) for f in all_frames]
    if "structure" in params and frames:
        counts.insert(0, sorted(structure.symbols.formula.count().items()))
    changed = [i for i, c in enumerate(counts) if c != counts[0]]
    report.add("elements_conserved", not changed, len(changed), 0, tool="ase",
               where=[{"frame": i} for i in changed[:20]])
    frame_charges = [info_number(f, "charge") for f in frames]
    if charge is None and not any(c is not None for c in frame_charges):
        report.skip("charge_conserved", "no charge is named by the call, the result or the frames", "ase")
    else:
        expected = charge if charge is not None else next(c for c in frame_charges if c is not None)
        off = [i for i, c in enumerate(frame_charges) if c is not None and abs(c - float(expected)) > 1e-6]
        if sdf_mol is not None and charge is not None:
            from rdkit import Chem
            if Chem.GetFormalCharge(sdf_mol) != int(charge):
                off.insert(0, -1)
        report.add("charge_conserved", not off, len(off), expected, tool="ase",
                   where=[{"frame": i} for i in off[:20] if i >= 0])
    if finite:
        report.skip("no_atom_clash", "a frame is not finite (see finite)", "ase")
    else:
        closest, at = _closest(all_frames)
        readings["min_distance_a"] = closest
        report.add("no_atom_clash", closest is None or closest >= thresholds["min_distance_a"], closest,
                   thresholds["min_distance_a"], tool="ase", where=[{"frame": at}] if at is not None else [],
                   reason=f"no two atoms within {NEIGHBOUR_A} Angstrom" if closest is None else None)

    # the molecule: sanitised, InChI round trip, PoseBusters' mol checks, bonds kept over the trajectory
    mol = None
    if crystal:
        for cid in ("sanitize", "inchi_roundtrip", "posebusters", "bonds_kept"):
            report.skip(cid, "the structure is periodic (a crystal): the molecule checks do not apply", "rdkit")
    else:
        mol = _molecule_checks(report, structure, sdf_mol, int(charge or 0))
        if len(frames) > 1 and not finite:
            try:
                first, last = connectivity(frames[0]), connectivity(frames[-1])
                report.add("bonds_kept", first == last, len(first ^ last), 0, tool="rdkit",
                           where=[{"frame": len(frames) - 1}] if first != last else [])
            except Exception as error:  # RDKit's connectivity perception raises on odd geometry
                report.unmeasured("bonds_kept", error, "rdkit", 0)
        else:
            report.skip("bonds_kept", "no trajectory of more than one frame", "rdkit")

    # energies: the optimiser's convergence and path, MD drift and temperature
    _energy_checks(report, frames, result, thresholds, readings)

    # structures against a reference, and frames against the first
    _rmsd_checks(report, structure, mol, frames, params, thresholds, readings, crystal)
    _crystal_checks(report, structure, params, readings, crystal)

    doc = rr.metrics_doc("chem.measure", inputs=inputs, thresholds=thresholds, checks=report.checks,
                         code_digest=sha256(Path(__file__)), kind="chem_measure",
                         extra={"readings": readings, "versions": versions()})
    OUT.mkdir(exist_ok=True)
    text = json.dumps(doc, sort_keys=True, indent=1, default=float) + "\n"
    (OUT / "metrics.json").write_text(text)
    return doc


def _sdf_molecule(path: Path) -> Any:
    from rdkit import Chem
    return next(iter(Chem.SDMolSupplier(str(path), removeHs=False, sanitize=False)), None)


def _closest(frames: Sequence[Any]) -> tuple[float | None, int | None]:
    """The shortest distance between two atoms over the frames (minimum image in a periodic cell), and its frame."""
    import numpy as np
    from ase.neighborlist import neighbor_list
    best, at = None, None
    for i, atoms in enumerate(frames):
        if len(atoms) < 2:
            continue
        if periodic(atoms) or len(atoms) > 400:
            d = neighbor_list("d", atoms, NEIGHBOUR_A)
            value = float(d.min()) if len(d) else None
        else:
            dist = atoms.get_all_distances()
            value = float(dist[np.triu_indices(len(atoms), 1)].min())
        if value is not None and (best is None or value < best):
            best, at = value, i
    return (None if best is None else round(best, 4)), at


def _molecule_checks(report: Report, structure: Any, sdf_mol: Any, charge: int) -> Any:
    from rdkit import Chem
    try:
        mol = Chem.Mol(sdf_mol) if sdf_mol is not None else molecule_from_atoms(structure, charge)
        problems = Chem.DetectChemistryProblems(mol)
        if problems:
            report.add("sanitize", False, [p.Message() for p in problems][:10], "no problems", tool="rdkit")
            mol = None
        else:
            Chem.SanitizeMol(mol)
            report.add("sanitize", True, [], "no problems", tool="rdkit")
    except Exception as error:  # DetermineBonds raises ValueError when no bond orders fit; sanitising raises its own
        report.add("sanitize", False, f"{type(error).__name__}: {error}"[:300], "no problems", tool="rdkit",
                   reason="no valid bonds and valences fit the structure")
        mol = None
    if mol is None:
        report.skip("inchi_roundtrip", "the molecule does not sanitise (see sanitize)", "rdkit")
        report.skip("posebusters", "the molecule does not sanitise (see sanitize)", "posebusters")
        return None
    try:
        inchi = Chem.MolToInchi(mol)
        back = Chem.MolFromInchi(inchi) if inchi else None
        again = Chem.MolToInchi(back) if back is not None else ""
        report.add("inchi_roundtrip", bool(inchi) and inchi == again, again or None, inchi or "an InChI", tool="rdkit")
    except Exception as error:  # an RDKit built without InChI raises
        report.unmeasured("inchi_roundtrip", error, "rdkit")
    try:
        from posebusters import PoseBusters
        table = PoseBusters(config="mol").bust([mol], None, None, full_report=False)
        for column in table.columns:
            value = table[column].iloc[0]
            if type(value).__name__ in ("bool", "bool_"):
                report.add(f"posebusters.{_slug(column)}", bool(value), bool(value), True, tool="posebusters")
    except Exception as error:  # PoseBusters raises on molecules it cannot load
        report.unmeasured("posebusters", error, "posebusters", True)
    return mol


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", str(text).lower()).strip("_")


def _energy_checks(report: Report, frames: Sequence[Any], result: Mapping[str, Any], thresholds: Mapping[str, Any],
                   readings: dict[str, Any]) -> None:
    relax_frames = [f for f in frames if "fmax" in f.info]
    md_frames = [f for f in frames if "t_fs" in f.info]
    relaxed = result.get("relax") if isinstance(result.get("relax"), Mapping) else {}
    said = [result[k] for k in ("converged", "scf_converged") if isinstance(result.get(k), bool)]
    if isinstance(relaxed.get("converged"), bool):
        said.append(relaxed["converged"])
    fmax = relaxed.get("fmax", result.get("fmax"))
    if relax_frames:
        fmax = info_number(relax_frames[-1], "fmax")
    if said or fmax is not None:
        within = fmax is None or float(fmax) <= thresholds["fmax"]
        report.add("converged", all(said) and within, {"said": said, "fmax": fmax}, {"fmax": thresholds["fmax"]},
                   tool="ase")
    else:
        report.skip("converged", "no convergence flag or final fmax in the result or the frames", "ase")
    energies = [info_number(f, "e_pot_ev") for f in relax_frames]
    if len(energies) > 1 and all(e is not None for e in energies):
        rises = [i for i in range(1, len(energies)) if energies[i] - energies[i - 1] > thresholds["energy_rise_ev"]]
        readings["relax_energy_ev"] = [energies[0], energies[-1]]
        report.add("energy_monotonic", not rises and energies[-1] <= energies[0], len(rises),
                   thresholds["energy_rise_ev"], tool="ase", where=[{"frame": i} for i in rises[:20]])
    else:
        report.skip("energy_monotonic", "no optimiser frames with energies (frames with fmax)", "ase")
    totals = [(info_number(f, "e_pot_ev"), info_number(f, "e_kin_ev")) for f in md_frames]
    totals = [p + k for p, k in totals if p is not None and k is not None]
    ensemble = {str(f.info.get("ensemble")) for f in md_frames}
    if len(totals) > 1 and ensemble == {"nve"}:
        drift = (totals[-1] - totals[0]) / len(md_frames[0])
        largest = max(abs(t - totals[0]) for t in totals) / len(md_frames[0])
        readings["energy_drift_ev_per_atom"] = {"end": drift, "largest": largest}
        report.add("energy_drift", largest <= thresholds["max_drift_ev_per_atom"], round(largest, 8),
                   thresholds["max_drift_ev_per_atom"], tool="ase")
    else:
        report.skip("energy_drift", "no NVE frames with potential and kinetic energy (a thermostat moves the total "
                                    "on purpose)", "ase")
    temps = [info_number(f, "temperature_k") for f in md_frames]
    target = info_number(md_frames[0], "target_k") if md_frames and ensemble == {"nvt"} else None
    temps = [t for t in temps if t is not None]
    if target is not None and len(temps) >= 10:
        settled = temps[len(temps) // 5:]
        mean = sum(settled) / len(settled)
        readings["temperature_mean_k"] = mean
        report.add("temperature", abs(mean - target) <= thresholds["temperature_tolerance_k"], round(mean, 3),
                   {"target_k": target, "tolerance_k": thresholds["temperature_tolerance_k"]}, tool="ase")
    else:
        report.skip("temperature", "fewer than 10 thermostatted (nvt) MD frames with a target temperature", "ase")


def _heavy(atoms: Any) -> list[int]:
    return [i for i, z in enumerate(atoms.numbers) if z != 1]


def _rmsd_checks(report: Report, structure: Any, mol: Any, frames: Sequence[Any], params: Mapping[str, Any],
                 thresholds: Mapping[str, Any], readings: dict[str, Any], crystal: bool) -> None:
    import numpy as np
    if "reference" in params and not crystal:
        try:
            from rdkit import Chem
            from spyrmsd import rmsd
            ref_path = Path(params["reference"])
            ref_mol = _sdf_molecule(ref_path) if ref_path.suffix.lower() in (".sdf", ".mol") else \
                molecule_from_atoms(structure_frames(ref_path)[-1], int(params.get("charge", 0)))
            mol = mol if mol is not None else molecule_from_atoms(structure, int(params.get("charge", 0)))
            pair = []
            for m in (ref_mol, mol):
                heavy = Chem.RemoveHs(m, sanitize=False)
                pair.append((heavy.GetConformer().GetPositions(), np.array([a.GetAtomicNum() for a in heavy.GetAtoms()]),
                             Chem.GetAdjacencyMatrix(heavy)))
            value = float(rmsd.symmrmsd(pair[0][0], pair[1][0], pair[0][1], pair[1][1], pair[0][2], pair[1][2],
                                        center=True, minimize=True))
            readings["reference_rmsd_a"] = value
            report.add("reference_rmsd", value <= thresholds["max_rmsd_a"], round(value, 4), thresholds["max_rmsd_a"],
                       tool="spyrmsd")
        except Exception as error:  # spyrmsd raises when the two graphs are not isomorphic
            report.unmeasured("reference_rmsd", error, "spyrmsd", thresholds["max_rmsd_a"])
    else:
        report.skip("reference_rmsd", "no molecular reference" if "reference" not in params else
                    "the structure is a crystal (see structure_match)", "spyrmsd")
    if len(frames) > 1 and not crystal and all(np.isfinite(f.positions).all() for f in frames):
        from MDAnalysis.analysis.rms import rmsd as mda_rmsd
        heavy = _heavy(frames[0]) or list(range(len(frames[0])))
        first = frames[0].positions[heavy]
        series = [float(mda_rmsd(f.positions[heavy], first, center=True, superposition=True)) for f in frames]
        readings["frame_rmsd_a"] = {"max": max(series), "last": series[-1],
                                    "every": [round(v, 4) for v in series[:: max(1, len(series) // 200)]]}
        if "max_frame_rmsd_a" in params:
            worst = int(np.argmax(series))
            report.add("frame_rmsd", series[worst] <= float(params["max_frame_rmsd_a"]), round(series[worst], 4),
                       float(params["max_frame_rmsd_a"]), tool="mdanalysis", where=[{"frame": worst}])
        else:
            report.skip("frame_rmsd", "no params.max_frame_rmsd_a (the series is in readings)", "mdanalysis")
    else:
        report.skip("frame_rmsd", "no molecular trajectory of more than one finite frame", "mdanalysis")


def _crystal_checks(report: Report, structure: Any, params: Mapping[str, Any], readings: dict[str, Any],
                    crystal: bool) -> None:
    if not crystal:
        for cid in ("structure_match", "spacegroup", "oxidation_balanced"):
            report.skip(cid, "the structure is not periodic", "pymatgen")
        return
    try:
        from pymatgen.io.ase import AseAtomsAdaptor
        from pymatgen.symmetry.analyzer import SpacegroupAnalyzer
        crystal_doc = AseAtomsAdaptor.get_structure(structure)
        analyzer = SpacegroupAnalyzer(crystal_doc, symprec=0.01)
        number, symbol = analyzer.get_space_group_number(), analyzer.get_space_group_symbol()
        readings["spacegroup"] = {"number": number, "symbol": symbol}
        if "spacegroup" in params:
            report.add("spacegroup", number == int(params["spacegroup"]), number, int(params["spacegroup"]),
                       tool="pymatgen")
        else:
            report.skip("spacegroup", f"no params.spacegroup (found {number}, {symbol})", "pymatgen")
    except Exception as error:  # spglib raises on a cell it cannot reduce
        report.unmeasured("spacegroup", error, "pymatgen", params.get("spacegroup"))
        crystal_doc = None
    if "reference" in params:
        try:
            from pymatgen.analysis.structure_matcher import StructureMatcher
            from pymatgen.io.ase import AseAtomsAdaptor
            ref = AseAtomsAdaptor.get_structure(structure_frames(Path(params["reference"]))[-1])
            dist = StructureMatcher().get_rms_dist(crystal_doc, ref)
            report.add("structure_match", dist is not None, None if dist is None else round(float(dist[0]), 5),
                       "a match", tool="pymatgen")
        except Exception as error:  # pymatgen raises on a reference that is not a crystal
            report.unmeasured("structure_match", error, "pymatgen")
    else:
        report.skip("structure_match", "no crystal reference", "pymatgen")
    if crystal_doc is not None and len(crystal_doc.composition.elements) <= 6:
        try:
            guesses = crystal_doc.composition.oxi_state_guesses(max_sites=-50)
            readings["oxidation_states"] = guesses[0] if guesses else None
            report.add("oxidation_balanced", bool(guesses), bool(guesses), True, tool="pymatgen")
        except Exception as error:  # pymatgen raises on compositions it has no data for
            report.unmeasured("oxidation_balanced", error, "pymatgen", True)
    else:
        report.skip("oxidation_balanced", "no structure, or more than six elements", "pymatgen")


VERBS = {"make": verb_make, "measure": verb_measure}


def main(argv: Sequence[str]) -> int:
    if len(argv) != 2 or argv[0] not in VERBS:
        print(f"usage: chem_run.py <{'|'.join(VERBS)}> <spec json>", file=sys.stderr)
        return 2
    try:
        VERBS[argv[0]](json.loads(argv[1]))
    except ChemFailure as failure:
        print(f"TOOL_FAILED {failure}", file=sys.stderr, flush=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
