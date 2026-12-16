---
name: render-box-interactive-piece
description: Make something a visitor plays with in a browser - a web toy that follows the pointer, a shader with sliders, a seeded generative piece that changes on a click, a one-screen micro-game, an interactive chart or map, a scroll-driven explainer or a small Godot build - as a self-contained build that runs offline, proved by a headless play that repeats exactly from its seed, with a short capture and a poster. Use it for "a little web toy where the particles follow my mouse", "a shader I can play with", "a tiny browser game with arrow keys", "an interactive version of this chart", "art that changes each time you click". Not for a video of something that only looks interactive, a loop nobody touches, or game assets alone.
---

# Interactive piece

Use it when the deliverable is the thing people touch. Send a video of something that only looks interactive to `render-box-app-and-website-demo`, a loop nobody touches to `render-box-seamless-loop-and-generative-artwork`, and game assets alone to `render-box-2d-sprite-tileset-and-ui-kit`. A branching text story is an ink story: `story.compile`, then `interactive.play` with the ink engine.

## What done looks like

- A self-contained web build: one folder with `index.html` and its files, zipped, working offline with no network request.
- A 10 to 20 second capture of it being used (a recorded input path), 16:9 or 9:16, and a poster still.
- It passes `interactive.play`: two runs from the same seed agree tick by tick, with no softlock, no runtime error, every assertion true, any stated goal reached and every checkpoint within tolerance.
- It looks good untouched: the first frame with no input is not blank.

## Define the look first

