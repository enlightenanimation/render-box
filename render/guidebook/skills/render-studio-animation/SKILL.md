---
name: render-studio-animation
description: Animate rigged characters for a staged film in three passes (blocking, spline, polish, with facial animation and lip sync from the picked voice take), in Blender for 3D or as a 2D cut-out page, each pass measured before it is judged. Load it for stage 14 on route A, E and 2D shots, once rigs, previs and voice picks exist.
---

# Animation: blocking, spline, polish, face

**Stage 14, id `animation-<shot>`.** From `render-studio-voice` (the picked takes) and the shot's anchors; hands
to `render-studio-shots`. More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides), [`lane-cloth-animation.md`](lane-cloth-animation.md) (cloth animation: today and not available yet), [`lane-complex-rigging.md`](lane-complex-rigging.md) (complex rigging: today and not available yet), [`lane-facial-animation.md`](lane-facial-animation.md) (facial animation: today and not available yet).

Read `render-box` and `render-box-blender` first. This stage gives every rigged character in an in-engine
shot (routes A and E, and the 2D route) its performance. Generated shots (routes B and C) have no rig curves; their
acting is checked in `render-studio-shots` (S06). Each pass ends in numbers you read, then a short vote, and only
then the next pass starts. A changed voice take reruns only the face pass and the render. Body motion from mocap, a filmed person, and 2D puppets (`puppet.render`): [body_motion.md](body_motion.md).

**Frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on a frame.
A character's feeling is shown by pose, timing, eyes and light, never by a word or icon beside them; picture and
sound carry the story.

## Inputs

- The shot card `shots/<id>.json`: `duration_frames`, the verb and timed beats, `holds`, `carrier`.
- Previs: the shot's `.blend` and `camera.json`. Rigs from the assets stage, bones named by side (`foot.L`) and
  face shape keys named with ARKit names (`jawOpen`, `mouthClose`, `mouthFunnel`, `mouthPucker`, `eyeBlinkLeft`).
- The line's start: `line_start_frame` from the animatic and the shot card (copied into `poses.json`'s `face`).
- The take: `voice/<line>/pick.json` (`speech_s`, `lead_s`, sha256), its trimmed `pick.wav` and its transcript.
- 2D only: `rig.json` (parts tree, pivots, z order, sprite swaps), 9 mouth sprites (A to H and X), eyes open,
  half and shut.

## Artefacts (under `anim/<shot>/`)

`poses.json` ([template](poses.template.json)) · `blocking.blend`, `spline.blend`, `polish.blend` (3D; the face on
its own action, saved as `face.json`) or `page/` with `rig.js` (2D) · `tracks.json`, `face_track.json` ·
`motion_report.json` (the `studio.report.v1` envelope `motion_check.py` writes as `out/report.json`) ·
`lipsync_report.json` · sheets `keys.png`, `onion.png`, `spacing.png`, `mouth_strip.png`, each with its sidecar JSON
of frames and timecodes. Mouth cues live beside the shot's face, not under `anim/`: `face/<id>/mouth.json` (Rhubarb)
and `face/<id>/mouth_frames.json` (rounded to film frames).

## The numbers (24 fps; starting values)

| Principle | Number |
|---|---|
| Anticipation | 3 to 8 frames against the move (a head turn: a 4-frame counter-tilt of 3 to 5 degrees) |
| Thought to action | 8 to 12 frames; a reaction hold 12 to 24 frames; an expression held 8+ frames to read |
| Overshoot and settle | 10 to 15% past the pose, settling over 6 to 8 frames |
| Follow-through, overlap | Children (antenna, ears, hair, cloth) lag their parent by 2 to 4 frames |
| Eyes lead | Eyes move 2 to 4 frames before the head |
| Squash and stretch | Keep volume (height 0.8 means width about 1.1), for 2 to 3 frames only |
| Spacing | Tighter near poses; never constant speed for 12+ frames in a character action |
| Contacts | A planted foot slides less than 2 cm over its contact |
| Blinks | 5 frames (2 close, 1 shut, 2 open), 2 to 8 s apart, at pauses or after a gaze shift, never mid-word |
| Saccades | Instant gaze jumps every 0.5 to 2 s, at most 5% of eye width, held still between |
| Mouth | Attack 2 to 3 frames; merge cues under 2 frames; hold A (closed) 2+ frames; D overshoots to 1.1 for 1 frame |

