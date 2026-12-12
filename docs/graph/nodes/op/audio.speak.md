# audio.speak

Render Box operation · `op:audio.speak`

Performs written lines in a synthetic voice, to a direction, with Qwen3-TTS 1.7B (Apache-2.0), on a GPU machine (a G4, then an L4).

- Source: ops.py (OPS['audio.speak'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: TTS, audio.speak, speech synthesis, synthetic narration, text to speech, 语音合成
- 'tts' also names, in rank order: `method:elevenlabs-tts`

## Guidance

Performs written lines in a synthetic voice, to a direction, with Qwen3-TTS 1.7B (Apache-2.0), on a GPU machine (a G4, then an L4). script is a .json input: {"lines": [{"text", "direction", "voice" or "design", "seed"}]}, 1 to 20 lines of up to 1,000 characters. direction says how the line is played ("furious, barely holding it together"); voice is a preset (aiden, dylan, eric, ono_anna, ryan, serena, sohee, uncle_fu, vivian); design describes a new voice in words ("an old sea captain, low and gravelly") instead. takes (1 to 8, default 1) performs each line again with the next seed, so pick by ear (at most 63 takes a call). Writes out/line_NN_take_NN.wav (48 kHz, mono, 24-bit; the model works at 24 kHz, so nothing is above 12 kHz) and out/report.json (seeds and seconds). Keep the takes you approve: to fix one line send only that line. A designed voice differs a little from line to line; audio.voice_convert brings lines to one reference. Nothing checks the words: read each take back with audio.transcribe. No real person's voice is copied. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Linked from

- [Text-to-speech generation with config kept out of the skill](../method/elevenlabs-tts.md) (`method:elevenlabs-tts`) uses this
- [Audio8 TTS Realistic 0.6B](../model/edge0--audio8-tts-realistic-0.6b.md) (`model:edge0/audio8-tts-realistic-0.6b`) alternative to this
- [PiVo 1.4M TTS](../model/empero-ai--pivo-1.4m.md) (`model:empero-ai/pivo-1.4m`) alternative to this
- [Fish Audio Drama 3](../model/fishaudio--drama-3.md) (`model:fishaudio/drama-3`) alternative to this
- [Phonon](../model/gradium--phonon.md) (`model:gradium/phonon`) alternative to this
- [Kokoro-82M](../model/hexgrad--kokoro-82m.md) (`model:hexgrad/kokoro-82m`) alternative to this
- [IndexTTS-2 (MLX fp16)](../model/mlx-community--indextts-2-fp16.md) (`model:mlx-community/indextts-2-fp16`) alternative to this
- [VoxCPM2](../model/openbmb--voxcpm2.md) (`model:openbmb/voxcpm2`) alternative to this
- [ElevenLabs](../project/elevenlabs.md) (`project:elevenlabs`) alternative to this
- [CosyVoice](../repo/funaudiollm--cosyvoice.md) (`repo:funaudiollm/cosyvoice`) alternative to this
- [Kokoro](../repo/hexgrad--kokoro.md) (`repo:hexgrad/kokoro`) alternative to this
- [IndexTTS](../repo/index-tts--index-tts.md) (`repo:index-tts/index-tts`) alternative to this
- [Qwen3-TTS](../repo/qwenlm--qwen3-tts.md) (`repo:qwenlm/qwen3-tts`) alternative to this
- [Chatterbox TTS](../repo/resemble-ai--chatterbox.md) (`repo:resemble-ai/chatterbox`) alternative to this
- [SoulX-Podcast](../repo/soul-ailab--soulx-podcast.md) (`repo:soul-ailab/soulx-podcast`) alternative to this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
- [Kokoro](../tool/kokoro.md) (`tool:kokoro`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Qwen3-TTS](https://arxiv.org/pdf/2601.15621) · Reviewed 2026-12-12 · audio.speak performs a script using a preset voice or a voice description. The research paper measures first-packet latency at different concurrency levels.
  **Limit** · The hosted route requires an eligible GPU worker. Measure delivery of the complete file separately. This operation has no reference-voice input.
