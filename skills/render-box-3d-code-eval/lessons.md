# Lessons

When the loop scores a good program badly or a bad one well, add one line below as a rule, its reason and the run
that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Score a part in its own units with `align: none`: centring or normalising hides the commonest CAD error, a wrong
  dimension. A bracket 1.3 times too large keeps a perfect shape (IoU 1.0 with `normalize`) but scores about 0.55 IoU
  and 5 per cent Chamfer without it (contract test, 12 Dec 2026).
- Use perspective views, never orthographic ones, for silhouettes: two opposite orthographic silhouettes are mirror
  images, so six views would be three. Even with pinholes, a prism seen along its axis from both ends gives mirror
  silhouettes (the bracket's front and back, 12 Dec 2026), so the top and side views carry the depth.
- A view along a small shift can round to a perfect IoU at 256 pixels (a 0.02-unit shift of a 3-unit bracket: left
  view 1.0, front 0.966). Judge the mean of the six and read the Chamfer beside it; never one view alone.
- Measure a run that failed its own engine's checks only to learn from it: a `cad.build` part that is not watertight
  can still match the silhouettes well. Keep its blockers in the same version.
