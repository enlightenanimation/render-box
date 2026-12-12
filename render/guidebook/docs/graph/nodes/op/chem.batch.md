# chem.batch

Render Box operation · `op:chem.batch`

Long job on a whole G4.

- Source: ops.py (OPS['chem.batch'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4
- Also called: GPU chemistry, MACE simulations, OpenMM replicas, batched molecular dynamics, chem.batch, 批量分子动力学

## Guidance

Long job on a whole G4. Plan for minutes. The 8-row MACE image check took 97.4 s and peaked at 82,405 MiB. Reduce count if a batch exceeds GPU memory. Runs many replicas (rows) of one molecular system at once on a GPU and samples their energies and positions. engine openmm (default): OpenMM 8.6.1 on CUDA from a system and a state input, an OpenMM System and State saved with openmm.XmlSerializer (build the force field, solvent and box first, for example in sandbox.run), a Langevin integrator at temperature_k (300), friction_per_ps (1) and timestep_fs (2); each row is its own process, eight at once, which a GPU's MPS runs about 3.8 times faster than one after another. deterministic (default true) makes the same seed give the same bits; precision single (default), mixed or double. engine mace: the MACE-MPA-0 machine-learned potential (MIT) on a structure input ASE reads (.xyz, .extxyz, .cif, .pdb, .vasp), NVE at timestep_fs (1) from velocities at temperature_k, every row a system of one batch; cueq (default true) uses cuEquivariance's Apache-2.0 layer, 2 to 9 times faster; MACE on a GPU does not repeat to the bit. count rows (up to 64); on openmm each row's starting velocities use its own seed (seed + row), on mace one generator seeded by seed draws them all; steps, and stride samples every stride steps (default steps/100). At most 400,000,000 atom steps a call on openmm and 5,000,000 on mace; rows that do not fit in GPU memory fail the call PHYSICS_OVERFLOW; a row whose coordinates go to NaN stops and is reported diverged. Writes out/rows.npz (row_id, t in ps, potential and kinetic energy as [row, sample], positions as [row, sample, atom, xyz], final_positions, final_velocities, diverged; kJ/mol and nm for openmm, eV and Angstrom for mace), out/measures.json (energy drift, temperature, displacement a row) and out/report.json (state_hash, output_hash, cache). A call that compiled kernels writes out/kernel_cache.tar: name it as kernel_cache next time. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row chem.batch: writes out/measures.json
- uses [ase](../tool/ase.md) (`tool:ase`): ops.py row chem.batch: its guidance names ase

## Linked from

- [render-box-chemistry](../skill/render-box-chemistry.md) (`skill:render-box-chemistry`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [OpenMM LangevinMiddleIntegrator API](https://docs.openmm.org/latest/api-python/generated/openmm.openmm.LangevinMiddleIntegrator.html) · Reviewed 2026-12-12 · chem.batch with engine openmm takes a serialized system and state. Record temperature_k, friction_per_ps, timestep_fs, seed and stride for each replica comparison.
  **Limit** · The exported operation requires a hosted G4 worker. The thermostat exchanges energy, so interpret energy changes differently from constant-energy drift. Validate the supplied force field separately.
- [MACE author registry of foundation potentials](https://github.com/ACEsuit/mace) · Reviewed 2026-12-12 · chem.batch with engine mace uses MACE-MPA-0 medium on structure inputs via TorchSim NVE. Check dtype and cueq when comparing the same start and seed.
  **Limit** · The hosted G4 route targets materials. Initial velocities use temperature_k, then NVE dynamics proceed without a thermostat. Verify the exact checkpoint and chemistry domain.
- [Batatia et al. on higher-order equivariant MACE force fields](https://arxiv.org/abs/2206.07697) · Reviewed 2026-12-12 · chem.batch uses the MACE model family for the materials branch. This paper describes the equivariant message-passing architecture underlying that branch.
  **Limit** · The paper predates the MPA-0 checkpoint and worker integration. It does not establish accuracy for a particular structure or throughput on hosted hardware.
