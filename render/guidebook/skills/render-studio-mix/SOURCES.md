# Sources

Every sentence in this skill is our own. Sources below were read for method and numbers; nothing was copied.

- EBU R 128 summary, https://en.wikipedia.org/wiki/EBU_R_128, CC BY-SA 4.0 (facts only, no text reused): BS.1770 gating (absolute −70 LUFS, relative −10 LU), 400 ms momentary and 3 s short-term windows, true peak at or under −1 dBTP.
- Spotify loudness normalization, https://support.spotify.com/us/artists/article/loudness-normalization/, site terms: a −14 LUFS reference and −1 dBTP for lossy delivery, the basis for keeping headroom after AAC.
- FFmpeg filters documentation, https://ffmpeg.org/ffmpeg-filters.html, FFmpeg is LGPL-2.1-or-later (documentation licence not stated on the page): the options of ebur128, loudnorm, astats, silencedetect, highpass, equalizer, sidechaincompress, alimiter, afir, acrossfade and afade used in mix.sh.
- ffmpeg-skill, https://github.com/kajisho5/ffmpeg-skill, MIT: probe first, act, then probe the output and verify; say plainly what is not measured.
- earshot, https://github.com/Leonxlnx/earshot, MIT code (not installed): render checks for clicks, cut tails, clipping and DC offset before a sound counts as finished.
- "Seeing isn't Hearing", https://arxiv.org/abs/2511.13225, licence unstated: vision models cannot read speech from spectrograms, so mix voters judge alignment, never content.
- Dixit et al., https://arxiv.org/abs/2411.12058, licence unstated: spectrogram strips help a vision model mainly with labelled examples, viridis and no colourbar.
- TAG-Bench, https://arxiv.org/abs/2609.01542, licence unstated: audio language models are weak at saying when events happen, so all timing comes from measurement.
- pyloudnorm, https://github.com/csteinmetz1/pyloudnorm, MIT (not installed): BS.1770-4 loudness and LRA; the kit uses ffmpeg's ebur128 instead.
- DNSMOS, https://github.com/microsoft/DNS-Challenge, MIT code, model licence unconfirmed (not installed): a rough speech-quality signal, advisory only.
- Audiobox Aesthetics, https://github.com/facebookresearch/audiobox-aesthetics, CC BY 4.0 (not installed): quality predictors for speech, music and sound, advisory only.
- whisper.cpp, https://github.com/ggml-org/whisper.cpp, MIT: the transcripts behind B11, through `audio.transcribe`.
- DeepFilterNet, https://github.com/Rikorose/DeepFilterNet, MIT or Apache-2.0: the default cleaner behind `audio.clean` for noisy takes.
