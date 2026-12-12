# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **whisper.cpp**, https://github.com/ggml-org/whisper.cpp, MIT (the `ggml-small` model is MIT in the image's notices): 16 kHz mono input, word-level token times, VAD flags, the CLI and server the `audio.transcribe` op wraps.
- **Rhubarb Lip Sync**, https://github.com/DanielSWolf/rhubarb-lip-sync, MIT (LICENSE.md read by the research; bundled PocketSphinx and Flite under BSD-style terms): shapes A to F plus G, H and X, JSON output, the `-d` dialogue-text option, English versus phonetic recognisers.
- **librosa**, https://librosa.org/doc/latest/index.html, code ISC: `pyin` pitch tracking, `rms`, `times_like`.
- **DeepFilterNet**, https://github.com/Rikorose/DeepFilterNet, MIT OR Apache-2.0: the speech enhancer behind `audio.clean`'s default method (as listed in the image's software page).
- **OpenVoice V2**, https://github.com/myshell-ai/OpenVoice, MIT: the converter behind `audio.voice_convert`; used here only through that op and its consent rules.
- **Gemini speech generation docs**, https://aistudio.google.com/docs/speech-generation, unstated (facts only): 24 kHz mono 16-bit output, which sets the resample and bandwidth notes.
- **MiniMax T2A v2 API reference**, https://platform.minimax.io/docs/api-reference/speech-t2a-http.md, unstated (facts only): word-level subtitle timing and pause markup that seed the pause check.
- **faster-whisper**, https://github.com/SYSTRAN/faster-whisper, MIT: the research's ASR round-trip method (WER thresholds, word timestamps); not installed.
- **SpeechBrain spkrec-ecapa-voxceleb**, https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb, Apache-2.0 weights, VoxCeleb data terms unstated: the speaker-similarity method of `render-box-speech-recognition-detail`; in the open image.
- **UTMOSv2**, https://github.com/sarulab-speech/UTMOSv2, MIT: take ranking by predicted naturalness; not installed.
- **Montreal Forced Aligner**, https://github.com/MontrealCorpusTools/Montreal-Forced-Aligner, MIT code, `english_mfa` model CC BY 4.0 with non-commercial corpora in its training: phone timing; not installed.
- **THEval**, https://arxiv.org/html/2511.04520, unstated (facts only): SyncNet's LSE scores track human ratings poorly, so no single sync score gates alone.
- **Fish Speech**, https://github.com/fishaudio/fish-speech, custom community and research licences (not permissive): learned only the idea of inline direction tags and a revise-one-line loop; nothing installed or copied.
