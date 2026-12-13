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

Puts motion on a figure (figure: a .blend with one armature, such as human.build's) and cleans it up, in the image's Blender. The motion is source (a .bvh, .fbx or .glb: mocap or any animated skeleton; animation names one of several; fps resamples it) or strips (motion.match's strips.json, read from the image's motion library). Bones are matched by name, with prefixes and case ignored, from presets (cmu, mixamo_names, game_engine, rigify) or the one naming the most source joints; each figure bone turns as its source bone turns from rest, whatever either rest pose, and the hips travel scaled by the two hip heights. options is a JSON file (render.motion_retarget.v1): bone_map (a preset or {figure bone: source joint}) and cleanup: jitter_hz (zero-phase low-pass, 0 off), drift (keep, in_place, detrend), ground (true), foot_lock (true: a ball within plant_height 0.08 m and slower than plant_speed 0.6 m/s is held where it plants by two-bone leg IK, eased over lock_blend 3 frames), limits ({bone: {x|y|z: [low, high]}} in degrees on the bone's pose, clamped). Writes out/<name>.blend (the action <name> on the armature, frames from 1), out/<name>.glb (modifiers applied, skinned, that one animation, no shape keys), out/<name>.curves.jsonl (previs.render's body layer for the same figure: {bone, ch, f, v} rows, each bone's rot.w|x|y|z and the root's loc.x|y|z, frames from 0; the root's loc carries the travel, so give previs one mark or use drift in_place), out/motion.json (render.motion.v1 for measure.motion: every bone's head, the balls as feet, limited bones as curves) and out/report.json (render.motion_facts.v1: bone map, scale, each limb's end-effector error over its length, the largest bone-direction error, and each cleanup pass's jerk, skate and penetration before and after). State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row motion.retarget: its guidance names Blender

## Linked from

- [Build a modular rigged 3D character from a design sheet](../method/rig-modular-characters.md) (`method:rig-modular-characters`) uses this
- [SMF: template-free, rig-free animation transfer](../paper/smf-animation-transfer.md) (`paper:smf-animation-transfer`) alternative to this
- [prompt2rig](../repo/blendi-remade--prompt2rig.md) (`repo:blendi-remade/prompt2rig`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Footskate Cleanup for Motion Capture Editing](https://research.cs.wisc.edu/graphics/Gallery/kovar.vol/Cleanup/) · Reviewed 2026-12-12 · For motion.retarget, label contact intervals independently and measure world-space foot motion while each planted foot should stay still.
  **Limit** · A rigid foot can conceal joint popping or leg stretching. Inspect transitions, pelvis continuity and intended pivots.
