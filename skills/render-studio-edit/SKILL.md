---
name: render-studio-edit
description: Cut a staged film in three named rounds (assembly, rough, fine and lock) as OpenTimelineIO files on Render Box, measuring every cut and keeping a round only when it beats the one before. Load it once shots and takes exist and the animatic is locked, and again whenever the edit is reopened.
---

# Edit rounds (stage 16)

**Stage 16, id `edit-r<n>`.** From `render-studio-shots` (approved takes); hands to `render-studio-score-sound`
(stage 17, which composes to the R3 lock).

Read `render-box` first for the call flow (`call_start`, `call_wait`) and `render-box-worlds` for keeping files.
This stage turns approved shots into a cut, in rounds R1 to R3. Each round is one `.otio` file, measured, then judged
against the round before it. A round that does not win is reverted. R3 is the picture lock the score is written to.

**Frames are film, not slides.** No cards, panels, bullet lists, captions-as-content or web-page chrome on any frame
of the cut. Picture and sound carry the story. At most one title card and one credit card, under 8 s together. The
edit never adds `drawtext`, `subtitles`, `ass` or `tile` to a frame; subtitles, if the brief asks, go out as a sidecar.

## Inputs

- `brief.json` (runtime, fps), `beats.json`, `script/script.fountain`, `shots/<id>.json` (shot cards with duration and carrier).
- `animatic.otio` with its temp MIDI and scratch dialogue: the timing the edit starts from.
- Approved shots with their receipts, plus the runner-up take of each shot (kept in OTIO metadata for swaps).
- Approved dialogue takes through `voice/<line>/pick.json` (the trimmed `pick.wav`, `speech_s`), never a raw
  `take_k.wav`; from R1 a temp score (the animatic's temp MIDI rendered).
- The studio kit (`kit.kit_inputs()`: `studio_main.py` plus `studio/*.py`) for sheets, audio sheets and `not-slide`
  (`docs/agents.md#the-studio-kit`). [edit_check.py](edit_check.py) needs nothing but Python.

## Artefacts

| File | What it is |
| --- | --- |
| `edit/rhythm_plan.json` | Written before R1 from [rhythm_plan.json](rhythm_plan.json): per shot the emotion, planned frames, the turn shot, declared silences and hero cuts |
| `edit/r<n>.otio` | The cut of round n. One video track, audio tracks named `dialogue`, `music`, `effects`, `ambience`. `metadata.studio` per clip: `shot`, `take`, `route`, `runner_up`, `hero_cut` |
| `edit/r<n>.mp4`, `edit/r<n>_dialogue.wav` | The round's proxy render, 24 fps, 1280 wide, and its dialogue-only stem, from the OTIO |
| `edit/r<n>_notes.json` | WHERE / PROBLEM / CHANGE / KEEP notes plus a preserve list, from [round_notes.json](round_notes.json) |
| `edit/cuts.json` | `studio.cuts.v1`, written from R3 at lock for the score stage and the mix |
| `pipeline/stages/edit-r<n>.json`, `pipeline/gates/edit-r<n>.json` | Stage and signed gate records, written by the driver |

## The rounds

| Round | What changes | Runtime check (E03) |
| --- | --- | --- |
| R1 assembly | Every shot in script order at full length, chosen take, scratch dialogue, temp score | within 10% of the brief |
| R2 rough | Heads and tails trimmed; cut on action at the motion peak; turn shaped | within 8% |
| R3 fine and lock | J and L cuts on dialogue; music cut points offset 2 to 4 frames off the temp beat; the composer writes to this cut | within 2%; lock |

## Loop (one round)

1. **Make.** Write `edit/r<n>.otio` from the last kept round. Change only what the round's notes name. Generated clips
   come out near the same length, so trim each to its action peak; never leave three equal lengths in a row.
2. **Render the proxy.** One `ffmpeg.run` call, every filter on its allowlist: per clip `trim=start_frame=A:end_frame=B,
   setpts=PTS-STARTPTS`, then `concat=n=<shots>:v=1:a=0` for picture; per audio clip `atrim`, `asetpts`, `adelay` to
   its timeline start (an L cut is simply an audio clip that ends after the picture cut), `afade` of at least 5 ms on
   every edge. Sum the dialogue clips first (`amix=normalize=0`), `asplit` that into `[dlg]` and `[dlgmix]`, then
   `[dlgmix]` plus the other tracks into `amix=inputs=4:normalize=0`. Two outputs from the same call: `out/r<n>.mp4`
   with `-c:v libsvtav1 -c:a aac`, and `-map "[dlg]" -c:a pcm_s24le out/r<n>_dialogue.wav`. Read the log on failure.
3. **Measure the render.**
   - Detected cuts: `sandbox.run {runtime: bash, entry: detect_cuts.sh, argv: ["r<n>.mp4"]}` with
     [detect_cuts.sh](detect_cuts.sh): with the light set PySceneDetect's content and adaptive detectors, merged into
     one list (`out/scene_cuts.json`); without it, ffmpeg's scene score. Pass that file as `detected`.
   - Dialogue words: `audio.transcribe {audio: "r<n>_dialogue.wav", language: "en"}` gives
     `out/transcript.json` with every word's start and end (about 1.5 s of work per input second).
   - Beats (from R2, once the temp score is placed): the score's MIDI is the beat grid; pass its beat times as
     `beats_s`.
   - Checks: `sandbox.run {runtime: python, entry: edit_check.py, argv: ["edit_spec.json"]}` with
     [edit_check.py](edit_check.py) and the files the spec names (`otio`, `detected`, `transcript`, `rhythm_plan`,
     `fps`, `round`, `target_runtime_s`, `beats_s`). Read `out/report.json`: each check's `status`, `value`, `where`.
4. **Make the evidence** with the studio kit: `sandbox.run {runtime: python, entry: studio_main.py, argv: ["sheets",
   "cut-strip", "strip_spec.json"]}` for every cut (frames cut−2, cut−1, red divider, cut, cut+1),
   `["sheets", "shot-lengths", ...]` (bars against the plan, running median), `["sheets", "contact", ...]`
   (12 to 16 tiles: cuts and motion peaks, timecode burned in), and `["audio-sheet", "audio_sheet_in.json"]` for the
   lanes (cuts, words, beats, short-term loudness). Run `not-slide` on raw frames from `video.frames {video:
   "r<n>.mp4", every_s: 1}`, never on a sheet PNG (its timecodes and tile borders would trip OCR and rectangles).
5. **Adjust.** Fix blockers first, from the report's `where` times. Each fix is one note: WHERE (shot, frame,
   timecode), PROBLEM (what the strip or number shows), CHANGE (one change), KEEP (what must not move). Fix a frame or
   a cut locally: never regenerate a whole shot in the edit. If a take must change, swap in `runner_up`.
