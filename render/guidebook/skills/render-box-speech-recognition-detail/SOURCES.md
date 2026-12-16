# Sources: render-box-speech-recognition-detail

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest and build checks and from `docs/ml-models.md`.

- Silero VAD, https://github.com/snakers4/silero-vad, MIT: `load_silero_vad`, `get_speech_timestamps(..., return_seconds=True)`, 16 kHz input.
- onnx-asr, https://github.com/istupakov/onnx-asr, MIT: `load_model`, `recognize`, `with_timestamps`.
- Parakeet TDT 0.6B v3 as int8 ONNX, https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx, CC-BY-4.0 (attribution required): the weights.
- SpeechBrain, https://speechbrain.github.io, Apache-2.0, and its ECAPA speaker model https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb, Apache-2.0 (training data terms not stated on the card): `EncoderClassifier`, `encode_batch`, the 192-number embedding.
- whisper.cpp, https://github.com/ggml-org/whisper.cpp, MIT, with the `ggml-small` model, MIT: what `audio.transcribe` runs.
- soundfile, https://github.com/bastibe/python-soundfile, BSD-3-Clause: `sf.read`.
