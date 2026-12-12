# Lessons

When an instrument passes or fails a picture wrongly at a gate, add one line below as a rule, its reason and the gate
that taught it (for example: "Mask the hands before flow on piano shots: key motion read as a tilt, shots S03 r1").
Keep only rules that still hold, and prune the list at each release.

## Rules
- A learned similarity (`lpips`, `dino`) is one term beside the pixel lanes, never a gate on its own: CLIP-class scores
  reward a picture that reads as the subject while the layout is wrong, and DINO forgives the small moves SSIM catches.
  Declared with the two lanes on 12 Dec 2026 (map part 1, move 2: DINOv2 had been `not_measured`).
- Calibrate `max_lpips` and `min_dino` on a known good and a known broken pair of the shot before freezing them: the
  readings move with the decode size (`width`, `height`), and a frame under 64 px a side is scaled up for LPIPS alone.

## Choosing and checking image components

For a local difference map align the inputs and check their data range before using `scikit-image`. The `dinov2-small` encoder measures feature similarity. Inspect geometry separately when layout matters. The perceptual metric pairs `lpips-alex-lin` with `torchvision-alexnet`. A poor distance for identical images points to preprocessing, model pins or input order before it points to a creative change.
