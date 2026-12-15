---
name: render-box-speech
description: Check speaker consistency across takes and align replacement dialogue (ADR). Measure and gate spoken dialogue on Render Box without hearing it (whisper.cpp transcripts with word times, words per second and pauses, pitch contours, Rhubarb mouth cues, audio.clean and consented audio.voice_convert, the lip-sync check). Load it before you pick a take, cut a line into the dialogue stem, drive a mouth, or claim a line says or sounds like what the script asks.
---

# Speech on Render Box

Read `render-box` first for the call flow, and `render-box-identity` before `audio.clean` or
`audio.voice_convert`. On the hosted Render Box `audio.speak` makes takes; in the open image they come from outside
the engine (see `render-box-generators`). This skill decides which take is right and lines it up with picture. You cannot hear a take, so a take is "right" only when its transcript, timing,
pitch and level are measured and match the direction. Picture and sound carry the story: a line that does not land is
redone as a take, never patched with a caption or text on a frame (frames are film, not slides). More in this folder: [`lane-lip-sync.md`](lane-lip-sync.md) (lip sync: today and not available yet), [`lane-voice-cleanup-and-audio-fx.md`](lane-voice-cleanup-and-audio-fx.md) (voice cleanup and audio fx: today and not available yet).

## Tools

| Job | How |
| --- | --- |
| Words with times | `audio.transcribe {audio, language: "en"}`: whisper.cpp small; `out/transcript.json` is `{language, text, words: [{word, start, end, p}]}` in seconds, plus `.srt`, `.vtt`, `.ass`. About 1.5 s per input second (measured on non-speech audio). For more than five takes open a session of the op (`op_family: "audio.transcribe"`) and close it after. |
| Format | `audio.process {audio, format: "wav", sample_rate: 48000, channels: 1, bit_depth: "24"}`: keep the original take beside it. |
| Pitch, energy | librosa `pyin` and `rms` in `/opt/tools/ml/bin/python` from a `bash` `sandbox.run`. |
| Mouth cues | `rhubarb` (Rhubarb Lip Sync 1.14.0), on PATH on **amd64** (the hosted image and the amd64 open image): pin dialogue gates to amd64. |
| A whole 3D face from the line | `face.from_audio` (NVIDIA Audio2Face-3D v3.0), hosted image only: ARKit curves, tongue, jaw and eyes in `out/face.json` (step 9b). |
| Noise and hum | `audio.clean` (DeepFilterNet 3 on amd64; `method: "ffmpeg_afftdn"` elsewhere): same length and sample count. |
| Make a take | `audio.speak` on the hosted Render Box: a script of lines, each with a direction and a preset or described voice, several takes a line. Read every take back with `audio.transcribe`. |
| Same speaker? | `audio.speaker_match {subject, reference}`: a cosine for the whole and for each 3 s, the same speaker from 0.25. A measure, never proof. |
| Voice identity | `audio.voice_convert`: only with documented consent of the performer and the target voice's owner. |

Not installed yet: faster-whisper, WhisperX, Montreal Forced Aligner, UTMOSv2, SyncNet. SpeechBrain with the
`spkrec-ecapa-voxceleb` weights is in the image (`/opt/tools/ml`): `audio.speaker_match` compares two recordings with
it, and `render-box-speech-recognition-detail` uses it in a script. Do not claim naturalness scores; you have no instrument for them.

## Inputs

- `script/script.json`, the script's sidecar: its `lines`, each shaped like [`line.json`](line.json): `id`,
  `speaker`, verbatim `text`, direction (`style`, `pace_wps`, `emphasis`, `pauses` after named words,
  `final_contour`: `rise`, `fall` or `flat`), the cue id and the shot it plays over.
- The frozen voice spec per character: provider, model, voice id, the style text used, three approved reference takes
  (neutral, high arousal, quiet) kept as files, because a provider voice can expire, and the neutral take's median F0
  and 99% roll-off (recipe 2).
- Takes: `voice/<line>/take_<k>.wav`, six to eight a line, differing only in style wording and seed.

## Artefacts

- `voice/<line>/take_<k>.transcript.json` (from `audio.transcribe`), `voice/<line>/take_<k>.metrics.json` (from
  [`take-metrics.json`](take-metrics.json)), `voice/<line>/take_<k>.f0.png` (pitch over energy, word ticks on the axis).
- `voice/<line>/chosen.json`: the chosen take, its sha256, the vote and the numbers.
- `face/<id>/mouth.json` (Rhubarb cues, take time) and `face/<id>/mouth_frames.json` (cues rounded to film
  frames), `<id>` being the shot card's id.
