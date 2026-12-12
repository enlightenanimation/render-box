# Voice cloning from speech

Use [voice_clone.py](voice_clone.py) for an approved dub, voice replacement, cross-language timbre transfer
or vocal continuity across takes. OpenVoice V2 transfers the target's tone colour to an existing performance.
The source supplies the words, language and delivery. Record the translated line first for a cross-language dub.
The converter accepts audio, so a text prompt alone cannot provide a reference clone.

Read [the identity skill](SKILL.md) first. Confirm the voice owner's documented permission for the specific
project, the words and the intended use. Confirm the performer's rights and any other affected people's
permission. Never misrepresent who spoke, bypass voice checks or publish without clear disclosure.
The engine adds no watermark.

## Through the render tools

1. Find `audio.voice_convert` and `audio.speaker_match` and read the matching identity skill before
   starting either call. Use the receipt returned by the skill read when the client requires one.
2. Provide dry, single-speaker WAVs. Use 1 to 300 seconds of performance in `source.wav` for this pair
   of calls. The matcher needs a full second. Use at least 3 seconds of detected speech in `target.wav`,
   preferably 10 or more. Remove music and noise first. Get clearance for the exact prepared files.
3. Run `audio.voice_convert` with `{"source":"source.wav","target":"target.wav","tau":0.3,"seed":0}`.
   Confirm the mono 24-bit output has the source sample rate and sample count. Check
   `out/timing.json` for lag and shifted pauses.
4. Pass `out/converted.wav` under the name `converted.wav` and reuse the approved target. Run
   `audio.speaker_match` with `{"subject":"converted.wav","reference":"target.wav"}`.
   Inspect the whole take and each three-second window. SpeechBrain's ECAPA model provides an independent
   comparison. Similarity cannot establish identity or consent.

## From a self-hosted checkout

Use Python 3.11 or later. Run from the checkout root. This first command stays offline and prints an
unsigned template with the two file digests, project and conversion settings.

```sh
python3 skills/render-box-identity/voice_clone.py --project P1 --source take.wav --target reference.wav > rights.json
```

Keep the record private. In `rights.json`, put a local reference to the actual authorization in `document`.
Set `voice_owner`, `performer`, `others` and `disclosure` to true only after confirming those permissions
and the plan to label altered audio. The form records your attestation. It cannot verify the underlying documents.
If a file, project, seed or tau changes, review the new template before proceeding.

Set `RENDER_KEY` for the trusted local engine. Supply `--url` for another approved self-hosted endpoint.
The following command uploads both WAVs, makes two CPU calls with a 300-second wall limit each and creates
a fresh private output directory. Each call can incur costs. A wall limit gives no measured runtime guarantee.

```sh
python3 skills/render-box-identity/voice_clone.py --project P1 --source take.wav --target reference.wav \
  --execute --consent rights.json --out out/voice-review
```

The helper does not send the rights record. The engine can retain inputs, cached audio and sensitive
speaker embeddings. Use an engine with an appropriate access and retention policy. The helper leaves the
embedding files on that engine.

Under `review/`, read `voice.json`, `conversion.json`, `timing.json` and `speaker.json`, then listen to
`altered.wav` beside the original. Exit 2 means hold for a timing error above one frame at 24 fps, a missing
speaker window set or any cosine below 0.25. Exit 0 still requires human review of words, pauses, pronunciation
and identity. Label every use as altered.
