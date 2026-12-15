# Lane toolkit: voice cleanup and audio fx: what Render Box does today, and what is not available yet

This lane makes a recorded or synthetic voice usable, takes sound apart, and shapes any sound with effects. It serves every cell of the grid that has a sound track.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `audio.clean` | Removes steady noise, hum and room tone from speech with DeepFilterNet 3 (default) or FFmpeg's FFT denoiser; output is sample-aligned with the input. Up to ten minutes of stereo a call, about 0.18 s per input second on CPU. | It only denoises. It cannot pull a voice out of music or a crowd, remove room echo, repair clipping, restore a band-limited (phone) voice, or remove clicks and harsh "s" sounds. |
| `audio.process` | Resample, channels, trim, loudness to a LUFS target, bit depth, format. | No EQ, dynamics or effects. One loudness number, no named delivery presets. |
| `mix.build` | Lanes with gain, pan, fades; ducking; a room send (a supplied impulse response or a synthetic one from a decay time); masking check; limiter; four loudness profiles. | No effect chain per clip or lane (EQ, compressor, de-esser, colour). The room is a decay time, not the scene's shape. |
| `audio.adr` | Replaces one line in a finished mix and matches it to the old line and the lips. | Works on the mix as given; with no separation the old line's music bed goes too. |
| `audio.transcribe` | Words with start and end times (whisper.cpp small). | Recognition, not alignment: known text cannot be forced onto the audio; sung words over music time poorly. |
| `audio.line_check`, `audio.speaker_match`, `audio.voice_consistency` | Check that a line says its script and still sounds like its speaker. | Checks only. They are the gates any generative restorer must pass. |
| `audio.voice_convert`, `audio.speak`, `audio.direct` | Voice identity conversion and synthetic speech. | Belong to the voice clone lane; listed because their output often needs this lane's bandwidth lift. |
| `sound.spatial` | Places sounds around a listener, binaural and first-order ambisonics. | No room reflections from geometry. |
| `sound.resample` | Varispeed, trim, reverse. | No time stretch without pitch change. |
| `ffmpeg.run` | The audio filters its allowlist admits: `highpass`, `lowpass`, `equalizer`, `acompressor`, `sidechaincompress`, `alimiter`, `agate`, `adeclick`, `afftdn`, `afir`, `aecho`, `atempo`, `areverse`, `loudnorm`, `volume`, `pan`, `amix`, fades and delays. | It refuses every other filter by name: no de-esser, de-clip, speech level riding, multiband compressor, exciter, widener, crusher, chorus, phaser, flanger, tremolo or vibrato. The agent must write raw filter strings. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Inworld Voice Isolator** (Apache-2.0 / Apache-2.0): Speech pulled out of music, crowd and noise at 48 kHz; the remainder is a background stem. Proposed as: Wider operation: `audio.clean` method `voice_isolate`. Size: 0.49 GB. Spec `01-inworld-voice-isolator`.
- **FFmpeg voice and mix filters** (as the image ships FFmpeg / none): Per-lane EQ, gate, de-click and compression from filters the allowlist already admits; de-ess, de-clip, level riding and colour effects need each filter confirmed in the build and admitted to the worker's own chain. Proposed as: Wider operation: `mix.build` gains a per-lane `fx` list and a `voice_chain` preset. Size: none. Spec `02-ffmpeg-voice-and-mix-filters`.
- **python-audio-separator (Demucs htdemucs first)** (MIT / per model; htdemucs MIT): Stems from a song or a film mix. Proposed as: New operation `audio.separate`. Size: not read. Spec `04-python-audio-separator`.
- In the image (graphics venv, for `sandbox.run`): `pyroomacoustics` (`ShoeBox` room impulse response from size and wall absorption, convolved in `mix.build` or numpy) and `noisereduce` (`reduce_noise(y, sr)`; `n_jobs` splits a long file across processes with joblib and cloudpickle, and `use_tqdm=True` prints its progress with tqdm). Proposed widening: **Pyroomacoustics** (MIT / none): A room response computed from the set's real size and materials. Proposed as: Wider operation: `mix.build` room from geometry. Size: tiny. Spec `07-pyroomacoustics`.
- **Pedalboard** (GPL-3.0 (allowed as its own worker program) / none): A scripted effects rack and a host for open VST3 effects; it supplies the colour effects FFmpeg's allowlist lacks. Proposed as: New operation `audio.fx`. Size: small. Spec `08-pedalboard`.
- **LavaSR** (Apache-2.0 / Apache-2.0): Lifts 16 or 24 kHz speech to full band, fast on CPU. Proposed as: Wider operation: `audio.clean` method `bandwidth`. Size: 0.12 GB. Spec `09-lavasr`.
- **Resemble Enhance** (MIT / MIT): Generative repair of bad recordings to 44.1 kHz. Proposed as: Wider operation: `audio.clean` method `restore`. Size: 0.81 GB. Spec `10-resemble-enhance`.
- **NVIDIA RE-USE** (OpenMDW-1.1 for model and code on the card (read: free use without restriction, keep the notice, rights end if you sue over the model)): Repairs clipping, codec damage, packet loss and band limits at 40 MB. Proposed as: Wider operation: `audio.clean` method `repair`. Size: 0.04 GB. Spec `27-nvidia-re-use`.
- **nara_wpe** (MIT / none): Removes room echo by a classical method, no weights, deterministic. Proposed as: Wider operation: `audio.clean` option `dereverb`. Size: tiny. Spec `19-nara-wpe`.
- **noisereduce** (MIT / none; it brings `tqdm`, `joblib` and `cloudpickle` into the graphics venv): Noise-profile reduction for non-speech material (ambience, foley, music stems). Proposed as: Wider operation: `audio.clean` method `profile`. Size: tiny. Spec `22-noisereduce`.
- **Signalsmith Stretch** (MIT / none): Time stretch without pitch change, permissive. Proposed as: Wider operation: `sound.resample` gains `stretch`. Size: tiny. Spec `21-signalsmith-stretch`.

