# Body motion from mocap or the library

A walk, a run or a crowd's background action can start from captured motion instead of hand keys; the blocking and
polish passes then work on top of it.

- **Along a path.** Write `path.json` (`render.motion_path.v1`): points `{at: [x, y], intent}` in metres on the
  ground, with `hold_s` to stand and act at a point and `face_deg` to face somewhere while holding (0 is +Y, 180 is
  -Y). `motion.match {path}` picks clips from the image's open library (CC0 and CMU mocap) by the intent's words and
  speed, enters each at its nearest pose and crossfades the seams. Read `report.json`'s `point_miss_m` (how far the
  figure ends from each point) and `seam_pop_ratio` (above about 3, a seam pops) before you use it.
- **Onto the figure.** `motion.retarget {figure, strips}` (the `strips.json` above) or `{figure, source}` (a `.bvh`,
  `.fbx` or `.glb`) keys it on a `human.build` figure, or any `.blend` with one armature. `options` (a `.json`,
  `render.motion_retarget.v1`) can name a bone map and the cleanup: `jitter_hz` for a noisy capture, `drift` to keep
  a loop in place, `foot_lock` (on by default) and `limits` to clamp a joint.
- **Measure it.** Both write `motion.json` for `measure.motion`; `report.json` gives each cleanup pass's jerk, skate
  and penetration before and after. The `.blend` holds one action named after `name`, from frame 1: append it to the
  shot's file, or render it as it is.
- **Into previs.** `<name>.curves.jsonl` is the same motion as `previs.render`'s body layer for that figure:
  list it in the figure's `body`. Its root location carries the travel, so give the figure one mark, or retarget
  with `drift: in_place` and let the marks move it.

## From a filmed person

- **Body and hands on GPU.** Read `render-box-identity` for consent and `video.mocap`. Check leg visibility
  and `travel_depth_from` in `out/report.json` before using root motion. Measure the resulting `out/motion.json`
  with `measure.motion` and check planted feet on the target rig.
- **Face and body on CPU.** `video.pose_track {video}` reads one person on CPU with MediaPipe's Pose and Face Landmarkers
  (Apache-2.0; nothing that needs SMPL or InsightFace). Film the whole body, still camera, plain light. It writes
  `track.bvh` (CMU bone names: `motion.retarget {figure, source: "track.bvh"}` maps it by itself), `face.json` (the 52
  ARKit curves, `face.from_audio`'s schema, so `face-derive` takes it as a voice's face) and `motion.json`.
- **Check it before you use it.** Read `report.json`: `frames_with_body` against `frames` (gaps are filled in a
  straight line), and the jerk and skate. Run `measure.motion` on `motion.json`. Fingers are not tracked and a jump
  stays on the ground; a moving camera needs `travel: in_place`.

## A 2D cut-out puppet

`puppet.render {rig, curves?, motion?, face?, audio?}` draws picture layers with pivots (`render.puppet_rig.v1`,
described in the op's guidance) and is the first choice over a hand-built `rig.js` page. The same files drive it: keyed
`.curves.jsonl` rows per part, a `motion.json` or `.bvh` (`video.pose_track`'s, `motion.match`'s or a retarget's) seen
from the front or side, where a part with `joint`, `toward` and `aim` lies along that bone, and a `face.json` that swaps
the mouth sprite by `jawOpen` (from the voice through `face.from_audio`, or from a filmed face). Measure its
`motion.json` with `measure.motion` (give feet a `contact` point and joints `limits`), and after each rig or key edit
save `out/` in the world and run `world_render_diff` on the clip to see what the edit changed on screen.
