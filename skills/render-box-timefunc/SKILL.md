---
name: render-box-timefunc
description: Animate a shot as a pure, seeded render-at-time function in a HyperFrames page and capture it frame by frame on Render Box; load it before writing any canvas, WebGL or page animation, and before the three.js, procedural, GLSL or Lottie skills, which build on it.
---

# Frame functions on Render Box

Read `render-box` and `render-box-pages` first. This skill is the contract every code-made shot keeps: the
frame at time `t` is a pure function of `t`, a seed and the numbers in one file. Then any frame can be rendered
alone, twice, out of order, or on another machine, and come out the same. The capture seeks; it never plays.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame. Picture and sound carry the story. A page is only the way pixels get drawn: what it draws is a place, a
light, a body or a thing, in at least three depth layers, moving. Reason: a frame that reads as a slide fails
the kit's `not-slide` and the reviewers' slide question, and the whole shot reruns.

## Inputs

- The shot card `shots/<id>.json` (`studio.shot.v1`): `fps`, `duration_frames`, `carrier`, `lens`, `move`,
  `depth_layers`, `palette_token`, `light_kit`, `holds`, `diegetic_text` (normally empty).
- The cue sheet `sound/cues.json` (`studio.cues.v1`): every picture event that sound hits has a cue with `in`, `out`
  and `picture_frame`, all counted on the cut's timeline, not the shot's.
- The locked cut `edit/cuts.json` (`studio.cuts.v1`): the `frame` of the cut that opens the shot is its in-frame.
- The board `boards/<id>.png` the shot must match, and the shot's seed from `seeds.json` (`{"s04": 7}`, keyed by
  shot id; element seeds from `render-box-procedural` live in the same file).

## Artefacts (in the shot's world folder `shots/<id>/`)

| File | What |
|---|---|
| `index.html`, `compositions/scene0.html` | the page shell, copied from `template/`; only durations change |
| `shot.js` | `window.SHOT`: id, seed, fps, start, size, cue frames. Every number the picture uses |
| `scene.js` | `window.renderAt(canvas, t)`: draws the whole frame. No other entry point |
| `test.html` | `index.html` with both `data-duration` set to `2`, for the 2 s test |
| `stills/t<sec>.png`, `capture.webm` | evidence and the shot (`capture.mp4`, H.264, on the hosted Render Box) |
| `reports/lint.json`, `reports/frames.json` | the two check reports (`studio.report.v1`) |

## The contract (rules, each with its reason)

1. **Draw from `t` only.** No `Date`, `performance.now`, `requestAnimationFrame`, timers or `Math.random`. The
   engine seeks each frame on one of 8 capture workers; anything else differs from worker to worker.
2. **Draw randomness once, at load, from the seed** (`rng(seed)` in `template/scene.js`, mulberry32). Per-frame
   noise such as grain uses `rng(seed * 100003 + f)` with `f = Math.round(t * fps)`. Same seed, same film.
3. **Never carry state between frames.** A simulation re-runs from 0 to `t` at a fixed step (1/240 s) inside
   `renderAt`, or is baked at load into an array indexed by frame. The seek order is not the play order.
4. **Frame f is `t = f / fps`.** Pass `fps` to `web.capture` every time: it defaults to 30, not the card's 24.
5. **Events land on frames from `shot.js`.** `shot.js` holds shot-relative frames only: a splash at frame 96 starts
   at `t = 96 / 24 = 4.000 s` exactly. Its cue in `sound/cues.json` is on the timeline: `picture_frame = shot
   in-frame (from edit/cuts.json) + shot-relative frame`, and the mix gate's B15 measures sync against that.
6. **No network, no GSAP, no text.** Send every file as an input. The open engine refuses GSAP `NOT_IN_IMAGE`, and a shot
   must run on the open and the hosted engine. Text only as a lit prop listed in `props.json`, never drawn with
   `fillText` as content.
7. **Display-referred sRGB out.** Page frames are display-referred sRGB. The grade happens downstream, in display
   space, with one CDL or LUT; never put page frames through an OCIO or AgX view (critic 15).

## The loop

1. **Make.** Copy `template/` (index, composition, `shot.js`, `scene.js`). Fill `shot.js` from the card. Write
   `renderAt` layer by layer: far, mid, near. Set both `data-duration` values to `duration_frames / fps`.
2. **Lint.** `sandbox.run {runtime: python, entry: lint.py, argv: ["lint_spec.json"]}` with inputs `lint.py`
   (`checks/lint.py`), the spec `{"packs": ["timefunc"], "files": ["index.html", "scene.js", "shot.js"]}` and those
   files. Read `out/report.json`: `timefunc.lint` must list no hits. Each hit names the line and the fix.
3. **Stills.** One `web.snapshot` call with `items` `[{at: 0}, {at: T/3}, {at: 2T/3}, {at: (N-1)/fps}]` (N frames,
   T seconds). Look at the four PNGs: subject readable, three depth bands, palette from the card, no flat panels.
   Compare the middle still with the board. Change `scene.js`, repeat this step until it holds.
4. **Determinism.** Start two `web.snapshot` calls together with the same body (`{at: 3.0}`) and different
   `idempotency_key`s; each runs on its own machine. Then `sandbox.run` `checks/frames.py` with
   `{"checks": [{"id": "timefunc.determinism", "op": "same", "a": "a/frame.png", "b": "b/frame.png"}]}`. Pass means
   value 0: identical decoded pixels. A non-zero value means rule 1, 2 or 3 is broken; find it before going on.
