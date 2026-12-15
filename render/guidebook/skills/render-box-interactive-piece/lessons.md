# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Advance only in `step(dt)` with a seeded generator, as `interactive.play` requires. Otherwise: game loops on the clock or `Math.random`, which cannot be replayed.
- Expose a goal in `getState()` and script a run that reaches it. Otherwise: no named goal, so a test proves nothing.
- Workers have no internet: use `vendor/` and files in the project. Otherwise: loading libraries or assets from the network.
- The page runs on a software renderer; measure step time early and cut counts. Otherwise: assuming GPU speed.
- Fixed internal size, whole-number scale, smoothing off. Otherwise: blurry pixel art in the canvas. Source: https://www.derekyu.com/makegames/pixelart.html

## Common failures and their fixes

- Non-deterministic: uses `Date.now`, `performance.now`, unseeded random or frame-rate dependent motion. Fix: fixed step, seeded generator, all time from the step counter.
- Blank or dull first frame until the visitor acts. Fix: start with motion and a default state.
- Needs instructions. Fix: one obvious interaction, and feedback on the first input.
- Network dependence (CDN scripts, web fonts). Fix: every file in the zip, relative paths.
- Too heavy for a phone or for CPU capture. Fix: cap particle counts and shader steps; scale the canvas, not the work.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From majidmanzarpour/threejs-game-skills, skills/threejs-game-director/SKILL.md (MIT).**
- Six phases in order: 1 loop and feel (brief, core loop, input, camera, physics, hit-stop and shake); 2 world and look (models, materials, lighting, budgets); 3 signature effects; 4 interface (HUD, menus, touch); 5 triage and performance (blank canvas, shader and NaN faults, mobile input); 6 QA and ship (screenshots, canvas pixels, motion captures, a bot playtest, production build).
- Asset work (3D, 2D, audio) is a side task called from any phase.
- Score the result on a fixed visual scorecard with anchors, from measured values, not opinion. The source's scorecard file was not read.
- Agent loop: **define** (the phase 1 brief), **add complexity** phase by phase, **judge**: `interactive.play` with an input script is the bot playtest; `web.snapshot` and `web.capture` give the screenshots and motion captures; `measure.visual` compares them.
- Heavy WebGL in SwiftShader runs about three hundred times slower than on an L4: a raymarched shader that takes a second a frame on CPU takes milliseconds on the GPU. Capture such a page with `web.capture.gpu`, not a longer `web.capture`.
- A GPU machine does not by itself give Chrome the GPU: headless Chrome falls back to SwiftShader without the driver's EGL and the right ANGLE flags. Read the renderer the capture reports before judging speed.
- GPU and SwiftShader frames of the same seeded shader differ in hash noise; compare a GPU capture only with another GPU capture.
- three.meshline's width is in pixels only with `sizeAttenuation: 0` and the material's `resolution` set to the canvas size; drive dashes from the seek time, not a clock. checked: vendor copy by test_render_meshline.py; licence read (MIT)
