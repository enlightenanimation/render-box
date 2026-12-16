---
name: molecules-and-particles
title: Molecules and particles
description: Matter modelled as atoms or particles that interact through forces between them. - **Small molecule in vacuum**: a drug-like molecule, a conformer search, a bond scan. - **Solvated biomolecule**: a protein, nucleic acid or membrane in water, in a periodic box. - **Crystal or material**: a periodic cell of a solid, a surface, a defect.
aliases: molecular dynamics, MD simulation, protein simulation, Lennard-Jones fluid, atoms and bonds, OpenMM, particle system physics, chemistry simulation, 分子动力学
---

# Molecules and particles

Matter modelled as atoms or particles that interact through forces between them. - **Small molecule in vacuum**: a drug-like molecule, a conformer search, a bond scan. - **Solvated biomolecule**: a protein, nucleic acid or membrane in water, in a periodic box. - **Crystal or material**: a periodic cell of a solid, a surface, a defect. - **Coarse particles**: Lennard-Jones fluids, colloids, polymers in reduced units. - **Electronic structure**: energies and orbitals from quantum chemistry (a single point, a scan). - **Reaction kinetics**: species concentrations over time (Cantera), not atoms. - **Radiation transport** (neutrons, photons through matter): named for completeness; no route today.

## Sub-kinds

### Small molecule in vacuum

- **Route:** chem.run (smiles, engine mmff or xtb).
- **Decides it:** conformers, fmax 0.05 eV/Angstrom.
- **Check:** chem.measure sanitize, posebusters, converged.

### Solvated biomolecule

- **Route:** sandbox.run builds system and state XML, then chem.batch engine openmm.
- **Decides it:** timestep_fs 2 with constraints, temperature_k 300, friction_per_ps 1.
- **Check:** temperature check, frame_rmsd; density needs a barostat in the system file (untested).

### Crystal and material

- **Route:** chem.run script with ASE or pymatgen; chem.batch engine mace.
- **Decides it:** cell, k-points or model; timestep_fs 1.
- **Check:** structure_match, spacegroup, energy_drift.

### Simple fluid of particles (Lennard-Jones, hard spheres)

- **Route:** chem.run script with ASE, or LAMMPS as a separate program [proposed].
- **Decides it:** reduced density and temperature, cut-off.
- **Check:** radial distribution and pressure against reference values [measure proposed].

### Reaction kinetics without atoms

- **Route:** chem.run script with Cantera.
- **Decides it:** mechanism file, T in K, P in Pa.
- **Check:** ignition delay refinement ladder, element conservation.

### Docking a ligand

- **Route:** chem.dock [proposed] with AutoDock Vina.
- **Decides it:** box centre and size in Angstrom, exhaustiveness.
- **Check:** posebusters, reference_rmsd under 2 Angstrom.

## Representation

- Identity: SMILES, SELFIES, InChI. Geometry: SDF/MOL, XYZ, extended XYZ (per-frame energies), PDB, mmCIF.
- Crystals: CIF, POSCAR (`.vasp`), extended XYZ with a lattice.
- Simulation state: OpenMM `system.xml` + `state.xml`; LAMMPS data + input deck.
- Trajectories: `traj.extxyz` (chem.run), `rows.npz` (chem.batch), DCD or XTC with a topology PDB.
- Units: Angstrom and eV (ASE, MACE), nanometre and kJ/mol (OpenMM), femtoseconds or picoseconds for time. Always
  write the unit beside the number; mixing the two unit sets is the most common silent error.

## Engines

1. `chem.run` (CPU): RDKit embed, MMFF94, UFF or GFN2-xTB relax and short MD on up to 2,000 atoms a row; or a
   script with PySCF, Cantera, pymatgen, ASE.
2. `chem.batch` (G4): OpenMM 8.6.1 from a serialised System and State, up to 64 replicas; or MACE-MPA-0 on a
   structure.
3. `chem.measure` (CPU): the grader.
4. `blender.render` with `molecules`: Molecular Nodes loads PDB and mmCIF structures for pictures.

