---
name: render-studio-voice
description: Cast, direct, generate and pick dialogue takes for a staged film (stage 13, voice acting), measured by transcript, timing and pitch because no agent can hear them. Load it after the script and animatic are locked and before animation or lip sync needs a take.
---

# Voice acting: takes you can verify without hearing them

**Stage 13, id `voice`.** From `render-studio-animatic` (locked line windows; it runs beside the shot stages after
`render-studio-anchors`); hands to `render-studio-animation`.

Read `render-box` for the call flow first. This stage turns each scripted line into a chosen take: a 48 kHz WAV
whose words, pauses, pace and pitch shape are measured against the line's direction, then voted on from pictures and
numbers. Animation, lip sync and the mix read the chosen takes; a change here reruns only the lines that changed.

Picture and sound carry the story. A line is spoken in the room it belongs to and is never turned into a caption on
the frame. Keep dialogue to the script's spoken share (30% or less of a story film).

## Inputs

- `script/script.fountain` and its sidecar `script/script.json` (each line: `id`, `speaker`, `text`).
- The animatic's line windows (`animatic.otio`): the seconds each line may take.
- The story bible's character notes (age, temperament, how they speak).
- `brief.json`: language, fps (24), loudness target (the mix applies it, not this stage).

## Artefacts

| File | What it is |
|---|---|
| `voice/spec/<character>.json` | The frozen voice ([`voice_spec.template.json`](voice_spec.template.json)): engine, model, voice id, base style, seed, reference clip and its sha256 |
| `voice/<line>/take_spec.json` | The line, its direction and its takes ([`take_spec.template.json`](take_spec.template.json)) |
| `voice/<line>/take_<k>.wav` | Every take, conformed to 48 kHz, mono, 24-bit. Keep all of them |
| `voice/<line>/take_<k>.transcript.json` | `audio.transcribe` output for the take |
| `voice/<line>/take_report.json` | [`take_check.py`](take_check.py)'s `out/report.json`, a `studio.report.v1` envelope: one row per take and check (V01 to V09, `where` names the take as `cue`), extra keys `takes` and `ballot` |
| `voice/<line>/sheet_<k>.png` + `.json` | The kit's audio sheet of the take: words lane and F0 track |
| `voice/<line>/pick.wav` | The chosen take trimmed at its first and last word (step 9): what animation, the edit and the mix read |
| `voice/<line>/pick.json` | The chosen take, `pick.wav`'s sha256, `speech_s`, `lead_s`, the votes and the receipt of the call that made it |

This stage writes no dialogue stem and no `sound/cues.json`: the mix builds the stem on the locked cut, and
score-sound owns `sound/cues.json`.

Hosted `audio.speak` requires a GPU worker. A legacy `compute` selector of `cpu` can still identify this row.
Omit `compute` when requesting a quote, then keep the quoted request unchanged. Check `requiresGpu` and
`eligibleMachines` in SuperDirector's `render_ops` when present. A past CPU benchmark offers no fallback.

## The loop