1. **`brief.md`:** the one interaction (pointer, touch, keys, a slider, sound) and the one visual idea. One of each.
2. **`look.json`:** the style (Shader and generative by default), the palette, the canvas size (1280x720 by default, scaling to the window).
3. **`params.json`:** 3 to 6 parameters a visitor can change, each with a range and a default.
4. **`input_script.json`** (schema `studio.input_script.v1`): the recorded input path used for the test and for the capture: fps 60, ticks, inputs as tick, action and down, milestones, a goal, assertions and checkpoints.
5. **From the person:** where it will be embedded, brand colours, whether phones must be supported.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, sub-look Icon and UI motion: goal: A small toy: toggles and sliders that animate flat icons · look: every control responds within 100 ms; Moves of 150 to 400 ms; 4 colours; State readable from getState; First frame is not blank · fixed: what the person supplied (product, logo, footage, words, data) · checks: `interactive.play` determinism holds; each action changes a state value; no runtime errors; then seen: it reads at phone size and nothing looks unfinished · judge at: states 1, 10 and the last of the input script · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-interactive-piece`; the style file, here `docs/styles/flat-vector.md`; `render-box-web-play` (for `interactive.play`); `render-studio-shots` (for `media.verify`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with interactive piece"}`; `docs_list {q: "what number passes for interactive piece"}`; `docs_list {q: "what should I do first on interactive piece"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/state.js` · `src/input.json` · `src/make_script.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `interactive.play` on the project in `src/` with `src/input.json`, 2 runs, one seed as saved in the recipe; it writes a state trace, frames and a determinism verdict. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At states 1, 10 and the last of the input script: determinism holds across the 2 runs; each action changes a state value; no runtime error; `media.verify` on the trailer capture at its planned length. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey rectangles with the state and step function working, check: the step function gives the same state for the same inputs · 2 test surface and a passing input script, check: the input script passes; determinism holds · 3 final shapes and palette (lookup), check: palette as briefed; hit areas unchanged · 4 feedback on every action (within 100 ms) (lookup), check: feedback within 100 ms of every action · 5 polish: easing, particles, sound cues (lookup), check: determinism still holds · 6 trailer capture from the input script (lookup), check: the trailer decodes at its planned length. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a person operates it. Not for a generator: generated art may be one of its assets.

## Steps

1. **Write the state function.** The whole piece is `state = step(state, dt, inputs)` and `draw(state)`: no wall clock, a seeded random generator, a fixed step of 1/60 s. This is what makes it testable and capturable.
2. **Expose the test surface:** `window.__game = {step(dt), sendAction(name, down), getState(), actions}`. `getState` returns plain numbers a test can assert on (positions, score, parameter values). For a toy with no goal, the actions are things like `pointer_to_centre`, `click`, `param_up`.
3. **Draw.** Canvas 2D for sprites and lines; WebGL (three.js from the vendored libraries, or raw) for shaders with the inputs as uniforms. `web.capture` and `web.snapshot` draw in SwiftShader on CPU: stay under 100,000 particles in 2D, keep shader cost modest, and measure step time early. Heavy WebGL (a raymarched shader, many lit meshes, post-processing, a large splat) is captured with `web.capture.gpu` on an L4 instead (see GPU capture).
4. **Still check.** `web.snapshot` of the first frame and of a frame after a few scripted steps. The resting state must be attractive and nothing blank.
5. **Play it headless.** Zip the build and run `interactive.play` with the project, the web engine, the input script and a seed. Read the blockers: determinism, softlocks, runtime errors, assertions, goal. Look at the checkpoint images. A determinism failure means something reads the clock or unseeded randomness: find it before anything else.
6. **Explore.** Run again with the random policy and 8 runs to reach states the script never does.
7. **Capture.** A capture page replays the input script on the seek clock (state recomputed from tick 0 up to the tick for time t, cached forward) and draws a cursor or a touch dot; record it with `web.capture`, or `web.capture.gpu` for heavy WebGL.
8. **Package.** The zip, the capture, the poster, and a short README with the controls and the embed code (an iframe with width, height and lazy loading).

A worked source for the smallest version is in `examples/common/grid/interactive-piece/` (written from reading, not run).

## Add complexity in this order

1. A static first frame that already looks good.
2. Motion over time with no input.
3. One input that changes one thing clearly.
4. Parameters and a small control panel (or keys).
5. Feedback for input within 100 ms: a ripple, a sound, a highlight.
6. For a game: one mechanic, one win state, one fail state.
7. Sound through WebAudio, started by the first gesture.
8. Touch layout and phone performance.

Sprites and rigged 2D characters: the image vendors PixiJS 8 (`vendor/pixi.min.js`, and `vendor/pixi.min.mjs` as a module) and the MIT DragonBones player for Pixi (`pixi-dragonbones-runtime`) as modules under `vendor/dragonbones/`. Map the bare name with `<script type="importmap">{"imports": {"pixi.js": "./vendor/pixi.min.mjs"}}</script>`, then in a module script `import {PixiFactory} from "./vendor/dragonbones/index.mjs"`, load `puppet.export`'s `skeleton_ske.json`, `skeleton_tex.json` and `skeleton_tex.png` with `Assets.load`, and `PixiFactory.factory.buildArmatureDisplay(...)` plays its timelines. Software rendering keeps a dozen armatures at 60 frames a second only on small canvases.

Wide or dashed lines: the image vendors three.meshline 2.0.0 (MIT) at `vendor/meshline/THREE.MeshLine.js`, an ES module under the same import map. `new MeshLineMaterial({lineWidth: 6, sizeAttenuation: 0, resolution: new THREE.Vector2(w, h)})` draws 6 pixels wide whatever the distance; without `resolution` the width is wrong. A light trail is `dashArray`, `dashRatio` and a `dashOffset` set from `t`, so a seek draws the same trail.

Scanned places: the image vendors Spark 2.4 (MIT), the Gaussian splat viewer for three.js, under `vendor/spark/` with the three.js 0.181 modules it imports (`three-module`). Map `{"imports": {"three": "./vendor/spark/three.module.min.js"}}`, import `{SplatMesh}` from `./vendor/spark/spark.module.min.js`, add `new SplatMesh({url: "scene.ply"})` (or `.spz`,
`.splat`) to a three scene and orbit it. Splats ignore scene lights. Capture large splats with `web.capture.gpu`: software
WebGL in `web.capture` draws a small one at a few frames a second.

## GPU capture

`web.capture.gpu` records the same HyperFrames page as `web.capture`, with Chrome drawing WebGL on an NVIDIA L4
(HyperFrames' hardware mode: ANGLE over the driver's EGL). Before the first frame it asks Chrome for its WebGL
renderer and fails the call by name when that is software, so a capture never runs at CPU speed unnoticed; the report
names the renderer. Measured on an L4 (14 Dec 2026): a 64-step raymarched 1080p fragment shader drew in 3.2 ms a
frame, against 1,120 ms in SwiftShader.

- **Choose by cost:** a page whose step time in a `web.snapshot` run is above about 30 ms a frame goes to the GPU; DOM,
  CSS, 2D canvas and small three.js scenes stay on `web.capture`, which is cheaper.
- **Compare like with like:** the GPU and SwiftShader round floating point differently (hash noise and `fract` of a
  large number change most), so judge a GPU capture against an earlier GPU capture, not against a CPU snapshot.
- **Whole on one machine:** the GPU capture is not split into parts; keep it to the 10 to 20 second capture.

## Sub-kinds

- **Web toy:** no goal; must look good untouched. Test with the random policy and checkpoints only.
- **Steerable shader:** pointer, time and 3 to 5 sliders as uniforms; a button that saves a still; a link with its parameters reproduces the picture.
- **Seeded generative piece:** a click or key gives a new seed; the seed is visible and carried in the address.
- **Micro-game:** one screen, one mechanic, 30 to 90 seconds; a goal milestone and assertions in the input script; sprites from `render-box-2d-sprite-tileset-and-ui-kit`. For pixel art: a fixed internal size, whole-number scale, smoothing off.
- **Interactive chart or map:** hover, filter and step through states with D3 from the vendored libraries; play it with the script's page steps (click, hover, select) and `dom` assertions.
- **Scroll-driven explainer:** scroll position drives the timeline; test with scroll steps.
- **Godot build:** a Godot 4 project zip or `.pck` whose state comes from `get_state()` on a node in group `render_state`; the same input script.
- **Clickable slides:** a deck of animated scenes advanced by key, each a seekable timeline.

See `render-box-web-play` for the player in depth and `render-box-game-engines-physics` for Godot.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | Interactive charts, maps and explainers; test with click and hover steps and dom assertions. | nothing |
| Pixel art (`pixel-art`) | core | The micro-game: one screen, one mechanic, sprites from the 2D sprite row. | none: `sprite.pack` writes the atlas, `vendor/pixi.min.mjs` draws it |
| Shader and generative (`shader-and-generative`) | core | The web toy and steerable shader: seeded, looks good untouched, parameters in the link. | nothing |
| Stylized 3D (`stylized-3d`) | works | Small 3D toys and viewers with orbit control. | nothing |
| Toon and cel (`toon-and-cel`) | works | Toon-shaded web toys. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Retro 3D micro-games; low cost to draw. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Clickable dioramas and tiny city toys. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Drawing toys and sketchy interactive diagrams. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | A character that reacts to pointer or keys; avatars. | none: `puppet.export` writes DragonBones, `vendor/dragonbones/` plays it |
| Motion graphics (`motion-graphics`) | works | Scroll-driven stories and click-through animated slides. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Type toys: variable-font axes bound to the pointer. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Satisfying physics toys. | CPU capture is slow for heavy WebGL |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | ASCII camera and dither toys ranked high on r/creativecoding this year. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Generators a visitor can reseed and download as SVG. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Fake desktops and terminals to click around. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | works | A scanned place the visitor can orbit. | none: `vendor/spark/` draws the splat in three.js |
| Photoreal 3D (`photoreal-3d`) | rare | Product configurators; real-time photoreal is heavy for a page. | CPU capture is slow for heavy WebGL |
| Anime (`anime`) | rare | Visual-novel style pieces; ink stories fit here. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Watercolour simulations that respond to the pointer were admired on Reddit, but are niche. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Paper-layer parallax that follows the pointer. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Rare. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Liquid-glass UI experiments. | refraction is heavy on CPU capture |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Text adventures with two-tone art; ink engine. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Interactive video with hotspots. | video playback on the test clock is untested |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Attract-screen sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Bake normals; keep real bevels modest. | bevel shading must be baked for the browser |

## Sound

Short event sounds per action, a loopable bed, no fixed timeline; level each asset to -18 to -16 so they sum safely.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Repeats from its seed | `interactive.play` determinism | state hashes agree tick by tick |
| Never stuck | softlocks | none (no state change for 240 ticks under input) |
| Checkpoints | reference diff | at most 1 percent of pixels off, at most 32 checkpoints |
| Network | the player loads only local files | no request leaves the build |
| First frame | `web.snapshot` with no input | not blank |

## Not available yet

- Sculpting-code shaders and seeded palette and geometry helpers beyond the vendored libraries.
- A measured phone frame rate: the headless player proves behaviour, not speed on a device.

## A 2D game in one page (kaplay)

Write the game as one `index.html` with kaplay: copy `/opt/tools/vendor/kaplay.js` into the project's `vendor/` in a `sandbox.run` step and load it with a classic `<script src>` (a `file:` page cannot import modules). Keep every rule in kaplay handlers (`onKeyPress`, `onUpdate`, `onCollide`), seed with `randSeed`, and write the facts a test needs into `document.body.dataset` each update. Zip it and play it with `interactive.play`, engine web, drive page: `press` steps for keys and `dom` assertions on the data attributes for the goal. Measured 14 Dec 2026 on the CPU image: a kaplay 3001.0.19 page where seven ArrowRight presses move a box 40 px each reached the goal by tick 50 of 60, and interactive.play passed determinism, softlocks, runtime errors and every dom assertion (score 1.0). Source: https://github.com/kaplayjs/kaplay (MIT).
