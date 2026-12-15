---
name: render-box-lottie-thorvg
description: Author a Lottie (Bodymovin JSON) element, render it with lottie.render in Chrome and with ThorVG on the CPU, prove the two agree, and lay its alpha layer into a painted or rendered plate; load it before any Lottie work on Render Box.
---

# Lottie with lottie-web and ThorVG on Render Box

Read `render-box` and `render-box-timefunc` first. Lottie is keyframed vector animation in one JSON file. The
engine draws it two ways: the op `lottie.render` (lottie-web 5.13.0, SVG renderer, headless Chrome, every host) and
ThorVG (ThorVG 1.0.4 through thorvg-python 1.1.3, a CPU rasteriser with no browser, in the light set the
open and the hosted image carry, from `sandbox.run`). Use ThorVG for the frames you ship, because it gives transparent RGBA; use
`lottie.render` as the second opinion that proves the file means what you think.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame; picture and sound carry the story. Lottie is for things that live in the picture: a moth at a lamp, rain
on glass, a hand-drawn creature in a painted 2D world, the parts of a cut-out character. Never a lower third, an
icon, a logo sting or an infographic. Reason: those are the look of an app, and fail the slide question.

## The two renderers

- `lottie.render {animation, width, height, fps, still_frame}` writes `out/lottie.webm` (or `.mp4`) at the file's
  size, rate and length, or `out/frame.png` for `still_frame`. Its page background is black. Images must be inlined
  as data URIs. The engine refuses a file without `w`, `h`, `fr`, `ip` and `op`.
- `thorvg_frames.py` (here) in `sandbox.run`: `--frames a b` or `--at n ...`, `--size W H`, `--background #rrggbb`
  for opaque frames or none for RGBA. `render_layer.sh` (here) is the one bash call that writes the layer and all the
  evidence. On a host without the light set there is no ThorVG, so the layer needs another route, named in the
  gate record: (a) key `lottie.render`'s black page out in the composite with `ffmpeg.run` `colorkey=0x000000:0.01:0`
  (on the allowlist). The cost: antialiased edges were blended with black, so they keep a dark fringe, and any
  black in the element's own fills turns transparent; keep fills off pure black and judge the edges at 2x. Or
  (b) when the plate is itself a `web.capture` page, draw the element with the page's lottie-web inside that page,
  seeked by `t` like the rest of `renderAt`, so there is no separate layer at all.
- Frame n means Lottie frame n counted from `ip`, in both. A 48-frame file has frames 0 to 47.

## Authoring rules, each with its reason

1. **Shapes, transforms, fills, strokes, trim paths, masks and mattes only.** No expressions (ThorVG builds them
   off by default), no text layers (fonts differ), no layer effects, no 3D layers (`ddd: 1`). `checks/lint.py` pack
   `lottie` finds each one.
2. **Ease every move.** Each keyframe carries out and in tangents (`"o": {"x": [0.33], "y": [0]}`,
   `"i": {"x": [0.67], "y": [1]}` on the earlier key is a gentle ease in and out). Linear keys read as machinery.
3. **Same size and rate as the film.** `w`, `h` the plate's pixels, `fr` the film's fps, `op - ip` the shot's frames.
4. **One element per file**, positioned in plate pixels. The plate (painted matte, Blender render, page capture)
   stays its own layer; the composite is the last step.
5. **Light it like the plate.** Fill colours come from the shot's palette token; a lamp-lit moth is warm on the lamp
   side. A flat-coloured element on a lit plate looks pasted on.

## Inputs and artefacts

Inputs: the shot card (fps, frames, palette, the plate), the plate itself, `sound/cues.json` and `edit/cuts.json`
(cue frames on the timeline, as in timefunc). Artefacts:
`elements/<id>/shot.json` (from `template.lottie.json`), `layer.mov` (PNG frames in MOV, lossless RGBA),
`black/f_NNNN.png` and `grey/`, `over_grey.png`, the composited shot, `reports/lint.json`, `reports/frames.json`.

## The loop

1. **Make.** Copy `template.lottie.json` (a moth: 48 frames, 24 fps, 1920x1080, flaps for 12 frames, then glides
   on an eased path). Change positions to the plate's pixels and the palette to the shot's.
