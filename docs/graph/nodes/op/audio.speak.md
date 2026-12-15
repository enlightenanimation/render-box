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

Performs written lines in a synthetic voice, to a direction, with Qwen3-TTS 1.7B (Apache-2.0), on a GPU machine (a G4, then an L4). script is a .json input: {"lines": [{"text", "direction", "voice" or "design", "seed"}]}, 1 to 20 lines of up to 1,000 characters. direction says how the line is played ("furious, barely holding it together"); voice is a preset (aiden, dylan, eric, ono_anna, ryan, serena, sohee, uncle_fu, vivian); design describes a new voice in words ("an old sea captain, low and gravelly") instead. takes (1 to 8, default 1) performs each line again with the next seed, so pick by ear (at most 63 takes a call). Writes out/line_NN_take_NN.wav (48 kHz, mono, 24-bit; the model works at 24 kHz, so nothing is above 12 kHz) and out/report.json (seeds and seconds). Keep the takes you approve: to fix one line send only that line. A designed voice differs a little from line to line; audio.voice_convert brings lines to one reference. Nothing checks the words: read each take back with audio.transcribe. No real person's voice is copied. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for synthetic voices performing lines from text. Not for a real person's own voice: use audio.voice_clone.

## Choice

- Best for: synthetic voices performing lines from text
- Not for: a real person's own voice
- Instead: `audio.voice_clone`
- Costs: cpu on g4, l4, start 45.0 s, 10.0 s per output_second (measured), 6 GiB VRAM
- Limits: [{"text", "direction", "voice" or "design", "seed"}]}, 1 to 20 lines of up to 1,000 characters; takes (1 to 8, default 1) performs each line again with the next seed, so pick by ear (at most 63 takes a call); wall 1800 s
- Model: Qwen3-TTS 1.7B
- Evidence (best_for, row): ops.py OPS['audio.speak'] guidance
- Evidence (costs, farm): live 12-01 on one L4 (with 3XL's 16 vCPU): two lines in two voices, 9.5 s of speech in 92 s, most of it the two models' first load; a CPU machine took 152 s for
- Evidence (limits, row): ops.py OPS['audio.speak'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.voice_clone'] guidance
- Empty for want of evidence: practitioner_link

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
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-speech](../skill/render-box-speech.md) (`skill:render-box-speech`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animatic](../skill/render-studio-animatic.md) (`skill:render-studio-animatic`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-mix](../skill/render-studio-mix.md) (`skill:render-studio-mix`) uses this
- [render-studio-script](../skill/render-studio-script.md) (`skill:render-studio-script`) uses this
- [render-studio-voice](../skill/render-studio-voice.md) (`skill:render-studio-voice`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Whiteboard explainer](../style/hand-drawn-sketch-and-doodle--whiteboard-explainer.md) (`style:hand-drawn-sketch-and-doodle/whiteboard-explainer`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Kokoro](../tool/kokoro.md) (`tool:kokoro`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Qwen3-TTS](https://arxiv.org/pdf/2601.15621) · Reviewed 2026-12-12 · audio.speak performs a script using a preset voice or a voice description. The research paper measures first-packet latency at different concurrency levels.
  **Limit** · The hosted route requires an eligible GPU worker. Measure delivery of the complete file separately. This operation has no reference-voice input.
