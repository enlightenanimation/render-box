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
