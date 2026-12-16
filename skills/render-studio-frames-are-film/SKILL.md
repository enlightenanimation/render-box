---
name: render-studio-frames-are-film
description: The owner rule that every frame of a studio film is a photographed or painted scene, never a slide, card or web page, and the not-slide check (prompt, DOM and FFmpeg lints, OCR, flat rectangles, depth bands, frozen runs, then a vote) that enforces it. Load it with every stage that makes pictures (shot cards, boards, previs, anchors, shots, HyperFrames pages) and before writing any image or video prompt.
---

# Frames are film, not slides

**The owner rule.** A frame of the film carries no cards, panels, bullet lists, captions used as content, title
bars or web-page chrome (buttons, rounded boxes, drop shadows, grids of tiles). Picture and sound carry the story.
Every beat is carried by one of six things: **composition, performance, prop, light, sound or cut**. If a beat can
only be told by writing words on the picture, the beat is not designed yet: send it back to the shot card.

Text may appear only as a **diegetic prop**: an object in the world (a sign, a calendar page, a phone screen in a
hand) that is lit by the scene's lights, sits in perspective, and is listed in `props.json` with its exact words.
A film may have at most **one title card and one credit card, under 8 s together**; they are the only frames exempt.

Why: a model that cannot draw a beat reaches for a caption, and a page renderer defaults to boxes and headings. Both
produce frames a viewer reads instead of watches. The check below catches that before money is spent on video.

## Inputs

- `shots/<id>.json` (`studio.shot.v1`, see `render-studio-shot-cards`): `kind`, `carrier`, `diegetic_text` (the
  exact words allowed on screen), `prop_ids` (the props that carry them), `holds`, `exempt`, `prompt`, `depth_layers`.
- `props.json` (`studio.props.v1`) from the story bible: every prop, and for one that shows words its `text` (the
  exact words, one line), `words` (the same words split), `lit: true`, `lit_by`, `in_perspective: true` and
  `surface` (template: `props.template.json`).
- The picture: a board PNG, an anchor PNG, or a shot video; for HyperFrames shots the page's `index.html`; the
  receipts of any `ffmpeg.run` call that touched the picture.

## What it writes

- `checks/not_slide/<id>/report.json`: the kit's report envelope (`studio.report.v1`, `kind: "not_slide"`) with
  `pixel`, `exempted` and `checks_hit` (the number of *distinct* pixel checks that hit after exemptions).
- `checks/not_slide/<id>/depth/<frame>.png` and `bands.json`, from `depth_bands.py`. **The one depth format** for
  `pixel.depth` (the spec's `depth`): 16-bit greyscale PNG, larger means farther, normalised between the frame's 1st and 99th depth
  percentile to 0..65535. Previs writes its own depth PNGs in this format (`previs/depth/`, no hit = 65535), so use them as they are and do not
  pass them to `depth_bands.py`, which would run the depth model on them as pictures.

## The kit

The studio kit is the `render/studio/` package (`docs/agents.md#the-studio-kit`). It travels as call inputs
(`kit.kit_inputs()`: `studio/<module>.py` plus `studio_main.py`, uploaded once per kit version) and runs as
`sandbox.run {runtime: "python", entry: "studio_main.py", argv: ["not-slide", "spec.json"]}`. The spec is
`studio.not_slide_in.v1`: `{schema, card, props?, cards?, boards?: [png], video?, depth?: [png16], html?: [path],
receipts?, evidence?, thresholds?}`; the card carries its own `prompt`. It writes `out/report.json`.

## The loop

1. **Lint before you make anything** (free, no picture needed). The not-slide command runs:
   - `lint.card` (`validate_card`): carrier is one of the six; never caption, overlay, card or UI; each
     `diegetic_text` line equals the `text` of a prop in `props.json` with `lit` and `in_perspective` true, and
     every `exempt` names a pixel check. `lint.budget` (`budget`, with `cards` given): at most 1 title and 1
     credit, under 8 s together.
   - `lint.prompt` (not on title or credit cards): fails on the whole words slide, card, title, label, caption,
     panel, layout, UI, infographic, poster, grid (any case), and on any quoted string not declared as diegetic
     text. It requires a lens, a light kit and three depth layers in the prompt, and one frame per call.
   - `lint.dom` for HyperFrames pages (`html`): fails on visible text outside `script`/`style`, on SVG `text`,
     `foreignObject`, `h1`–`h6`, `button`, `input`, `table`, `ul`, `ol`, and on `border`, `border-radius` or
     `box-shadow`, unless the element carries `data-diegetic`; `fillText`/`strokeText` unless the words are listed.
   - `lint.ffmpeg` (`receipts`): `drawtext`, `subtitles`, `ass`, `tile`, `showwavespic`, `showspectrumpic` in an `ffmpeg.run`
     receipt fail, except on the title and credit cards. Never use `media.concat`'s `caption` or `cta` on film.
   Any lint problem is a fail with no vote. Fix the card or prompt and lint again.
2. **Make the picture** in its own stage (board, previs, anchor, shot).
3. **Sample frames.** A board or anchor is one frame. A shot: `video.frames {video, every_s: 1, width: 1280}`.
4. **Depth maps** (Depth Anything V2 Small is in the light set, on the open and the hosted image):
   `sandbox.run {runtime: "bash", entry: "run_depth.sh", argv: ["frames/"]}` where `run_depth.sh` calls
   `/opt/tools/ml/bin/python depth_bands.py "$@"`. **At most 63 frames per call** (one PNG per frame plus
   `bands.json` against sandbox.run's 64 outputs); split a longer shot into `items`. `bands.json` (8 equal bands,
   5% each) is a quick look; the kit's `pixel.depth` decides with its own bins (10 across the map's range, 3% each,
   at least 3 bands). If
   `/opt/tools/models/depth-anything-v2-small` is missing, `bands.json` says `not_measured`: pass no depth maps and
   say so in the gate; `pixel.depth` is then `not_applicable` (no depth maps given).