Found and licence-clear, with no spec written yet:

- **audiomentations** (MIT / none; tiny): "Sounds like a phone, a radio, the next room, old tape", seeded and repeatable. No spec yet.
- **LSP Plugins** (LGPL-3.0 / none; small): Mastering-grade multiband dynamics and true-peak limiting, hosted by the effects worker. No spec yet.
- **ffmpeg-normalize** (MIT / none; tiny): Named delivery presets and a dynamic or linear switch for `audio.process`. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### legostin/smashcut/skills/studio-voice-processing/SKILL.md (MIT)

A measured decision table for a microphone recording (synthetic speech needs none of it). Report changes in dB, never "sounds cleaner".

Order, with the reason for each place:
1. Trim the edges (button click, first breath).
2. High-pass at 80 Hz, first, or rumble drives the compressor.
3. De-click, before anything raises level.
4. Denoise, before compression: a compressor lifts whatever is quiet, noise included (the source measured about 5 dB of signal-to-noise lost at 3:1).
5. Breaths, then compression, then loudness.

When to stop or change strength, from measurements before and after:

| Measured | Do |
|---|---|
| Signal-to-noise before is 40 dB or more | Light denoise or none; a denoiser on a clean voice only costs detail |
| After is 35 dB or more | Clean. Stop |
| After is 25 to 35 dB | Fine under music; stronger denoise for voice alone |
| After is under 25 dB at the strong setting | The room is the fault: say so; isolation is the next step |
| Loudness range before is 4 LU or less | Already even: light compression or none |
| Loudness range before is 10 LU or more | Strong compression |
| The take has no pause of 0.7 s or more | Noise figures are an estimate; do not quote them as measured |
| More than 2 s trimmed from the start | Captions timed on the raw file shift by that amount |

Targets: -16 LUFS for a voice under music in a -14 LUFS video, -14 for voice alone, true peak at or below -1.5 dBTP.

Agent loop: judge and compare (measure before, act, measure after, stop at the first threshold met).
Ours: `audio.measure` and `sound.measure` for the numbers, `audio.clean` for denoise, `ffmpeg.run` for high-pass, de-click and compression, `audio.process` for loudness. Our sheet's order (isolate, denoise, de-reverb, repair) gains steps 1 to 3 in front and the thresholds.
Does not transfer: its tool names and its paid isolation route.

### sickn33/agentic-awesome-skills ffmpeg-lufs-voiceover-mastering (MIT)

Two-pass loudness with exact parameters, and a verify step:

- Pass one measures only: high-pass 80 Hz, light compression, then loudnorm printing JSON; read `input_i`, `input_tp`, `input_lra`, `input_thresh`, `target_offset`.
- Pass two applies those as measured values in linear mode, which avoids the pumping of single-pass.
- Defaults: -14 LUFS, -1.0 dBTP, range 7 for short video; -16 for stereo podcasts. A platform's own requirement wins.
- Never overwrite the source; write a new file; measure the exported file again before finishing.
- Not for removing heavy reverb or bleed, which needs separation.

    # sickn33/agentic-awesome-skills, MIT (pass one)
    -af "highpass=f=80,acompressor=threshold=-18dB:ratio=3:attack=10:release=120,loudnorm=I=-14:TP=-1.0:LRA=7:print_format=json" -f null -

