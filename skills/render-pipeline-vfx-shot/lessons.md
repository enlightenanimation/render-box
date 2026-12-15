# Lessons

These rules come from published practice and studio pages, not yet from runs of this pipeline. When a run fails for
a reason this skill did not warn about, add one line: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune at each release.

## Rules

- **Naming late.** Fix every shot's name at breakdown; departments that invent their own names lose files between
  stages. Source: Netflix shot and version naming; https://github.com/rik-python/CC-VFX-Pipeline-AI-Centric
- **Baking the look into plates.** Keep the editorial look as a sidecar transform and return ungraded comps, or
  finishing grades twice. Source: Netflix VFX best practices.
- **Solving what cannot be solved.** A static or nodal shot has no parallax; choose a 2D track at breakdown rather
  than at matchmove. Source: https://github.com/kleer001/shot-gopher
- **Trusting the solve's error.** Stick a test object at three distances before lighting starts. Source:
  https://studio.blender.org/training/track-match-2/
- **Frame numbers that disagree.** Write the numbering start into `shots.json`; tools differ between 0001 and 1001.
  Source: https://github.com/kleer001/shot-gopher
- **Proxies taken for finals.** Keep review proxies in review storage and deliver only frames named by a FINAL note.
  Source: Netflix VFX best practices.
- **A lossy comp fails "unchanged outside the effect".** x264 spends bits differently across the whole frame once
  an element is added, so pixels far from it change. Compare and deliver lossless frames. Source: this skill's proof
  piece, measured with `measure.visual` (14 Dec 2026).
- **Chroma format reads as colour.** A 4:4:4 reference against a 4:2:0 review proxy of the same grade measured
  ΔE 10.7 on a noisy plate; at one format it measured 0. Source: this skill's proof piece (14 Dec 2026).

## From practitioners (14 Dec 2026, see SOURCES.md)

- Script breakdown, bid and shot naming: Names typed by hand; a version without padding; bidding from a script alone.
- Plate turnover and ingest: Cropped, scaled or re-contained plates; missing handles; camera data dribbled out; clip names as file names.
- Matchmove: Guessing distortion on long lenses; approving from one frame; CG rendered at plate size when the undistorted plate is larger.
- Roto and prep: Parts of the subject missing from the matte; flicker repaired twice in two tools; edges judged only at fit view.
- Layout: No metric scale from a single photo; splat or model placed by eye.
- Animation and effects: Generic elements that drift from the plate.
- Lighting and render: No reference captured; matching by eye on an uncalibrated view.
- Compositing: Premult fringes; over-clean inserts; grain and black level changing between shots.
- Dailies and client review: Different transform per review; untagged colour in the movie; unversioned files.
- Delivery: Fixing the delivered file instead of the source; dropped frames found by the client.