## Parameters

| Parameter | Typical value |
| --- | --- |
| Time step, all-atom with constrained hydrogens | 2 fs (4 fs with hydrogen mass repartitioning) |
| Time step, free hydrogens or reactive potential | 0.5 to 1 fs |
| Temperature, thermostat friction | 300 K, 1 per ps (10 per ps to settle a short run) |
| Pressure | 1 bar |
| Non-bonded cutoff with PME | 0.9 to 1.2 nm |
| Box padding around a solute | at least 1.0 nm of water on each side |
| Relaxation tolerance | 0.05 eV/A (0.01 for vibrations) |
| Equilibration before measuring | 100 ps to 1 ns |
| Saved frame stride for film | 1 to 10 ps a frame for a protein; 10 fs for bond vibration |
| Lennard-Jones argon | sigma 3.4 A, epsilon/kB 120 K, reduced step 0.005 |

## Define the target first

Write what must be true before any run:
- a geometry (bond lengths and angles plausible, RMSD to a reference under 2 A),
- a conserved quantity (NVE drift at most 0.01 eV per atom),
- a state (temperature within 50 K of target, density of water 0.98 to 1.00 g/cm3),
- a comparison (lattice constant within 2 percent of experiment; an energy against a known value),
- or a ranking (the lowest-energy conformer of 20).

## Build it

- **Molecule from a name**: `chem.run` with `smiles`, `conformers` 10 to 50, `engine` `xtb` for the final relax,
  then `chem.measure` with the result as its own reference.
- **Short MD of a small molecule**: `chem.run` with `md_steps` 2,000 or more, `friction_per_ps` 10, `stride` 20.
- **Protein in water**: `sandbox.run` builds the system (today only if the image carries OpenMM on CPU: probe
  first), then `chem.batch` engine `openmm`, then `chem.measure` on the DCD or `rows.npz`.
- **Crystal**: `chem.run` script with pymatgen to build the cell, `chem.batch` engine `mace`, `chem.measure`
  with `spacegroup`.
- **Quantum single point**: `chem.run` script with PySCF writing `out/result.json`.
- **Into film**: see the skill `explainer-film-of-a-simulation`.

- **Sweeps and fits:** sample the parameters in `sandbox.run`, run them as `chem.batch` rows, read `chem.measure`,
  and fit or rank in `sandbox.run` against the measured density or diffusion.
- **Toy:** the Lennard-Jones recipe in the game-engine skill.

## Verify

- Conservation: NVE energy drift; elements and charge constant in every frame.
- Analytic and reference cases: H2 RHF/STO-3G energy about -1.1167 hartree at 0.74 A; water O-O radial
  distribution first peak near 2.8 A; liquid water density near 1.0 g/cm3; silicon lattice 5.43 A.
- Convergence: halve the time step and compare the drift; repeat with another seed.
- Real data: RMSD to an experimental structure with `reference`.

## First test

Written from the references named below; it has not been run on Render Box yet.

**Case.** Lennard-Jones dimer: equilibrium distance, well depth and curvature.

**Operation.** `chem.run`

**Set-up.** A script (param `script`) using ASE: two argon-like atoms, calculator `ase.calculators.lj.LennardJones(sigma=1, epsilon=1, rc=3)`, BFGS to fmax, then a finite-difference second derivative of the energy along the bond. Writes out/result.json with converged, fmax, energy_ev and the three readings.

**Settings.** Model settings (such as a timestep or friction) go in the model file; only names in the operation's own row are call parameters.

```json
{"script": "lj_dimer.py", "seed": 0, "fmax (inside the script)": 0.0001, "start distance (reduced)": 1.3}
```

