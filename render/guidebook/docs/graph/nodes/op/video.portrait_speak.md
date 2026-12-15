# video.portrait_speak

Render Box operation · `op:video.portrait_speak`

Makes one still or painted face speak a recorded line from the sound alone, with no driving clip: Ampixa talkinghead's full tier (Apache-2.0 code and weights, 0.25 GB, pulled onto the machine on the first call), a small student of Ditto...

- Source: ops.py (OPS['video.portrait_speak'])
- Status: waiting for a proven image
- State: world_derived
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: video.portrait_speak, 照片开口说话

## Guidance

Makes one still or painted face speak a recorded line from the sound alone, with no driving clip: Ampixa talkinghead's full tier (Apache-2.0 code and weights, 0.25 GB, pulled onto the machine on the first call), a small student of Ditto (Apache-2.0) on LivePortrait's networks (MIT), with MediaPipe's face landmarker; it loads no InsightFace model. Use it only with the right to the face and the voice; read the render-box-identity skill first. source is the still (.png, .jpg or .webp; one face from the front with its mouth closed works best; profiles, very small faces and heavy brushwork may fail NO_FACE); audio is a PCM .wav of 0.5 to 120 s of one voice (English and Nepali are what its publisher tested); consent is the render.consent.v1 .json record: project, document, disclosure, face_rights (the person pictured agrees, or the picture is an artwork of no living person), voice_rights and non_deceptive all exactly true, and inputs holding the sha256 of this source and this audio. Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any model loads. head_motion (0 still to 1.5 lively, default 1) and seed (default 1) shape the head's movement; the same inputs and seed are meant to give the same video. Writes out/speaking.mp4 (25 frames a second, the line's sound in it) and out/report.json. The file's comment tag says AI-generated, which is a label and not a watermark: say so when you publish. Nothing here scores the result: read the mouth against the sound with face.readback and the face against the still with video.face_match. With a filmed performance to copy, use video.portrait_animate; for a 3D or drawn head, face.from_audio. Fails WEIGHTS_NOT_MIRRORED:talkinghead until the weight set is mirrored. Untimed and unseen until a real machine runs it. This image's default video is H.264 (x264) with AAC in MP4. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a still face speaking from sound alone. Not for filmed faces: use video.lip_sync.

## Choice

- Best for: a still face speaking from sound alone
- Not for: filmed faces
- Instead: `video.lip_sync`
- Costs: cpu on g4, l4, start 45.0 s, 12.0 s per input_second (estimate), 8 GiB VRAM
- Limits: Without it the call is refused CONSENT_REQUIRED or CONSENT_MISMATCH before any model loads; wall 1800 s
- Model: Ampixa talkinghead
- Evidence (best_for, row): ops.py OPS['video.portrait_speak'] guidance
- Evidence (costs, estimate): design estimate, not a live call: the model's full tier was never run here on any machine; its publisher measures only its real-time tier, at 25 frames a second
- Evidence (limits, row): ops.py OPS['video.portrait_speak'] params and guidance
- Evidence (instead, row): ops.py OPS['video.lip_sync'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Hosted

Not for making a talking character when a hosted generator is available: one still made to speak talks without turning and reads as fake. Use instead: `skills/render-box-natural-talking-head/SKILL.md`.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row video.portrait_speak: writes out/report.json
- uses [MP4](../format/mp4.md) (`format:mp4`): ops.py row video.portrait_speak: writes out/speaking.mp4
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): ops.py row video.portrait_speak: its guidance names MediaPipe

## Linked from

- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-identity](../skill/render-box-identity.md) (`skill:render-box-identity`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Ditto: Motion-Space Diffusion for Controllable Realtime Talking Head Synthesis](https://arxiv.org/abs/2411.19509) · Reviewed 2026-12-13 · video.portrait_speak drives a still face from sound with Ampixa talkinghead, a distilled student of Ditto. Secure the right to the face and the voice.
  **Limit** · The paper describes the teacher. The call runs a smaller student that its publisher scores slightly lower on lip sync and tested on English and Nepali only. Read the result back with face.readback.