6. Go to the gate. A round that fails its numbers twice reverts to r(n−1) with a note.

## Gate

- **Numbers first.** `edit_check.py` blockers E01 to E07 (E08 warns: a shot outside its planned frame range), and
  `not-slide` on the round's frames. Any blocker fails the round before a vote is read. The
  mix-gate cut checks B09 and B10 run on the R2 and R3 audio.
  - E01: every OTIO hard cut is in the render within 2 frames, and the render has no extra cut (dissolves exempt).
  - E02: no audio edit on the `dialogue` track falls inside a transcribed word.
  - E03: runtime against the brief (table above). E04: shot-length standard deviation at least 25% of the mean, and
    no more than 2 equal-length shots in a row. E05 (from R2): the turn shot holds at least 2 times the median, or
    three shots in a row run under 24 frames. E06: a cut within 1 frame of a beat is a declared hero cut; 2 at most.
    E07: every planned shot is present, in plan order.
- **Vote.** Pairwise, r(n) against r(n−1), three voters from different model families, each shown both rounds' cut
  strips, shot-length chart, contact sheet, audio sheet (structure only) and both reports, in order AB and again BA.
  Questions: does each cut keep eye position (within about 15% of frame width) and screen direction; is any cut a jump
  cut; does each cut serve the beat's emotion in the rhythm plan. A voter's win counts only when both orders agree.
- **Pass rule.** R1 and R2: the new round wins with 2 of 3. R3, the lock: 3 of 3. No human approval here: the owner approves the
  animatic lock, the sound lock and the final file. A tie is no win. Numbers overrule votes.
