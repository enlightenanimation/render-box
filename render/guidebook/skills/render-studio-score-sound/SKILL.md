---
name: render-studio-score-sound
description: Write a film's theme and tempo map after the script (stage 4), then its score as MIDI cues on that tempo map and its effects and ambience from a cue sheet once the picture is locked (stage 17), proving every cue by measurement because no agent can hear it. Load it after the script locks, and again once edit R3 locks, to spot, compose, render and check music, effects, ambience and declared silences.
---

# Theme, tempo map, score and sound effects (stages 4 and 17)

**Stage 4, id `theme-tempo`.** From `render-studio-script` (the locked script); hands to `render-studio-shot-cards`. More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).

**Stage 17, id `score-sfx`.** From `render-studio-edit` (the R3 picture lock); hands to `render-studio-mix`.

Read `render-box` first for the call flow, and `render-box-audio` for the tools. This stage makes the music,
effects and ambience stems for the cut. You cannot hear them, and neither can the reviewers, so every sound is born
as a cue with frame times, music is notes you can check in code, and each cue is proved from its notes and its
rendered stem. The motif, the tempo map and any pitch-driven picture curve (a light whose hue follows a note) are
made at stage 4 and locked at the animatic: keep them.

## Stage 4: theme and tempo map

- **Writes** `music/motif.mid` (the theme, 2 to 4 bars, from a note list by a mido script), `music/motif_plan.json`
  (the shape of [cue_plan.json](cue_plan.json): key, parts, ranges, the motif), `music/tempo_map.mid` (tempo and
  meter on the film timeline, set from the script's timed beats so hard hit points fall on beats or half beats), and
  `curves/pitch_to_hue.json` (`studio.curve.v1`, template in `render-studio-animatic`) when a light follows the music.
- **Gate (checks):** `score_check.py` on the motif plan and MIDI (M01 to M03, M05, M06; M07 and M08 are
  `not_applicable` with no render). The animatic renders its temp score from these files and freezes their sha256 in
  `animatic/locks.json`; after that a change reopens the animatic.

## Stage 17: score and sound effects

Picture and sound carry the story. Never explain a sound with on-screen text, and never add a caption or card because
a cue is hard to read. The audio sheet is evidence for reviewers, never a frame of the film.

## Inputs

- `edit/r3.otio` and `edit/cuts.json` (`studio.cuts.v1`): compose to the locked cut. A cue that needs the picture
  moved bounces to `edit-r3` with a fix note, which reopens the picture lock.
- `edit/rhythm_plan.json` (silences, hero cuts), `beats.json` (seen, heard, withheld per beat), shot cards' `sound_line`.
- From stage 4, locked and read only: `music/tempo_map.mid`, `music/motif.mid`, `curves/pitch_to_hue.json` if any.
- Dialogue timing from `voice/<line>/pick.json` (`speech_s`). This stage owns `sound/cues.json`; nobody else writes it.
- The studio kit (`kit.kit_inputs()`: `studio_main.py` plus `studio/*.py`) for `audio-sheet` and `mix-gate`. A
  check whose tool is missing is `not_measured`, which fails the gate (B24).
- For rendering: FluidSynth (command line only), MuseScore General, mido, librosa and beat_this are in the light set,
  on the open and the hosted image.

## Artefacts

| File | What it is |
| --- | --- |
| `sound/cues.json` | `studio.cues.v1`, from [cues_template.json](cues_template.json): every dialogue, music, effect, ambience and silence cue, frames in and out, stem, sync kind, target level |
| `music/<cue>_plan.json` | From [cue_plan.json](cue_plan.json): key, chords per bar, parts and ranges, motif, hit points, tension per bar |
| `music/<cue>.mid` | The cue's notes, cue-relative (tick 0 is its `in_frame`), written by a script, never by hand |
| `music/score.mid`, `music/detune_curve.json` | Every cue on the film timeline, and the detune segments in film seconds: the only score files the gates read |
| `stems/music.wav`, `stems/effects.wav`, `stems/ambience.wav` | 48 kHz, float, stereo, each exactly the film's length |
| `sfx/PROVENANCE.jsonl` | One line per outside or generated sound, as in [PROVENANCE.example.jsonl](PROVENANCE.example.jsonl) |
| `music/<cue>_report.json`, `score_report.json` | `score_check.py` per cue; the kit's mix-gate report on the stems |

## Loop

1. **Spot.** From the R3 cut, write `sound/cues.json`. Each beat in `beats.json` gets what is heard. Music is selective:
   score the beats the plan names, and leave the turn and the last shot to room tone and effects. Declare each silence
   as a `silence` cue with `floor_dbfs: [-70, -55]`, never as digital zero. A dialogue cue runs from its line's start to
   at least in + ceil(`speech_s` × fps) frames, `speech_s` read from that line's `pick.json`. `score.from_cuts` puts
   every hard hit on a beat; after a re-cut, pass its `score.json` as `previous`.
2. **Plan each cue** in `music/<cue>_plan.json`: key and mode, one chord per bar in Roman numerals, parts with General
   MIDI programs and ranges, the motif's place, hit points (film frames, `hard` or `soft`, `on_beat`), a tension value
   per bar. Write the plan before any note.
3. **Compose in sections** of 4 to 8 bars, as a note list (`t_beats, dur_beats, pitch, velocity, channel`). Derive
   variations from the motif by named operations (transpose, invert, augment, fragment) in your script, so each one is
   provably related to the motif. Write the MIDI with mido in `/opt/tools/venv` (a bash entry calls its python), with a
   program change at tick 0 on every channel. A detuned note (a story point) goes on its own channel, declared in the
   plan's `parts`: at tick 0 set RPN 0 to a bend range of 2 semitones (CC 101 = 0, CC 100 = 0, CC 6 = 2, CC 38 = 0),
   then at the note's onset a `pitchwheel` of 8192 + round(cents / 200 × 8192) (mido takes it minus 8192), and back to
   centre after its note-off.
4. **Check the notes:** `sandbox.run {runtime: python, entry: score_check.py, argv: ["M2_plan.json"]}` with
   [score_check.py](score_check.py), the plan and the MIDI as inputs. Read `out/report.json`. Fix the named section only.
5. **Render:** `sandbox.run {runtime: bash, entry: render_cue.sh, argv: ["M2.mid", "16.0"]}` with
   [render_cue.sh](render_cue.sh): FluidSynth at 48 kHz with reverb and chorus off, padded to the cue's exact length,
   then beat_this (`dbn=False`) and an `ebur128` reading. Add `"beats"` to the plan and run step 4 again for M07, M08.
6. **Put the score on the film timeline.** One mido script writes `music/score.mid`: the tempo map's tempo track,
   then each cue's tracks shifted by its `in_frame / fps` seconds, converted to ticks through the tempo map (never a
   fixed tempo). It also writes `music/detune_curve.json`: a JSON list of `{"t0", "t1", "cents"}` segments in film
   seconds that covers the whole film, `0` cents between the detuned notes. B18 expects every note starting in a
   segment at its pitch plus that segment's cents, so give a detuned note a segment of its own that no other onset
   shares. Check: every note in `score.mid` sits within 1 ms of its cue-relative time plus the cue's in point.
