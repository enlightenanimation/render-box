---
name: render-box-chemistry
description: Build, relax and move molecules and crystals on Render Box's CPU machines (chem.run, from SMILES, SELFIES, a structure file or an ASE, PySCF, Cantera or pymatgen script) and grade the result with named checks (chem.measure). Load it before any chemistry work, before you trust a molecule's geometry in a shot, and before you reach for the GPU's chem.batch.
---

# Chemistry on Render Box

Read `render-box` first for the call flow. Two CPU ops carry chemistry; `chem.batch` (OpenMM, MACE-MPA-0) stays on the
hosted service's G4 machines. Treat it as a long job. Check `render_ops` for availability before quoting a batch.

OpenMM takes system and state XML files. MACE takes a structure such as extended XYZ. Reduce `count` on GPU memory errors.
Check energy drift in `out/measures.json` and diverged rows in `out/rows.npz`. See [G4 measurements](batch.md).

The two CPU ops run in the chemistry interpreter `/opt/tools/chem`. On an image
without it, they refuse `NOT_IN_IMAGE`; `render setup --only python.chem` fetches it on a native host. tblite
(GFN2-xTB) has Linux x86_64 wheels only, so an arm64 image has no `engine: "xtb"`.

| Package | Version | Licence | Used for |
| --- | --- | --- | --- |
| RDKit | 2026.9.3 | BSD-3-Clause | SMILES, sanitising, ETKDG conformers, MMFF94 and UFF, InChI |
| SELFIES | 2.2.0 | Apache-2.0 | SELFIES to SMILES |
| ASE | 3.30.0 | LGPL-2.1-or-later | atoms, BFGS, Langevin and velocity Verlet, extxyz |
| tblite | 0.8.0 | LGPL-3.0-or-later | GFN2-xTB energies and forces (amd64) |
| PySCF | 2.15.1 | Apache-2.0 | quantum chemistry, in a script |
| Cantera | 3.2.0 | BSD-3-Clause | kinetics and equilibrium, in a script |
| pymatgen | 2026.10.24 | MIT | crystals, space groups, structure matching |
| PoseBusters | 0.6.5 | BSD-3-Clause | geometry plausibility |
| spyrmsd | 0.9.0 | MIT | symmetry-corrected RMSD |
| MDAnalysis | 2.11.0 | LGPL-3.0-or-later | DCD trajectories, per-frame RMSD |

## chem.run

Give exactly one form: `smiles` (a list, up to 16 rows), `selfies` (a list), `structure` (an `.sdf`, `.mol`, `.xyz`,
`.extxyz` or `.pdb` input), or `script` (a Python input).

A molecule row is embedded with ETKDGv3 under `seed` (a 3D structure keeps its own coordinates), then, unless
`optimize` is false, relaxed with BFGS to `fmax` (eV/Å, default 0.05) in at most `max_steps` (500). With `md_steps`
above zero it then moves: Langevin at `temperature_k` (300) with `friction_per_ps` (1; 0 means velocity Verlet, NVE),
`timestep_fs` (0.5), one frame every `stride` steps. `engine` is `mmff` (default), `uff` or `xtb`; `charge` is the
total charge. Bounds: 2000 atoms a row (500 with xtb), and atoms × (MD + relax steps) at most 20 million (1 million
with xtb).

Outputs: `out/result.json` (`render.chem_result.v1`: each row's formula, energies, relax and MD summary, and
`converged`), `out/report.json` (`render.chem_report.v1`: engine, seed, package versions, each output's sha256), and
per row `out/<row>/molecule.sdf`, `relax.extxyz` and `traj.extxyz` (each frame's `info` carries `step`, `t_fs`,
`e_pot_ev`, `e_kin_ev`, `temperature_k`, `target_k`, `ensemble`).

The same seed gives byte-identical files.

```json
{"op": "chem.run", "params": {"smiles": ["CCO", "c1ccccc1"], "md_steps": 2000, "stride": 20,
                              "friction_per_ps": 10, "seed": 1}}
```

A script runs as `python -I script.py` in the call's folder with `RENDER_SEED` set (random and numpy are seeded from
it). It must write `out/result.json` as a JSON object, and may write anything else under `out/`, for example a CIF or
an extxyz trajectory. A script takes no molecule parameters; it is refused if it names one.

```python
import json
from pyscf import gto, scf
mf = scf.RHF(gto.M(atom="H 0 0 0; H 0 0 0.74", basis="sto-3g", verbose=0)); e = mf.kernel()
json.dump({"converged": bool(mf.converged), "energy_ev": e * 27.211386}, open("out/result.json", "w"))
```

## chem.measure

Give a `structure` (`.sdf`, `.mol`, `.xyz`, `.extxyz`, `.pdb`, `.cif` or `.vasp`) and/or a `trajectory` (`.extxyz`,
`.xyz`, or `.dcd` with a `topology` PDB). Optional: `reference` (a structure to compare against), `result` (chem.run's
`result.json`) with `row`, `charge`, `spacegroup`, and the thresholds below. It writes `out/metrics.json` in
`studio.report.v1` with a verdict, a score and named checks; blockers decide the verdict, warnings only lower the
score. A check that cannot be measured says why and does not count.

