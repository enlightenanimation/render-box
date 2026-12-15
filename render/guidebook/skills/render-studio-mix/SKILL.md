---
name: render-studio-mix
description: Mix a film's dialogue, music, effects and ambience stems into a master on Render Box and pass the measured mix blockers (loudness, peaks, clicks, silence, intelligibility, ducking, sync, mono, bandwidth) before anyone votes. Load it after picture lock (R3) and the score stage, when the stems exist, and whenever a stem or the cut changes.
---

# Mix (stage 18, a lock)

**Stage 18, id `mix`.** From `render-studio-score-sound` (stems and cue sheet); hands to
`render-studio-grade-deliver`.

Read `render-box` first for the call flow, and `render-box-identity` before cleaning a take (`audio.clean`).
This stage turns four stems into `master.wav` at the brief's loudness. Nobody on the model side can hear it, so the mix
passes only on numbers: 24 blockers that no vote can override, then a vote on alignment strips, then one listen by the
owner at sound lock.

## Inputs

- `edit/r3.otio` (locked) and `edit/cuts.json`; `sound/cues.json` (`studio.cues.v1`, every sound as a cue, silences
  included).
- `stems/music.wav`, `stems/effects.wav`, `stems/ambience.wav` from the score stage; approved takes through
  `voice/<line>/pick.json` (the trimmed `pick.wav`), never a raw `take_k.wav`; `music/score.mid` and
  `music/detune_curve.json` (film timeline) from the score stage.
- `brief.json`: target −16 LUFS integrated (±1 LU), true peak −1 dBTP, loudness range 4 to 12 LU, 24 fps.
- The studio kit (`kit.kit_inputs()`: `studio_main.py` plus `studio/*.py`) for `mix-gate` and `audio-sheet`. A
  check whose tool is missing is `not_measured`, so B24 fails and the mix cannot pass.

## Artefacts

| File | What it is |
| --- | --- |
| `stems/dialogue.wav` | Every take placed at its cue, cleaned, level-matched and in its scene's room, room tone under every gap |
| `out/stems/<stem>.wav` | The four stems after EQ, ducking and the master gain: they add up to the master |
| `master.wav` | 48 kHz float stereo, the film's exact length |
| `ir/<scene>.wav` | A generated impulse response per space, from [make_ir.py](make_ir.py), with a provenance line |
| `transcripts/dialogue_dry.json`, `transcripts/master.json` | `audio.transcribe` of the dry dialogue stem and of the master |
| `mix_in.json`, `mix_report.json` | The gate's spec, from [mix_in.json](mix_in.json), and its `out/report.json` |
| `audio_sheet.json` plus window PNGs | The kit's audio sheet of the master and stems, for the voters |

## Loop

