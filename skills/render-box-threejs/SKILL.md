---
name: render-box-threejs
description: "Build a three.js shot for Render Box against the image's pinned three.js r147, with camera recipes in numbers and measured checks for subject size, parallax and loop seams; load it whenever a page draws with THREE."
---

# three.js on Render Box

Read `render-box-timefunc` first: a three.js shot is a frame-function page, and every rule there holds. This
skill adds what is particular to three.js: the version in the image, the mistakes that newer examples teach, and the
camera in numbers so a claim about framing can be measured.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame; picture and sound carry the story. A three.js shot is a lit place with a subject in it, never a floating
UI of 3D widgets. Reason: the kit's `not-slide` and the reviewers' slide question fail such frames.

## The version is r147, a global script

The engine supplies `three@0.147.0` as `vendor/three.min.js` (its `build/three.min.js`). It is not a file in this
repository: when it renders a page, the engine copies it into the page's `vendor/` folder (`copy_vendor` in
`render/worker/tool_run.py`), from the image's `/opt/tools/vendor/`, or on a local engine from npm `three@0.147.0`,
fetched once (`VENDOR` in `render/toolchain.py`). Load it with
`<script src="vendor/three.min.js"></script>` and use `THREE.*`. No module imports, no `three/addons`, no
`OrbitControls`, `GLTFLoader` or post-processing: they are not vendored. Most examples online (and the skill set
in SOURCES) target r186. Translate them:

| Newer code | In r147 |
|---|---|
| `import * as THREE from 'three'` | the global `THREE` from `vendor/three.min.js` |
| `renderer.outputColorSpace = THREE.SRGBColorSpace` | `renderer.outputEncoding = THREE.sRGBEncoding` |
| `texture.colorSpace = THREE.SRGBColorSpace` | `texture.encoding = THREE.sRGBEncoding` (colour maps only) |
| `THREE.ColorManagement.enabled = true` | `THREE.ColorManagement.legacyMode = false` |
| physical light units by default | `renderer.physicallyCorrectLights = true` |
| `BatchedMesh`, `WebGPURenderer`, TSL, node materials | `InstancedMesh`, `WebGLRenderer`, `ShaderMaterial` |
| `renderer.setAnimationLoop`, `THREE.Clock` | nothing: `renderAt(canvas, t)` is called by the seek |

Create the renderer with `{canvas, antialias: true, preserveDrawingBuffer: true}` and `setPixelRatio(1)`. It runs
on SwiftShader (CPU WebGL2): shadow maps and many lights cost seconds a frame, so use a hemisphere light plus one
directional light, a blob shadow (a dark transparent disc), and fog for depth. `checks/lint.py` with the pack
`three147` finds every row of the table in your files. The regex cannot see which three.js the page loaded, so
`template/scene.js` also asserts `THREE.REVISION === "147"` and paints every frame flat magenta (255, 0, 255) when
it is not; `frames.py` op `flag` on the first still, as `threejs.revision`, fails any magenta pixel.

## Camera in numbers

Set `camera.filmGauge = 36` and `camera.setFocalLength(lens_mm)` from the card. At 16:9 this is the same vertical
field of view Blender gives a 36 mm sensor, so previs and page agree: 24 mm 45.75°, 35 mm 32.27°, 50 mm 22.90°,
85 mm 13.59°. With `H` the frame height in pixels and `v` the vertical field of view:

- **Focal length in pixels:** `F = (H / 2) / tan(v / 2)`; at 1080 px and 35 mm, `F = 1866.7`.
- **Subject size:** an object `h` metres tall at distance `d` is `F * h / d` pixels tall. For a 1.7 m figure at 40%
  of the frame height (432 px) at 35 mm, `d = 7.35 m`.
- **Parallax:** a camera trucking sideways `s` metres a frame moves a point at depth `z` by `F * s / z` pixels. The
  ratio between two layers is `z_far / z_near`, whatever the speed.
- **Dolly zoom:** keep `d * tan(v / 2)` constant. From 6 m at 35 mm to 3 m the lens goes to 17.5 mm (60.1°).
- **Loop:** a looping shot of N frames is periodic in `t` with period `N / fps`, so the frame at `t = N / fps`
  equals the frame at 0.
