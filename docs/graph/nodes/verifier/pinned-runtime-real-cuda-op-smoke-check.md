# Pinned runtime check with real CUDA operations

Verifier · `verifier:pinned-runtime-real-cuda-op-smoke-check`

After installing a model runtime, compare Python and every package version with a lock file, import the pipeline, then run tiny known-answer GPU operations (connected components, NMS, attention) so a broken build fails before a real job.

- Source: https://github.com/toyxyz/toyxyz_rgbmocap
- Also called: cuda smoke test, runtime lock verification, verify_prompthmr

## Links

- part of [RGB MoCap](../repo/toyxyz--toyxyz_rgbmocap.md) (`repo:toyxyz/toyxyz_rgbmocap`)