5. **Pixel checks** (the same `not-slide` call with `boards` or `video`, and `depth`): `pixel.ocr` (Tesseract
   `--psm 11`, confidence floor 80, a hit is a mostly alphabetic word of 3+ letters off the diegetic list), `pixel.rectangle`
   (largest flat axis-aligned single-colour rectangle at 320 px wide over 10% of the frame, std at most 2.0, regions
   darker than luma 20 skipped), `pixel.depth` (fewer than 3 depth bands), `pixel.static` (`freezedetect` span of
   24 frames outside the card's `holds`). Read `checks_hit` and each hit's `where`.
6. **Vote.** The slide question is one criterion (`not_slide`) of the stage's own ballot, so it costs no extra call:
   *"Photographed or painted scene with depth, or slide, web page or UI?"* Voters must already have passed
   `calibration/not_slide.json` (slide positives, good scenes, hard negatives), built by `render-studio-gates`. If
   it is absent, the vote cannot run and the gate escalates.
7. **Decide** with the kit's `not_slide.decide(report, slide_votes, of=3)`; never by eye.

## The gate

| Condition | Verdict |
|---|---|
| any lint problem | fail, no vote |
| 2 or 3 of 3 voters say slide | fail |
| 1 slide vote and `checks_hit` ≥ 2 | fail |
| 1 slide vote and `checks_hit` = 1, or OCR or the still check `not_measured` | escalate |
| 0 slide votes and `checks_hit` ≥ 2 | escalate (never a silent pass) |
| otherwise | pass |

Reviewers are shown the frame at full size, the sampled frames as a `sheets contact` sheet with timecodes burned into
each tile (evidence, never a film frame), and the hit list as text. On fail, rerun only the stage that made the
picture, with the fix note; on escalate, the vote table goes to the owner.

## Fixing a hit

| Hit | Change in the card or prompt, not in post |
|---|---|
| OCR word | Delete the words from the prompt. If the words are the beat, make them a prop in `props.json`, lit and in perspective, or tell the beat with light or a prop state instead. |
| Flat rectangle | Break the area: light falloff across it, texture, an out-of-focus foreground object overlapping its edge. |
| Fewer than 3 depth bands | Add a foreground element, haze or a background light; say the three layers in the prompt. |
| Frozen run | Mark a planned hold in `holds`, or add motion: breath, drifting dust, a slow push. |

## Exemptions

Some honest subjects look like slides to a pixel check: piano keys, window grids, a dark frame, shallow-focus macro,
a flat-shaded 2D sky. Declare them on the card before the check runs:
`exempt: [{check: "rectangle", reason: "keyboard macro, keys are the subject", region: [x0, y0, x1, y1]}]`,
the region as shares of the frame (0 to 1).
An exemption removes one check's hits in one region; it never removes the vote. An exemption added after a fail
needs the reason to name what is in the region, and goes in `lessons.md`.

## Worked example (the planted slide board)

Board `S05` was drafted with the prompt *a dark panel with the words "THREE DAYS LATER" centred*. `lint.prompt` fails
on *panel* and on the undeclared quoted string, so the vote never runs. Forced through to show the pixel checks:
OCR finds THREE (conf 93), DAYS (91), LATER (95); the largest flat rectangle is 41% of the frame (std 0.7); depth has
1 occupied band. `checks_hit` = 3; 3 of 3 voters answer slide; verdict fail.
Fix: the beat "time passes" moves to a prop and light. New prompt: *35mm, eye level, a tear-off calendar on the
kitchen wall, three torn pages on the counter in the foreground, low warm morning sun raking from frame left, a
window behind going from blue to gold*. `props.json` gets `calendar_page {text: "14", words: ["14"], lit: true, in_perspective: true}`, the card
`diegetic_text: ["14"], prop_ids: ["calendar_page"]` (a 2-character word is below the OCR minimum anyway).
Result: OCR 0 hits, largest flat rectangle 6%, 4 depth bands, 0 slide votes: pass.

## Do not

- Do not ask for a storyboard sheet, a grid, a turnaround or a contact sheet as one generated image: ask for one
  frame per call and build sheets with `sheets` as evidence.
- Do not add a caption to explain a frame the voters found unclear: redesign the beat.
- Do not burn shot codes, timecodes or numbers into a film frame; they live in sidecar JSON.
- Do not lower a threshold to pass a frame. Thresholds change only through calibration, with the hard negatives.
- Do not judge a hit away by eye: declare an exemption or fix the frame.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Lint before making anything** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the not-slide lint passes on cards and props · search: "not slide", "frames are film"
2. **Make the picture in its own stage** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` (the stage's own branch) · check: the stage's procedure runs unchanged · search: "picture stage", "lit prop"
3. **Sample frames** · ops `video.frames` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one frame a board or anchor; one a second for a shot · search: "sample frames", "every second"
4. **Depth and pixel checks** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the pixel checks pass on the sampled frames · search: "pixel check", "depth map"
5. **Vote and decide** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes the decision beside the stage's gate record · check: the slide question is one criterion of the stage's own ballot · search: "slide vote", "decide"
### Assemble by merge
This check runs on every picture branch before its merge: a merge into trunk of a branch whose frames fail is refused by the session. After each merge the sampled frames across the new cut are checked again, because a cut can join two clean shots into a slide-like sequence.