| Expected | Value | Unit | Tolerance | From |
| --- | --- | --- | --- | --- |
| equilibrium distance | 1.122462 | sigma | 1e-3 | 2^(1/6) sigma, textbook |
| well depth | -1.0 | epsilon | 1e-3; -0.99452 if the calculator shifts the energy to zero at rc = 3 sigma (4 epsilon (3^-12 - 3^-6) = -0.005479 removed) | definition of the potential |
| curvature at the minimum | 57.146 | epsilon/sigma^2 | 1 % | 72 epsilon / (2^(1/3) sigma^2) |

Also check: Number: the three readings inside tolerance; Shape: energy falls monotonically during relaxation (chem.measure energy_monotonic); Convergence: fmax 1e-5 moves the distance by less than 1e-5.

Note: Whether the installed ASE shifts the energy at the cut-off is not read; the test accepts either stated value and reports which.

## Common failures

1. Unit mix (nm against Angstrom, kJ/mol against eV).
2. Clashing start structure: minimise before dynamics, or the first step diverges.
3. Missing hydrogens or wrong charge: `sanitize` fails; pass `charge`.
4. Time step too large for free hydrogens: energy rises steadily.
5. A 200-step run judged on temperature: the thermostat has not settled (the live skill says so).
6. Periodic wrapping shown as a molecule torn in two: unwrap before pictures.
7. A machine-learned potential used outside its training domain: check bonds kept and energies finite.

## For film

- **Output a film step reads:** `traj.extxyz` (chem.run) or `rows.npz` positions [row, sample, atom, xyz] (chem.batch).
- **Units and axes:** Angstrom and eV (chem.run, mace) or nm and kJ/mol (openmm); right-handed, box axes as stored.
- **Time of each saved frame:** chem.run: frame n is MD step n x stride, t_fs in each frame; chem.batch: t in ps.
- **Domain size:** box vectors from the structure; state them in the facts file.
- **Fields worth colouring:** per-atom speed, charge or displacement. For each, the simulation step writes the global minimum and maximum and the 1 to 99 % range into `film_facts.json` [proposed], with the unit, so the legend is exact.
- **Trajectory export (proposed, one form for all particle systems):** `traj.npz` with `pos` [frame, particle, 3] float32, `t` [frame] seconds, `fps` (fixed), `units`, `box` if periodic, and `unwrapped: true`: positions are unwrapped across periodic boundaries so trails and displacement are right; a wrapped copy is derived, never the reverse.
- **Value image:** beside each colour frame save one float channel from the same camera (EXR, or NPY for 2D frames) holding the raw field value per pixel. Round trip: invert the colour map on the film frame and compare with the value image; pass when the mean error is under 2 % of the fixed range.

## Benchmarks

None of the 298 catalogue entries simulates molecules. Nearest: **ALE** (a science task can ship as a task folder whose `verify.py` reads `chem.measure` output). Requested for the catalogue: PoseBusters benchmark set (pose plausibility, the same checks `chem.measure` runs), Matbench Discovery and MLIP Arena (energy and stability error of machine-learned potentials), ScienceAgentBench and SciCode (a program is judged by its output files), NIST standard reference simulation values for the Lennard-Jones fluid.

## Toolkits

First picks: OpenMM builder path (PDBFixer, OpenFF,
Packmol), MDAnalysis readings in `chem.measure`, Molecular Nodes trajectories, 3Dmol.js, LAMMPS.

## Notes from published guides

Read and restated. Operation names were checked against the operations table and MuJoCo names against its XML reference (13 Dec 2026); the practice itself has not been run on Render Box.

### K-Dense-AI/scientific-agent-skills/skills/molecular-dynamics/SKILL.md (MIT)

**Teaches what we lack:** the steps before `chem.batch`. Our op starts from a finished OpenMM system and state; this skill builds them.
1. Fix the structure (missing atoms, hydrogens at a stated pH), pick a force field and water model that belong together.
2. Solvate with padding, add ions to neutral, minimise to a stated tolerance in kJ/mol/nm.
3. Equilibrate at constant volume, then constant pressure, with restraints released in steps; only then production.
4. Write a checkpoint on an interval and at the end; analyse with MDAnalysis (RMSD, RMSF, contacts) and refuse empty selections.
**Agent loop:** between `chem.run` (proposed mode `build`) and `chem.batch`; analysis feeds `chem.measure`.
**Does not transfer:** its virtual-environment setup and Windows paths; its smoke tests on synthetic systems prove no convergence.
**Pitfall it names:** a parameter changed on a live Context must be pushed to the Context, or the run silently keeps the old value.

