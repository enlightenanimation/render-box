# Sources: render-studio-voice

Every sentence in this skill is our own. Nothing below was copied; each line says what was learned and under what terms.

- Gemini speech generation docs, https://aistudio.google.com/docs/speech-generation, Google API terms (hosted service docs, no open licence): verbatim text plus a per-turn style field, inline vocal tags, capitals for stress, at most two prebuilt speakers a request, 24 kHz mono output, and the advice to keep fixed traits in the voice choice rather than the style.
- Gemini API pricing, https://aistudio.google.com/docs/pricing, Google API terms: 25 audio tokens a second and the per-token price that makes eight takes of a short line cost under a cent (prices change; quote before spending).
- MiniMax T2A v2 reference, https://platform.minimax.cn/docs/api-reference/speech-t2a-http.md, MiniMax API terms: the second engine's single emotion label per call, pause markup and word-level timing output.
- whisper.cpp, https://github.com/ggml-org/whisper.cpp, MIT: the engine's `audio.transcribe` (small model), whose word times the checks read.
- librosa, https://github.com/librosa/librosa, ISC: pYIN pitch tracking, available in the open image's ml venv as a cross-check of take_check.py's YIN.
- SpeechBrain ECAPA speaker model, https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb, Apache-2.0 weights trained on VoxCeleb (data terms need review): speaker consistency by embedding; installed in the hosted image, where `audio.speaker_match` runs it.
- UTMOSv2, https://github.com/sarulab-speech/UTMOSv2, MIT code, weight terms unverified: ranking takes of one line by predicted naturalness; not installed yet.
- Kokoro-82M, https://huggingface.co/hexgrad/Kokoro-82M, Apache-2.0: a CPU voice for scratch dialogue; not installed yet.
- Qwen3-TTS, https://github.com/QwenLM/Qwen3-TTS, Apache-2.0: voices designed from a written description and acted from an instruction; GPU, not installed.
- Fish Speech, https://github.com/fishaudio/fish-speech, Fish Audio Community License (not on our permissive list): only the idea of direction as inline tags plus a direct-and-revise loop; no text, code or weights used.
- Excluded for licence: emotion2vec (custom licence), audEERING dimensional emotion model (CC BY-NC-SA 4.0).
