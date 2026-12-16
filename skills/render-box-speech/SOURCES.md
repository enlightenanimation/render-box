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

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.

- **bytedance/LatentSync/README.md (Apache-2.0 code; weights OpenRAIL++, 9.64 GB in all, the U-Net alone 5.07 GB)**, https://github.com/bytedance/LatentSync: notes in `lane-lip-sync.md`.
- **TMElyralab/MuseTalk/README.md (MIT)**, https://github.com/TMElyralab/MuseTalk: notes in `lane-lip-sync.md`.
- **DanielSWolf/rhubarb-lip-sync/README.adoc (MIT by its licence file, which also lists the licences of bundled third-party parts)**, https://github.com/DanielSWolf/rhubarb-lip-sync: notes in `lane-lip-sync.md`.
- **https://www.youtube.com/watch?v=6MN6eui4zpE (YouTube standard licence: cite, copy nothing)**: notes in `lane-lip-sync.md`.
- **legostin/smashcut/skills/studio-voice-processing/SKILL.md (MIT)**, https://github.com/legostin/smashcut: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **sickn33/agentic-awesome-skills ffmpeg-lufs-voiceover-mastering (MIT)**, https://github.com/sickn33/agentic-awesome-skills: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **damionrashford/media-os ffmpeg-audio-filter (MIT)**, https://github.com/damionrashford/media-os: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **damionrashford/media-os ffmpeg-audio-fx (MIT)**, https://github.com/damionrashford/media-os: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **damionrashford/media-os media-denoise-ai (MIT)**, https://github.com/damionrashford/media-os: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **bitwize-music-studio/claude-ai-music-skills mix-engineer (CC0-1.0)**, https://github.com/bitwize-music-studio/claude-ai-music-skills: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **damionrashford/media-os media-demucs (MIT)**, https://github.com/damionrashford/media-os: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **damionrashford/media-os workflow-podcast-pipeline (MIT)**, https://github.com/damionrashford/media-os: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **Rafnuss/bird-audio-editing-skill (MIT)**, https://github.com/Rafnuss/bird-audio-editing-skill: notes in `lane-voice-cleanup-and-audio-fx.md`.
- **mphinance/alpha-skills audio-production (MIT)**, https://github.com/mphinance/alpha-skills: notes in `lane-voice-cleanup-and-audio-fx.md`.
