# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- The frame after the last must equal the first; render one extra frame and compare it with frame 0. Otherwise: comparing the last frame with the first and calling it a loop.
- Make every motion periodic by construction: noise sampled on a circle, whole-number cycles. Otherwise: using free noise or simulation and trying to fix the seam afterwards. Source: https://www.youtube.com/watch?v=na7LuZsW2UM
- Write seed and settings beside the output; the same seed must give the same picture. Otherwise: not saving the seed and settings. Source: https://www.reddit.com/comments/1wlpq1t
- It takes one fragment shader; keep feedback effects for a later tool. Otherwise: writing a multi-buffer Shadertoy piece for `glsl.render`.
- Render frame 0, the middle and the last first and judge the still. Otherwise: judging motion before composition. Source: https://www.youtube.com/watch?v=1q7dORuGe6I
- Drive motion with periodic functions, or blend the bake's last 20 frames into the first. Otherwise: free simulation in a 3D loop. Source: https://www.youtube.com/watch?v=dZBHS1tTE6s

## Common failures and their fixes

- A visible seam. Fix: no raw time anywhere; test the wrap frame.
- Noise that does not return. Fix: sample noise along a circle, or use periodic noise.
- Muddy colours. Fix: fixed small palette; map values to palette entries, not to free hues.
- GIF too large or banded. Fix: lower frame rate and size, fixed palette with dither.
- Cannot be made again. Fix: save seed and parameters beside every output.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From charlie947/motion-graphics-skills `loop-cover` (MIT).**
- Not verified: `palettegen` and `paletteuse` were not found in the worker allowlist grep; GIF output may need `sandbox.run`.
- Motion is a pure function of time with one clean cycle across the whole length, so the last frame flows into the first.
- **Rotate the loop so frame 1 is the finished picture**: feeds and previews show frame 1 as a still. Frame i draws time `((i + offset) mod N) / fps`.
- Only one named element moves; on a flat image, mask it by colour, soften the edge a few pixels and change only those pixels.
- **Measure the seam, do not eyeball it**: scale frames small and grey, take mean absolute difference. Seam = last frame against first; excursion = largest difference of any frame from the first. Their shipped values: seam 0.0 to 0.3, excursion about 0.7 to 2.8; an excursion near zero means nothing visible moves.
- For GIF, no dithering: dither adds flicker to every frame of a flat image.
- **Mapping.** Seam and excursion are two numbers for the look definition; compute with `video.frames` plus `measure.visual`. **Loop position:** judge and compare.

**From scenario-labs/skills `scenario-motion-loops` (MIT).**
- **What it teaches.** One HTML file, one `draw(ctx, w, h, t, P)` that paints the frame at `t` seconds; **every period in the drawing divides the loop length** (12 s), so the frame at 12 s equals the frame at 0 s by construction. A `?t=3` address freezes a frame for review. Checks before any video: determinism (same `t`, same pixels) and the seam; stills at 0, 3, 6, 9 s to look at; then 1920x1080 at 24 fps, and the same page at 1080x1920. Tone and palette are parameters, so one loop serves a brand in several tones.
- **Mapping.** Stills = `web.snapshot` at four times; determinism = two snapshots at one time compared with `measure.visual`. **Loop position:** write source, judge, then render.
