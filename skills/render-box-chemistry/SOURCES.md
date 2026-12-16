# Sources: render-box-chemistry

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's recipe (`images/render_cpu.sh`), its build probe, `worker/chem_run.py` and runs of it on the libraries below.

- RDKit, https://github.com/rdkit/rdkit, BSD-3-Clause: SMILES parsing, sanitising, ETKDGv3, MMFF94 and UFF, InChI.
- SELFIES, https://github.com/aspuru-guzik-group/selfies, Apache-2.0: SELFIES to SMILES.
- ASE, https://gitlab.com/ase/ase, LGPL-2.1-or-later: atoms, BFGS, Langevin, velocity Verlet, extxyz.
- tblite, https://github.com/tblite/tblite, LGPL-3.0-or-later: GFN2-xTB through its ASE calculator.
- PySCF, https://github.com/pyscf/pyscf, Apache-2.0: the RHF example.
- Cantera, https://github.com/Cantera/cantera, BSD-3-Clause: GRI-Mech 3.0 equilibrium in the build probe.
- pymatgen, https://github.com/materialsproject/pymatgen, MIT: space groups, StructureMatcher, oxidation states.
- PoseBusters, https://github.com/maabuu/posebusters, BSD-3-Clause: the `mol` configuration's checks.
- spyrmsd, https://github.com/RMeli/spyrmsd, MIT: symmetry-corrected RMSD.
- MDAnalysis, https://github.com/MDAnalysis/mdanalysis, LGPL-3.0-or-later: DCD reading and per-frame RMSD.
