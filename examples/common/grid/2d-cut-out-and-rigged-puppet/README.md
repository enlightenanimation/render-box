# 2D cut-out first test (written, not run)

Two calls.
1. `sandbox.run` `{"entry": "make_parts.py", "runtime": "python"}` writes five PNG parts under `out/parts/`.
2. `puppet.render` `{"rig": "rig.json", "curves": "wave.curves.jsonl", "frames": 48, "name": "wave", "view": "front"}` with the parts as inputs under `parts/`. Output: `out/wave.mp4`, `out/motion.json`, `out/report.json`.

`rig.json` follows `render.puppet_rig.v1` as the operation's live description lists it (size, fps, background, px_per_m, ground_y, parts with id, image, pivot, at, parent, z, sprites, limits; mouth with part, channel and sprite thresholds). Unverified until run: the exact shape of `limits` (written here as `{"rot": [low, high]}` in degrees), of `sprites` on a part (written as a name-to-file map), the `background` colour form, and whether `at` for a child is in the parent's pixel space. `wave.curves.jsonl` holds 96 rows `{part, ch: "rot", f, v}`: the upper arm swings between -120 and 0 degrees and the forearm between -115 and -5, both inside their limits, and frame 48 would equal frame 0.

The three checks:
1. `media.probe`: 512 x 512, 24 frames per second, 48 frames.
2. `measure.motion` on `out/motion.json`: motion is present and no curve leaves its limits.
3. `measure.visual`: the first frame against the frame after the last (render 49 frames and compare frame 48 with frame 0), `expect: "same"`, `min_ssim` 0.99: the loop closes.

A magenta background is used on purpose: any magenta pixel inside the arm's joint overlap is a gap.