2. **Lint.** `sandbox.run` `lint.py` with `{"packs": ["lottie"], "files": ["shot.json"]}`: `lottie.lint` no hits. (`lottie.lint`, `lottie.renderer_agree`, `lottie.silhouette_agree` and `lottie.alpha_ok` are the names of checks in this skill, not operations: each is run with the operation its step names.)
3. **Look.** `lottie.render` with `items` `[{still_frame: 0}, {still_frame: 24}, {still_frame: 47}]`. Check the
   silhouette, the arc of the path, and that the element sits where the plate needs it.
4. **Layer and evidence.** `sandbox.run {runtime: bash, entry: render_layer.sh}` with inputs `render_layer.sh`,
   `thorvg_frames.py`, `shot.json`. It writes `out/layer.mov`, `out/black/f_0000.png`, `f_0024.png`, `f_0047.png`,
   `out/grey/f_0024.png` and `out/over_grey.png`.
5. **Prove agreement.** `frames.py` op `close`, `min_psnr: 30`, between each `lottie.render` still and the ThorVG
   frame on black of the same number, as `lottie.renderer_agree` (three checks, frames 0, 24, 47); and op `iou`,
   `threshold: 40`, `min_iou: 0.98` on the same pairs, as `lottie.silhouette_agree`. Edge antialiasing differs
   between the two, so identity is not expected (the 30 dB floor is a starting value, not yet measured). A failure
   means a feature one of them ignores.
6. **Prove the alpha.** Op `close`, `min_psnr: 40`, between `out/grey/f_0024.png` and `out/over_grey.png` as
   `lottie.alpha_ok`. It fails if ThorVG's buffer was straight, not premultiplied: rerun with `--straight`.
7. **Composite.** `ffmpeg.run {"args": ["-i", "plate.webm", "-i", "layer.mov", "-filter_complex",
   "[0:v][1:v]overlay=0:0:format=auto", "-c:v", "libsvtav1", "-pix_fmt", "yuv420p", "out/shot.mp4"]}`, then
   `timefunc.frame_count` (op `frames`, `expect` the card's frames) on the result.

## The gate

- **Blockers:** `lottie.lint`, `lottie.renderer_agree` (3 frames), `lottie.silhouette_agree`, `lottie.alpha_ok`
  (when ThorVG is used), `timefunc.frame_count` on the composite, then the kit's `not-slide` on the composite
  at 1 fps (`not_slide.json`) and `picture` on the composite (`colour_*:<shot>`; see timefunc).
- **Reviewers see:** the composite's 12-frame contact sheet (timefunc step 6: kit `sheets contact`), the plate
  alone beside one composited frame, the card. Criteria: the element belongs to the plate (light, scale, edge
  softness match); its motion has ease, arcs and a reason; it carries or supports the card's beat; the slide question.
- **Pass:** no blocker failed, then 2 of 3 voters with every criterion at 4 or more. **On fail:** WHERE / PROBLEM /
  CHANGE / KEEP; change `shot.json` and rerun from step 2, or from step 7 when only the composite is wrong.

## Worked example: the moth at the lamp, shot n12

The plate is a 2 s painted night interior at 1920x1080 and 24 fps, 48 frames, lamp at pixel (1340, 560). The moth
file is `template.lottie.json` moved so its path ends at the lamp: it flaps for 12 frames (0.5 s, wing scale 100% to
25% and back twice) and glides on an eased arc from (620, 640) through (960, 470) to (1300, 600), rotating -8° to
6° and back. `fx_moth_tap` is shot frame 47, where it meets the lamp shade; in `sound/cues.json` its
`picture_frame` is the shot's in-frame from `edit/cuts.json` plus 47. Evidence: three agreement pairs,
one alpha pair, and a 48-frame composite. None of these numbers has been measured yet: the first run records its
PSNR values in `lessons.md`, and the thresholds are recalibrated after 20 files.

## Do not

- Do not ship an unkeyed `lottie.render` video as a layer: it has no alpha, and its black page becomes the shot's.
- Do not put words, numbers or icons in the file to explain a beat.
- Do not let a gate pass on ThorVG alone or lottie-web alone when both are available: agreement is the check.
- Do not use thorvg-python on an image without the light set: probe first.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).