- **Moving ground:** snap the terrain grid to whole cells (`Math.round(z / cell) * cell`) and sample heights at
  world coordinates; a grid that slides by fractions makes the surface swim.

## Inputs and artefacts

Inputs: the shot card, `sound/cues.json` and `edit/cuts.json` (cue frames on the timeline, as in timefunc), the
board, and the previs `camera.json` when the shot has one (its lens and path win over anything written here).
Artefacts in `shots/<id>/`: the timefunc page files plus `vendor/` left to the engine, `noise.js` when terrain is procedural (from `render-box-procedural`), a
`shot_matte.js` (the same `shot.js` with `matte: true`), stills, `capture.webm` (`capture.mp4` on the hosted Render Box),
`reports/lint.json`, `reports/frames.json`. `template/` holds the first Hover Rally's `scene.js` and `shot.js`; the page shell is timefunc's,
with `vendor/three.min.js` and `noise.js` added before `shot.js` in `index.html`.

## The loop

1. **Make.** Copy timefunc's shell and this `template/`. Put the card's lens, speed and camera offsets in `shot.js`.
2. **Lint.** `sandbox.run {runtime: python, entry: lint.py, argv: ["lint_spec.json"]}` with
   `{"packs": ["timefunc", "three147"], "files": [...]}`. `timefunc.lint` and `three147.lint` must list no hits.
3. **Stills.** One `web.snapshot` with four `items` (0, T/3, 2T/3, last frame). Look for: horizon level, subject
   in the planned third, fog separating near, mid and far. Run op `flag` on the `t = 0` still as `threejs.revision`.
4. **Subject size.** Snapshot the same moments with `shot_matte.js` sent under the name `shot.js`. Run
   `checks/frames.py` (timefunc) op `bbox` on each matte frame as `threejs.subject_px`, with `min_h` and `max_h`
   (height share) or `min_w` and `max_w` (width share) the card's shot size ±10% (a medium shot of a figure is 0.40
   to 0.55 of the height; a wide subject such as a vehicle is sized by width).
5. **Parallax.** For a trucking move, snapshot two frames one frame apart and run op `shift` as
   `threejs.parallax_ratio`, a box on the near layer and a box on the far layer, `expect_ratio` = `z_far / z_near`,
   `tolerance: 0.15`. A wrong ratio means a layer is at the wrong depth or moves with the camera.
6. **Determinism and loop.** `timefunc.determinism` as in timefunc (two calls, op `same`). For a loop, snapshot
   `t = 0` and `t = N / fps` and run op `close` with `min_psnr: 45` as `threejs.loop_seam`.
7. **2 s test, full capture, frame count, mux:** timefunc steps 5 to 7, with `web.capture {fps: <card fps>}`.

## The gate

- **Blockers:** `timefunc.lint`, `three147.lint`, `threejs.revision`, `timefunc.determinism`,
  `timefunc.seek_vs_play`, `timefunc.frame_count`, `threejs.subject_px`, plus `threejs.parallax_ratio` on trucking
  moves and `threejs.loop_seam` on loops; then the kit's `not-slide` (`not_slide.json`) and `picture` (`picture.json`, `colour_*:<shot>`
  against the card's `colour_target`; see timefunc).
- **Reviewers see:** the 12-frame contact sheet from timefunc step 6 (kit `sheets contact` with burned
  timecodes), the board beside the middle still,
  the matte frames with their measured heights, and the card. Criteria: framing matches the board and the lens;
  motion has weight (bank into turns, anticipation before a jump); depth reads in three bands; the slide question.
- **Pass:** no blocker failed, then 2 of 3 voters with every criterion at 4 or more. **On fail:** WHERE / PROBLEM /
  CHANGE / KEEP, change `shot.js` numbers before code, rerun from step 3. After 2 retries, bounce to previs or the card.

## Worked example: hover rally, shot h03

