---
name: render-box-audio
description: "Check RMS, peak level, band energy and CLAP reference similarity. Compose, render, measure and gate film sound on Render Box without hearing it (cue sheet, mido MIDI, FluidSynth with the MuseScore General SoundFont, librosa and beat_this, EBU R128 loudness with FFmpeg, the audio sheet and the mix gate). Load it before you write a music cue, render or mix a stem, or claim anything about how a film sounds."
---

# Sound on Render Box, for an agent that cannot hear

Read `render-box` first for the call flow. You cannot listen, so every claim about sound is a number from a tool or an alignment you can see in a picture: never "it sounds good". Sound carries story the same way picture does: a beat that does not land in picture and sound is not fixed by a caption, a card or text on a frame. Frames are film, not slides.

## Where the tools are

mido, FluidSynth, librosa and beat_this run inside `sandbox.run` with a `bash` entry for custom analysis, on the open and the hosted image, which carry the light set. `ffmpeg` and the `audio.process` op need no group. Probe first with a one-line script: `ls /opt/tools/ml/bin/python /usr/bin/fluidsynth`.

| Job | Tool, as installed |
| --- | --- |
| Write and read MIDI | mido 1.3.3 in `/opt/tools/venv/bin/python` |
| MIDI to audio | `fluidsynth` program only, SoundFont `/usr/share/sounds/sf3/MuseScore_General_Full.sf3` (General MIDI programs) |
| Onsets, chroma, pitch | librosa 1.0.1 in `/opt/tools/ml/bin/python` (first call about 10 s while numba compiles) |
| Beats and downbeats | One call: ops `music.beats` (beat grid, click track, estimated bar lines) and `music.sections` (what repeats), see [`recipes.md`](recipes.md). Trained downbeats: beat_this 1.1.0, `/opt/tools/models/beat_this/beat_this-final0.ckpt`, always `dbn=False` |
| Loudness, peaks, silence | `ffmpeg` on PATH: `ebur128=peak=true`, `loudnorm`, `astats`, `silencedetect`; to a LUFS target in two passes: `audio.loudness` op (writes the measured input and output); brightness and noisiness: `audio.measure` (`spectrum.centroid_hz`, `flatness`, `rolloff_85_hz`) |
| Format and level changes | `audio.process` op (48 kHz, `bit_depth: "32f"`, LUFS target); effects and voice clean-up in one call: `audio.fx` op (`highpass_hz`, `lowpass_hz`, `denoise_db`, `gate_db`, `deess`, `eq_hz` with `eq_gain_db`, `compress_threshold_db` with `compress_ratio`, `tempo`, `echo_delay_ms` with `echo_decay`, `gain_db`, `limit_db`; fixed order, writes `out/fx.wav`), chain in [`recipes.md`](recipes.md) |

Not installed: pyfluidsynth, madmom (non-commercial models), any audio captioner. pretty_midi (`/opt/tools/ml`) and pyloudnorm (`/opt/tools/venv`) are in the light set. Never use
`media.evidence` for sound gates: it gives 24 kHz mono windows, so stereo and anything above 12 kHz cannot be measured.

## Measure a passage or compare timbre

- To locate a quiet line or a masking instrument, call `audio.measure` with `audio` and the same `start_s` and
  `end_s` on the mix and the isolated stem. The end must follow the start. Set `bands` to the frequency ranges
  you need in `name:low-high` Hz. Compare RMS, peak dBFS and band energy in `out/audio_measure.json`. Check the
  first audio stream and the time window before raising gain. Keep the EBU loudness check for delivery.
- For likeness, give `measure.audio_match` a `candidate` list and either a one-element `prompt` list with optional
  `negatives`, or a `reference` list, or both. Use recordings for similar percussion and short notes. GPU CLAP
  confuses close instruments by text. Read `out/metrics.json` for silence blockers, reference cosine and prompt
  share. Resolve silence first. Compare FAD only across similarly sized sets of windows. Pair the ranking with
  `sound.measure` for signal quality. A high cosine cannot clear a failed signal check.

## Inputs

- `brief.json`: `target_lufs` -16, `tolerance_lu` 1, `true_peak_dbtp` -1, `lra` [4, 12], `fps` 24, `silent` false.
- The locked cut (`edit/cuts.json`, `studio.cuts.v1`, or an OTIO file) and the shot cards' `sound_line`.
- Approved dialogue takes from `render-box-speech`, and licence-cleared effects (CC0 or CC BY, credited).

## Artefacts (file names are the contract)

- `sound/cues.json` (`studio.cues.v1`, start from [`cue-sheet.json`](cue-sheet.json)): every sound is a cue first.
- `music/tempo_map.mid` (stage 4) and `music/<cue>.mid`; tempo, motif and any pitch-driven picture curve lock at
  the animatic.
- `music/score.mid`: every `cue_<id>.mid` merged at its timeline offset (recipe 1b). The audio sheet and the mix gate
  read this file as `score` (B17 and B18 need every scored note on the timeline, which the tempo map does not hold).
