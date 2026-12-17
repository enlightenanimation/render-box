---
name: render-box-glsl
description: "Write a GLSL ES 3.00 fragment shader for glsl.render on Render Box (sky, water, fire, haze, light and procedural surface layers), with seekable time, exact loops and checks for NaNs, determinism and seams; load it before writing any shader for a shot."
---

# GLSL shaders on Render Box

Read `render-box-timefunc` first: a shader is the purest frame function there is, colour from pixel and time.
The op `glsl.render` compiles it with glslang and draws it with headless WebGL2 on SwiftShader (CPU).

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame; picture and sound carry the story. A shader makes light and matter inside a shot (a sky, a sea, a flame,
caustics on a wall, haze between depth layers). An abstract full-frame pattern is not a shot unless the card's
carrier is `light` and a story beat rides on it. Reason: a pattern alone reads as a screensaver or a UI background.

## The op

`glsl.render {shader, seconds, width, height, fps, still}`. The shader is a `.frag`, `.glsl` or `.fs` input, either:

- **Shadertoy form:** a `mainImage(out vec4 fragColor, in vec2 fragCoord)` and no `main`. The engine adds
  `#version 300 es`, `precision highp float` and the uniforms `iResolution`, `iTime`, `iTimeDelta` (1/fps),
  `iFrame` (`round(t * fps)`) and `iMouse` (always zero). Alpha is forced to 1.
  The file may lead with `#version 300 es`, which the engine drops because its prelude already carries it; any
  other `#version` line is refused with an error that names it.
- **Plain form:** a file starting `#version 300 es`, with `main`, its own `out vec4`, and the uniforms `u_time` and
  `u_resolution` if it declares them.

Pictures enter as `channel0` to `channel3` (8-bit PNG inputs, at most 2048 a side), read as `sampler2D iChannel0` to
`iChannel3` with the top row at the top and repeating edges: a logo for a sting, a plate to distort, a noise tile.
State between frames lives in `buffer_a` to `buffer_d`, more fragment shaders (the same Shadertoy or plain forms) run in
that order before the image each frame into half-float targets, read by every pass as `iBufferA` to `iBufferD`. A pass
sees itself and later buffers as last frame left them and earlier buffers as written this frame, so a fluid is Buffer A
advecting its own last frame and the image reading `iBufferA`; buffers start clear (`iFrame == 0` is the frame to seed
them) and keep their alpha. A seek replays every frame from 0, so a split render costs the frames before its start.
There is no `iDate` and no uniform of your own: parameters are constants in the file. Defaults are 1080x1920 (portrait), 4 s and 30 fps, so always pass `width`, `height`, `seconds` and `fps`.
`still: true` writes `out/frame.png` at t = 0 only; otherwise `out/shader.webm` (or `.mp4`). `seconds` is at most 120.

## Rules, each with its reason

1. **Time only through `iTime` (or `u_time`), plus one constant offset `T0`** for stills at other moments (copies
   of the file with `T0 = 2.0`, `4.0` ...). The copies differ from the original only in that one `T0` line, so
   `glsl.determinism` and `glsl.loop_seam` compare like with like. Nothing else changes between frames.
   (`glsl.lint`, `glsl.nan_free`, `glsl.determinism` and `glsl.loop_seam` are the names of checks in this skill,
   not operations: each is run with the operation its step names.)
2. **Loops turn whole numbers of times.** With `ph = TAU * t / LOOP`, write motion as `sin(k * ph + ...)` with whole
   `k`; then the frame at `t = LOOP` equals the frame at 0. A `sin(0.7 * t)` never loops.
3. **No undefined maths.** `pow(x, y)` with `x < 0`, `sqrt` or `log` of a negative or zero, division by zero,
   `normalize` of a zero vector, and `smoothstep(a, b, x)` with `a >= b` are undefined: SwiftShader may give NaN
   (black or garbage pixels) where a GPU gave something plausible. Square by multiplying, guard with `max(x, 1e-6)`.