| Check | Kind | Failure code | What it reads |
| --- | --- | --- | --- |
| `sanitize` | blocker | `VALENCE_INVALID` | RDKit's chemistry problems and sanitising |
| `inchi_roundtrip` | warning | `INCHI_MISMATCH` | InChI back to the same molecule |
| `posebusters.*` | blocker | `GEOMETRY_IMPLAUSIBLE` | PoseBusters' `mol` checks (bond lengths and angles, planarity, clashes, internal energy) |
| `elements_conserved` | blocker | `ELEMENTS_NOT_CONSERVED` | every frame has the first frame's elements |
| `charge_conserved` | blocker | `CHARGE_NOT_CONSERVED` | the SDF's formal charges against `charge` |
| `finite` | blocker | `DIVERGED` | no NaN or infinite coordinates |
| `no_atom_clash` | blocker | `ATOM_CLASH` | closest pair ≥ `min_distance_a` (0.5 Å) |
| `bonds_kept` | warning | `BONDS_CHANGED` | connectivity of the last frame equals the first |
| `converged` | blocker | `NOT_CONVERGED` | the run's own flag and final fmax ≤ `fmax` |
| `energy_monotonic` | warning | `ENERGY_ROSE` | a relaxation never rises more than `energy_rise_ev` (0.01) |
| `energy_drift` | blocker | `ENERGY_DRIFT` | NVE total energy drift ≤ `max_drift_ev_per_atom` (0.01) |
| `temperature` | warning | `TEMPERATURE_OFF` | NVT mean within `temperature_tolerance_k` (50 K) of target |
| `reference_rmsd` | blocker | `REFERENCE_RMSD_HIGH` | spyrmsd symmetry-corrected heavy-atom RMSD ≤ `max_rmsd_a` (2 Å) |
| `frame_rmsd` | blocker | `RMSD_HIGH` | per-frame RMSD ≤ `max_frame_rmsd_a`, only when given |
| `structure_match` | blocker | `STRUCTURE_MISMATCH` | pymatgen StructureMatcher against the reference crystal |
| `spacegroup` | blocker | `SPACEGROUP_MISMATCH` | the crystal's space group equals `spacegroup` |
| `oxidation_balanced` | warning | `CHARGE_UNBALANCED` | pymatgen finds a charge-balanced oxidation assignment |

Grade a run's own molecule against itself as reference, and a crystal against its space group:

```json
{"op": "chem.measure", "params": {"structure": "r0/molecule.sdf", "trajectory": "r0/traj.extxyz",
                                  "result": "result.json", "row": "r0", "reference": "r0/molecule.sdf"}}
```

A 200-step NVT run is too short for the thermostat to settle and fails the `temperature` warning; 2000 steps at
10/ps passes it.

## Into a shot

`traj.extxyz` is the hand-off to pictures. Frame n of the trajectory is MD step n × `stride`; at a 0.5 fs step and
stride 20 one frame is 10 fs, so choose the frame rate of the shot from that, not from the trajectory's length.

- Blender: read the extxyz in the script of a `blender.render` call (atoms as instanced spheres, bonds from `molecule.sdf`), keyframe per
  frame; light and grade as any prop.
- A page: 3Dmol.js reads extxyz and SDF; capture it with `web.capture` under `render-box-pages`, frame number as time.

- A protein or nucleic acid from a `.pdb` or mmCIF: `blender.render`'s `molecules` (below).

Run `chem.measure` before a molecule appears in a shot: a clashing or wrongly bonded structure looks wrong to anyone
who knows chemistry.

### A structure file in a Blender shot: `molecules`

`blender.render` takes `molecules`, up to 16 of the call's `.pdb`, `.cif` or `.mmcif` inputs. Molecular Nodes
520.3.0 loads each one before your script, as an object named after the file in the spheres style, at 0.1 Blender units
an Angstrom (a unit is a nanometre). Restyle it from the script:

```python
import molecularnodes as mn
# bpy is Blender's module, which your script already uses
mn.session.get_session().match(bpy.data.objects["4HHB.cif"]).add_style("cartoon")
```

Styles: `spheres`, `cartoon`, `ribbon`, `surface`, `ball_and_stick`, `sticks`. Before a frame renders, each file is read
again and checked against the scene. The atoms, elements and positions must match, every covalent bond the file
declares must be present (an mmCIF's disulfides, which the import misses, are added), the backbone must be unbroken
and no atom may be over-bonded. A failure stops the call `MOLECULE_MISMATCH`. `out/molecules.json` (one output slot)
records each file's hash and checks, including `added_bonds`. Only the first model is loaded. To stay small, use a few
thousand atoms a molecule and cartoon for proteins. 4HHB in cartoon at 1280x720 and 32 samples took 11 s a frame on
16 vCPU. Avoid a surface style on a large complex.

```json
{"op": "blender.render", "inputs": ["shot.py", "4HHB.cif"],
 "params": {"script": "shot.py", "molecules": ["4HHB.cif"], "frame_start": 1, "frame_end": 1, "samples": 32}}
```

## Next work

- RXNMapper (MIT) for reaction atom mapping: it needs PyTorch and transformers, so it waits for a timed GPU or CPU row.
- Packmol (MIT) to pack solvent boxes before MD.

Procedure in the world tree: `procedure.md` beside this page.
