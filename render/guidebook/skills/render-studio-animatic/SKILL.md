---
name: render-studio-animatic
description: Assemble and lock the studio film's animatic - the keeper boards timed to the shot cards on an OpenTimelineIO timeline with scratch dialogue and a temp MIDI score, measured for runtime, ending position and line fit, read through an audio sheet, tested by a silent retell, and locked by three of three reviewers plus the owner, which also freezes the motif, tempo map and any picture-driving curve. Load it after the boards pass and before previs, anchors, voice or any paid video.
---

# The animatic

**Stage 8, id `animatic`.** From `render-studio-storyboard` (every board passed); hands to `render-studio-previs`
(route A and E shots), `render-studio-anchors` (static B and C shots) and `render-studio-voice`.

The animatic is the film before it is made: every keeper board held for its shot's exact length, with scratch
lines and a temp score. It is the cheapest place to find that a beat does not read, a line does not fit or the
ending lands too early. Its lock is a single point: everything after it (previs, anchors, shots, voice, score)
builds to its timing. Read `render-studio-frames-are-film`; the animatic shows boards only, no words on the frame.

## Inputs

- Locked `shots/<id>.json` (durations, scenes, order), `boards/<id>.png` keepers, the script sidecar (lines,
  speakers), `brief.json` (fps, `runtime_s`), `premise.json`, `beats.json`, `ending_image.md`.
- From stage 4 (`theme-tempo`): `music/motif.mid` and `music/tempo_map.mid`. Any picture-driving curve, such as
  `curves/pitch_to_hue.json` when a light's colour follows the music (template `pitch_to_hue.template.json`).
- Scratch line takes, one WAV per line, from `audio.speak` on the hosted Render Box (in the open image, a voice
  service outside it). No take yet: set `wav: null` and the line becomes a silent placeholder of its words ÷ 2.5 seconds, so timing still holds.

## What it writes

- `animatic/animatic.otio`, `animatic/cuts.json` (`studio.cuts.v1`), `animatic/cues.json` (`studio.cues.v1`),
  `animatic/locks.json` (sha256 of motif, tempo map and curves), `animatic/report.json` (timing checks).
- `animatic/stems/dialogue.wav`, `animatic/stems/music.wav` (48 kHz stereo, 24-bit), `animatic/animatic.mp4`
  (`.webm` on the open image, which has no x264), `animatic/temp_score.wav`.
- `animatic/audio_sheet.json`, its window PNGs and `per_second.json`; `animatic/keyframes.png` (+ sidecar JSON);
  `animatic/shot_lengths.png`.

## The loop

Kit commands (`sheets <kind>`, `picture`, `not-slide`, `audio-sheet`) run as `sandbox.run {runtime: "python",
entry: "studio_main.py", argv: [<command>, "spec.json"]}` with the studio kit sent as inputs (`kit.kit_inputs()`,
uploaded once per kit version; see `docs/agents.md#the-studio-kit`). Image and video services are outside the image and paid: one owner
approval covers a stated budget.

1. **Temp score** (FluidSynth and mido are in the light set, on the open and the hosted image).
   Write the cue MIDI on the locked tempo map with your own `write_cues.py`, run as
   `/opt/tools/venv/bin/python write_cues.py` from a bash `sandbox.run` entry (mido is in `/opt/tools/venv`, not in
   the python runtime), then in the same entry:
   `fluidsynth -ni -g 0.6 -r 48000 -F temp_score.wav /usr/share/sounds/sf3/MuseScore_General_Full.sf3 temp.mid`.
2. **Spec.** Write `spec.json` (`studio.animatic_in.v1`, the fields at the top of `assemble_animatic.py`): shots in
   order with `duration_frames` copied from the cards, the ending shot marked `ending_image: true` with
   `ending_frame` (where in the shot the ending image is complete), each line's shot and `at_frame`, the music, the
   locks, and `silences` (`{id, shot, at_frame, frames, floor_dbfs: [-70, -55]}`, one per card `sound.silences`
   entry, converted to frames). Place a line at least 6 frames after its shot's cut and so it ends 6 frames before
   the next one. A line with a take is as long as its WAV (read from the header); only `wav: null` uses words ÷ 2.5.
3. **Assemble and encode in one call.** The frame links exist only inside an `--encode` call and are always
   removed before it returns (they would exceed 64 outputs); without `--encode` the script checks timing only:
   `sandbox.run {runtime: "python", entry: "assemble_animatic.py", argv: ["spec.json", "--encode"]}` with the
   boards, WAVs and locked files as inputs. Read the printed checks and `out/report.json`:
   `animatic.duration` (total frames within ±2% of `runtime_s` × fps), `animatic.ending` (the ending image lands
   in the last 10%), `animatic.line_fit` (every line starts 6 or more frames after its cut, ends 6 frames before the
   next, overlaps no other line; every silence inside its shot),
   warning `animatic.short_shot` (a shot under 1 s needs a reason in the gate). The encode checks its own frame
   count with `ffprobe` and fails if it differs. Also read `animatic.otio` back with
   OpenTimelineIO in `/opt/tools/venv` and compare clip durations with the cards (the file is written by hand).
