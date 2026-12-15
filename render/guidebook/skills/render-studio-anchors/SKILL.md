---
name: render-studio-anchors
description: Make each generated shot's first and last frames (and at most one timestamped middle frame) by restyling the lit previs or the board, and prove they keep the staging, identity and colour before any video is paid for. Load it after lighting passes and before every route B, C or E shot is generated.
---

# Anchor frames: no video spend until they pass

**Stage 12, id `anchors-<shot>`.** From `render-studio-lighting` (or `render-studio-storyboard` for a shot without
previs); hands to `render-studio-voice`, and its signed gate opens `render-studio-shots` for that shot.

A video model fills the time between two pictures well and invents staging badly. So the staging is fixed first:
the lit clay frame (or the board, for a shot without previs) is repainted into the film's look, measured against its
source, and only then handed to a video model as its first and last frames. A shot stage cannot start until this
stage's gate is signed: the driver checks the gate record, not your word. Read `render-studio-previs` and
`render-studio-lighting` for the sources, `render-box-worlds` for where files live.

**Owner rule: frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome
on a frame. Picture and sound carry the story. An anchor is a frame of the film: text appears only as a lit,
in-perspective prop listed in `props.json`.

**The studio kit** (`picture`, `sheets <kind>`, `not-slide`) is the `render/studio/` package: send it as call inputs
(`kit.kit_inputs()`) to `sandbox.run {runtime: "python", entry: "studio_main.py", argv: [<command>, "spec.json"]}`.
Spec fields: `docs/agents.md#the-studio-kit` and `render-studio-frames-are-film`.

## Which shots, which anchors

| Route | Anchors |
|---|---|
| A (Cycles in engine) | None: the render is the frame. |
| C (Omni from first and last frames) | First and last. Two-frame clips run 3 to 10 s, handles included; a longer shot is split at a middle anchor into two clips. |
| B (H3) | First and last in first/last-frame mode. In reference mode (a previs clip for the camera, reference audio for a lip-synced take) the model takes no first or last frame: the anchors become reference images, and only the first is checked as a frame. Never mix the two modes in one call. |
| E (hybrid) | First and last of the generated plate; the in-engine part comes from route A. |

**Anchors sit at the clip's ends.** A generated clip carries the card's `handles_frames` at each end, so its first
anchor is clip in (frame in minus `handles_frames`) and its last is clip out (frame out plus `handles_frames`); the
edit trims the handles. Frame in and out come from `animatic/cuts.json`. A **middle anchor** (0 or 1 per shot) is
for a pose or an occlusion the two ends do not imply, or for a shot too long for one two-frame call. It is named by
its place on a 0 to 1 scale (`_mid_0.50`); its source frame is `round(clip_in + t x (clip_out - clip_in))`, and the
shot is then generated as two clips joined at it.

## Inputs

- `lighting/ref/<id>_first.png` and `_last.png` (1920x1080, clip in and clip out), or `boards/<id>.png`.
- `shots/<id>.json`: `route`, `lens`, `light_kit`, `depth_layers`, `handles_frames`, `light_change` (`false` or the
  reason the light changes inside the shot) and `wardrobe` (`{<char>: "<locked phrase>"}`).
- `look/characters/<char>/{front,three_quarter,profile,back}.png`, `look/locations/<loc>/`, the style token,
  `look/colour_script.json`; `previs/camera/<id>.json` subject boxes; `brief.json` (`budget`).

## Artefacts

| File | What |
|---|---|
| `anchors/<id>_first.png`, `anchors/<id>_last.png`, `anchors/<id>_mid_0.50.png` | 1920x1080 PNG at the delivery aspect; scale a copy down for a route's input size, never re-make it |
| `anchors/<id>.json` | Sidecar: per anchor its role, t, source path, sha256 and frame, reference sha256s, model, prompt text, provider job id, attempt |
| `anchors/<id>_check.json` | Spec for [anchor_checks.py](anchor_checks.py): shot, frame in and out, `handles_frames`, size, anchors with sources, source frames and subject boxes, `light_change` |
| `anchors/<id>_report.json` | Its `studio.report.v1` envelope |

## The loop

1. **Pick sources.** Previs shots use `lighting/ref/` at clip in and clip out; others use the board. Copy the
   subject boxes for those frames from `camera.json` into the check spec.
2. **Write the prompt** from [anchor_prompt.txt](anchor_prompt.txt): Picture 1 is the source, Pictures 2 to 4 the
   identity and location references, the same references and the card's `wardrobe` phrase, word for word, in every
   shot of a sequence.
   It names the lens, the light kit and three depth layers. Lint it before spending: the kit's
   `not-slide spec.json` runs `lint.prompt` and fails any banned word or quoted string.
3. **Price, then generate.** Read the image model's per-image price on its provider's pricing page that day; anchors x
   3 candidates x price, plus the line's `spent`, must fit the brief's `budget` line for boards and anchors images, and that line must be
   `approved`; otherwise stop and ask the owner. Then make 3 candidates per anchor with the model through the
   generation gateway (outside the image: no engine operation makes images). Record `provider`, `model` and
   `provider_job_id` in the sidecar and in the stage receipts (`studio.stage.v1`).