Agent loop: render, judge.
Ours, checked in the worker: `audio.process` runs loudnorm **once** (target as asked, true peak -1.5 dBTP and range 11 fixed), so it can pump on dynamic material. The two-pass recipe runs today inside `ffmpeg.run`: highpass, acompressor and loudnorm are all on its allowlist. Making `audio.process` two-pass is a change request for the build threads.

### damionrashford/media-os ffmpeg-audio-filter (MIT)

A choose-by-job list for `ffmpeg.run` audio graphs:

- Master loudness: two-pass loudnorm (values above; its podcast example uses -16 LUFS, range 11, -1.5 dBTP). Rough jobs: single-pass dynamic normalisation.
- Speed without pitch change: `atempo`, chained for large factors (two of 0.5 for a quarter speed).
- Pitch: sample-rate change plus resample; Rubber Band is rarely built in.
- `amix` sums signals (music plus voice); `amerge` interleaves channels (two mono files into stereo). Confusing them is the common fault.
- Use the complex filter graph whenever more than one input feeds the chain (mix, merge, sidechain).
- Verify with the loudness meter filter (`ebur128`, on our allowlist). The source's statistics filter (`astats`), its single-pass dynamic normaliser (`dynaudnorm`) and its sample-rate pitch trick (`asetrate`) are **not** on `ffmpeg.run`'s allowlist; use `audio.measure` for peak and RMS.
- On our allowlist from this list: loudnorm, atempo, amix, amerge, pan, volume, aresample, sidechaincompress.

Agent loop: look up, write source, judge.

### damionrashford/media-os ffmpeg-audio-fx (MIT)

Effects sorted into five groups, which is a good shape for an effect section in this skill:

| Group | Filters named | Use |
|---|---|---|
| Modulation | chorus, flanger, phaser, tremolo, vibrato | movement, thickness |
| Delay | echo | slap-back, doubling |
| Dynamics | speech leveller, dialogue enhancer for 5.1, dynamic EQ, soft clip, psychoacoustic clipper, transient sharpener | level an interview, tame resonance, saturate, final limit |
| Restoration | de-click, de-clip, decorrelate, steep rumble cut | vinyl and cassette transfers, clipped peaks |
| Spectral | band filters, biquad, all-pass, tilt, frequency shift (not pitch), FFT expression filter | surgical work |

Pitfalls: several filters take positional arguments (echo, chorus) and a wrong count gives a cryptic error, so copy the full recipe; echo delays are in milliseconds; a frequency shifter is not a pitch shifter.

    # damionrashford/media-os, MIT (the one recipe of this set that ffmpeg.run accepts today)
    -af "aecho=0.8:0.9:1000:0.3"      # in-gain:out-gain:delay-ms:decay

Agent loop: look up, write source.
Ours, checked against the worker's allowlist (`worker/ops_gpu.py`, `FILTERS`): of this table only `aecho` and `adeclick` are accepted. **All twelve of** speechnorm, dialoguenhance, adynamicequalizer, asoftclip, apsyclip, crystalizer, adeclip, chorus, flanger, aphaser, tremolo and vibrato **are refused by `ffmpeg.run` today**, as are the plugin hosts (ladspa, lv2, refused as file-reading filters). The audio shaping filters it does accept: highpass, lowpass, equalizer, acompressor, sidechaincompress, alimiter, agate, afir, aecho, adeclick, afftdn. So modulation effects, de-clip and level riding are a request to extend the allowlist, not something a sheet may promise.

### damionrashford/media-os media-denoise-ai (MIT)

Why the FFmpeg denoisers fall short, in terms an agent can use to choose: the FFT denoiser is hard on breathy speech and music and smears consonants; the non-local-means one is slow and suits only constant noise; the RNNoise port needs model files, is speech-only and leans to 16 kHz. Its choice table: DeepFilterNet for default full-band 48 kHz speech (about real time on CPU, partial de-reverb, no bandwidth lift); Resemble Enhance for noise plus reverb plus bandwidth (0.2 to 0.5 times real time on CPU). It also places denoise before transcription (fewer invented words) and before a voice-clone reference is taken.

Agent loop: look up, judge.
Ours: matches `audio.clean`'s two engines. Add the two orderings: `audio.clean` before `audio.transcribe` on noisy takes, and before a clone reference.
Does not transfer: its install commands (nothing is installed by an agent on our service).

### bitwize-music-studio/claude-ai-music-skills mix-engineer (CC0-1.0)

Three rules for working with separated stems:

- **Stems are for balance, not surgery.** Level, pan and broad tone apply cleanly to a stem. De-essing, de-clicking and narrow notches do not, because bleed means the cut lands on everything that leaked into that stem.
- **Solo the named element first.** When a complaint names a part ("the vocals are harsh"), compare that stem raw and after each stage before touching any other layer. A complaint tested at the wrong layer wastes every experiment.
- **Preserve the performance.** Remove defects, not character; over-processing sounds worse than under-processing.

Agent loop: judge and compare (per stem, per stage).
Ours: `mix.build` lanes after any separation; no separation operation exists yet.
Does not transfer: its hosted stem splitter and its service terms.

### damionrashford/media-os media-demucs (MIT)

Parameters a separation operation would expose: model (default hybrid transformer; fine-tuned for best quality; a quantised one for CPU; a six-stem one adding guitar and piano), two-stem mode for vocals against the rest, shifts (averaging N shifted passes, cost grows with N), overlap between chunks (0.25), segment length for small memory, output as WAV, 24-bit, FLAC or MP3. Weights are 200 MB to 2 GB each.

Agent loop: render.
Ours: no `audio.separate` (proposed, not in this release) exists; this is the parameter list for the spec already written. The upstream repository says it is no longer maintained.

### damionrashford/media-os workflow-podcast-pipeline (MIT)

An ordered pipeline from raw speech recordings to a loudness-compliant episode, now read in full. The order: denoise each microphone **before** mixing; then high-pass at 80 Hz, a presence lift near 3 kHz and level control; then the music bed ducked under the voice by sidechain compression (the voice is the key input and comes first, the music second); transcribe with word times; chapters from silences of 5 s below -35 dB; loudness last, two-pass. Targets: -14 LUFS is a music-streaming master, **not** a podcast; podcasts take -16, audiobooks -19.

Input traps: the denoiser wants mono at 48 kHz (or 16 kHz); a stem separator wants stereo at 44.1 or 48 kHz and degrades on mono; single-pass loudnorm rides the level and its limiter flattens an over-driven file.

Names checked: highpass, equalizer, sidechaincompress, silencedetect and loudnorm are on `ffmpeg.run`'s allowlist; the source's `compand` is not (use acompressor).

Agent loop: write source, render, judge. Ours: `audio.clean`, `mix.build`, `audio.process`, `audio.transcribe`.

### Rafnuss/bird-audio-editing-skill (MIT)

Restraint rules for restoration that suit any documentary or archive sound:

1. Originals are read-only; write to a new folder.
2. Never invent bandwidth. A phone's voice path ends near 7.4 kHz and nothing above it comes back: no bandwidth extension, no "enhancement", no splicing.
3. Never cut into the subject: the low-cut stays at least 1.5 times below the lowest wanted sound, the high-cut above the highest; a steady tone inside the wanted band is reported, not removed.
4. Noise reduction is light: about 6 dB, 9 dB only on hissy files that stay clean; 3 dB or none for an archive copy.
5. Make two versions when two audiences disagree: a faithful one and a listening one, and say what was done to each.
6. Keep recordings from different devices apart by an explicit list, not by file-name pattern.

Its listening chain: de-clip, click repair, adaptive low-cut between 100 and 500 Hz, high-cut above the subject, band-cuts on steady tones outside the subject's band, light noise reduction, level with the subject's peak at -3 dBFS.

Agent loop: define the look (which of the two versions), judge.
Ours: a "faithful" profile for `audio.clean` and `ffmpeg.run` chains on documentary rows; the dB ceilings are the new facts.

### mphinance/alpha-skills audio-production (MIT)

Editing long speech by its transcript: transcribe with timestamps, choose cuts as text ranges, cut at those times so the join sounds natural, then master to -16 LUFS with an 80 Hz high-pass and adaptive noise suppression, and deliver the cleaned audio with its transcript in one folder. For transcription services with a size cap it splits by measured bitrate, not by a fixed duration, and stitches timestamps back onto the original timeline.

Agent loop: write source (the cut list is text), render, judge.
Read in full, it adds: name the ranges to **remove** (that is how one reasons about a transcript) and compute the keep-segments from them, sorted, including removals touching the start or end; never hard-cut, crossfade each seam; what to cut in a talk: liability and private disclosures, technical fumbling at the start, dead air, rambling. Its mastering chain is `highpass=f=80,afftdn=nf=-25,loudnorm=I=-16:TP=-1.5:LRA=11`, every filter of which is on `ffmpeg.run`'s allowlist, and whose peak and range are the values `audio.process` already fixes.

Ours: `audio.transcribe` gives word times; `media.concat` or `ffmpeg.run` (atrim, acrossfade, both allowed) makes the cuts; `audio.process` masters. The transcript-as-edit-list step is not in this skill.
Does not transfer: its hosted transcription route.