- **On fail.** Revert to r(n−1) and write the losing criteria into the next notes. Two rounds in a row with no win:
  stop and keep r(n−1). If the fix needs a new shot, bounce to the shots stage with `fix.earliest_stage`.

## Rules

- **The order of what a cut serves:** emotion first, then story, then rhythm, then eye-trace, screen plane, 3D space.
  Sacrifice from the bottom. A cut that serves no emotion in the plan goes.
- **Audio leads the cut.** Approved dialogue and the score's tempo map are fixed; picture follows. Start J cuts with
  audio 4 to 12 frames ahead of picture and L cuts with audio 6 to 18 frames past it (starting values; calibrate).
- **Cut near the beat, not on it.** Offset music cuts 2 to 4 frames; only the one or two hero cuts land on it. Cutting
  every beat reads as a music video. Score selectively: let silence carry the turn and the last shot, with room tone.
- **Measure, never eyeball, a boundary.** Models are weak at seeing cut boundaries and cannot hear sync; E01 and E02 are
  the truth, and the strips are for craft questions only.
- **Reopening R3 invalidates the score, the mix and the grade.** A cue that needs picture room bounces here from
  `score-sfx` with a fix note; change the lock only through that bounce.

## Worked example: a 75 s film, 22 shots at 24 fps

Plan: 1,800 frames, 5 s of title and credit, 70 s of story, median target 72 frames (3 s), turn at shot S14 (60%). R2
ran 79.4 s, +5.9% against 75 s (E03 passes at 8%). E04 cv 0.41, longest equal run 2. E05: S14 holds 168 frames, 2.3
times the 73-frame median. R3: trimmed to 75.6 s (+0.8%). E01 first found 20 of 21 cuts: the match cut at frame 1104
between two dark frames was missed by the content detector; the adaptive detector found it at 1105, within 2 frames
(the merged list caught it). E02 failed once: the dialogue edit at 63.40 s fell inside "tomorrow" (63.21 to 63.62 s);
the edit moved 6 frames later, to 63.65 s, and passed. E06: cut 1104 sat 1 frame from a beat and was not a hero cut,
so it moved 3 frames off. Vote R3 against R2: voters 1 and 2 chose R3 in both orders, voter 3 chose R3 in AB and a tie
in BA (no win): R3 is a lock, so 2 of 3 failed it. The retry moved cut 1104 as voter 3's cite asked and won 3 of 3.

## Do not

- Do not trim by regenerating shots, or let a generator re-time a locked shot.
- Do not burn in captions, labels or explainer text, or add a lower third.
- Do not judge sync or a J/L cut from stills, or ask a voter what a sound is.
- Do not lock R3 on a tie, or keep any round that only tied.
- Do not skip a cut strip: every cut gets one, every round.

Lessons from failed gates are in [lessons.md](lessons.md); sources and licences in [SOURCES.md](SOURCES.md).

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Round on a branch** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_branch {world_id, name}` named `edit-r<n>` from the last kept round · check: the round changes only what its notes name · search: "edit round", "notes"
2. **Write the cut** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: `edit/r<n>.otio` and `edit/cuts.json` written; generated clips trimmed by frame · search: "otio", "cuts"
3. **Render the proxy** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one call, every filter on the allowlist · search: "edit proxy", "trim filter"
4. **Measure and make evidence** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: blockers fixed first from the report's times · search: "cut measure", "edit evidence"
5. **Compare with the last round** · ops `measure.visual` · world `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` against the previous round's proxy · check: the pairwise vote prefers the new round; else revert to r(n-1) with a note · search: "pairwise edit", "revert round"
6. **Promote the kept round** · world `world_promote {world_id, branch, if_head}` · check: R3 is the picture lock · search: "picture lock", "R3"
7. **Gate and tag the lock** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the lock vote passes; sound pins this tag · search: "edit gate", "lock tag"
### Assemble by merge
Rounds are sequential, not parts: each round is a branch promoted or dropped. Notes from two editors on one round can be separate branches merged with `edit/cuts.json` typed `timeline`: different clips merge, one clip trimmed two ways is a clash the session settles by the round's notes, and a merge that overlaps two clips on one lane clashes too.
### Branch to compare
A round is compared pairwise with the one before by proxy and `world_render_diff`; the vote decides; `world_promote` or drop.
