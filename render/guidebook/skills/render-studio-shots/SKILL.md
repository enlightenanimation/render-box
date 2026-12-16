---
name: render-studio-shots
description: Make each shot of a staged film by its route (A in-engine Cycles, B MiniMax H3 with references, C Gemini Omni from first and last frames, E hybrid, 2D page), as several takes checked against anchors, previs camera, neighbours and budget before a vote picks one. Load it for stage 13, after the anchor frames have passed their gate.
---

# Shots: routes, takes and shot checks

**Stage 15, id `shots-<shot>`.** From `render-studio-animation` (routes A, E, 2D) or `render-studio-anchors` (routes
B and C); hands to `render-studio-edit`.

Read `render-box`, `render-box-blender` and `render-box-pages` first. This stage turns each shot card plus
its passed anchors into a conformed take on the timeline. No video is paid for until the shot's anchors have passed.

**Frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on a frame.
Text appears only as a lit, in-perspective prop listed in `props.json`; picture and sound carry the story.

## Inputs

- `shots/<id>.json` (route, `duration_frames`, lens, move, beats, `holds`, `exempt`, `colour_target`, prompt).
- `anchors/<id>_first.png`, `anchors/<id>_last.png` (passed); the board; previs clay frames and `camera.json`.
- The identity pack (at most 3 images a character, never changed mid-film) and the location plate.
- Route A, E and 2D: the animation stage's caches. Route B with dialogue: the voice stage's picked take.
- `brief.json`: the shot's budget line; `look/colour_script.json`.
- Shots whose light follows the score: `music/motif.mid` and `curves/pitch_to_hue.json`, locked at the animatic.

## Artefacts (under `shots/<id>/`)

`take_<k>.<ext>` raw outputs, downloaded at once · `take_<k>.receipt.json` ([template](receipt.template.json)) ·
`take_<k>.mkv` conformed with its handles · `take_<k>/` evidence (frames, sheets, and every report as a
`studio.report.v1` envelope) · `pick.json` (the chosen take, its in-point, any lip-sync slip, votes, sha256) ·
`final.mkv`: PNG in Matroska (lossless), exactly `duration_frames` at 24 fps, no audio.

## Routes

| Route | Use it for | How |
|---|---|---|
| A, Cycles | Exact blocking, rigged characters, props and macro inserts | `blender.render` on the polished `.blend`: one call for the whole range (items of 24 frames run at once), PNG frames, then `ffmpeg.run` to video. About a minute a 1080p frame at 128 samples |
| B, MiniMax H3 | Motion a rig cannot give; lip-synced dialogue takes | Reference mode: up to 9 reference images, up to 3 reference videos (2 to 15 s each, 15 s in all), up to 3 reference audio clips (15 s in all). First and last frames cannot be used in that mode; use first-frame mode instead when frame 0 must match the anchor. 4 to 15 s, whole seconds |
| C, Gemini Omni | Generated people from a designed start and end | `gemini-omni-1.2-flash` first and last frame, 3 to 10 s, 16:9 or 9:16. No audio input, no seed, no negative field: write negatives and "single unbroken shot, no scene cuts" in the prompt |
| E, hybrid | An in-engine element over a generated plate | Cycles element with a transparent film to RGBA PNG, laid over the plate by depth (Depth Anything V2 Small, light set) with `ffmpeg.run` overlay |
| 2D | Cut-out characters | The animation stage's page, captured frame by frame with `web.capture` |

B and C are hosted services outside the image, called by the orchestrator. Every call is paid: show the quote and
get the owner's yes before the first call (one yes may cover a set shown together). Prices from the research, to
re-check: drafts H3-Lite 480P $0.025 a second, Omni 360p about $0.023; finals H3 768P $0.08, 2K $0.13, Omni 720p
about $0.07. Prompt skeletons are in [prompts.md](prompts.md).

## The loop

1. **Plan the takes.** Two takes a shot, three or more for performance shots. Ask for 1 to 2 s more than the cut
   needs (handles). Within one location chain shots run in order, each next shot starting from the last frame of
   the previous pick; chains run in parallel.
