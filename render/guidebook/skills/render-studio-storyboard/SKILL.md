---
name: render-studio-storyboard
description: Draw the studio film's boards - three 1K thumbnails per shot from the locked look references, the best one kept at 2K with a sidecar, fixes made by annotating a copy and regenerating a clean frame - and gate them on the not-slide check, annotation leaks, copy-paste framing, identity and board-against-card questions. Load it after look development locks and before the animatic or any anchor frame.
---

# Storyboards

**Stage 7, id `boards-<shot>`.** From `render-studio-look-dev` (the locked look); hands to `render-studio-animatic`.

A board is the one frame of a shot that proves the shot can be told in picture: the right size, angle and lens,
the right character in the right state, in the right place, with the beat readable with the sound off and no words.
Read `render-studio-frames-are-film` first; every board is a film frame and passes the not-slide check. Once previs exists, `board.from_previs` pastes its frames into a panel sheet (the panel ids are the typed merge's keys), checks coverage, screen direction and eyelines across panels, and writes the animatic on `studio.timeline.v1` for `world_perf_check`.

## Inputs

- `shots/<id>.json` (locked cards), the locked look (`look/style_preset.json`, character sheets, location plates,
  `look/colour_script.json`), the bible's character states and `props.json`, and the previous shot's keeper.

## What it writes

- `boards/continuity.json`: per shot, the location, each character's state, each prop's state, and the anchors to
  pass. Write it first; it decides which references every board gets.
- `boards/thumbs/<id>_c1.png`, `_c2.png`, `_c3.png` (1K candidates).
- `boards/<id>.png` (2K keeper) and `boards/<id>.json` (`studio.board.v1`, template `board_sidecar.template.json`).
- `boards/history/<id>/v<n>.png` and `v<n>_marks.png`: every earlier version and its marked copy, never deleted.
- `checks/boards/<id>/*.json` and `checks/boards/set.json`: the reports.

## The loop

Kit commands (`sheets <kind>`, `picture`, `not-slide`, `audio-sheet`) run as `sandbox.run {runtime: "python",
entry: "studio_main.py", argv: [<command>, "spec.json"]}` with the studio kit sent as inputs (`kit.kit_inputs()`,
uploaded once per kit version; see `docs/agents.md#the-studio-kit`). Image and video services are outside the image and paid: one owner
approval covers a stated budget.

1. **Continuity table.** From the cards and the bible: for each shot, location, character states, prop states.
   A shot in the same location as the one before also gets the previous keeper as a reference.
2. **Prompt** from `board_prompt.md`: references with roles (Image A is the keeper, C the place, D the look), then
   the card's camera, action at its key moment, light, three depth layers and the preset's signature features word
   for word. Lint it with the kit's `not-slide` (`lint.prompt`, `render-studio-frames-are-film`).
3. **Three thumbnails** at 1K, one image per call, three calls started together, from an image model behind the
   generation gateway, outside the engine (no engine operation makes images; paid: about 0.03 USD a 1K image and
   0.05 at 2K on the cheapest model, unverified; read the price page and keep the total inside the brief). Record
   `provider`, `model`, `provider_job_id`, seed and prompt sha256 for each, in the stage receipts
   (`pipeline/stages/<id>.json`, `studio.stage.v1`) and in the sidecar.
4. **Measure each candidate.**
   - Not-slide pixel checks and depth bands (`render-studio-frames-are-film`, steps 4–5).
   - Crops for identity: `image.detect {image, labels: ["the keeper"]}`, then `sheets crop` with the crops
     beside the character's front view and the expression for the state in the continuity table.
   - Compare each character crop with the matching approved expression via `measure.visual` with `expect`
     set to `match` and `lanes` set to `["ssim", "dino"]`. Review low DINOv2 matches on the crop sheet.
     The vote still decides `same_character`.
5. **Pick** by the ballot (gate below). The chosen thumbnail is remade at 2K with itself as the composition
   reference and the same seed and references; run the not-slide check again on the 2K keeper.
6. **Fix by annotation, never by re-prompting from scratch.** Copy the keeper, draw the change in magenta with
   `sandbox.run {runtime: "python", entry: "board_measure.py", argv: ["annotate", "marks.json"]}` (circles, arrows,
   short notes), send the marked copy with the fix request from `board_prompt.md`, then run
   `argv: ["leak", "leak.json"]` (`clean` = the new frame; `before` = `history/<id>/v<n>.png`, the unmarked
   original, never the `_marks` copy, whose marks would be subtracted and hide the leak; a `before` of another size
   is resized to `clean`'s size and the report says so): check
   `board.annotation_leak`, no more than 0.05% of pixels within RGB distance 60 of `#FF00FF` that were not
   mark-coloured before. Also run the not-slide OCR: a leaked note shows as words. Keep both images in `history/`.
7. **Set check.** With every keeper made, run `argv: ["diversity", "div.json"]` over the `image.detect` boxes of the
   main character (`{label, detections: {id: detections.json}, boards: {id: boards/<id>.png}}`; boxes are divided by
   each board's own size, from `detections.json`'s `size` or the PNG): check `board.diversity`, fails when the
   subject's centre x, centre y and height all vary by less than 0.04 (as a share of the frame) across boards, the
   signature of one composition pasted everywhere.
8. Write each sidecar with the anchors' sha256, so a later look change shows which boards it touches.

## The gate

Run per shot (one stage per shot, `boards-<shot>`, needing the sheets and plates it uses, so a wardrobe change reruns
only the boards whose continuity rows hold that character state). Numbers first: `not-slide` on the keeper,
`board.annotation_leak` on every regenerated version, and for the set `board.diversity`; any failed blocker removes
the candidate before the vote. Then one batched ballot, three voters from three model families, rubric mode.
Reviewers are shown: the candidates at full size, the crop sheet, the card as text (size, angle, lens, screen
direction, eyeline, action, light, layers), the continuity row, and the neighbouring keepers at the same scale.
Criteria, 1–5: `matches_card` (each card field answered yes or no first, then scored), `same_character`,
`continuity` (place, wardrobe and props as the table says), `not_slide` (the slide question), `reads_without_text`
(the beat is clear with sound off and no words). A candidate passes with 2 of 3 voters and every criterion ≥ 4; the
passing candidate with the highest median total is kept. None passes: three new candidates with the voters' cited
notes, two retries, then bounce to `shot-cards` (the shot cannot be drawn as written) or `look-dev` (a sheet is
wrong). The not-slide verdict follows its own table, whatever the totals.

## Rules

- **Plan and anchors before candidates.** Stored character and location references carry consistency; picking
  among candidates adds little, and gains stop at about three.
- **One frame per call, edge to edge.** Asking for a board sheet or panels gives borders, captions and drift.
- **Fix with marks, keep history.** A fresh prompt loses everything that was right; a marked copy keeps it, and the
  history shows the reviewers what changed.
- **Shot code, size and timing live in the sidecar,** never in the picture.

## Worked example (shot S08)

Card: MCU, 50 mm, eye level, keeper faces frame right, beam on her face. Thumbnails: c1 has the keeper facing frame
left (`matches_card` 2, 2, 3: out); c2 shows a window grid at 14% flat area, `checks_hit` 1 and 0 slide votes (not-slide
passes) but `same_character` 3 (hood missing in the soaked state); c3 scores 4/5/4/4/5, 4/4/4/5/4, 5/4/4/4/4: kept,
remade at 2K. Fix v1 → v2: horizon too high; one arrow and the note "lower the horizon to her shoulder". First
regeneration kept a magenta stroke: leak 0.21% of pixels inside [880, 412, 1010, 470], fail. Second: leak 0.0000%,
OCR 0 words, depth 4 bands: pass. Set check over 22 keepers: std of centre x 0.17, centre y 0.06, height 0.21: pass.
Spend: three 1K thumbnails, the 2K keeper and two fix regenerations, 3 × 0.034 + 3 × 0.050 = 0.25 USD, unverified.

## Do not

- Do not regenerate a board without its references; a free prompt drifts the face and the costume.
- Do not crop or paint over a leaked mark by hand; regenerate and measure again.
- Do not let a reviewer see the prompt; they judge the picture against the card.
- Do not reuse a board across two shots to save a call; the diversity check and the edit will both catch it.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Continuity table on trunk** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: every shot's location, character states and prop states are written before any board · search: "continuity table", "storyboard"
2. **Branch per shot** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `boards-<id>` (lower case) per shot · check: each branch owns `boards/<id>.*` only · search: "board per shot", "shot branch"
3. **Three thumbnails as sub-branches** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` of the shot branch three times, one image call each · check: each thumbnail is made from the board prompt with its references named · search: "thumbnail", "board prompt"
4. **Measure each candidate** · ops `image.detect`, `measure.visual` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the candidate's measures pass the gate's thresholds · search: "board measure", "detect boxes"
5. **Pick and promote** · ops `measure.visual` · world `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` between the three, then `world_promote {world_id, branch, if_head}` into the shot branch · check: the ballot picks; the keeper is remade at 2K with itself as the composition · search: "board vote", "best of three"
6. **Assemble by merge** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_merge {world_id, theirs, if_head}` per shot branch, in film order · check: after all merges the set check (diversity over the detect boxes) passes on the head · search: "merge boards", "set check"
### Assemble by merge
Each shot's board is built on `boards-<id>` and merged into trunk in film order; boards are images and never merge, so disjoint ownership is the rule that keeps every merge clean. Clash rule: two branches wrote one board path means `owners.json` was wrong: `escalate`, never take a side.
### Branch to compare
Three thumbnails per shot are sibling branches; `world_render_diff` beside the ballot; the gate's ballot picks; `world_promote` lands the keeper on the shot branch.