### K-Dense-AI/scientific-agent-skills/skills/cantera/SKILL.md (MIT)

**Teaches what we lack:** a refinement ladder for a kinetics number. `chem.run` carries Cantera but our skill gives no acceptance rule.
1. Name the mechanism, its source, version and validated range; check every species exists.
2. State constant volume or constant pressure from the experiment; give K, Pa, seconds and mole amounts explicitly.
3. Compute ignition delay four ways: base, finer output spacing, both solver tolerances divided by ten, longer horizon. Accept only when they agree within a stated relative tolerance and element and energy conservation hold.
4. Report the mechanism hash, the delay definition and the numerical changes with the number.
**Agent loop:** inside one `chem.run` script-mode call; the four estimates become a named check in `chem.measure`.
**Does not transfer:** the bundled helper scripts; the hydrogen example is a demonstration, not a recommended mechanism.

### K-Dense-AI/scientific-agents/scientific-agents/statistical-physicist/skills/statistical-physicist/SKILL.md (MIT)

**Teaches what we lack:** when a particle run's number can be trusted.
- Name the ensemble first (what is fixed, what is exchanged); it decides which fluctuation formulas apply.
- Discard a burn-in of several correlation times after every parameter change; estimate the integrated correlation time and block the data by it before quoting an error bar.
- Intensive quantities compare across sizes, extensive ones do not; repeat at L, 2L, 4L before claiming a transition.
- A peak in heat capacity or susceptibility is a variance, so it needs the longest runs.
**Agent loop:** a pre-flight note before `chem.batch` and a block-averaging step in `chem.measure` (proposed checks `rdf`, `msd`, `density` should return blocked errors).
**Does not transfer:** renormalisation-group theory and critical-exponent fitting; too deep for a first skill.

### K-Dense-AI/scientific-agents/scientific-agents/computational-chemist/skills/computational-chemist/SKILL.md (MIT)

**Teaches what we lack:** a method ladder and a reporting list across quantum and classical runs.
- Start cheap (semi-empirical, as tblite in `chem.run`), move to density functional only where the cheap answer is known to fail; state functional, basis and dispersion correction together.
- Converge geometry before any property; confirm a minimum by frequencies (no imaginary mode) and a transition state by exactly one.
- Report charge, multiplicity, solvent model, convergence thresholds and software version with every energy.
- Never mix energies from different levels of theory in one comparison.
**Agent loop:** planning step before `chem.run`; the frequency rule is a `chem.measure` check.
**Does not transfer:** commercial package advice and cluster job scripts.

### MDAnalysis/UserGuide (see repository; guide text not re-pulled today)

**Teaches what we lack:** the three measurements `chem.measure` does not have. In our own words, from the guide read in round one:
- Radial distribution: histogram pair distances under the minimum-image rule, normalise by ideal-gas density; first peak position and height are the test values.
- Mean squared displacement: needs unwrapped coordinates; fit only the linear part; diffusion constant is slope over six in three dimensions.
- Density: mass over box volume per frame, averaged after equilibration.
**Agent loop:** after `chem.batch`; export positions unwrapped at a fixed frame rate so the same file feeds the film.
**Does not transfer:** GPL-era modules; check the licence of each analysis module before bundling (the package moved towards LGPL).

### BradyAJohnston/MolecularNodes/docs (MIT (add-on); docs not re-pulled today)

