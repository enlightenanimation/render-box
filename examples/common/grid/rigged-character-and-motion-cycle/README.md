# Smallest rigged character and walk (written, not run)

World source: `cast.json`, `path.json`, `options.json`. Calls in order:
1. `human.build` `{"cast": "cast.json"}` > `out/walker.blend` (a body on the `game_engine` skeleton with 52 face keys).
2. `motion.match` `{"path": "path.json"}` > `out/strips.json`: a 4 m walk assembled from the image's motion library.
3. `motion.retarget` `{"figure": "walker.blend", "strips": "strips.json", "options": "options.json", "name": "walk"}` > `out/walk.blend`, `out/walk.glb`, `out/motion.json`, `out/report.json`. `drift: in_place` keeps the walker on the spot for a cycle view.
4. `measure.motion` `{"motion": "motion.json", "max_skate": 0.05, "max_penetration": 0.01}`.
5. `blender.preview` of `walk.blend` from the side for a proof video, then `ffmpeg.run` to encode.

Unverified until run: the `skin` file name in `cast.json` (the operation description says `skin` is required and is a `.mhmat` from the pack's skins, but lists no file names; `rig` defaults to `game_engine` and the face parts default to plain ones); `intent` words the library accepts; the knee bone names in `limits` (taken from the game-engine naming) and the axis of knee flexion; whether `motion.match` yields an exact loop (it does not promise one, so cutting one stride and blending the seam is the next step).

Then add, in order: the loop cut, a run and an idle, holds on twos for toon looks, finger poses.
