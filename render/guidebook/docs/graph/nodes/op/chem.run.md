# chem.run

Render Box operation · `op:chem.run`

Chemistry on CPU, in an interpreter with RDKit, SELFIES, ASE, tblite (GFN2-xTB), PySCF, Cantera and pymatgen.

- Source: ops.py (OPS['chem.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: chem.run, chemistry simulation, molecular modeling, 分子建模
- 'chemistry simulation' also names, in rank order: `system:molecules-and-particles`

## Guidance

Chemistry on CPU, in an interpreter with RDKit, SELFIES, ASE, tblite (GFN2-xTB), PySCF, Cantera and pymatgen. Molecules by name: smiles or selfies (a list of 1 to 16 strings, one row each, ids r0, r1...) or structure (.sdf, .mol, .xyz, .extxyz or .pdb). RDKit builds each with hydrogens, ETKDGv3 embeds conformers (default 1) from seed (default 0) and MMFF94 keeps the lowest; then engine mmff (default, RDKit's MMFF94), uff or xtb (GFN2-xTB through tblite; amd64 images only) relaxes it with ASE's BFGS to fmax (eV/Angstrom, default 0.05) in at most max_steps (default 500), unless optimize is false; md_steps (default 0) of molecular dynamics follow at temperature_k (default 300) and timestep_fs (default 0.5): Langevin with friction_per_ps (default 1), or NVE velocity Verlet when it is 0, a frame every stride steps (default md_steps/100). charge overrides the molecule's formal charge. At most 2,000 atoms a row (500 on xtb). Each row writes out/<id>/molecule.sdf (the final geometry), out/<id>/relax.extxyz (every optimiser step: step, e_pot_ev, fmax, charge) and out/<id>/traj.extxyz (frame n is MD step n x stride: t_fs, e_pot_ev, e_kin_ev, temperature_k, target_k, ensemble, charge); Angstrom and eV. Or script: a .py the call brings, run in the same interpreter beside the call's inputs, with random and NumPy seeded from seed and RENDER_SEED set, for PySCF, Cantera, pymatgen or any ASE calculator above; it must write out/result.json, a JSON object (chem.measure reads converged, scf_converged, fmax, energy_ev and charge from it), and may write out/traj.extxyz and other files under out/. Both write out/result.json and out/report.json (mode, engine, seed, library versions, each output's sha256, each trajectory's frames and atoms). Grade the run with chem.measure; render a traj.extxyz as frames with Blender or a 3Dmol.js page (render-box-chemistry). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for molecule chemistry on CPU (RDKit, xTB, PySCF). Not for many replicas of one system: use chem.batch.

## Choice

- Best for: molecule chemistry on CPU (RDKit, xTB, PySCF)
- Not for: many replicas of one system
- Instead: `chem.batch`
- Costs: cpu on cpu, start 45.0 s, 30.0 s per call (estimate)
- Limits: smiles or selfies (a list of 1 to 16 strings, one row each, ids r0, r1; 05) in at most max_steps (default 500), unless optimize is false; At most 2,000 atoms a row (500 on xtb); wall 1800 s
- Evidence (best_for, row): ops.py OPS['chem.run'] guidance
- Evidence (costs, estimate): design estimate: ETKDG and MMFF94 take milliseconds for a small molecule; GFN2-xTB takes about a second a step for a few hundred atoms on 16 vCPU
- Evidence (limits, row): ops.py OPS['chem.run'] params and guidance
- Evidence (instead, row): ops.py OPS['chem.batch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row chem.run: writes out/result.json
- uses [ase](../tool/ase.md) (`tool:ase`): ops.py row chem.run: its guidance names ase
- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row chem.run: its guidance names Blender
- uses [cantera](../tool/cantera.md) (`tool:cantera`): ops.py row chem.run: its guidance names cantera
- uses [numpy](../tool/numpy.md) (`tool:numpy`): ops.py row chem.run: its guidance names numpy
- uses [pymatgen](../tool/pymatgen.md) (`tool:pymatgen`): ops.py row chem.run: its guidance names pymatgen
- uses [pyscf](../tool/pyscf.md) (`tool:pyscf`): ops.py row chem.run: its guidance names pyscf
- uses [rdkit](../tool/rdkit.md) (`tool:rdkit`): ops.py row chem.run: its guidance names rdkit
- uses [selfies](../tool/selfies.md) (`tool:selfies`): ops.py row chem.run: its guidance names selfies
- uses [tblite](../tool/tblite.md) (`tool:tblite`): ops.py row chem.run: its guidance names tblite

## Linked from

- [render-box-chemistry](../skill/render-box-chemistry.md) (`skill:render-box-chemistry`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-molecular-and-cellular-animation](../skill/render-box-molecular-and-cellular-animation.md) (`skill:render-box-molecular-and-cellular-animation`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [Heat transfer and thermal management](../system/heat-transfer-and-thermal-management.md) (`system:heat-transfer-and-thermal-management`) uses this
- [Molecules and particles](../system/molecules-and-particles.md) (`system:molecules-and-particles`) uses this
- [Smoke, gas and aerodynamics](../system/smoke-gas-and-aerodynamics.md) (`system:smoke-gas-and-aerodynamics`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [RDKit force field helpers](https://www.rdkit.org/docs/source/rdkit.Chem.rdForceFieldHelpers.html) · Reviewed 2026-12-12 · For chem.run, compare MMFF94 and UFF on identical starting conformers in an independent RDKit run. Record the embedding seed, force-field coverage and convergence status for each conformer.
  **Limit** · The named-input route selects a conformer internally. Use a separate RDKit comparison to control individual conformer IDs and inspect every embedding and optimization attempt.
- [RDKit distance geometry and ETKDGv3 embedding](https://www.rdkit.org/docs/source/rdkit.Chem.rdDistGeom.html) · Reviewed 2026-12-12 · chem.run uses ETKDGv3 to initialize molecular conformers on the named-input path. Record seed, conformers, engine and fmax to distinguish embedding from subsequent relaxation.
  **Limit** · Initial conformer choice can affect the final local minimum. Script mode has a different contract. Embedding success does not validate energy or dynamics.