2. **Draft.** Route A: `blender.preview` at 16 samples or fewer. B and C: the draft tier. Download each output at
   once (MiniMax links expire) and write its sha256 into the receipt. A lip-synced B take is transcribed first
   (step 3); every other take's audio is stripped at conform.
3. **Lip-sync offset (lip-synced B takes).** H3 acts to its own audio, so before stripping it, `audio.transcribe`
   the H3 output and compare its word onsets with the pick's transcript. Slip the in-point by the median offset
   when it is within 2 frames and record the slip in `pick.json`; beyond 2 frames the take fails S08.
4. **Conform.** `ffmpeg.run {"args": ["-i", "take_2.mp4", "-an", "-vf", "fps=24", "-frames:v", "168", "-c:v",
   "png", "out/take_2.mkv"]}` (168 frames: the 120-frame cut plus 24 handles on each side; FFV1 is not on the `ffmpeg.run` allowlist). Then
   `media.verify {file, fps: 24, duration_s: 7.0, duration_tolerance_s: 0.02, container: "mkv"}` and a bash
   `sandbox.run` of `ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of
   json take_2.mkv > out/frames.json`: `media.probe` reads no frame count from Matroska.
5. **Measure** (checks below). Extract frame 0 and the last frame (`video.frames`), run `shot_check.py anchors`
   (spec `mode` of `first_frame`, `first_last` or `reference`). Alongside S02 compare each applicable frame and its
   anchor in `measure.visual` as one-item `candidate` and `reference` lists with `expect` set to `match` and
   `lanes` set to `["ssim", "dino"]`. Review DINOv2 outliers against the crops and keep `out/metrics.json`
   with the shot report. For a camera move run `shot_check.py measure` on
   the take and on the previs clay render (bash entry, `/opt/tools/venv/bin/python`), then `shot_check.py follow`
   ([shot_check.py](shot_check.py), always with `shot_check.py` itself among the inputs). Run the kit:
   `sandbox.run {runtime: "python", entry: "studio_main.py", argv: ["not-slide", "not_slide.json"]}`, then one
   `["picture", "picture.json"]` with `video`, `shots` and `colour_script` (`colour_*:<shot>`), plus `light` where the
   card declares a score-driven light (`hue_follow`) and `pose` for generated people (`pose_*`).
6. **Look.** Make the kit's sheets: `sheets contact` (12 frames, timecodes burned in), `sheets side-by-side`
   (frame 0 and the last frame against the anchors), `sheets cut-strip` against the neighbouring picks, and
   `sheets crop` on the worst frames any check names. Confirm by eye each failure the numbers report.
7. **Adjust one variable a round** (prompt wording, one reference, the camera sentence), at most two rounds.
8. **Final.** Regenerate the winner at the final tier (A: `blender.render` at the shot's samples, `denoise: true`).
   There is no seed on B or C, so a final is a new take: run every check again on it before `pick.json`.

## Checks (S ids are this skill's own; kit commands named where they run)

| Id | Kind | Rule (starting values; calibrate on approved shots) |
|---|---|---|
| S01 | blocker | `media.verify` (24 fps, size as briefed) plus `ffprobe -count_frames`: the asked frame count after conform (`final.mkv`: exactly `duration_frames`) |
| S02 | blocker | First-frame and first/last-frame takes: `shot_check.py anchors`, frame 0 (and the last frame on C) against its anchor: layout ≥ 0.80, edges ≥ 0.60, colour gap ≤ 0.12. Reference-mode B takes: `not_applicable` (no first frame); S07 carries identity and S12 warns on layout. Keep the separate DINOv2 reading as supporting evidence |
| S03 | blocker | Camera moves: `shot_check.py follow`, r ≥ 0.9, endpoint error ≤ 5% of width, lag ≤ 3 frames; inlier median under 0.5 is `not_measured` |
| S04 | blocker | Kit `not-slide`: prompt lint, `drawtext`, `subtitles`, `ass` and `tile` banned in receipts, OCR, flat rectangles, depth bands, freezes over 24 frames outside `holds`; decided with the ballot's slide question |
| S05 | blocker | Kit `picture` `colour_luma_p2:<shot>`, `colour_luma_p98:<shot>`, `colour_hue:<shot>`: within 12 luma levels and 20° of the card's `colour_target`, never global limits |
| S06 | blocker | Generated people: MediaPipe pose JSON (`studio.pose.v1`), kit `pose_jitter` (90th percentile acceleration ≤ 0.02 torso lengths per frame²), `pose_limbs` (limb-length CV ≤ 0.08), `pose_hands` (hand count steady) |
| S07 | blocker | Faces: YuNet and SFace cosine against the identity pack, median ≥ 0.5 pass, 0.363 to 0.5 to review, below fails. `video.face_match` measures it. Stylised non-human characters mark it `not_applicable` with a reason; stylised human faces need their own calibration |
| S08 | blocker | Lip-synced B takes: the H3 audio's word onsets within 2 frames of the pick's (step 3), then kit `lipsync` with the pick's word times and a Face Landmarker mouth track (inner lip gap 13 to 14 over eye corners 33 to 263); open within 2 frames of each onset, P, B and M closed within ±1 |
| S09 | warning | `shot_check.py follow`: frame-difference spikes over 3× the median (pops, flicker, melting) |
| S10 | blocker | The receipts' spend for the shot is within its budget line |
| S11 | blocker | Where the card declares a score-driven light (else `not_applicable`): kit `picture` `hue_follow`, the light's per-frame hue against `music/motif.mid` through `curves/pitch_to_hue.json`, circular correlation at least 0.6 (the kit's starting floor; calibrate) |
| S12 | warning | Reference-mode B takes: `shot_check.py anchors` layout ≥ 0.80 against the anchor |