6 s at 24 fps (144 frames), 1920x1080, seed 7, lens 35 mm (32.27°), craft at 30 m/s, camera 8 m behind and 3 m up
(8.54 m away). The craft is 1.6 m wide, so `F * 1.6 / 8.54 = 350 px`, 0.18 of the frame width: a medium-wide
chase, so `threejs.subject_px` uses `min_w: 0.16`, `max_w: 0.20`.
The terrain is `render-box-procedural`'s fBm on a 120 x 220 grid of 1 m cells, snapped each frame. The cue
`fx_pass` at shot frame 72 (3.000 s) is where the craft crests; its cue in `sound/cues.json` names the shot's
in-frame from `edit/cuts.json` plus 72. A side-on variant trucks
at 6 m/s (0.25 m a frame): rocks at 10 m move 46.7 px a frame, the ridge at 80 m moves 5.8 px, so
`threejs.parallax_ratio` expects 8.0 and accepts 6.8 to 9.2.

## Do not

- Do not paste r150+ code without the table above; it fails quietly (washed-out colour, black textures).
- Do not use `Math.random` for scatter, or `Clock` for motion: seed at load, derive from `t`.
- Do not add a minimap, speedometer, labels or any HUD: they make the frame a game UI, not film.
- Do not trust "the subject is large enough" by eye: measure it with the matte pass.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).

## Particles in a page (three.quarks)

For a burst, trail, aura or mesh-particle effect built in a three.js page (captured with `web.capture`, or played in an
interactive piece), use the image's three.quarks 0.16 (MIT) instead of writing a particle system: map
`{"imports": {"three": "./vendor/spark/three.module.min.js", "quarks.core": "./vendor/quarks/quarks.core.esm.js",
"three.quarks": "./vendor/quarks/three.quarks.esm.js"}}`, make a `BatchedRenderer`, add each `ParticleSystem`'s
emitter to the scene, and call `batch.update(dt)` with a fixed step from the seek time, never the wall clock. Seed it:
replace `Math.random` with a seeded generator before the systems are built, so a seek renders the same frame. Check:
two captures with the same seed give identical frames, a different seed differs, and the flipbook's last frame of a
loop matches the first (`measure.motion`). Pitfalls: `update` with the frame's real delta drifts between captures; an
emitter left `looping` in a one-shot keeps spawning past the end; additive blending on a light ground vanishes.
Best for a stylised game burst or trail a game will also play from the same page. Not for smoke, fire or liquid that
must move like a fluid: use Blender's Mantaflow (`blender.render`) or `glsl.render`.

## Path-traced light in a page (three-gpu-pathtracer)

For soft studio light, contact shadows, glass and true reflections on a three.js scene in a page (an object study, a
product on white, a web piece that must look photographed), use the image's three-gpu-pathtracer 0.0.24 (MIT) instead
of tuning shadow maps: map `{"imports": {"three": "./vendor/spark/three.module.min.js", "three-mesh-bvh":
"./vendor/pathtracer/three-mesh-bvh.module.js", "three/examples/jsm/postprocessing/Pass.js":
"./vendor/pathtracer/Pass.js", "three-gpu-pathtracer": "./vendor/pathtracer/three-gpu-pathtracer.module.js"}}`,
make a `WebGLPathTracer(renderer)`, set `renderDelay = 0`, `fadeDuration = 0`, `minSamples = 0`, `tiles.set(1, 1)` and
`stableNoise = true`, seed `Math.random` before it is built, call `setScene(scene, camera)`, and in the seek handler
call `renderSample()` until `samples` reaches the frame's count (32 to 256) before the frame is taken; after a camera or
object move call `updateCamera()` or `setScene` again. Check: noise (the spread of a flat patch of the white ground)
falls as samples rise, and two captures with the same seed give identical frames. Pitfalls: the defaults wait on the
wall clock (`renderDelay`, `fadeDuration`), so a capture without the settings above catches the raster preview; the
worker's GPU is a CPU (SwiftShader), so keep pages small (under about 1280 px) and samples modest, and leave a film to
`blender.render` (Cycles). Best for one path-traced still or a short page on CPU. Not for a long film or heavy
geometry: use `blender.render`.