5. **2 s test.** Set `SHOT.start` to the hardest 2 s (fastest motion), send `test.html` under the input name
   `index.html`, and run `web.capture {fps: 24}`. Sample it: `video.frames {video, times: [(f + 0.5) / 24, ...]}`
   for frames f = 12, 24, 36 (the half-frame offset avoids rounding to the neighbour). Snapshot the full page at
   `start + f / 24` for the same f. Check `timefunc.seek_vs_play`: op `close`, `min_psnr: 32` (the video is lossy).
6. **Full render.** `web.capture {fps: 24}` with the real `index.html`. Check `timefunc.frame_count`: op `frames`,
   `expect: duration_frames`. Contact sheet: the kit's `sandbox.run {runtime: python, entry: studio_main.py, argv:
   ["sheets", "contact", "sheet.json"]}` (12 frames, `HH:MM:SS:FF f<n>` burned on each tile, a sidecar JSON
   of every tile's frame and timecode).
7. **Mux** the cut's audio only at the end: `ffmpeg.run {"args": ["-i", "capture.webm", "-i", "mix.wav", "-map",
   "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "libopus", "-b:a", "192k", "-shortest", "out/<id>.webm"]}`.
   On the hosted Render Box use `capture.mp4`, `"-c:a", "aac"` and `out/<id>.mp4` (WebM cannot hold H.264).
8. **Fix one frame.** A reviewer's note on frame f is checked with one `web.snapshot {at: f / fps}` before any
   re-capture. Re-capture the shot only once the still is right.

## The gate

Numbers first, then votes; numbers overrule votes.

- **Blockers:** `timefunc.lint`, `timefunc.determinism`, `timefunc.seek_vs_play`, `timefunc.frame_count` (reports
  from `lint.py` and `frames.py`), and the kit's `not-slide` on the page and at 1 fps: `lint.dom` (text nodes,
  borders, rounded boxes, `fillText`), `pixel.ocr`, `pixel.rectangle`, `pixel.static` (a still run of 24 frames
  outside the card's `holds`). The kit runs as `sandbox.run {runtime: python, entry: studio_main.py, argv: ["not-slide",
  "not_slide.json"]}` with `not_slide.json` = `{schema: "studio.not_slide_in.v1", card, props, video, html?, depth?}`.
  Also blockers: the kit's `picture` (`argv: ["picture", "picture.json"]`, `{schema: "studio.picture_in.v1", video,
  fps, shots: [{card, first_frame}], colour_script}`): `colour_luma_p2:<shot>`, `colour_luma_p98:<shot>` and
  `colour_hue:<shot>` against the card's `colour_target` in `look/colour_script.json`. A kit check whose tool is
  missing is `not_measured`: a fail, or for OCR an escalation, never a silent pass.
- **Reviewers see:** the 12-frame contact sheet (step 6) with each tile's frame number and timecode, the
  board beside the middle still, and the shot card. Criteria: the card's carrier is what carries the beat; motion
  has ease and weight (no constant-speed slides of whole layers); it matches the board's composition; and the slide
  question "Photographed or painted scene with depth, or slide, web page or UI?".
- **Pass:** no blocker failed, then 2 of 3 voters (three model families) score every criterion 4 or more; 3 of 3 at a
  lock. **On fail:** write the fix as WHERE / PROBLEM / CHANGE / KEEP, change `scene.js` or `shot.js`, rerun from
  step 3 for this shot only. After 2 retries the gate bounces to the board or card stage it names.

## Worked example: shot s04, the pond at night

Card: 8 s at 24 fps, 192 frames, 1920x1080, seed 7, move "slow push-in", depth layers hills (depth 8), water
(depth 3), reeds (depth 1). `template/` is this shot. The push-in scales 1.00 to 1.06 over 8 s with a smoothstep;
the drift moves the camera 40 px, so the reeds move 40 px, the water 13 px and the hills 5 px: parallax from one
number. The cue `fx_plop` is shot frame 96, so the ripple starts at 4.000 s. The shot opens at cut frame 1440 in
`edit/cuts.json`, so `sound/cues.json` carries `{"id": "fx_plop", "stem": "effects", "type": "effect", "in": 1536,
"out": 1550, "picture_frame": 1536, "sync": "hard"}` (1440 + 96 and 1440 + 110). Stills at 0, 2.667,
5.333 and 7.958 s; the 2 s test at `start: 3.0` covers the plop; the full capture must count 192 frames. The page's
capture costs about 1.2 s of machine time per output second (the `web.capture` row's measured rate for a light
page), about 10 s here; heavier canvases cost more, so quote first.

## Do not

- Do not draw a frame from the previous frame (trails, integrators, `+=` on time): seek order is not play order.
- Do not iterate with `web.capture`. Stills first; a capture is for a shot that already looks right.
- Do not call `web.snapshot` once per frame. One call with `items`, or `video.frames` from a capture.
- Do not judge sync by eye. The cue frame in `shot.js` (plus the shot's in-frame, in `sound/cues.json`) is the
  single source; the mix gate measures it.
- Do not put a title, label or caption on the frame to explain the beat. Re-stage it: light, prop, move, cut.