## The gate

1. Numbers first: takes with a failed blocker are out. If none is left after two rounds, re-route.
2. Ballot: the surviving takes, 3 voters from 3 model families, each shown the contact sheet, the side-by-side with
   anchors and board, both cut strips, the worst-frame crops and the take's check table with its card. Criteria:
   action, framing and verb match the card; continuity holds at both cuts; no artefacts (extra fingers, melting
   faces, invented text, morphing props); a photographed or painted scene with depth, not a slide, web page or UI.
3. Pass: best of the takes by 2 of 3 voters, every criterion 4 or more. With two passing, a pairwise vote run in
   both orders picks; a win counts only when both orders agree. Numbers overrule votes.
4. On fail: two retries; then re-route (B to C, C to E or A, E to A) and record why in `pick.json`. A board or
   anchor that cannot be met bounces to the anchors stage. After two bounces, escalate with the vote table.

## Rules

- **One camera control.** A reference video carries the move, or the prompt does; never both, never against it.
- **One job per reference,** named in the prompt with "only" and "do not copy" (a clay previs: camera and timing
  only, ignore its grey surfaces).
- **Our sound, not theirs.** Generated audio is stripped; dialogue, score and effects come from their own stages.
- **Fixed identity pack, verbatim wardrobe phrase** in every shot of a character. A new reference is added only to
  fix a named failure.
- **No real people.** Designed characters only; never a real person's face or voice as a reference.
- **Receipts for every call,** including the failed ones: model, request without secrets, job id, cost, sha256.

## Worked example (illustrative numbers)

Shot S07, route C: Mara's hands find the keys, 5 s, 120 frames; 7 s (168 frames) asked for handles. Two 360p drafts cost
2 × 7 × $0.023 = $0.32. Take 1: frame 0 layout 0.91, edges 0.74; last frame layout 0.58 (her hands had left the
keys): S02 fail. Take 2: 0.93/0.81 and 0.88/0.70. Static camera, so S03 does not apply. `not-slide`: one rectangle
hit on the keys, exempted on the card (`{check: "rectangle", region: <the keys>}`); no OCR hit. Colour: luma p98 181 against a
target of 178 (within 12 levels). The vote passed take 2, 3 of 3. The 720p final cost $0.49, passed S01 to S05 again, and
`final.mkv` was cut to 120 frames from in-point 24; `ffprobe -count_frames` read 120.

## Do not

- Do not spend on video before the anchors pass, or past the shot's budget line.
- Do not burn titles or captions into a shot; text is a lit prop or nothing.
- Do not trust a draft's checks for its final, or one take's numbers for another.
- Do not grade a generated plate through a scene-referred view: grade every route in display space with one LUT.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

Procedure in the world tree: `procedure.md` beside this page.