4. **Picture evidence.** `video.frames {video, times: [<midpoint of each shot in s>], width: 640}`, then
   `sheets contact` (timecode burned into each tile) for `keyframes.png`, and `sheets shot-lengths` from
   `animatic/cuts.json`.
5. **Sound evidence.** The kit's `audio-sheet` command with `studio.audio_sheet_in.v1`: `fps`, `stems` (dialogue,
   music), `cues`, `cuts`, `score` (the cue MIDI, so beats come from the score), `window_s: 24`, `width_px: 1600`.
   Read `lane_status`: every lane `measured` or `not_applicable` with a reason. Look at three things on each window
   PNG: each word lane tick sits inside its shot, the music's short-term loudness dips at least 6 LU under lines,
   and music entrances fall within 2 frames of a cut or a downbeat.
6. **Silent retell** (`retell_ballot.md`): a voter sees only `keyframes.png` and retells the film in three
   sentences; a voter of another family scores the retell against the premise and beats.
7. **Adjust.** Timing changes go into the shot cards (rerun `card_lint.py`), never into the spec alone; a beat that
   does not read goes back to its board or card. Reassemble and remeasure.
8. **Lock.** After the gate passes, the motif, tempo map and curves are frozen at the sha256 in `locks.json`.
   From here, a change to any of them reopens this stage, and the driver reruns everything that needs it.

## The gate

Numbers first: `animatic.duration`, `animatic.ending`, `animatic.line_fit` and every audio-sheet lane measured or
justified. Then the lock ballot: three voters from three families, rubric mode, 3 orders, one call per criterion.
Reviewers are shown `keyframes.png` with its sidecar, `shot_lengths.png`, the audio-sheet windows with 2–3
labelled reference strips, the cue sheet and script lines as text, and the retell scores. They judge alignment on
the sheets, never what a sound is. Criteria, 1–5: `retell_matches`, `timing` (no beat rushed or held past its
point), `ending_lands`, `lines_fit` (each line has room before and after), `music_supports` (entrances and dips
line up with cuts and lines). Pass: 3 of 3 voters with every criterion ≥ 4, then the owner's yes on the human
field of the gate (the driver never fills it). On fail: two retries; then bounce with `fix.earliest_stage`
`shot-cards` for timing or `boards-<shot>` for a beat that does not read. Two votes in a row with no majority escalate.

## Rules

- **The animatic is the timing truth.** Previs frame ranges, voice pauses and score cues are measured against it.
- **Lock what the picture will follow.** A light keyed to the music must have its curve locked here, or every
  in-engine render of it is redone when the score changes.
- **Silence is a cue.** A planned silence goes in the spec's `silences` and comes out in `animatic/cues.json` as
  `{stem: "ambience", type: "silence", in, out, floor_dbfs}`, so the sheet and later the mix do not read it as
  dead air.
- **No words on the frame.** Do not use `media.concat` captions, `drawtext` or subtitles for scratch lines.

## Worked example (75 s, 22 shots, 24 fps)

Brief: `runtime_s` 75 = 1,800 frames. Cards sum to 1,812 frames (75.5 s): +0.67%, `animatic.duration` passes.
Ending shot S22 runs frames 1,668–1,812 and the ending image is complete at `ending_frame` 24, frame 1,692 = 93.4%:
passes (last 10% starts at 1,630.8). Line L5 "Same time tomorrow?" has no take yet: 3 words ÷ 2.5 = 1.2 s = 29
frames, at `at_frame` 48 (frame 1,716), ending at 1,745. Its scratch take then arrives at 1.42 s: 34 frames, ending
at 1,750, 62 frames before the end: `line_fit` still passes, and the lock uses the take. S14 is 18 frames (a cut on the power
failing), warning justified. Audio sheet: 4 windows of 24 s; music under L5 sits 8 LU below the second before.
Retell: "A keeper tends a lamp through a storm; when its beam stops she climbs to it; she gets it turning and asks
it the same thing as every night" scored 5, 4, 5. Ballot: every criterion ≥ 4 from all three voters; owner says
yes; `locks.json` freezes the motif, tempo map and pitch-to-hue curve.

## Do not

- Do not pad a short animatic with held frames to meet the runtime; fix the cards.
- Do not lock with a placeholder where a real scratch take exists; the take's real length is the point.
- Do not show voters the script while they retell; the retell tests the pictures alone.
- Do not change the motif or tempo map after the lock without reopening this stage.