4. **Hash integers, not floats.** Use `uint` hashes on `floor` cells (the template's `hash21`, or
   `render-box-procedural`'s `noise.glsl`), not `fract(sin(x) * 43758.5)`, whose result changes with float
   precision between machines.
   For simplex, classic, cellular or flow noise, name it in `noise` (`["simplex3d", "cellular2d"]`): the op puts
   webgl-noise's tested functions in front of the shader and every buffer pass, helpers renamed so your own
   `mod289` stays yours. Do not also define `snoise`, `cnoise` or `cellular` in the file, and take `simplex2d` or
   `psrdnoise2d`, never both (both define `snoise(vec2)`; the pair is refused before any machine). For a seamless
   loop use `psrdnoise(p, period, 6.2831853 * iTime / LOOP)`.
5. **Keep time small and steps few.** `sin(iTime * 1000.0)` loses precision; 100-step raymarching costs seconds a
   frame on CPU. Render soft layers (haze, glow) at half size and scale them up in the composite.
6. **Depth in three bands.** Far, mid and near are separate terms of the shader (the template: sky, horizon haze,
   water), so the composite and the kit's `pixel.depth` reading have layers to find.
7. **Write it yourself.** Shaders on public sharing sites default to share-alike, non-commercial terms; never copy or
   port one. Learn the technique, write the code.

## Inputs and artefacts

Inputs: the shot card (size, fps, frames, carrier, palette), the plate it joins, `sound/cues.json`. Artefacts:
`layers/<id>/night_sea.frag` (from the template here) and its `T0` copies, `nan.frag` (the same with
`#define DEBUG_NAN` as line 1), stills, `shader.webm` (or `.mp4`), the composite, `reports/lint.json`, `reports/frames.json`.

## The loop

1. **Make.** Copy `night_sea.frag`. Set `LOOP` to the shot's length, colours from the palette, bands from the board.
2. **Lint.** `sandbox.run` `lint.py` with `{"packs": ["glsl"], "files": ["night_sea.frag"]}`: `glsl.lint` no hits.
   A compile error comes back from the op itself with glslang's log; fix the line it names.
3. **Stills.** One `glsl.render` call with `items` `[{shader: "t0.frag"}, {shader: "t2.frag"}, {shader:
   "t4.frag"}, {shader: "t6.frag"}]`, each `{still: true, width: 1920, height: 1080}` and the four files as inputs.
   Look: horizon where the board has it, moon and glitter path aligned, no banding, no black specks.
4. **NaN check.** `glsl.render {shader: "nan.frag", still: true, ...}`, then `frames.py` op `bbox` with
   `min_h: 0`, `max_h: 0` as `glsl.nan_free`: any white pixel fails. Repeat at the `T0` of the busiest moment.
5. **Determinism.** Two `still` calls with the same body and different `idempotency_key`s, then op `same` as
   `glsl.determinism`.
6. **Loop seam.** A still with `T0 = LOOP` against the still at `T0 = 0`: op `close`, `min_psnr: 45`, as
   `glsl.loop_seam` (float rounding allows a tiny difference, not a visible one).
7. **Render.** `glsl.render {shader, seconds: LOOP, width: 1920, height: 1080, fps: 24}`, then
   `timefunc.frame_count` (op `frames`, `expect: seconds * fps`).
8. **Composite** with the plate's other layers in `ffmpeg.run` (`overlay`, `alphamerge`, `scale`, and
   `loop=loop=<n>:size=<LOOP * fps>` to play an exact loop n more times; `blend` is not on the allowlist), then run
   the shot's gate on the composite, not on the shader alone.

## The gate

- **Blockers:** `glsl.lint`, `glsl.nan_free`, `glsl.determinism`, `glsl.loop_seam` (looping layers),
  `timefunc.frame_count`, and on the composite the kit's `not-slide` (`not_slide.json`) and `picture` (`picture.json`, `colour_*:<shot>`
  against the card's `colour_target`; see timefunc).
- **Reviewers see:** the composite's 12-frame contact sheet (timefunc step 6: kit `sheets contact`), the four
  stills of the layer alone, the board, the card. Criteria: the layer reads as the material it claims (water moves
  like water at this scale); light direction agrees with the plate; it supports the card's carrier; the slide question.
- **Pass:** no blocker failed, then 2 of 3 voters with every criterion at 4 or more. **On fail:** WHERE / PROBLEM /
  CHANGE / KEEP; change constants first, then code; rerun from step 2.

## Worked example: the night sea, plate p02

1920x1080 at 24 fps, an 8 s loop: `LOOP = 8.0`, 192 frames. The horizon sits at 42% of the height (row 626 from
the top). The moon's centre is at (0.68, 0.74) of the frame, pixel (1306, 281) from the top left, radius 0.055 to
0.060 of the height (59 to 65 px); its glitter path narrows with distance as `6 + 10 * depth`. The water's terms
turn 3 and 5 times a loop and the stars twinkle twice, so `glsl.loop_seam` compares `T0 = 8.0` with `T0 = 0.0`.
Stills at `T0` 0, 2, 4 and 6; `timefunc.frame_count` expects 192. A rowboat silhouette (a Lottie or Blender layer)
crosses the glitter path in the composite, so the shot has a subject; the shader alone is never the shot. None of
these renders has run yet: record the first measured values in `lessons.md`.

## Do not

- Do not leave `width` and `height` out: the default is portrait 1080x1920.
- Do not use `iMouse` or `iDate`, or an `iChannel` or `iBuffer` you did not pass: the op binds none of them.
- Do not draw text with signed-distance fonts, and do not make a full-frame logo or pattern shot.
- Do not port a shader you found online; do not re-host shaders extracted from web pages.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides), [`lane-procedural-graphics.md`](lane-procedural-graphics.md) (procedural graphics: today and not available yet).

## Ready ISF generators (glsl.render reads ISF)

glsl.render reads an ISF generator (a `/*{...}*/` JSON header, then GLSL with `TIME`, `RENDERSIZE`, `isf_FragNormCoord`): send the `.fs` file as the shader input and drive its inputs with `isf_inputs`, `name=value` to fix one or `name=a..b` to swing it from a to b and back over the clip on a cosine, so the clip loops with no jump. Swing only the inputs, not `TIME`: a shader that reads `TIME` loops only if its own maths does. Pick VIDVOX-credited generators from https://github.com/Vidvox/ISF-Files (MIT; Stripes, Spiral, Star, Lines, Checkerboard, Grid Warp, Sine Warp Gradient) and keep their CREDIT line; read the licence of any port before using it. Check the loop: the first and last frame should match.