4. **Measure every candidate.**
   `sandbox.run {runtime: python, entry: anchor_checks.py, argv: ["<id>_check.json"]}` with the anchors, sources
   and spec as inputs (it exits 1 on a failed blocker); then the kit's `["picture", "spec.json"]` (`colour_*:<shot>` against each card's target; `picture` reads a
   `video`, so pass the anchors as a short clip at the film's fps) and `["not-slide", "spec.json"]` (`boards`) on
   every anchor. A bash-entry script of your own in
   `/opt/tools/venv` can add YuNet and SFace face similarity against the character sheet for faces at least 80 px
   tall (OpenCV's same-person cosine is 0.363; calibrate it on our stylised faces before trusting it).
5. **Look.** The kit's `["sheets", "side-by-side", "spec.json"]` (source beside anchor) and
   `["sheets", "crop", "spec.json"]` (subject crops beside the sheet's crops, scale 2).
6. **Re-anchor, one change at a time:** strengthen the keep sentence, add the plate, swap one reference, or lower
   the restyle strength. A candidate that moves the subject fails `anchor.edges`; do not argue with it.

## The gate

Numbers first, all blockers: `anchor.size` (exact size, aspect within 0.5% of the source), `anchor.frames` (sources
are exactly clip in, clip out and the middle's rounded frame; one first, one last, at most one middle),
`anchor.edges` (at least 60% of the source's strong edges have an anchor edge within 3 px at 512 px width),
`anchor.pair` (first and last median luma within 0.03 and hue within 10 degrees, unless the card's `light_change`
gives a reason), the kit's colour targets and not-slide. Warnings to justify in the gate: `anchor.clay` (more than half of a
subject box still clay grey), low face similarity. Use `measure.visual` with the board as `reference`, the anchor as
`candidate` (each a one-picture list), `expect` set to `match`, `lanes` set to `["ssim", "dino"]` and `min_dino`
set to 0.85. Read the DINOv2 warning beside edge recall and pixel scores. The vote judges identity.

Then 3 voters from 3 model families see, per candidate, the side-by-side, the crop sheet and the numbers, and score:
staging matches the source (positions, camera, horizon); the character matches the sheet (face, wardrobe, colour);
the look matches look development; light direction and shadows match the lit clay; plus the ballot's slide
question. Keep the best candidate that passes 2 of 3 with every criterion at 4 or more. On fail, two retries, then a
bounce to lighting or previs when the source itself is wrong, or to look development when references conflict.

## Rules

- **No video before a signed anchor gate.** Video calls cost money and minutes; a wrong first frame wastes both.
- **Repaint the staging, never re-stage it.** If the frame needs a new composition, that is a previs change.
- **Same references, same words, every shot.** Changing a reference mid-sequence changes the character.
- **Chain continuity.** The next shot's first anchor may be the approved last frame of the shot before; record it.

## Worked example (courtyard portal, shot S11, route C)

72 frames on screen (3.0 s), 2401 to 2472, `handles_frames` 24, so the clip runs 2377 to 2496 (5.0 s, inside route
C's 3 to 10 s) and the anchors come from those two lit frames. Round 1, best candidates: first `anchor.edges` 0.71, last 0.44 (the model moved
the gate to frame centre): fail. Round 2 added the location plate as Picture 4 and one keep sentence (the gate
opening stays in the left third): last 0.68. Pair luma difference 0.012, hue 4 degrees; clay share 0.07 and 0.09; hue
median 208 degrees against target 205 plus or minus 15. Votes 4/5/4/4/5, 4/4/4/5/4, 3/4/4/4/4: passed 2 of 3. Cost:
2 anchors x 3 candidates x 2 rounds = 12 images, priced that day and checked against the anchors' budget line before
each round; the video call was released only after the gate was signed.

## Do not

- Send a clay frame straight to a video model as a first frame: expect grey surfaces to leak into the shot.
- Ask for a middle anchor to fix a bad end frame: fix the end frame.
- Put written words, signs or symbols in an anchor unless `props.json` lists them.
- Trust a vision model's opinion of where the camera is over the measured edges.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Pick sources on the shot branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `anchors-<id>`, then `world_files {world_id, version, prefix}` with `lighting/ref/` · check: previs shots use the lit references, others the board · search: "anchor frame", "source frame"
2. **Write the prompt** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the prompt names Picture 1 as the source and keeps its composition · search: "anchor prompt", "keep sentence"
3. **Price, then generate candidates** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` per candidate, one image each · check: the price is read that day before any spend · search: "anchor price", "image generation"
4. **Measure every candidate** · ops `measure.visual` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each candidate passes the gate's measures against its source · search: "anchor measure", "likeness"
5. **Re-anchor one change at a time** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: a change is a version of its candidate branch · search: "re-anchor", "one change"
6. **Pick, promote, merge** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_promote {world_id, branch, if_head}` the winner into `anchors-<id>`, then `world_merge {world_id, theirs, if_head}` into trunk in film order · check: first and last anchors exist for the shot; no video spend before the gate passes · search: "anchor vote", "before video spend"
### Assemble by merge
Anchors are made per shot on `anchors-<id>` and merged in film order; each owns `anchors/<id>_first.png` and `anchors/<id>_last.png`. Images never merge: a clash is an ownership error, `escalate`.
### Branch to compare
Candidates are sibling branches of the shot branch; `world_render_diff` against the source beside the ballot; the vote picks; `world_promote`.
