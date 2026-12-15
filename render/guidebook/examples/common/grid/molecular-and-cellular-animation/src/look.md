# Look

goal: One caffeine conformer from SMILES, optimised, ready to render in ball-and-stick.
look: ball-and-stick, CPK colours, soft studio light (render step after this call)
checks:
- chem.run returns one optimised conformer
- chem.measure finds bond lengths within 0.05 angstrom of standard values
- The SMILES source is named on the end card
