# Held-out view PSNR/SSIM/LPIPS benchmark

Verifier · `verifier:held-out-view-psnr-ssim-lpips-benchmark`

Train a radiance-field or splat model per scene of a standard set (Mip-NeRF 360, Tanks and Temples, NeRF synthetic) without eval, then evaluate checkpoints on held-out views with PSNR, SSIM and LPIPS plus Gaussian count and time.

- Also called: 3DGS benchmark, MipNeRF360 benchmark, novel view synthesis eval

## Links

- part of [gsplat](../repo/nerfstudio-project--gsplat.md) (`repo:nerfstudio-project/gsplat`)
- part of [3DGRUT](../repo/nv-tlabs--3dgrut.md) (`repo:nv-tlabs/3dgrut`)
- uses [LPIPS](lpips.md) (`verifier:lpips`)
- verifies [Gaussian splat PLY](../format/gaussian-ply.md) (`format:gaussian-ply`)

## Linked from

- [Reconstruct a splat from video through typed agent tools with a frozen holdout](../method/reconstruct-a-splat-from-video-through-typed-agent-tools-with-a-frozen-holdout.md) (`method:reconstruct-a-splat-from-video-through-typed-agent-tools-with-a-frozen-holdout`) uses this
