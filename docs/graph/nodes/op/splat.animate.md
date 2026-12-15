# splat.animate

Render Box operation · `op:splat.animate`

Moves a Gaussian splat set over time (a 3D Gaussian splatting PLY).

- Source: ops.py (OPS['splat.animate'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: splat.animate, 高斯泼溅动画

## Guidance

Moves a Gaussian splat set over time (a 3D Gaussian splatting PLY). mode dissolve (default) scatters each splat along its own seeded direction, drifting up, while its opacity falls, strength scene radii by the end; reveal sweeps a plane along axis (default x) that hides the splats beyond it and scatters those in its band; field carries them through a velocity grid a simulation wrote with sandbox.run: field is an .npz of origin (3), spacing and velocity (X x Y x Z x 3, or frames x X x Y x Z x 3), in scene units per second, times strength (default 1). seconds default 2, fps 24, seed 0; at most 30 million position values. Writes out/motion.npz (positions frames x splats x 3, opacity in the file's logit form), out/splat_motion.py (blender.render's script, with the same .ply in its splats and motion.npz as an input: it sets the cloud's points on every frame) and out/report.json (count, no_jumps). The splats keep their baked colour and light while they move. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for moving or dissolving a splat set. Not for camera moves: use splat.camera_path.

## Choice

- Best for: moving or dissolving a splat set
- Not for: camera moves
- Instead: `splat.camera_path`
- Costs: cpu on cpu, start 45.0 s, 5 s per call (estimate)
- Limits: at most 30 million position values; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 600 s
- Evidence (best_for, row): ops.py OPS['splat.animate'] guidance
- Evidence (costs, estimate): design estimate, not a live call: numpy over every splat on every frame
- Evidence (limits, row): ops.py OPS['splat.animate'] params and guidance
- Evidence (instead, row): ops.py OPS['splat.camera_path'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [3D Gaussian Splatting for Real-Time Radiance Field Rendering (Kerbl et al., 2023)](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · Reviewed 2026-12-14 · splat.animate edits the paper's per-splat positions and logit opacities frame by frame, the representation Blender's splat import reads.
  **Limit** · Moved splats keep their baked colour and shading; a large move shows light that no longer matches where the splat now is.
