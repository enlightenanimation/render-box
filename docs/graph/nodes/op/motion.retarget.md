# motion.retarget

Render Box operation · `op:motion.retarget`

Puts motion on a figure (figure: a .blend with one armature, such as human.build's) and cleans it up, in the image's Blender.

- Source: ops.py (OPS['motion.retarget'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: motion.retarget, retarget skeleton, transfer animation, 动作重定向

## Guidance

Puts motion on a figure (figure: a .blend with one armature, such as human.build's) and cleans it up, in the image's Blender. The motion is source (a .bvh, .fbx or .glb: mocap or any animated skeleton; animation names one of several; fps resamples it) or strips (motion.match's strips.json, read from the image's motion library). Bones are matched by name, with prefixes and case ignored, from presets (cmu, mixamo_names, game_engine, rigify, vroid, vrm_humanoid; a figure whose bones carry VRoid or VRM humanoid names, a VRM avatar imported with the vrm extension, gets the map turned onto its names) or the one naming the most source joints; each figure bone turns as its source bone turns from rest, whatever either rest pose, and the hips travel scaled by the two hip heights. options is a JSON file (render.motion_retarget.v1): bone_map (a preset or {figure bone: source joint}) and cleanup: jitter_hz (zero-phase low-pass, 0 off), drift (keep, in_place, detrend), ground (true), foot_lock (true: a ball within plant_height 0.08 m and slower than plant_speed 0.6 m/s is held where it plants by two-bone leg IK, eased over lock_blend 3 frames), limits ({bone: {x|y|z: [low, high]}} in degrees on the bone's pose, clamped), exaggerate (default 1: each bone's turn from its mean pose scaled, 0.25 to 3) and hold_every (default 1: each pose held that many frames, on twos or threes for stop-motion timing, applied last). Writes out/<name>.blend (the action <name> on the armature, frames from 1), out/<name>.glb (modifiers applied, skinned, that one animation, no shape keys), out/<name>.curves.jsonl (previs.render's body layer for the same figure: {bone, ch, f, v} rows, each bone's rot.w|x|y|z and the root's loc.x|y|z, frames from 0; the root's loc carries the travel, so give previs one mark or use drift in_place), out/motion.json (render.motion.v1 for measure.motion: every bone's head, the balls as feet, limited bones as curves) and out/report.json (render.motion_facts.v1: bone map, scale, each limb's end-effector error over its length, the largest bone-direction error, and each cleanup pass's jerk, skate and penetration before and after). State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for putting mocap on a figure and cleaning it. Not for clips along a path: use motion.match.

## Choice

- Best for: putting mocap on a figure and cleaning it
- Not for: clips along a path
- Instead: `motion.match`
- Costs: cpu on cpu, start 45.0 s, 30 s per call (estimate)
- Limits: wall 900 s
- Evidence (best_for, row): ops.py OPS['motion.retarget'] guidance
- Evidence (costs, estimate): design estimate: Blender's start, the figure's file, numpy retarget and cleanup, every bone keyed each frame of a 10 s clip, a .blend and a GLB; not yet measure
- Evidence (limits, row): ops.py OPS['motion.retarget'] params and guidance
- Evidence (instead, row): ops.py OPS['motion.match'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row motion.retarget: its guidance names Blender

## Linked from

- [Build a modular rigged 3D character from a design sheet](../method/rig-modular-characters.md) (`method:rig-modular-characters`) uses this
- [SMF: template-free, rig-free animation transfer](../paper/smf-animation-transfer.md) (`paper:smf-animation-transfer`) alternative to this
- [prompt2rig](../repo/blendi-remade--prompt2rig.md) (`repo:blendi-remade/prompt2rig`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Fighting-game 2D-look 3D](../style/anime--fighting-game-2d-look-3d.md) (`style:anime/fighting-game-2d-look-3d`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Footskate Cleanup for Motion Capture Editing](https://research.cs.wisc.edu/graphics/Gallery/kovar.vol/Cleanup/) · Reviewed 2026-12-12 · For motion.retarget, label contact intervals independently and measure world-space foot motion while each planted foot should stay still.
  **Limit** · A rigid foot can conceal joint popping or leg stretching. Inspect transitions, pelvis continuity and intended pivots.