1. **Rooms.** One impulse response per space, named by the cue's `scene`: `sandbox.run {runtime: python, entry:
   make_ir.py, argv: ["0.5", "night_room"]}` gives `out/ir/night_room.wav` (RT60 0.3 s small room, 0.5 s living
   room, 1.8 s hall).
2. **Dialogue stem.** Level-match each pick with `audio.process {audio, format: "wav", sample_rate: 48000,
   channels: 2, bit_depth: "32f", loudness: -23}`. Then one `sandbox.run {runtime: bash}` entry (ffmpeg from PATH:
   the stems are 32-bit float, and `pcm_f32le` is not on the `ffmpeg.run` allowlist) builds the stem: per take, `afade` in and out 10 to 20 ms,
   `asplit` into dry and send, the send through its scene's IR (`[send][ir]afir`, the IR `asplit` once per use),
   dry plus 20% wet (`amix=inputs=2:weights='1 0.2':normalize=0`), `adelay` to its cue frame; then every take and
   each scene's room tone under the whole scene into `amix=normalize=0`, so no gap is digital zero. Give every
   `amix` input the film's length (`apad=whole_len`): when one ends first, a later filter that reads `t` (a
   `volume` ramp with `eval=frame`) can meet frames with no time and mute the rest. **When to clean:** run `mix-gate` once on this raw stem (any scratch master) and read B22's floor per clip, the 10th percentile of
   50 ms RMS. A take whose floor is above −55 dBFS, or under 20 dB below its speech, goes through `audio.clean`
   (same length, rate and sample count back), is level-matched again, and the stem is built again.
3. **Mix:** `sandbox.run {runtime: bash, entry: mix.sh, argv: ["-16", "0.05"]}` with [mix.sh](mix.sh) and the four
   stems as inputs. It runs ffmpeg from PATH (for the same reason): high-pass dialogue at 80 Hz (its room is already on from step 2),
   music carved 3 dB at 2.5 kHz and high-passed at 40 Hz, music and ambience ducked by the dialogue (threshold 0.05,
   ratio 4, attack 10 ms, release 400 ms), one linear gain to the target on every stem, a limiter at −2 dBFS. It prints
   the master's integrated loudness, LRA and true peak.
4. **Transcribe:** `audio.transcribe {audio: "stems/dialogue.wav", language: "en"}` on the dry stem from step 2
   (before `mix.sh`: no EQ, duck or gain) as `transcripts/dialogue_dry.json`, and the same on `out/master.wav` as
   `transcripts/master.json`, started together. B11 needs both.
5. **Measure:** `sandbox.run {runtime: python, entry: studio_main.py, argv: ["mix-gate", "mix_in.json"]}` with the kit,
   the master, the stems, cues, cuts, transcripts and score as inputs. Paste the list in `music/detune_curve.json`
   into the spec's `detune_curve` inline (the gate takes no path there). Read `out/report.json`:
   `blockers_failed`, then each check's `value`, `limit` and `where` (times and cue ids). Once per kit version, also run
   `argv: ["mix-gate", "--self-test"]`: every planted fault must fail its expected checks.
6. **Adjust** by the table below, one change per pass, then go back to step 3. Keep each pass's report.
7. **Evidence:** `argv: ["audio-sheet", "audio_sheet_in.json"]` on the passing mix: one 1,600 px PNG per 24 s window
   with lanes for cuts, words, beats, effects, silences, short-term loudness per stem and a spectrogram per stem.

| Failed | Usual cause | Change |
| --- | --- | --- |
| B02 | The limiter took level off | Re-run with the target raised by the miss (−16 + 1.4 = −14.6), or lower the effects stem |
| B03 | Peaks after AAC | Limit at 0.75 (−2.5 dBFS), or tame the loudest effect cue |
| B07, B08, B06 | A gap with no room tone | Extend the room tone, or declare a `silence` cue with `floor_dbfs` |
| B09, B10 | Splices, bed switches at cuts | Fade 10 to 20 ms; crossfade beds 200 to 500 ms (`acrossfade`), or mark the cut `hard_audio` |
| B11 | Words lost | Cleaner take (`audio.clean`), dialogue up 2 dB, or beds down; never a noisy take |
| B12, B13 | Beds too loud under speech | Duck threshold 0.05 to 0.03, or music −3 dB |
| B14 | Range too flat or too wide | Ride music down in quiet scenes; compress beds if over 12 LU |
| B19, B20 | Phase or hard panning | No layer panned past 70%; no stereo layer that cancels in mono |
| B21, B22 | Clips from different rooms | Clean the odd take, match its bandwidth, or lay the scene's room tone under it |
| B23, B24 | Format, missing tool | Resample to 48 kHz float, equal lengths; send the kit and the missing tool | Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first): on the hosted service, where a step's maker decision is generator first or mixed, one-shot it on a frontier model chosen live with `gen_models`, judge it by the checks above, then edit it, then replace it with the route above. Data that must be true stays code first. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what is audio.clean good for and not for"}`; `docs_list {q: "limits of audio.clean"}`.

## Gate

- **Blockers B01 to B24**, all must pass: B01 audio present and decodes; B02 integrated −16 ±1 LUFS; B03 true peak at
  or under −1 dBTP, also after AAC 192k; B04 no clipped run; B05 DC offset at or under 0.005; B06 no 480-sample run of
  exact zeros; B07 no silence of 1 s at −50 dB outside a silence cue; B08 silence cues sit on their room-tone floor; B09
  no sample jump at a cut; B10 no step over 6 LU or 4 times centroid at a cut unless `hard_audio`; B11 lines of 10 or
  more words at WER 5% or less dry and 10% on the mix, shorter lines an exact normalised match dry and at most 1 word
  wrong on the mix, no gap over 0.3 s inside a line; B12 dialogue at least 10 LU over the beds during speech, no 400 ms
  block under 6; B13 music ducked at least 6 dB under speech; B14 LRA 4 to 12 LU; B15 effect sync within 1 frame hard,
  2 soft; B16 every cue present; B17 render matches the score; B18 detune within 10 cents; B19 mono fold-down loses
  2 dB or less; B20 L/R correlation at least 0.3; B21 dialogue bandwidth within 4 kHz of the scene median; B22 dialogue
  noise floors within 6 dB per scene, speech 20 dB above; B23 stem format; B24 nothing `not_measured`.