**Teaches what we lack:** playing a trajectory, where `blender.render` `molecules` today draws only the first model.
- Load topology and trajectory together; frames map to Blender frames with a stated stride and optional interpolation.
- Style (spheres, sticks, cartoon, surface) is a node group; selections are named attributes, so colour-by-value can come from a per-atom attribute.
- Subframe interpolation must be off across periodic jumps or atoms streak across the box.
**Agent loop:** `chem.batch` then `blender.render`; the film's clock reads simulated time from the stride.
**Does not transfer:** interactive panel steps; everything must be set through the add-on's Python calls.

## Not available yet

Operations this sheet names that Render Box does not have: chem.dock.

- To add: a builder (PDBFixer, OpenFF, Packmol) in front of OpenMM; LAMMPS as a separate program for
   materials and coarse particles; AutoDock Vina for docking.

## Not verified

- OpenMM's benchmark figure and the NIST Lennard-Jones table values were recalled, not re-read today.
- Whether `sandbox.run`'s interpreter carries OpenMM for building systems.
- UMA weights' licence text (treated as refused).

## Sources

https://github.com/openmm/openmm; https://github.com/BradyAJohnston/MolecularNodes;
https://www.youtube.com/watch?v=Uo4n4FUCf-U.
- https://github.com/K-Dense-AI/scientific-agent-skills (guide read, MIT)
- https://github.com/K-Dense-AI/scientific-agents (guide read, MIT)
- https://github.com/MDAnalysis/UserGuide (guide read, see repository; guide text not re-pulled today)
- https://github.com/BradyAJohnston/MolecularNodes (guide read, MIT (add-on); docs not re-pulled today)

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Define the target first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `target.json`, `world.render.json` and the model stub `src/structure.json` · check: `target.json` names the quantity, unit and tolerance, for example the relaxed bond length matches reference within 0.01 angstrom · search: "molecules", "define the target", "molecular dynamics"
2. **Write the smallest model** · ops `chem.run` (loads the model) · world `world_change {world_id, write, if_version}` · check: the model follows Representation above and loads; one engine named from Engines above · search: "molecules representation", "relax structure"
3. **First test on trunk** · ops `chem.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the structure relaxes and energy falls monotonically · search: "first test", "force field"
4. **Lay out the parts** · ops `chem.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: one stub per part that runs alone; `owners.json` gives each part's path to its branch; trunk still passes the first test · search: "owners.json", "assemble by merge"
5. **Build the parts on branches** · ops `chem.run` · world `world_branch {world_id, name}` per part: `structure`, `environment`, `protocol` · check: `structure` writes `src/parts/structure.json` (atoms and bonds); `environment` writes `src/parts/environment.json` (solvent and box); `protocol` writes `src/parts/protocol.json` (minimise, heat, run); each runs alone with trunk's settings and touches nothing else · search: "solvent box", "trajectory"
6. **Assemble by merge** · ops `chem.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: after each merge the session reruns the first test on the head and the target's measure moves no further than the tolerance from the part's own run · search: "merge parts", "energy minimise"
7. **Sweep on branches** · ops `chem.run` · world `world_branch {world_id, name}` per value of temperature (280, 300, 320 K), then `world_compare {world_id, candidates, verifiers}` · check: every variant ran the same seed and settings; the one inside the target is promoted with `world_promote` · search: "parameter sweep", "temperature"
8. **Verify** · ops `chem.measure`, `chem.batch` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every Verify item above passes · search: "verify", "atoms"
9. **For film, then tag** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the picture replays the verified run (label it an illustration if it does not); the tag lists the checks that passed · search: "molecules for film", "render cache"
### Assemble by merge
Merge structure, then environment, then protocol; type the JSON files `json` so different keys merge. Caches, bakes and renders never merge: each part keeps its own, and after the last merge the session reruns the solve on trunk (`recompute`). Clash rule: the force field is trunk's; a temperature both changed is `escalate`. A merge is the session's act, on this order; nothing merges by itself.
### Branch to compare
Branch one variant per value of temperature; run each with the same seed and settings; `world_compare` ranks them when each holds its measure report, or `world_render_diff` shows the pictures side by side; promote the variant inside the target with `world_promote`, never an average of two.
