# Chemistry replicas on a Spot G4

`chem.batch` reserves the whole GPU. A single sizing call on 12 December 2026 ran eight rows of 1,008
copper atoms for 50 MACE steps on a Spot G4. It took 97.4 seconds and peaked at 82,405 MiB.
The same load exhausted L4 memory. Start with a few rows and increase the count only after checking
the energy drift and peak memory for the structure you use.

The measurement used mace-torch 0.3.17, torch-sim-atomistic 0.7.0, torch 2.14.1+cu130,
cuEquivariance 0.10.0 and cuEquivariance-torch 0.10.0. This is one observation of one workload.
Check the median warm runtime separately when evaluating a new model.