- `stems/dialogue.wav` (48 kHz, float) and `transcripts/dialogue_dry.json` for the mix gate's B11.

## The loop

1. **Normalise the take**: `audio.process` to 48 kHz mono 24-bit. Gemini speech arrives 24 kHz mono 16-bit; the
   resample is fine, but nothing above 12 kHz exists, so judge brightness only against other takes of that engine.
2. **Transcribe** each take, `language` set (auto-detect wastes time and guesses wrong on a two-word line).
3. **Compare words** (recipe 1 in [`recipes.md`](recipes.md)): lower-case, strip punctuation, spell out numbers, then
   word error rate against the script line. A line of 10 or more words passes at WER 0.05 or less; a shorter line must
   match exactly. A dropped or added word rejects the take outright, whatever the rate.
4. **Measure timing** from word times: words per second over the line (the table read assumes 2.5; natural film
   dialogue sits about 2 to 3); each directed pause within 0.15 s or 25% of its target, whichever is larger; no gap over
   0.3 s inside a line unless directed; no silence over 2 s anywhere in it. whisper.cpp word times are token times at
   10 ms steps and drift on short words: treat them as about ±0.1 s and never as frame-exact.
5. **Measure pitch and level** (recipe 2): `librosa.pyin` with `fmin` 65 Hz and `fmax` 600 Hz gives median F0, range
   in semitones and the slope of the last 300 ms of voiced speech. A `rise` direction needs a slope of at least +2
   semitones; `fall` at most -2. Reject a take with 0.1% or more samples at full scale, or a peak over -1 dBFS.
6. **Clean only when needed**: if the 10th percentile of 50 ms RMS between words is above -55 dBFS, run `audio.clean`
   on that take alone, then measure step 3 to 5 again on the cleaned file (cleaning can eat soft consonants).
7. **Match the voice spec**: median F0 within 2 semitones and 99% roll-off within 4 kHz of the spec's neutral take,
   or the take is a hard reject (`speech.voice_match`). The survivors go to the pairwise voice ballot below.
8. **Rank**: drop every hard reject (steps 3, 5 and 7), sort the rest by the distance of pace, pauses and contour
   from the direction, and send the top three to the vote with their numbers and F0 pictures.
9. **Mouth cues** for the chosen take (recipe 3): `rhubarb -q -f json -d line.txt -o out/mouth.json take.wav`, always
   with the line's text in `line.txt` (the English recogniser is far better with it). Round each cue to a frame
   (`round(t * fps)`), merge cues shorter than 2 frames into their neighbour, hold `X` (rest) through silence. Keep
   the two files as `face/<id>/mouth.json` and `face/<id>/mouth_frames.json`.
9b. **A whole 3D face** (hosted Render Box): `face.from_audio` (NVIDIA Audio2Face-3D v3.0) with
    `{audio: "pick.wav", identity: "Mark", fps: 60, seed: 0}` and an optional `emotion` `.json` of
    `{"keys": [{"t": 0.0, "joy": 0.4}]}` over its ten emotions (write the mood from the shot card; no model guesses
    it). `out/face.json` holds the 52 ARKit skin curves by name, 16 tongue curves, the jaw's 4x4 transform
    (column-major) and each eye's rotation; frame i is at i / fps seconds of the take. Key each skin curve onto the
    shape key of the same name at shot frame (i / fps − `lead_s`) × 24 + `line_start_frame`, the eyes onto the eye
    bones, and keep the seed in `poses.json`. Eye-look shapes stay 0 because the eyes come as rotations; blinks
    still come from the animation pass, and step 10 reads `jawOpen` the same way.
9c. **Layers, a body and a read-back**: kit `face-derive` turns `face.json` (or Rhubarb's `mouth.json`, the CPU
    fallback) into `perf/<char>/face/lipsync.curves.jsonl`; kit `face-layers` stacks it under the blink, brow, gaze
    and hand-fix layers (set or add, in order) into `out/face_track.json` with the same checks as step 10.
    `human.build` makes an open MPFB2 figure from a small cast `.json` that already carries the 52 ARKit keys, and
    `face.readback` reads a render's face back (MediaPipe) and gives the mouth's lag behind the sound in frames.
10. **Check the mouth against the words**: kit `argv: ["lipsync", "lipsync.json"]` through `studio_main.py`, with
    `lipsync.json` = `{schema: "studio.lipsync_in.v1", words: <take transcript path>, mouth: {rhubarb:
    "face/<id>/mouth.json"}, fps}` (both in take time); it writes `mouth_opens` and `bilabials_close`. The mouth
    opens within 2 frames of each word onset and is closed (Rhubarb `A`) within ±1 frame on every P, B and M. For a generated face, measure the mouth from video instead
    (`render-box-vision-measure`, recipe 6: mouth curve against RMS).
