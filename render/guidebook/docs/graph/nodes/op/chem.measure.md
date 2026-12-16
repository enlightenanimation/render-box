# chem.measure

Render Box operation · `op:chem.measure`

Grades a chemistry run and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops', each failed check carrying a named code.

- Source: ops.py (OPS['chem.measure'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: check molecular geometry, chem.measure, molecule validation, 分子几何检查

## Guidance

Grades a chemistry run and writes out/metrics.json, a studio.report.v1 envelope like the measure.* ops', each failed check carrying a named code. Inputs: structure (.sdf, .mol, .xyz, .extxyz, .pdb, .cif or .vasp), trajectory (.extxyz or .xyz, or .dcd with topology, its .pdb; at most 2,000 frames are read, evenly spaced), reference (a structure to compare with), result (chem.run's or a script's out/result.json; row names the row of a molecules run). Blockers: sanitize (VALENCE_INVALID; RDKit, bonds found from the geometry at charge when the file has none), posebusters.<test> (GEOMETRY_IMPLAUSIBLE; PoseBusters' mol checks: bond lengths and angles, ring and double-bond flatness, internal clash, internal energy), elements_conserved (ELEMENTS_NOT_CONSERVED, every frame), charge_conserved (CHARGE_NOT_CONSERVED), finite (DIVERGED), no_atom_clash (ATOM_CLASH: no two atoms closer than min_distance_a, default 0.5), converged (NOT_CONVERGED: the result's flags and the last optimiser frame's fmax at most fmax, default 0.05), energy_drift (ENERGY_DRIFT: NVE frames' total energy within max_drift_ev_per_atom, default 0.01), reference_rmsd (REFERENCE_RMSD_HIGH: spyrmsd's symmetry-corrected heavy-atom RMSD at most max_rmsd_a, default 2), frame_rmsd (RMSD_HIGH, given max_frame_rmsd_a: MDAnalysis' superposed RMSD of each frame to the first), and for crystals structure_match (STRUCTURE_MISMATCH, pymatgen's StructureMatcher against reference) and spacegroup (SPACEGROUP_MISMATCH, given spacegroup). Warnings: inchi_roundtrip, bonds_kept (BONDS_CHANGED between the first and last frame), energy_monotonic (ENERGY_ROSE: an optimiser step rose more than energy_rise_ev, default 0.01), temperature (TEMPERATURE_OFF: the MD mean after the first fifth within temperature_tolerance_k, default 50, of its target) and oxidation_balanced (CHARGE_UNBALANCED). A check with nothing to read is not_applicable with its reason. readings holds the formula, the closest approach, the energies, the RMSD series and the space group. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for grading a chemistry run's structure and trajectory. Not for running the chemistry: use chem.run.

## Choice

- Best for: grading a chemistry run's structure and trajectory
- Not for: running the chemistry
- Instead: `chem.run`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: at most 2,000 frames are read, evenly spaced), reference (a structure to compare with), result (chem; the result's flags and the last optimiser frame's fmax at most fmax, default 0; spyrmsd's symmetry-corrected heavy-atom RMSD at most max_rmsd_a, default 2), frame_rmsd (RMSD_HIGH, given max_frame_rmsd_a; wall 900 s
- Evidence (best_for, row): ops.py OPS['chem.measure'] guidance
- Evidence (costs, estimate): design estimate: RDKit's bond perception and sanitising, PoseBusters' mol checks and a distance pass over at most 2,000 frames
- Evidence (limits, row): ops.py OPS['chem.measure'] params and guidance
- Evidence (instead, row): ops.py OPS['chem.run'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row chem.measure: writes out/metrics.json
- uses [mdanalysis](../tool/mdanalysis.md) (`tool:mdanalysis`): ops.py row chem.measure: its guidance names mdanalysis
- uses [posebusters](../tool/posebusters.md) (`tool:posebusters`): ops.py row chem.measure: its guidance names posebusters
- uses [pymatgen](../tool/pymatgen.md) (`tool:pymatgen`): ops.py row chem.measure: its guidance names pymatgen
- uses [rdkit](../tool/rdkit.md) (`tool:rdkit`): ops.py row chem.measure: its guidance names rdkit
- uses [spyrmsd](../tool/spyrmsd.md) (`tool:spyrmsd`): ops.py row chem.measure: its guidance names spyrmsd

## Linked from

- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-chemistry](../skill/render-box-chemistry.md) (`skill:render-box-chemistry`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-molecular-and-cellular-animation](../skill/render-box-molecular-and-cellular-animation.md) (`skill:render-box-molecular-and-cellular-animation`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [Molecules and particles](../system/molecules-and-particles.md) (`system:molecules-and-particles`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Meli and Biggin on symmetry-corrected molecular RMSD](https://pmc.ncbi.nlm.nih.gov/articles/PMC7457508/) · Reviewed 2026-12-12 · chem.measure uses spyrmsd on heavy atoms for a molecular reference. It removes hydrogens, aligns equivalent graphs and compares the result in angstroms with max_rmsd_a.
  **Limit** · Non-isomorphic graphs can leave this check unmeasured. The crystal matching and frame-to-frame checks are separate.
