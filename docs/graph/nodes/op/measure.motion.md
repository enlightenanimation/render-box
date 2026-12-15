# measure.motion

Render Box operation · `op:measure.motion`

Measures a pose or curve file (motion, a render.motion.v1 .json: {fps, up: y|z (default z), ground (default 0), joints: {name: [[x, y, z] per frame]}, feet: [joint names], curves: {name: [value per frame]}, limits: {curve: [low,...

- Source: ops.py (OPS['measure.motion'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.motion, motion quality, motion verification, 运动质量评估

## Guidance

Measures a pose or curve file (motion, a render.motion.v1 .json: {fps, up: y|z (default z), ground (default 0), joints: {name: [[x, y, z] per frame]}, feet: [joint names], curves: {name: [value per frame]}, limits: {curve: [low, high]}}, in metres and seconds). Blockers: motion present (joint path length plus curve range at least min_motion, default 0.05: a still pose scores 0); jerk, the 99th percentile of the joints' third difference, under max_jerk (default 1000 m/s^3; a teleport fails it); foot skate, a foot's horizontal speed while within contact_height (default 0.05 m) of the ground and rising or falling under 0.1 m/s, under max_skate (default 0.15 m/s); ground penetration, the deepest joint under the ground, under max_penetration (default 0.02 m); and no curve sample outside its limits. A lane with nothing to read (no feet, no limits) is not_applicable. Writes out/metrics.json with the worst frame of each lane and a score from 0 to 1. The defaults are design figures, not yet calibrated on filmed motion. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for pose and curve files (feet, limits). Not for physics traces: use measure.trajectory.

## Choice

- Best for: pose and curve files (feet, limits)
- Not for: physics traces
- Instead: `measure.trajectory`
- Costs: cpu on cpu, start 45.0 s, 1 s per call (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 900 s
- Evidence (best_for, row): ops.py OPS['measure.motion'] guidance
- Evidence (costs, estimate): design estimate: plain arithmetic over the samples of one file
- Evidence (limits, row): ops.py OPS['measure.motion'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.trajectory'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.motion: writes out/metrics.json

## Linked from

- [Solve character motion from a JSON rhythm, style and program](../method/solve-character-motion-from-a-json-rhythm-and-program.md) (`method:solve-character-motion-from-a-json-rhythm-and-program`) verifies this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-web-motion-libraries](../skill/render-box-web-motion-libraries.md) (`skill:render-box-web-motion-libraries`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Zheng et al. on joint jitter, ground distance and foot skating, ICCV 2023](https://openaccess.thecvf.com/content/ICCV2023/papers/Zheng_Realistic_Full-Body_Tracking_from_Sparse_Observations_via_Joint-Level_Modeling_ICCV_2023_paper.pdf) · Reviewed 2026-12-12 · measure.motion checks joint smoothness and planted-foot slip. Record frame rate, contact_height, max_skate and max_jerk. Compare the paper’s use of jerk and skating as motion diagnostics.
  **Limit** · The paper reports average jerk. The worker checks the 99th percentile of third-difference magnitudes and needs four pose frames. Paper scores and local thresholds are not interchangeable.