11. **Place** the take on the dialogue stem with 20 to 40 ms fades at word boundaries, room tone under every gap (never
    digital zero), and the next line's start pulled 80 to 250 ms earlier where the direction asks for overlap.

## Match a speaker and replace a line

Use `audio.voice_consistency` with parallel `takes` and `speakers` lists, 2–32 clips with at least two per character.
In `out/metrics.json`, review each take below `min_cosine` (default 0.25) against its peers. Check labels and
reselect drifting takes. To replace a line, pass `audio.adr` the `mix`, new `line`, `start_s`, `end_s` and `fps`.
Supply aligned `guide` dialogue and `bed` effects/music stems to preserve the background. Without a bed it drops out.
Read onset (within two frames) and visible lip lag (within one) in `out/metrics.json`. If stretching clamps,
choose a closer duration. Verify the words with `audio.line_check` on `out/mix.wav`.

## The gate

- **Per take, numbers first.** Check ids: `speech.words` (exact match or WER, recipe 1), `speech.pauses` and
  `speech.gaps` (directed pauses, undirected gaps, recipe 1's `gaps_s`), `speech.contour` (final slope, recipe 2),
  `speech.level` (clipping and peak, recipe 2), `speech.voice_match` (step 7, recipe 2) and, for the chosen take,
  kit `lipsync` (`mouth_opens`, `bilabials_close`). Any hard reject is out before the vote. The recipes
  write working JSON; the gate's `numbers.report` is a `studio.report.v1` envelope with these ids as `checks`.
- **Voice ballot** (pairwise, alignment only): each surviving take beside the spec's reference take, as F0 pictures
  and spectrogram strips, both orders. "Same voice and register as the reference?" A take needs 2 of 3 yes in both
  orders. Never ask who it sounds like.
- **Reviewers** (three model families) see the script line and its direction, the metric table, the F0-over-energy
  picture and the spectrogram strip. They answer one question per take, "does this delivery match the direction?",
  scored 1 to 5 with a cited time. Pass: 2 of 3 at 4 or more on one of the top three takes; that take is chosen.
- **In the mix**, the kit's mix gate rechecks dialogue: B11 (transcript of the dry stem and of the mix: every line
  present, WER rules as above, no gap over 0.3 s), B12 (dialogue 10 LU over beds), B21 (each clip's 99% roll-off within
  4 kHz of the scene median: takes from different engines clash) and B22 (noise floors within 6 dB in a scene, speech
  20 dB over its floor).
- **On fail**: change the style wording or the pause marks, not the line's text, and regenerate only that line. After
  two failed rounds send the line back to the script stage with WHERE, PROBLEM, CHANGE, KEEP.

## Rules that matter most

- **No real person's voice.** Design voices from a written description; never clone or replicate a recording of a
  real person, and use `audio.voice_convert` only with the consents `render-box-identity` lists.
- **A transcript is not proof of speech.** whisper.cpp writes text such as `[MUSIC]` over non-speech; check that the
  words are the script's words.
- **Exact match beats WER on short lines.** On a three-word line one wrong word is 33%; the rate means nothing.
- **Keep every take and its numbers.** A retake is compared against the kept ones, not regenerated from memory.

## Worked example (illustrative numbers)
Line `d03`, "Same time tomorrow?", direction: quiet, slightly amused, `final_contour: rise`, `pace_wps` 2.0. Eight
takes. Take 2's transcript read "same time to borrow": rejected. Take 5 peaked at -0.4 dBFS: rejected. Take 4: exact
match, 3 words over 1.42 s (2.1 words a second), no undirected gap over 0.12 s; the directed pause after *time*
measured 0.21 s (target 0.25), median F0 212 Hz (spec neutral 204 Hz, 0.7 semitones), last 300 ms rising
+3.4 semitones, peak -4.2 dBFS. Votes on takes 4, 6 and 7: take 4 scored 4, 5, 4. Placed at cue `d03` (frame 264,
11.0 s), "Same" starts at 11.05 s (frame 265.2); Rhubarb's first open cue starts on frame 266, within 2 frames: pass.
No word starts with P, B or M, so the closure check reports `not_applicable` with that reason.

## Do not
- Trust `language` auto-detect on short lines, or a transcript from music-heavy audio.
- Use the mix's transcript to choose a take: music raises the error rate; choose on the dry take.
- Time-stretch a take to fit a cut: re-time the cut or regenerate with a new pace instruction.
- Run Rhubarb without the dialogue text, or on arm64 (it is not there).

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).