## Checks (motion_check.py; ids are this skill's own)

| Id | Kind | Rule (starting values) |
|---|---|---|
| A01 | blocker | Pop: a frame step over 2× the mean of its neighbours and over 1.5× the track's median step, outside holds |
| A02 | warning | Constant speed (speed CV under 0.05) for 12+ frames, on any track not listed in `mechanical_ok` |
| A03 | blocker | Foot slide: a planted contact travels more than 2 cm (`not_applicable` with no contacts declared) |
| A04 | warning | A big move without anticipation: no counter-move of 3 to 8 frames and at least 3% of the move |
| A05 | warning | Freeze: no control moves for 24 frames (5 for 2D) outside the card's `holds` |
| A06 | warning | A blink not 4 to 6 frames long, or a blink inside a spoken mouth cue |

## The loop

1. **Pose list.** From the card's beats write `poses.json`: each key pose's frame, name, hold, ease, and which move
   it anticipates. Frames must end at `duration_frames`. One idea per shot.
2. **Blocking.** Key only the key poses, interpolation `CONSTANT`. Render each key frame as one item of one
   `blender.preview` call (`frame_start` = `frame_end` = the key, `samples` 4). Run the kit's `sheets contact`
   on them and `sheets side-by-side` against the board. Ask: does each silhouette read the card's verb with the
   sound off? Fix poses here; spacing comes later.
3. **Spline.** Set every key to `BEZIER` with auto-clamped handles. Dump the curves with your own short bpy
   script, run from a bash `sandbox.run` with `dump.py` and `spline.blend` as inputs, as `/opt/render/blender/blender
   -b spline.blend --python dump.py`: for each frame, `scene.frame_set(f)`, then `rig.matrix_world @ rig.pose.bones[name].head` for each control bone and
   each face shape key's `value`, written as `out/tracks.json` (`{frames, points: {name: [[x, y, z], ...]}}`,
   metres, Z up) and `out/face_track.json`. Check one frame against the viewport before trusting it. Then
   `sandbox.run {runtime: "python", entry: "motion_check.py", argv: ["motion_spec.json"]}` with `motion_check.py`,
   the spec and `tracks.json` as inputs ([motion_check.py](motion_check.py), [spec](motion_spec.template.json)).
   Save `out/report.json` as `motion_report.json`; plot its `speed_curves` with `sheets metric-plot` and the
   biggest move with `sheets onion-skin` (frames t−1, t, t+1).
   Fix every A01 and A03 hit, then the A02, A04 and A05 warnings, and dump again.
4. **Polish the body.** Add overlap, follow-through and moving holds (a held pose drifts a few millimetres so it does
   not die: a slow sine plus a little seeded noise on the root is enough). Re-run step 3's checks; a pass that adds
   a pop is not finished.
5. **Mouth from the take.** The face pass runs only on an open amd64 engine (critic 5): Rhubarb is in the light
   set, amd64 only. Elsewhere the lipsync check is `not_measured` and the stage waits; never key a mouth by hand
   from a waveform. Bash, with `pick.wav` and `line.txt` as inputs:
   `rhubarb -f json --extendedShapes GHX -d line.txt -o out/mouth.json pick.wav` (`-r phonetic` for a language
   other than English; about 1.1 s per input second). Keep it as `face/<id>/mouth.json`, and its cues rounded to
   frames as `face/<id>/mouth_frames.json` (`render-box-speech`, recipe 3). Shot seconds are Rhubarb's time − `lead_s` +
   `line_start_frame` / 24. Map each cue with [mouth_map.json](mouth_map.json): key its weights at that time × 24,
   apply the mouth rules above, smooth the mouth channels with a 3-tap filter (0.25, 0.5, 0.25), then re-key A
   frames closed.
   Hosted Render Box: `face.from_audio` gives the whole face as ARKit curves instead (`render-box-speech`, step 9b).
6. **Eyes and brows.** Blinks and saccades from `random.Random(seed)` with the seed in `poses.json`, skipping
   spoken cues. Emotion presets are a base layer blended over 6 to 10 frames; mouth cues add on top, clamped 0 to 1.
