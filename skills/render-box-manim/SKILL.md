---
name: render-box-manim
description: "Render a Manim Community scene on Render Box (manim.render) as a diegetic insert, chalk on a board or a projection on a wall, mapped onto a lit prop in the set; load it before any Manim work, and never to make a full-frame explainer shot."
---

# Manim on Render Box

Read `render-box` and `render-box-timefunc` first. Manim Community 0.22.1 (with ManimPango, Pycairo and TeX
Live) runs as the op `manim.render`. It draws exact, clean diagrams. In a film that is a property of a prop: what a
character draws on a blackboard, a projection on a classroom wall, an instrument's dial. It is never the shot.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame; picture and sound carry the story. A Manim render goes onto a surface in the set, lit by the set's
lights and seen in perspective, and it covers well under the whole frame. Reason: a full-frame diagram is the look
of a lecture video; it fails the slide question and the kit's `not-slide`.

## The op

`manim.render {script, scene, quality, format, fps, transparent}` renders one `Scene` class to
`out/<scene>.<format>`. Quality `l` 480p15, `m` 720p30, `h` 1080p60 (default), `p` 1440p60, `k` 2160p60; `fps`
overrides the quality's rate, so always pass the film's `fps`. Format defaults to `mp4` (H.264) on the hosted Render
Box, and to `webm` (VP9) on the open image, where `mp4` is AV1 (SVT-AV1: `worker/tool_run.py` `manim_argv`); `png` is
for a still scene only; `transparent: true` needs `mov`, `webm`, `gif` or `png`.
The op runs the Cairo renderer only (no OpenGL, so ManimGL code fails). Design estimate: about 7 s of machine time
per output second at quality `h`.

## Rules, each with its reason

1. **Write Manim Community, not ManimGL:** `from manim import ...`, `Create` not `ShowCreation`, `Text`, `Tex`,
   `MathTex`. `checks/lint.py` pack `manim` finds the old names.
2. **Run times are whole frames.** At 24 fps every `run_time` and `wait` is a multiple of 1/24 s (0.5, 1.0, 1.5 ...).
   The shot's frame count is then exact and the cut lands where the edit says.
3. **Render at the prop's size, not the film's.** A board 373 px tall in the shot needs quality `m` (720 px), twice
   its size, not 4K. Reason: render time, and over-sharp lines on a soft prop look pasted on.
4. **Opaque background in the prop's colour** (slate, wall, paper), so the video can be the material's base colour.
   Use `transparent` only when compositing over a moving plate.
5. **No words unless the story needs them,** and then each is diegetic text: listed in `props.json` and in the shot
   card's `diegetic_text`, so the OCR check passes it. Prefer drawings: they read without language.
6. **Sound is not in the scene.** No `add_sound`: chalk strokes are effect cues in `sound/cues.json` where each
   `Create` starts (insert frames 0 and 24 in the template), on the cut's timeline: `picture_frame` = the shot's
   in-frame (`edit/cuts.json`) + the insert's start in the shot + the insert frame.
7. **Seed any randomness:** `rng = np.random.default_rng(SEED)`, `SEED` = `seeds.json` keyed by shot id
   (`{"c07": 7}`), as in `render-box-timefunc`.

## Inputs and artefacts

Inputs: the shot card (fps, duration, the prop and its colour), `props.json`, `sound/cues.json`, `edit/cuts.json`,
`seeds.json`. Artefacts:
`inserts/<id>/board.py` (from `board.py` here), `inserts/<id>/OrbitBoard.webm`, frames sampled for evidence, the
shot that maps it (a Blender scene, `render-box-blender`), and `reports/lint.json`, `reports/frames.json`.

## The loop

1. **Make.** Copy `board.py`. Set the colours from the set's palette and the run times from the card's duration.
2. **Lint.** `sandbox.run {runtime: python, entry: lint.py, argv: ["lint_spec.json"]}` with
   `{"packs": ["manim"], "files": ["board.py"]}`. `manim.lint` must list no hits.
