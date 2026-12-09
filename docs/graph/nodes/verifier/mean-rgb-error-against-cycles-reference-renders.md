# Mean RGB error against Cycles reference renders

Verifier · `verifier:mean-rgb-error-against-cycles-reference-renders`

Renderer quality benchmark comparing images to independent high-sample Blender Cycles references per scene, reporting mean absolute RGB error and frame time with fixed seeds and input hashes.

- Source: https://github.com/wrong-nebula/jolteon/blob/138fa41c225fd549b43886a9e65a6e68919f19fd/bench/README.md
- Also called: cycles reference, path tracer comparison, renderer benchmark

## Links

- alternative to [Golden image PSNR and percentile tolerance](golden-image-psnr-and-percentile-tolerance.md) (`verifier:golden-image-psnr-and-percentile-tolerance`): reference is an independent renderer, not a stored golden
- part of [Jolteon](../repo/wrong-nebula--jolteon.md) (`repo:wrong-nebula/jolteon`): verifier:mean-rgb-error-against-cycles-reference-renders locator names 'wrong nebula jolteon'
- requires [blender](../tool/blender.md) (`tool:blender`): verifier:mean-rgb-error-against-cycles-reference-renders summary names 'blender'