- `stems/dialogue.wav`, `stems/music.wav`, `stems/effects.wav`, `stems/ambience.wav`: 48 kHz, 32-bit float, stereo,
  equal length within one frame (2,000 samples at 24 fps).
- `out/audio_sheet.json`, its window PNGs and `out/per_second.json` (kit `audio-sheet`).
- `transcripts/dialogue_dry.json` and `transcripts/master.json` (the dry stem's and the mix's transcripts, B11), `master.wav`, and the mix gate's `out/report.json` (`studio.report.v1`, `kind: "mix"`), kept as `mix_report.json`.

## The loop

1. **Cue sheet.** One cue per line, music cue, effect, ambience bed and planned silence, with `in`, `out` and
   `picture_frame` in frames on the cut's timeline (the shot's in-frame from `edit/cuts.json` plus the shot-relative
   frame), `stem`, `level_lufs` and `sync` (`hard` for impacts, `soft` for swells). A silence is a cue of
   `type: "silence"` with `floor_dbfs: [-70, -55]`: room tone, never digital zero.
2. **Write the MIDI** with mido (recipe 1 in [`recipes.md`](recipes.md)): 480 ticks a beat, `set_tempo` and
   `time_signature` first, one channel per instrument, `end_of_track` one bar after the last note so the tail renders.
   Read it back and print `MidiFile(...).length`: it must equal the cue's frames divided by fps, plus that bar. Then
   merge every cue into `music/score.mid` at its `in` frame (recipe 1b) and rebuild it whenever a cue changes.
3. **Render each cue dry**: `fluidsynth -ni -q -R 0 -C 0 -r 48000 -O float -g 0.5 -T wav -F out/cue_<id>.wav
   /usr/share/sounds/sf3/MuseScore_General_Full.sf3 cue_<id>.mid`. Read the header back with `media.probe` (48 kHz,
   `pcm_f32le`). Reverb is added in the mix (`afir`), so the render-against-score check sees clean onsets.
4. **Check the render against the score** (recipe 2), before anything else touches it:
   - at least 90% of MIDI onsets (chord notes within 30 ms count as one) have a detected onset within 20 ms;
   - per-bar chroma correlation against the score: median at least 0.6, no bar under 0.3;
   - beat_this's median beat interval within 2% of the tempo map; downbeats every 3 or 4 beats as written.
   A wrong program, a silent channel or a velocity error shows here, not in the score.
5. **Measure loudness per stem** (recipe 3): `ffmpeg -nostats -i stem.wav -filter_complex ebur128=peak=true -f null -`,
   read `I`, `LRA` and the true peak from the summary. Aim stems at about -23 LUFS integrated, true peak under -6 dBTP.
6. **Mix** with recipe 4 (high-pass dialogue at 80 Hz, cut music 3 dB at 2.5 kHz, duck music under dialogue with
   `sidechaincompress`, limit, then two-pass `loudnorm` to -16 LUFS) in a `bash` `sandbox.run`: its filters are on
   `ffmpeg.run`'s allowlist too, but 32-bit float output (`pcm_f32le`) is not. Put a fade of at least 5 ms (10 to 20 ms is better) on every edit
   point, and room tone under every gap.
7. **Build the audio sheet**: `sandbox.run {runtime: "python", entry: "studio_main.py", argv: ["audio-sheet",
   "sheet.json"]}`. The kit goes in as inputs named `studio/<module>.py` (one per sandbox module) plus `studio_main.py`,
   uploaded once per kit version (`fs_upload` from disk, never file contents in arguments), with
   [`audio-sheet-spec.json`](audio-sheet-spec.json) as `sheet.json`. Read `lane_status` first: every lane must say
   `measured` or a reasoned `not_applicable`.
8. **Transcribe the mix**: `audio.transcribe {audio: "master.wav", language: "en"}`, kept as
   `transcripts/master.json` (B11 reads it as `transcripts.mix`). **Run the mix gate**: `argv: ["mix-gate",
   "mix.json"]` with [`mix-spec.json`](mix-spec.json). Read `blockers_failed` and `warnings_raised` in `out/report.json`. Before the first real gate on a new engine, run
   `argv: ["mix-gate", "--self-test"]` once: every planted fault must fail its expected checks.
9. **Fix locally.** Each failing check names a time span (`where`). Change only the cue or stem it names, rerender that
   cue, rebuild the sheet and rerun the gate. Never re-render the whole score for one cue.

The kit (`render/studio/`, commands `audio-sheet` and `mix-gate`; `docs/agents.md#the-studio-kit`) ships in this release. A
check whose tool is missing is `not_measured`, which fails B24; never hand in your own pass in its place. The recipes' files (`score_check.json`, `loudness.txt`) are
working evidence only: the gate's `numbers.report` is the kit's `mix-gate` envelope (`studio.report.v1`).

**Temp score first.** Edit rounds R1 and R2 cut against a temp score rendered from the locked tempo map; the music is
composed to the R3 picture lock, and a cue that needs picture room bounces to `edit-r3` (which reopens the score).

## The gate

