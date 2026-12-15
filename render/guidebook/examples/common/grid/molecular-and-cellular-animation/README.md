# Molecular and cellular animation

The smallest version of skill `render-box-molecular-and-cellular-animation`, as a source-only world.

1. Send `chem.run {smiles: ..., engine: "mmff", conformers: 1, optimize: true}, then chem.measure on its structure`.
2. Judge it as the skill's Judge line says.

Not run: chem.run needs RDKit, which the Mac lacks. On the farm it is the chem.run smoke case with this SMILES; the Blender render step after it is the blender_molecules case.