1. **Cast once per character.** Write a voice description from the bible (never a real person's name or voice).
   Render three test lines per candidate voice: neutral, high arousal, whisper. Keep the candidate whose neutral
   and high-arousal F0 medians (`take_check.py`'s `takes[].f0_median_hz`) are within 4 semitones; a whisper has
   no F0, so judge it by V01 and the vote. Freeze it in
   `voice/spec/<character>.json` with its reference clip. Never change a frozen voice mid-film.
2. **Write the direction, not new words.** One `direction` object per line: `style` (plain English, with subtext),
   `pace_wps` (2.5 words a second unless the scene says otherwise), `pauses` (`after` a word, seconds),
   `contour` (`rise`, `fall` or `flat`), `window_s` from the animatic. The text stays the script's text.
3. **Generate 8 takes.** On the hosted Render Box, `audio.speak` performs them (Qwen3-TTS 1.7B, Apache-2.0): a
   `script` .json of lines, each with the verbatim `text`, a `direction` (the style, with subtext) and the frozen
   `voice` preset or `design`, and `takes` up to 8, each the next seed. It is a render like any other: free while
   rendering is free, so no one's yes is needed for a 0-credit quote. It writes 48 kHz mono 24-bit takes whose
   sound stops at 12 kHz (the model works at 24 kHz). Vary only the direction's wording (3 variants) and the seed.
   The open image has no speech model: there a take comes from a service you choose, and a paid one needs the
   owner's yes before the first call. Record each call's receipt (op or model, request without secrets, job id,
   output sha256).
4. **Conform each take.** `ffmpeg.run {"args": ["-i", "take_3.wav", "-ar", "48000", "-ac", "1", "-c:a",
   "pcm_s24le", "out/take_3.wav"]}`. Upsampling adds no detail above 12 kHz; the mix's B21 check compares clips
   from one engine, so keep one engine per scene.
5. **Transcribe.** Open one `audio.transcribe` session for the line and send each take with `language` set (it is
   whisper.cpp small, about 1.5 s per input second). Read `out/transcript.json`: `words` with `start`, `end`, `p`.
   Word times come from tokens and often swallow a silence, so never read a pause from them alone.
6. **Measure.** `sandbox.run {runtime: "python", entry: "take_check.py", argv: ["take_spec.json"]}` with
   `take_check.py`, the takes, transcripts and spec as inputs. Save `out/report.json` as `take_report.json`. Read
   `checks` (filter by `where[0].cue`), `takes` (`wps`, `f0_median_hz`, `speech_s`, each gap's `token_gap_s` and
   `energy_gap_s`) and `ballot` (the best three passing takes).
7. **Draw.** For each ballot take, run the kit: `sandbox.run {runtime: "python", entry: "studio_main.py", argv:
   ["audio-sheet", "sheet_spec.json"]}` with the take as the `dialogue` stem, its transcript as `words`, a one-cue
   cues file, an empty cuts file and `window_s` 24. The PNG shows word ticks, short-term loudness, the spectrogram and the F0 track.
   Open it and check that what the numbers say is visible: the rise on the last word, the gap after a pause.
8. **Adjust and repeat.** A take failing V01 is gone. If every take misses V06 or V08, change the style wording
   (for example "a real breath after 'time', then a lift on the last word"), never the text, and make 8 more.
9. **Trim the pick.** Cut the chosen take at its first and last word (`takes[].speech_t0`, `speech_t1`) with 20 to
   40 ms fades and 0.5 s handles into `voice/<line>/pick.wav`. Record `speech_s` and `lead_s` (the handle before the
   first word) in `pick.json`. Room tone, overlaps and the stem belong to the edit and the mix.

## Checks (take_check.py; ids are this skill's own)

| Id | Kind | Rule (starting values, calibrate on 20 approved takes) |
|---|---|---|
| V01 | blocker | Lines of 10+ words: WER at most 5%. Shorter lines: the normalised transcript equals the line exactly |
| V02 | blocker | Not truncated: the last word ends at least 50 ms before the file ends |
| V03 | blocker | No run of 3 or more samples at full scale (0.9999) |
| V04 | blocker | Speech span fits the animatic window (`window_s`) |
| V05 | blocker | No undirected quiet run over 0.3 s between words (the mix's B11 holds the same rule) |
| V06 | warning | Each directed pause's quiet run is within 0.15 s of the asked length |
| V07 | warning | Pace within 20% of `pace_wps`; a spread over 25% across takes is flagged in the report |
| V08 | warning | The last word's F0 moves the asked way: a rise or fall of at least 1 semitone, flat under 1 |
| V09 | warning | F0 median within 2 semitones of the frozen voice's reference median |

V05 and V06 read the quiet run: 10 ms RMS frames under `voiced_dbfs` (−50 dBFS) between the middles of the two
words; the token gap is reported beside it. Naturalness scores (UTMOSv2) are not installed yet; V09 and the vote stand in for them. Speaker likeness is
`audio.speaker_match` (SpeechBrain's ECAPA-TDNN): the same speaker from 0.25, a measure and never proof.

## The gate

1. Numbers first: a take with any blocker failed never reaches a ballot. If no take of a line passes, the gate fails
   with no vote.
2. Ballot: the three `ballot` takes, rubric mode, 3 voters from 3 model families. Each voter sees the line, the
   direction object, the take's rows of `take_report.json`, its audio sheet PNG with the sidecar timecodes, the frozen
   voice's reference sheet, and two labelled reference strips (a rising question, a falling statement). Voters judge
   alignment only, never what a sound "is". Criteria: words and pauses land where the direction puts them; the F0
   shape and range match the direction; the F0 band and spectrogram texture match the reference sheet. Every score
   cites a timecode.
3. Pass: a take passes when 2 of 3 voters score every criterion 4 or more; the pick is the passing take with the
   highest median. Numbers overrule votes. The owner listens once at sound lock, not here.
4. On fail: two more rounds of 8 takes with new style wording. Then bounce to the script stage with
   `fix.earliest_stage: "script"` and a note ("line needs 1.9 s, window is 1.6 s"). After two bounces, escalate.

## Rules

- **No real voices.** Never clone, replicate or match a real person's voice, even from a recording you were given.
  Voice conversion of a real performer is the identity skill's domain and needs their consent.
- **Direction lives in the style field.** Changing the text to get a reading changes the script, which reruns
  every downstream stage that read it.
- **Never digital silence.** Exact zeros inside a scene fail the mix (B06, B08); the mix lays room tone between −70
  and −55 dBFS under every gap, so `pick.wav` carries its handles rather than padded zeros.
- **One engine and one voice per character per scene.** Mixed engines differ in bandwidth and noise floor, which the
  mix fails (B21, B22).
- **Keep every take and its receipt.** A later vote or a lip-sync failure may need the runner-up.

## Worked example (illustrative numbers)

Line L07, the AI, "Same time tomorrow?", window 1.6 s, direction: `style` "warm, a little hopeful, half a breath
after 'time'", `pace_wps` 2.5, `pauses` `[{"after": "time", "s": 0.35}]`, `contour` `rise`; the frozen voice's
reference median is 208 Hz. Eight takes cost under one cent. `take_check.py`: take 5 heard "same time today" (V01
fail); take 2 left a 0.42 s gap after "same" (V05 fail). Of the six left, take 3 measured span 1.31 s, 2.3 words a
second, pause 0.31 s of quiet (V06 pass; the token gap read 0.12 s), last-word change +3.1 semitones (V08 pass), median 214 Hz (+0.5 semitones, V09
pass). Takes 3, 7 and 1 went to the ballot; take 7 was flat (−0.4 semitones) and two voters scored its contour 2.
Take 3 passed 3 of 3 and became the pick, trimmed to `pick.wav` with `speech_s` 1.31.

## Do not

- Do not judge a take by its waveform alone or claim it "sounds" anything: report the measured numbers.
- Do not run lip sync or animation on a take that has no `pick.json`; read the take through `pick.wav`.
- Do not use emotion classifiers whose licence is non-commercial or unclear; pitch, pace and the vote carry it.
- Do not put the dialogue on screen as text to make a line land.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

Procedure in the world tree: `procedure.md` beside this page.
