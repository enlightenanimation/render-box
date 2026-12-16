# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Re-voicing a tight close-up: the mouth is drawn at 256 px and looks soft past about 500 px of face width. Frame wider or restore the face after.
- Judging sync on a whispered line by the number: the measure follows loudness and reads low on whispers. Watch that take with its sound.
- Starting the driving clip mid-expression: every move is measured from its first frame. Cut it to start on a face at rest.
- Leaving pauses and filler in: tutorials cut a six-minute take to about three and a half before anything else. Cut on transcript word gaps first. Source: https://www.youtube.com/watch?v=X_2gjhfJqrg
- Holding one static frame: slow pushes and quick punch-ins on a new idea keep a talking head watchable without inserts. Source: https://www.youtube.com/watch?v=y7GoUICupVM
- Letting a designed voice drift between lines: convert every line to one approved reference take.
- Assuming the engine marks altered speech: it adds no watermark; the caller must label and mark.

## Common failures and their fixes

- Soft mouth in a close-up. Fix: frame wider, or restore the face region after the sync.
- The still portrait's identity drops on a head turn. Fix: lower `strength`, use `motion: expression`.
- A designed voice changes between lines. Fix: convert every line to one approved reference take.
- Dead air and filler. Fix: cut on transcript word gaps, then listen once through.
- Captions under the app's interface. Fix: keep them in the middle band and check with `measure.layout`.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From heygen-com/skills/heygen-video/SKILL.md (MIT).**
- A frame check runs before every generation, even when the presenter is already chosen: compare the presenter image's aspect with the target (16:9 or 9:16) and correct the framing first, not after.
- The script is written as a prompt with fixed parts (framing directive, motion words, style block); technical directives stay in English even when the speech is another language.
- Delivery: the file and one line (duration, presenter), not a dump of fields.
- Maps to: `measure.layout` on the portrait before the paid step; our planning step; `media.evidence` for delivery.
- Loop: define the look, then judge before spending.
- Does not transfer: the hosted presenter service and its identifiers.

**From digitalsamba/claude-code-video-toolkit/docker/runpod-sadtalker/README.md (MIT wrapper; SadTalker's own licence is mixed, checked in ).**
- The call form of an open still-photo presenter: one image, one audio file, `still_mode` (less head movement), `enhancer` (a face restorer on the output), `preprocess: crop`.
- Port the form, not the model: our presenter operation takes the same four inputs.
- Maps to: `video.portrait_animate` (a still performs a filmed performance) and `video.lip_sync` (a filmed face says a new line) already cover this; a still plus audio alone has no row yet.
- Loop: write source, render.
- Does not transfer: SadTalker itself until its weights licence is cleared.

**From digitalsamba/claude-code-video-toolkit/docker/modal-soulx/README.md (MIT wrapper; SoulX-FlashHead stated Apache-2.0).**
- Measured facts about an Apache presenter model: weights 14.7 GB; first call compiles for about 600 s and again for each new resolution; legal resolutions differ by variant and nothing validates them; peak about 17.5 GB of GPU memory at 640x640.
- Verdict for our screen (about 2 GB, 300 s): **fails both**. Record it as measured-out, so nobody re-tests it.
- Lesson that transfers: pin one resolution per warm machine; validate the resolution ourselves before the call.
- Loop: look up.

**From fal-ai-community/skills/skills/ugc/SKILL.md (MIT).**
- Direct-to-camera pieces: usually 9:16; 6 to 15 s for a hook, 15 to 45 s for an advertisement.
- Build the script as short spoken beats, not polished copy; first beat is one concrete tension, problem, result or curiosity gap. Inputs to settle first: exact script or bullets, runtime, crop.
- Maps to: our planning step; `audio.speak` (one line a beat in `script.lines`, so one beat is redone alone), then `audio.voice_convert` to the consenting person's reference.
- Loop: define the look.
- Does not transfer: its hosted model names.
- Content Credentials bind to the exact bytes: sign after the last transcode or crop, keep the signed master, and re-read the handed-off copy, because a platform re-encode breaks or strips them. Source: C2PA specification and the c2pa-python README (https://github.com/contentauth/c2pa-python).
- Mark last: measured on a 1280x720 picture with the publisher's ONNX models, the mark costs about 48 dB PSNR and reads back after a JPEG at quality 75 and at half size; any edit after marking can break it, so mark the final pixels once.
- Mark a generated or cloned voice with `audio.watermark` on the voice stem before the mix, and read the delivered file back with mode read: music laid over afterwards is not what it was trained on. (Source: AudioSeal's README and paper, 14 Dec 2026; not yet run here.)
