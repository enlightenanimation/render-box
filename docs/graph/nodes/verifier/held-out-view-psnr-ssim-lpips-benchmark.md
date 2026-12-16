# Held-out view PSNR/SSIM/LPIPS benchmark

Verifier · `verifier:held-out-view-psnr-ssim-lpips-benchmark`

Train a radiance-field or splat model per scene of a standard set (Mip-NeRF 360, Tanks and Temples, NeRF synthetic) without eval, then evaluate checkpoints on held-out views with PSNR, SSIM and LPIPS plus Gaussian count and time.

- Source: https://github.com/nerfstudio-project/gsplat/blob/512d366b67073d77ca099ede742683c165dfc23b/examples/benchmarks/basic.sh
- Also called: 3DGS benchmark, MipNeRF360 benchmark, novel view synthesis eval

## Links

- part of [gsplat](../repo/nerfstudio-project--gsplat.md) (`repo:nerfstudio-project/gsplat`): read in nerfstudio-project/gsplat at 512d366b6707: docs/source/tests/eval.rst, docs/source/tests/profile.rst, docs/source/tests/tests.rst
- part of [3DGRUT](../repo/nv-tlabs--3dgrut.md) (`repo:nv-tlabs/3dgrut`): read in nv-tlabs/3dgrut at dfd3d54c8c61: scripts/benchmark/mipnerf360.sh, scripts/benchmark/mipnerf360_ncore.sh, scripts/benchmark/mipnerf360_nht.sh and 7 more
- uses [LPIPS](lpips.md) (`verifier:lpips`): verifier:held-out-view-psnr-ssim-lpips-benchmark summary names 'lpips'
