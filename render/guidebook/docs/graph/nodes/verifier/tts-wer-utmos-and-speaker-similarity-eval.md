# TTS eval: WER, UTMOS and speaker similarity

Verifier · `verifier:tts-wer-utmos-and-speaker-similarity-eval`

Scores generated speech three ways: transcribe it and compute word error rate against the text, predict naturalness with UTMOS, and measure speaker similarity to the reference with a WavLM ECAPA-TDNN verifier.

- Source: https://github.com/debpalash/VoiceStudio/blob/c66647814ff2231c1cc3bb41f601afcc373eb1d2/docs/evaluation.md
- Also called: SIM-o, TTS evaluation, UTMOS, WER, speaker similarity
- 'speaker similarity' also names, in rank order: `op:audio.speaker_match`, `verifier:likeness-stage-gates`

## Links

- part of [VoiceStudio](../repo/debpalash--voicestudio.md) (`repo:debpalash/voicestudio`): verifier:tts-wer-utmos-and-speaker-similarity-eval locator names 'debpalash voicestudio'
- verifies [WAV audio](../format/wav.md) (`format:wav`): read in debpalash/voicestudio at 99d8bd7ec8aa: omnivoice/eval/utils.py names 'wav'