7. **Effects and ambience.** Per effect cue: a CC0 sound (Kenney packs; Freesound items whose `license` field reads
   "Creative Commons 0", downloaded by a person, since originals need a login), or a sound made by a numpy script with
   gentle 12 to 24 dB per octave filters. Build rain and crowds from layered events, never a static noise wall. Write
   the provenance line with the file's sha256 at import. Place each at its cue frames with `adelay` and `afade`.
8. **Assemble the stems** (one `sandbox.run` bash entry with ffmpeg, or `ffmpeg.run` with `adelay`, `afade`,
   `amix=normalize=0`), then measure them with the kit: `sandbox.run {runtime: python, entry: studio_main.py, argv:
   ["mix-gate", "score_mix_in.json"]}` where `master` is a scratch sum of the stems, `score` is `music/score.mid` and
   `detune_curve` is the list in `music/detune_curve.json` pasted inline (the gate takes no path there), never the
   per-cue files: B17 and B18 read film-length stems. Read only B15 to B18, B23 and W04 to W06 here; loudness
   belongs to the mix stage. Then `["audio-sheet", "audio_sheet_in.json"]` for the reviewers' strips.
9. **Adjust** one cue at a time and re-run its checks. Three rounds at most per cue; then recompose from step 2. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is ffmpeg.run good for and not for"}`; `docs_list {q: "limits of ffmpeg.run"}`.

## Gate