7. **Check the face.** Dump `face_track.json`, then the kit: `sandbox.run {runtime: "python", entry:
   "studio_main.py", argv: ["lipsync", "lipsync_spec.json"]}` with the transcript's words moved to shot time (take
   time − `lead_s` + `line_start_frame` / 24) and the rig's mouth as `mouth: {track: {fps, frames: [{frame,
   open}]}}` from `face_track.json` (`jawOpen` as `open`, 0 where `mouthClose` is 1). Render the frame at each cue start as items of one `blender.preview` call, crop the
   mouth with `sheets crop`, and write each cue letter under its tile. Check A is closed on every P, B and M.
8. **Render** through `render-studio-shots` (route A, or E over a plate).

## 2D cut-out variant

- One `rig.js` holds the parts tree and the easing, and is loaded both by the page and by node, so the numbers and
  the picture come from the same code. The page registers the rig's timeline as
  `window.__timelines["<composition id>"]` (`seek`, `time`, `duration`) and draws the rig at `t = frame / 24` on
  each `seek`, exactly as `render-box-pages` shows; `web.capture` seeks it frame by frame.
- Tracks: `sandbox.run {runtime: "node", entry: "rig.js", argv: ["--dump", "poses.json"]}`, with `rig.js` and
  `poses.json` as inputs, writes
  `out/tracks.json` in pixels. Run `motion_check.py` with `units: "px"`, `px_per_m` from the character's height
  (a 1.6 m character drawn 640 px tall is 400), and `freeze_frames` 5.
- The mouth is a sprite swap by cue; dump the shown sprite per frame and confirm it equals the cue letter at every
  cue's middle frame. Capture frame 48 twice: both PNGs must have the same sha256.
- Art is drawn sprites with texture, shadow and at least 3 depth planes for camera parallax; parts are images or
  canvas paths, never DOM text or boxes (the kit's `not-slide` DOM lint fails text nodes and bordered boxes).
- Not available here: Grease Pencil (it needs EEVEE or Workbench, which are not offered); Spine runtimes (proprietary licence);
  Bone-2D (MIT, not installed; read its format only).

## The gate (one per pass, then the stage gate after polish)

1. Numbers first: A01 and A03 from `motion_check.py`; the kit's `lipsync` blockers `mouth_opens` and `bilabials_close` (mouth opens within 2 frames of
   each word onset; P, B and M closed within ±1 frame; cues under 2 frames merged first); the kit's `not-slide` on
   the rendered frames at 1 fps with the card's `holds`. Any blocker fails the pass with no vote.
2. Reviewers (3 voters, 3 model families) see: the keys contact sheet beside the board, the onion-skin sheet, the
   spacing chart, the mouth strip with letters, the `motion_report.json` table and the card's verb and beats.
   Criteria: the poses read the verb with the sound off; spacing eases in and out along arcs; every mouth tile
   matches its letter; a photographed or painted scene with depth, not a slide, web page or UI.
3. Pass: 2 of 3 voters score every criterion 4 or more. Numbers overrule votes.
4. On fail: redo only that pass of that shot, at most twice. A pose problem found in spline goes back to blocking.
   A rig fault (bad pivot, missing shape key) bounces to the assets stage; a take that will not fit bounces to
   voice. After two bounces, escalate with the vote table.

## Worked example (illustrative numbers)

Shot s14, the AI's lantern face in a close-up, 72 frames, line L07 ("Same time tomorrow?") from frame 18. Blocking:
four poses (f1 idle, f12 look up, f18 lean in, f60 settle). Spline: A04 flagged the lean peaking at f16 with no
counter-move, so a 4-frame counter-tilt of 4 degrees went in at f8 to f12; A01 and A03 were clean. Polish: Rhubarb
gave 9 cues over 1.31 s; two under 2 frames were merged. `lipsync`: the mouth opened 1 frame after each word onset;
A was closed on the M of "same" and the M of "tomorrow". One blink, f62 to f66, after the line. The vote passed 3 of 3.

## Do not

- Do not start spline before the blocking poses pass, or polish before spline has no blocker.
- Do not key every Rhubarb cue linearly or at full weight: it chatters. Merge, ease and smooth.
- Do not give a stylised face realistic teeth and tongue; flat shapes read better and avoid the uncanny.
- Do not claim a move "feels" right: cite the frame numbers and values from the report.
