# Blender Python and render regression suite

Verifier · `verifier:blender-python-and-render-regression-suite`

Blender's own regression layer: Python tests run headless against a large corpus of committed .blend, Alembic, USD, OBJ and other files, render tests compare Cycles/EEVEE output with stored reference images, and operator runners load files and fire every operator to catch crashes.

- Source: https://github.com/blender/blender/tree/47a9e6f267afdaca897d3a002952663b711b2290/tests/python
- Also called: blender render tests, bpy regression, operator fuzz, reference image compare

## Links

- part of [Blender](../repo/blender--blender.md) (`repo:blender/blender`)
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`)
- verifies [blender](../tool/blender.md) (`tool:blender`)