- **Numbers.** Per cue, `score_check.py` blockers: M01 (parses; bar count as planned; no note past the cue's out),
  M02 (at least 85% of note-time on the declared scale), M03 (program set at tick 0 on each channel; every note in
  range), M04 (an onset within 1 frame of each hard hit, 2 of a soft one), M05 (the motif recurs at least `min_count`
  times), M06 (polyphony at or under the limit), M07 (median beat period within 2% of the score's), M08 (a detected
  beat within 40 ms of each on-beat hard hit, 80 ms soft; both `not_applicable` until beats exist). Warnings MW01
  (velocity spread under 6: flat dynamics), MW02 (melody spans under an octave), MW03 (tension proxy correlates under
  0.7 with the plan). The M and MW ids are this skill's; B and W ids are the kit's mix-gate. From the kit's mix-gate
  on the stems: B15 (effect onset within 1 frame of its hard `picture_frame`, 2 soft), B16 (every cue present above
  its stem's floor; every synced effect has an onset), B17 (90% of MIDI onsets within 20 ms in the stem; per-bar
  chroma correlation median at least 0.6, none under 0.3), B18 (per `detune_curve` segment, the median note offset within 10 cents),
  B23 (48 kHz, equal length, float or 24-bit). Any blocker fails before a vote.
- **Vote.** Metrics first, then the top 3 renders of a cue go to 3 voters from different model families with the
  audio sheet windows, the cue plan, the reports and 2 or 3 labelled reference strips (a clean beat, an impact, a
  room-tone silence). Questions are about alignment only: do music sections change at scene boundaries, does each
  effect bar sit on its picture event, is there room tone where the plan says silence. Never ask what a sound is.
- **Pass rule.** All blockers pass, and 2 of 3 voters score every criterion 4 or more. Warnings need a written reason.
- **On fail.** Recompose or re-source only the failing cue; two failures, then bounce to the edit (`fix.earliest_stage`)
  if the cut gives the cue no room.

## Rules

- **The cue sheet is the source of truth.** Analysis checks the render against cues; it never discovers what is there.
- **The score is read from the MIDI, then proved on the render.** A wrong program, a missing channel or a velocity error
  passes a MIDI check and fails B17, which is why both run.
- **Synth reverb and chorus stay off.** Chorus detunes the pitch checks; room is added once, in the mix.
- **Writing is not checking.** Models write ABC but miscount bars and miss their errors: trust `score_check.py`.
- **Keep the GM programs that sound least synthetic:** piano 0, celesta 8, cello 42, pizzicato 45, harp 46, strings 48,
  french horn 60, flute 73. Avoid synth leads, pads and distorted guitars. Humanise after the checks pass: onsets
  within 5 to 15 ms, velocity within 8 per phrase; re-run M04 with the jitter in mind.
- **Licences:** CC0 or a recorded generated source only in the world; CC BY only with a credits file. Never NC,
  Sampling Plus or share-alike sounds. Sonniss bundles may be mixed in but never committed.

## Worked example: cue M2, "first wrong note"

Frames 288 to 672 (12.0 to 28.0 s), 90 BPM in 3/4 (one beat 0.667 s), D major, 8 bars, so the cue is exactly 24 beats
long. The tempo map puts the hard hit, the hammer at frame 336 (14.0 s, 2.0 s into the cue), on the downbeat of bar 2.
First render: B17 failed, chroma median 0.52, because channel 2 had no program change and played piano instead of harp
(M03 now catches that before rendering). Fixed: M02 91% diatonic (the sharp note is deliberate), M04 onset at 13.987 s
(13 ms early), M05 motif 4 times, M07 period 0.6690 s against 0.6667 s (0.35%), M08 beat 9 ms from the hit, B17 94% of
onsets within 20 ms, chroma median 0.74 and minimum 0.41, B18 detune measured +16 cents against +18 in the plan (the
sharp note on its own channel, bend 8192 + 737). Effect F7 (a CC0 felt hammer) has its onset 1 frame after frame 336:
B15 passes. Voters: 3 of 3 at 4 or more.

## Do not
- Do not compose to picture you have not locked: no cue before R3, and no tempo map change on a cue that drives picture.
- Do not ask a voter, or yourself, to name an instrument, a word or a sound from a spectrogram.
- Do not render music from numpy sine partials, or brick-wall a band with FFT bins.
- Do not use tools outside the image as if installed: SuperCollider and earshot (CLAP fit scores) are not installed;
  music21 is not installed; a hosted music model is outside the image, paid and needs approval.

Lessons from failed gates are in [lessons.md](lessons.md); sources and licences in [SOURCES.md](SOURCES.md).
