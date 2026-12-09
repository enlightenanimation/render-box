# Video depth AbsRel and delta after scale-and-shift alignment

Verifier · `verifier:video-depth-abs-rel-and-delta-after-scale-shift-alignment`

Score predicted video depth against ground truth (Sintel, Bonn, KITTI) per sequence: resize predictions to GT size, align with one scale-and-shift (or median) across the sequence, clip to a max depth, and average metrics weighted by valid pixels.

- Source: https://github.com/Junyi42/monst3r/blob/574cc77ad278bad582f470e5382624e01f8769a7/depth_metric.ipynb
- Also called: abs rel, delta 1.25, monst3r depth metric, sintel bonn kitti depth, video depth evaluation

## Links

- part of [MonST3R](../repo/junyi42--monst3r.md) (`repo:junyi42/monst3r`): verifier:video-depth-abs-rel-and-delta-after-scale-shift-alignment locator names 'junyi42 monst3r'