- **Warnings**, per cue, each exempted on its cue or justified in writing in the gate record: W01 a band hole:
  an adjacent third-octave drop over 30 dB (100 Hz to 10 kHz) in at least 70% of frames; W02 share of energy below 120 Hz outside 5 to 35%; W03 dull top (85% roll-off under
  2 kHz, or the 8 to 16 kHz octave 30 dB under 0.5 to 2 kHz); W04 median flatness under 0.001; W05 RT60 after
  isolated transients under 0.15 s; W06 uncued onset rising over 6 dB; W07 short-term loudness over 6 LU above
  target; W08 L/R correlation below 0 for over 2 s.
- **Vote** (a lock: 3 of 3). Three voters from different families see the audio-sheet windows, the report, the cue
  sheet and 2 or 3 labelled reference strips. They judge alignment only: loudness rises where the story rises, silence
  sits where the plan puts it, every effect bar lands on its picture event. Never ask what a sound is or how it sounds.
- **Human.** The owner listens once at sound lock; the gate records `human.approved_by`. Nothing replaces this listen.
- **On fail.** Remix (steps 3 to 6). Two failed passes on the same blocker: bounce to its source with
  `fix.earliest_stage`: a take to voice, a cue to score and sound, a cut to edit R3 (which reopens the lock).

## Rules

- **Numbers decide.** A vote never passes a failed blocker, and voters are never asked to hear.
- **Stems stay separate, 48 kHz float, until the master.** One gain for all stems keeps them summing to the master.
- **Never normalise each stem to the target.** Level-match takes to −23 LUFS, then set the master with one gain.
- **Silence is a cue with room tone,** −70 to −55 dBFS, never digital zero; dead air reads as a fault.
- **Measure true peak on the delivered encode too.** AAC adds overshoot; B03 checks it, and grade-deliver reruns it.
- **Gentle filters only.** A brick-wall band leaves a hard edge and a dull, boomy mix.

## Worked example: a 75 s film

First pass: raw sum −27.3 LUFS, gain +11.3 dB, master −17.4 LUFS (the limiter took 1.4 LU), true peak −1.9 dBTP, AAC
−1.2. B02 failed (−17.4). B12 failed: dialogue minus beds median 7.8 LU at 62 to 64 s. B07 failed at 41.0 to 43.5 s,
the power cut, because the room tone stopped. Fixes: target raised to −14.6; duck threshold 0.03; the silence declared
as cue S1 with room tone at −62 dBFS. Second pass: I −16.2 LUFS, LRA 8.6 LU, true peak −1.6 dBTP (−1.1 after AAC),
B12 11.4 LU, B13 duck 7.5 dB, B08 −62 dBFS, B11 exact match on all four lines, B19 mono loss 0.6 dB, B20 correlation
0.71. W05 (RT60) raised on the effects cue F7: justified (a close felt hammer, dry by design). Votes 3 of 3; the
owner listened and approved.

## Do not

- Do not pass a mix whose report has any `not_measured` line, or whose log says it was not measured.
- Do not use the noisy take, or leave dialogue at 0 dB gain under beds without a duck.
- Do not judge the mix from a spectrogram by eye, or ask a model to describe what it hears in it.
- Do not install or call outside tools as if present: DNSMOS, Audiobox Aesthetics and SyncNet are not
  installed; a hosted audio model is outside the image, paid, and each call needs the owner's approval.

Lessons from failed gates are in [lessons.md](lessons.md); sources and licences in [SOURCES.md](SOURCES.md).

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Rooms** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: one impulse response per space named by the cue's scene · search: "impulse response", "room"
2. **Dialogue stem** · ops `audio.clean` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: `stems/dialogue.wav` level-matched from every pick · search: "dialogue stem", "level match"
3. **Merge the department branches first** · ops `sandbox.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` voice, then score, then effects branches into the mix's base · check: every stem the mix reads is on the head · search: "merge stems", "department merge"
4. **Mix** · ops `sandbox.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: `master.wav` at the loudness target · search: "mix", "loudness"
5. **Transcribe and measure** · ops `audio.transcribe`, `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the mix gate's B checks pass; the dry transcript matches the script · search: "mix gate", "transcribe"
6. **Adjust one change a pass** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: each pass's report kept as a version · search: "adjust mix", "one change"
7. **Lock and tag** · ops `sandbox.run` (rerun for the check) · world `world_change {world_id, write, if_version}` writes `pipeline/stages/<id>.json` and `pipeline/gates/<id>.json`, then `world_tag {world_id, version, name, checks}` names the gated version · check: the owner approves the mix · search: "mix lock", "owner approval"
### Assemble by merge
The mix assembles three department branches: voice, then score, then effects, each owning its stems; it then makes one master on trunk. Audio mixes and stems never merge: two branches that wrote one stem is `escalate`; a changed input reruns the mix (`recompute`).
### Branch to compare
Two mix balances are sibling branches with one change between them; measure both; the owner picks; `world_promote`.
