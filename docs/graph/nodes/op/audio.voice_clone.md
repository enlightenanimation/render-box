# audio.voice_clone

Render Box operation · `op:audio.voice_clone`

Clones a voice: speaks new English text in a consenting person's own voice from a short sample, with Chatterbox Nano (Resemble AI, MIT code and weights, 1.94 GB, pulled onto the machine on the first call and never in the image).

- Source: ops.py (OPS['audio.voice_clone'])
- Status: waiting for a proven image
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: audio.voice_clone, 克隆说话人声音

## Guidance

Clones a voice: speaks new English text in a consenting person's own voice from a short sample, with Chatterbox Nano (Resemble AI, MIT code and weights, 1.94 GB, pulled onto the machine on the first call and never in the image). Use it only for the person's own voice with their permission; read the render-box-identity skill first. text is a .txt of 1 to 600 characters (send a longer script a paragraph at a time; [laugh], [cough] and [chuckle] are the model's own tags); voice is a PCM .wav of 5.5 to 30 s of that one voice, clean, no music; consent is the render.consent.v1 .json record: project, document (where the signed permission is kept), disclosure, voice_owner, script_rights and non_deceptive all exactly true, and inputs holding the sha256 of this voice and this text, so a record cannot be reused for another sample. Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any model loads. temperature (0.05 to 2, default 0.8) and seed (default 0) are the model's draw. Writes out/voice.wav (mono, 16-bit, the model's own rate) and out/report.json (hashes, the consent record's hash, the watermark reading and the checks to run). Every take carries the model's inaudible Perth watermark; the call reads it back and delivers nothing when it is missing, so keep the mark and label the published piece as machine-made. Nothing here scores the take: compare it to the sample with audio.speaker_match (0.25 or above on every window) and hear the words back with audio.line_check. To keep a recorded performance's timing and change only the voice, use audio.voice_convert. Fails WEIGHTS_NOT_MIRRORED:chatterbox-nano until the weight set is mirrored. Untimed and unheard until a real machine runs it. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for new text in a consenting person's voice from a sample. Not for changing the voice of an existing performance: use audio.voice_convert.

## Choice

- Best for: new text in a consenting person's voice from a sample
- Not for: changing the voice of an existing performance
- Instead: `audio.voice_convert`
- Costs: cpu on g4, l4, start 45.0 s, 0.4 s per output_second (estimate), 8 GiB VRAM
- Limits: txt of 1 to 600 characters (send a longer script a paragraph at a time; Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any model loads; wall 1800 s
- Model: Chatterbox Nano
- Evidence (best_for, row): ops.py OPS['audio.voice_clone'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the publisher's page gives about 3 times faster than real time on 8 CPU cores; the model was never run here, and the first cal
- Evidence (limits, row): ops.py OPS['audio.voice_clone'] params and guidance
- Evidence (instead, row): ops.py OPS['audio.voice_convert'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row audio.voice_clone: writes out/report.json
- uses [WAV audio](../format/wav.md) (`format:wav`): ops.py row audio.voice_clone: writes out/voice.wav

## Linked from

- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Chatterbox (Resemble AI)](https://github.com/resemble-ai/chatterbox) · Reviewed 2026-12-13 · audio.voice_clone runs the repository's Nano model through its own loader on a short voice sample. Obtain the documented consent of the voice's owner and keep the watermark.
  **Limit** · The repository has no paper; its page gives the speed and the watermark's survival as the publisher's own claims. The call reads the watermark back but scores neither likeness nor words: run audio.speaker_match and audio.line_check.
