# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **librosa**, https://librosa.org/doc/latest/index.html, code ISC (docs licence unstated): onset detection, CQT chroma and frame-to-time conversion used in the score check.
- **beat_this**, https://github.com/CPJKU/beat_this, MIT code and weights (some training data under limited terms, per its README): `Audio2Beats`, the `final0` and `small0` checkpoints, and why `dbn=False` (the DBN needs madmom).
- **madmom**, https://github.com/CPJKU/madmom, BSD code but CC BY-NC-SA 4.0 models: the reason it is never installed.
- **FluidSynth user manual**, https://www.fluidsynth.org/wiki/UserManual/, software LGPL-2.1 (the image's program links GNU readline, GPL-3.0; wiki text unstated): offline render flags `-ni`, `-F`, `-T`, `-r`, `-g`, SoundFont before MIDI.
- **MuseScore General SoundFont**, Ubuntu package `musescore-general-soundfont`, MIT: the one SoundFont in the image and its General MIDI program map.
- **Mido documentation**, https://mido.readthedocs.io/en/latest/files/midi.html, code MIT, docs CC BY 4.0: ticks per beat, tempo in microseconds, playback-order iteration in seconds, `end_of_track`.
- **FFmpeg filters documentation**, https://ffmpeg.org/ffmpeg-filters.html, licence unstated on the page (link only): `ebur128`, `loudnorm` two-pass linear mode, `astats`, `silencedetect`, `sidechaincompress`, `alimiter`, `equalizer`, `highpass`, `acrossfade`.
- **FFmpeg loudnorm reference mirror**, https://ayosec.github.io/ffmpeg-filters-docs/8.0/Filters/Audio/loudnorm.html, unstated (link only): linear mode falls back to dynamic when the LRA or peak target cannot be met.
- **ffmpeg-normalize**, https://github.com/slhck/ffmpeg-normalize, MIT: the measure, apply, re-measure habit (the tool itself is not in the image).
- **EBU R 128 article**, https://en.wikipedia.org/wiki/EBU_R_128, CC BY-SA (facts only, no text): -23 LUFS broadcast target, 400 ms and 3 s windows, gating at -70 LUFS and -10 LU.
- **Spotify loudness normalization**, https://support.spotify.com/us/artists/article/loudness-normalization/, unstated (facts only): -14 LUFS reference and the -1 dBTP ceiling for lossy delivery.
- **Loakman et al., "Seeing isn't Hearing"**, https://arxiv.org/html/2511.13225v1, licence unstated (facts only): vision models read speech spectrograms near chance, so reviewers judge alignment, never content.
- **Dixit et al., spectrogram classification by vision models**, https://arxiv.org/html/2411.12058v1, unstated (facts only): few-shot reference strips roughly double accuracy; viridis, no colourbar.
- **TAG-Bench abstract**, https://arxiv.org/abs/2609.01542, unstated (facts only): audio language models are weak at event timing, so times come from classical tools.
- **pyloudnorm**, https://github.com/csteinmetz1/pyloudnorm, MIT: installed in the open image (`/opt/tools/venv`); FFmpeg's `ebur128` is still the default for loudness, LRA and true peak.
- **earshot**, https://github.com/Leonxlnx/earshot, MIT code: the "sketch unless it passes" labelling and timeline-against-cue checks (not installed).
- **Openverse API**, https://api.openverse.org, per-item licences: search effects with `license=cc0,by` only and record each attribution.
- LavaSR v2 (Yatharth Sharma, Apache-2.0 code and weights; Interspeech 2026, arXiv 2603.07285): https://github.com/ysharma3501/LavaSR and https://huggingface.co/YatharthS/LavaSR
