# audio.isolate_voice

Render Box operation · `op:audio.isolate_voice`

Pulls the speech out of a recording, away from music, crowd, traffic and room noise, with Inworld's voice isolator (voice-isolator-v1, Apache-2.0 code and weights, 0.26 GB pulled on demand), on CPU.

- Source: ops.py (OPS['audio.isolate_voice'])
- Status: waiting for a proven image
- State: files
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: audio.isolate_voice, speech from music, voice isolation, 人声提取
- 'voice isolation' also names, in rank order: `repo:inworld-ai/voice-isolator`

## Guidance

Pulls the speech out of a recording, away from music, crowd, traffic and room noise, with Inworld's voice isolator (voice-isolator-v1, Apache-2.0 code and weights, 0.26 GB pulled on demand), on CPU. audio is any sound or video FFmpeg reads, up to 600 s; it is decoded to 48 kHz stereo and the model hears its mono sum. Writes out/voice.wav (24-bit mono, 48 kHz), out/background.wav (24-bit stereo, the input less the voice, so the two add back up to the input exactly) and out/isolate.json: input_rms_db, voice_rms_db, background_rms_db and voice_share_db. A voice under -60 dBFS fails the call as no voice found. It keeps the speaker's own timbre; overlapping speakers stay together in voice. Best for interviews, talking heads and street recordings where music or a crowd sits under the speech, before audio.transcribe or a remix of the background. Not for a song's sung vocal (use audio.separate stems vocals, trained on music) or steady hiss and hum alone (audio.clean is lighter). The weights are not in the image: a machine pulls them the first time, and a service that has not mirrored them answers WEIGHTS_NOT_MIRRORED:inworld-voice-isolator. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: files. A file selected for reuse as a source asset is taken whole, never merged. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for speech pulled away from music, crowd and street noise. Not for light room noise on a clean take: use audio.clean.

## Choice

- Best for: speech pulled away from music, crowd and street noise
- Not for: light room noise on a clean take
- Instead: `audio.clean`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per input_second (estimate)
- Limits: wall 3600 s
- Evidence (best_for, row): ops.py OPS['audio.isolate_voice'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['audio.isolate_voice'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.clean'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.isolate_voice: writes out/isolate.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.isolate_voice: writes out/voice.wav
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): ops.py row audio.isolate_voice: its guidance names ffmpeg
- uses [inworld-voice-isolation](../tool/inworld-voice-isolation.md) (`tool:inworld-voice-isolation`): ops.py row audio.isolate_voice: its guidance names Inworld

## Linked from

- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [inworld-voice-isolation](../tool/inworld-voice-isolation.md) (`tool:inworld-voice-isolation`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Inworld Voice Isolator README](https://github.com/inworld-ai/voice-isolator) · Reviewed 2026-12-14 · audio.isolate_voice: two 48 kHz models, offline and realtime; not a speaker selector or restoration model; voice plus background reconstructs the input; restoration planned for v2
  **Limit** · Input up to 600 s; the model hears the mono sum of the input.
- [Introducing Voice Isolator](https://inworld.ai/blog/introducing-voice-isolator) · Reviewed 2026-12-14 · audio.isolate_voice: keeps timbre, breaths and laughter; removes chatter, music and transients; vendor VIBE scores; start with a recording you know well
  **Limit** · Input up to 600 s; the model hears the mono sum of the input.
- [Offline FP32 CPU: bundled demo exhausts 32 GiB on Windows](https://github.com/inworld-ai/voice-isolator/issues/5) · Reviewed 2026-12-14 · audio.isolate_voice: a user's report of the offline CPU model running out of 32 GiB memory
  **Limit** · Input up to 600 s; the model hears the mono sum of the input.
