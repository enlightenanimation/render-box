# Quad remesh bench against QuadriFlow

Verifier · `verifier:quad-remesh-bench-against-quadriflow`

Runs quad remeshers on a corpus of organic and mechanical models at fixed quad budgets in Blender and scores validity, irregular vertices, patch count, alignment, angle deviation, Hausdorff and mean distance, budget error and time, with acceptance thresholds against QuadriFlow.

- Source: https://github.com/marcgardent/openclare/blob/905c3ccab4eca68ec68ef5621b0d547c43d62088/bench/README.md
- Also called: Hausdorff, QuadriFlow comparison, quad remeshing benchmark, retopology metrics

## Links

- part of [openclare](../repo/marcgardent--openclare.md) (`repo:marcgardent/openclare`): verifier:quad-remesh-bench-against-quadriflow locator names 'marcgardent openclare'
- requires [blender](../tool/blender.md) (`tool:blender`): verifier:quad-remesh-bench-against-quadriflow summary names 'blender'
- verifies [Wavefront OBJ](../format/obj.md) (`format:obj`): read in marcgardent/openclare at 905c3ccab4ec: ALGORITHM.md names 'obj'
