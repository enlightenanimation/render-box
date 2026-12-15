# Worked source: smallest useful music video

Written, not run. Operations: `sandbox.run` (bash entry `beats.sh`) makes the beat map and the cut plan; `ffmpeg.run`, `media.concat` and `measure.cuts` build and check the animatic; `recipe.json` lists the calls in order.

The three checks:
1. `out/song/beats.json` `check.jumpy_share` under 0.1, and `tracker_phase` equal to `loudest_phase` (the downbeat sits where the kick is).
2. `measure.cuts` with `cuts` from `out/plan.json` and `tolerance_frames` 1: no missed and no spurious cut.
3. `media.probe`: video length equals the song's within one frame.

Unverified lines are marked in the files: where the image keeps the beat_this checkpoint, and two FFmpeg options against the allowlist. `media.concat`'s parameters and the checkpoint's place in the image were read. Flash frames and dissolves come after check 2, never before.