3. **Draft.** `manim.render {script: "board.py", scene: "OrbitBoard", quality: "l", fps: 24,
   format: "webm"}`: low resolution, true timing. Sample it with `video.frames {video, times: [0.5, 1.5, 2.5, 4.0, 5.9], sheet: true, columns: 5}`
   and look: strokes in order, nothing clipped at the frame edge, the hold at the end.
4. **Count.** `checks/frames.py` op `frames`, `expect: 144` (6.0 s at 24 fps), as `manim.frame_count`.
5. **Final insert.** The same call at the quality rule 3 gives. Same frame count check.
6. **Put it in the set.** Decode the insert with `video.frames {video, times: [(f + 0.5) / 24, ...]}` (at most 120
   frames a call, so 144 frames are two calls: f 0 to 119, then 120 to 143). Send the PNGs as inputs
   `insert/f_0000.png` to `f_0143.png` with the mapping script to `blender.preview` (Cycles on CPU, at most 16
   samples) and then `blender.render`, never a Blender run inside `sandbox.run`. The script loads them as an image
   sequence (`image.source = "SEQUENCE"`, `image_user.frame_duration = 144`, `use_auto_refresh = True`) on the
   board's Principled BSDF base colour, roughness 0.9, lit by the room's key. Cycles only: EEVEE is not offered.
   In a painted 2D plate where the board faces the camera squarely, `ffmpeg.run` `overlay` at the board's corner
   works; `perspective` is refused (GPL).
7. **Measure the share.** Render one matte frame of the shot (board white, all else black) and run op `bbox` with
   `min_h: 0.05`, `max_h: 0.60` as `manim.board_share`: the insert is a prop, not the frame.

## The gate

- **Blockers:** `manim.lint`, `manim.frame_count`, `manim.board_share`, then the shot's own gate
  (`render-box-blender` checks, `timefunc.frame_count` on the shot) and the kit's `not-slide` with the
  board's words on the diegetic list (`not_slide.json`) and `picture` on the shot (`colour_*:<shot>`; see timefunc).
- **Reviewers see:** the shot's 12-frame contact sheet (timefunc step 6: kit `sheets contact`), a crop of
  the board at 2x (kit `sheets crop`), the card. Criteria:
  the drawing reads as chalk or light on the surface (lit, in perspective, no glow from nowhere); strokes appear in
  the order a hand would draw them; the shot is about the character, not the diagram; the slide question.
- **Pass:** no blocker failed, then 2 of 3 voters with every criterion at 4 or more. **On fail:** WHERE / PROBLEM /
  CHANGE / KEEP; fix `board.py` or the mapping, rerun from step 3 (insert) or step 6 (mapping).

## Worked example: classroom shot c07

The card: 6.0 s at 24 fps (144 frames), lens 35 mm, a 1.6 x 0.9 m board 4.5 m from the camera. Its height on screen
is `1866.7 * 0.9 / 4.5 = 373 px` (35% of 1080), so the insert renders at quality `m` with `fps: 24`. `board.py`
runs 1.0 + 1.5 + 3.0 + 0.5 s: 24 + 36 + 72 + 12 = 144 frames, and `manim.frame_count` expects 144. The chalk cues
are `fx_chalk_1` and `fx_chalk_2` at insert frames 0 and 24. The insert runs the whole shot (start 0) and the
shot opens at cut frame 2400, so `sound/cues.json` names `picture_frame` 2400 and 2424. The board matte covers
rows 352 to 725 of 1080, a share of 0.35, inside 0.05 to 0.60.

## Do not

- Do not cut to the Manim render full frame, however clear it is. Re-stage: the character at the board.
- Do not use `ShowCreation`, `TextMobject`, `CONFIG` dicts or `--renderer=opengl`: they are ManimGL or old API.
- Do not render titles, bullet lists or equations as captions. An equation on the board is a prop the story needs.
- Do not judge the timing from the low-quality draft's look; judge it from the frame count and the sampled frames.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).