- **Numbers first.** Blockers B01 to B24 (stream and decode, loudness -16 ±1 LU, true peak at most -1 dBTP after AAC
  192k, clipping runs, DC offset, digital zeros, uncued silence, cut clicks and steps, dialogue WER, dialogue 10 LU over
  beds, music ducked 6 dB, LRA 4 to 12, sync within 1 or 2 frames, cue coverage, render against score, detune in cents,
  mono fold-down, L/R correlation, bandwidth and noise-floor match between clips, stem format, nothing `not_measured`).
  With a `delivery` file, B01 to B03, B14, B19 and B20 rerun on the delivered bytes. Any failed blocker fails the gate
  before a single vote is read.
- **Warnings** W01 to W08 (a band hole: a 30 dB third-octave drop in 70% of frames; low end, dull top, sine-like
  flatness, too dry, uncued onset, a loud moment, phase) each need an `exempt` on the cue or a one-line justification
  in the gate. Solo quiet piano trips W01 to W03 by design: exempt it on that cue, with the reason.
- **Reviewers** (three models of different families) see the audio sheet windows, two or three labelled reference
  strips (a clean dialogue line, a music downbeat on a cut, an impact on its frame), the cue sheet and the per-second
  table. They judge alignment only: does each cue sit in its window, does loudness rise where the story rises, is there
  quiet where the script says quiet. Never ask a model to name a sound, a word or an instrument from a spectrogram:
  vision models score near chance at that.
- **Pass:** no blocker, every warning justified, then 2 of 3 reviewers with every criterion at 4 or more. Sound lock
  needs 3 of 3 and one listen by the person you work for. **On fail**, write the fix as WHERE (cue id and seconds),
  PROBLEM, CHANGE, KEEP, rerun only that cue, and after two failed retries send it back to the cue sheet.

## Rules that matter most

- **The cue sheet is the truth.** Analysis checks the render against cues; it never discovers what is in the mix.
- **Stems stay separate** at 48 kHz float until the master, so each check reads one stem with no source separation. A finished mix that arrives without stems is split by op `audio.separate` (Demucs htdemucs: drums, bass, other and vocals, with how closely they add back up).
- **Music is read from the MIDI, then checked in the audio.** Key, tempo and bars come from the score (exact, free);
  step 4 proves the render matches it.
- **Measure the delivered file.** AAC adds inter-sample peaks: re-encode at 192k and re-measure the true peak.
- **FluidSynth stays a separate program.** Its library links GNU readline (GPL-3.0); load it into nothing.

## Worked example (illustrative numbers)

A 24 s storm cue: 90 bpm in 4/4, so a beat is 0.667 s, a bar 2.667 s, and 24 s is exactly 9 bars (576 frames at
24 fps; bar k, counted from 1, starts at frame 64(k-1)). The picture cut at frame 384 is the downbeat of bar 7. Step 4 found 212 of 216
onsets within 20 ms (98%), chroma median 0.81 (lowest bar 0.52), beat interval 0.664 s (0.5% off). The first mix
measured -16.4 LUFS, true peak -1.6 dBTP (-1.2 after AAC), LRA 7.2, but B12 failed: dialogue over beds was 7.5 LU
from 11.0 to 14.2 s, line 3. Fix: WHERE `m03` 11.0 to 14.2 s; PROBLEM music masks line 3; CHANGE sidechain ratio 4 to 6,
music -3 dB in that span; KEEP the downbeat swell at 16.0 s. Rerun: 11.8 LU, B12 passes, nothing else moved.

## Do not
- Leave digital silence anywhere: declare silence as a cue with a room-tone floor.
- Use beat_this with `dbn=True` (it needs madmom) or install madmom, pyfluidsynth or a GPL SoundFont.
- Trust a whisper transcript as proof of speech: it writes `[MUSIC]` over music.
- Loosen a threshold to pass. Thresholds are starting values calibrated on the first 20 artefacts, then frozen.

## Choosing and checking image components
Resample once with `soxr` and check sample count against duration at the new rate. For binaural work, `sadie-ii-d2-48k` supplies measured responses. Inspect SOFA axes and rate with `h5py`. Check a stationary source on each side before automating movement. Reversed direction often signals a swapped channel or azimuth convention.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

## A thin or phone-quality voice (audio.restore)

`audio.restore {audio, input_rate, denoise}` gives a band-limited or noisy speech take back as full-band 48 kHz speech with LavaSR v2 (Apache-2.0, 57 MB, CPU). Set `input_rate` to the band the take truly carries, not its file rate: 8000 for a phone call, 16000 for most voice notes, archive interviews and TTS, 22050 or 24000 for a dull podcast. Read `out/restore.json`: `high_band_gain_db` must be positive (the call fails under 3 dB); then run `audio.transcribe` on the input and on `out/restored.wav` and keep the restore only when the words match. The output is mono, 48 kHz and exactly the input's length, so it replaces the take on a timeline. Best for: phone or Zoom interviews, archive voices and thin TTS lines cut beside studio speech. Not for: music or effects, steady room noise on a full-band take (`audio.clean`), or changing whose voice it is. LavaSR v2 rebuilds the band with the Vocos vocoder (vocos, at its pinned commit).
