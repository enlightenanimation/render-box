# Lip sync: what Render Box does today, and what is not available yet

Making a mouth follow a line: on footage, on a still, on a 3D face, on a drawn puppet. And measuring it.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `video.lip_sync` (GPU, MuseTalk 1.5; about 32 s per input second) | `video`, `audio` (required); `trim` (false keeps the rest of the shot, silent); `max_frames` 1 to 1,800 (default 600) | Mouth drawn at 256 px (soft over about 500 px face width); smears past 45 degrees, under a hand or a beard; soft teeth on dark faces; largest face only; no quality or strength control |
| `face.from_audio` (GPU, Audio2Face-3D v3.0, NVIDIA Open Model License) | `audio` (required, at most 120 s); `identity` Claire, James, Mark; `fps` 60 or 30; `emotion` key file over ten emotions; `seed` | One engine under a vendor licence; three fixed speaking styles; no visemes for limited animation |
| `face.readback` (CPU, MediaPipe) | `video` (required); `audio`; `track` with `track_offset`; `max_frames` 24 to 1,800 (default 600) | Its sync figure is mouth opening against loudness, so closed-mouth sounds and whispers measure badly; one face |
| `video.portrait_animate` | `motion: lips` carries only a filmed performer's lips | No sound-only drive |
| `audio.adr`, `audio.dialogue_time` | replace and place lines | Sound only |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **Rhubarb Lip Sync** (MIT / bundled permissive acoustic model): Mouth shapes A to F plus G, H, X on a timeline, for puppets and limited animation; CPU, no model download. Proposed as: new `face.visemes`. Size: 0.05 GB. Spec `05-face-visemes-rhubarb`.
- **LAM Audio2Expression** (Apache-2.0 / Apache-2.0; encoder wav2vec2-base-960h Apache-2.0 (read)): A second face-from-audio engine under Apache, 52 ARKit curves, streaming. Proposed as: extend `face.from_audio` (`engine: a2f \| lam`). Size: 0.41 GB. Spec `16-face-from-audio-lam`.
- **JoyVASA** (MIT / MIT; encoder chinese-hubert-base MIT (read)): Sound to LivePortrait motion: a still speaks with head movement and no driving clip. Proposed as: extend `video.portrait_animate` (`driving` may be audio). Size: 0.41 + 0.38 GB. Spec `joyvasa`.
- **Ampixa talkinghead** (Apache-2.0 / Apache-2.0): Small Apache talking head. Proposed as: watch. Size: 0.17 GB. Spec `talkinghead`.

Found and licence-clear, with no spec written yet:

- **Lip Sync and ARKit Blendshape Helper (Blender extensions)** (GPL-3.0-or-later; small): Viseme keying and ARKit shape-key set-up inside Blender. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### bytedance/LatentSync/README.md (Apache-2.0 code; weights OpenRAIL++, 9.64 GB in all, the U-Net alone 5.07 GB)

- Inputs must be prepared: video resampled to 25 fps, audio to 16 000 Hz mono. Version 1.6 works at 512x512 on the face and fixes the blur of 1.5.
- Two dials: `inference_steps` 20 to 50 (quality against time), `guidance_scale` 1.0 to 3.0 (higher follows the audio more closely but can jitter or distort). Start 20 and 1.5; raise guidance only when the judge says sync is weak.
- Verdict: **fails the 2 GB screen** and its weights are not under an open-source licence. Keep the input rules and the two-dial habit; do not add the model. Our row is `video.lip_sync` (MuseTalk 1.5).
- Maps to: `ffmpeg.run` (resample to 25 fps and 16 kHz before `video.lip_sync`), `audio.line_check` (judge: words and onset frames).
- Loop: write source, render, judge, change one dial.
- Does not transfer: its training configuration.

### TMElyralab/MuseTalk/README.md (MIT)

- A mouth-region model: edits a 256x256 face region, audio through whisper-tiny, 30 fps or more on an older data-centre GPU; version 1.5 improves clarity and identity. It changes only the mouth area, so the head motion must already be in the video.
- Use: the fast first choice for re-voicing a consenting person's existing footage; LatentSync when the mouth needs more detail.
- Already ours: `video.lip_sync` runs MuseTalk 1.5 (params `video`, `audio`, `max_frames`, `trim`). Weights MIT; the 1.5 U-Net is 3.40 GB, above the 2 GB screen, an exception already taken.
- Maps to: `video.lip_sync`, then `audio.line_check`.
- Loop: render, judge.
- Does not transfer: its real-time streaming mode.

### DanielSWolf/rhubarb-lip-sync/README.adoc (MIT by its licence file, which also lists the licences of bundled third-party parts)

- Mouth shapes for drawn and 3D characters: six basic (A closed for P, B, M; B slightly open with teeth for most consonants and EE; C open for EH, AE; D wide for AA; E slightly rounded for AO, ER; F puckered for UW, OW, W) and three optional (G teeth on lip for F, V; H tongue up for long L; X idle). C is the in-between from A or B to D; E from C or D to F: those sequences must look smooth.
- Recognizer: `pocketSphinx` for English, `phonetic` for any other language. Output as TSV, XML or JSON of time and shape.
- Maps to: `sandbox.run` (the tool; not in an image yet) → shape keys or sprite swaps keyed in `blender.render` or `web.capture` → `face.readback` (the check that a 3D or drawn face moves with its line). For a 3D head with ARKit shapes, `face.from_audio` already exists; Rhubarb is the route for drawn mouths.
- Loop: write source (the cue file is source), render, judge.
- Does not transfer: the After Effects and Moho exporters.

### https://www.youtube.com/watch?v=6MN6eui4zpE (YouTube standard licence: cite, copy nothing)

Automatic mouth shapes from audio in Blender, and what still needs a hand. ThreeDee, 120k views.
- Export the voice as WAV at the project's frame rate (24 there).
- The Rhubarb add-on needs one saved pose for each mouth shape plus a rest pose, stored as pose-library entries on the face controls; put the face controls in one bone group so they are selected together.
- Assign each pose to its mouth-shape slot, choose the sound file and start frame, and bake onto the face bones.
- Then one manual pass on the jaw: with the sound in the sequencer, key the jaw open on the loud syllables. The bake alone looks mechanical.
- A character with shape keys needs control bones driving them, so poses can be stored.
Operations: `audio.transcribe` (word times), `blender.render`; for filmed faces `video.lip_sync`.
Agent loop: **write source**, **judge** (mouth closed on m, b and p within one frame of the sound).
Does not transfer: the add-on itself until its licence is read.

Not verified: the add-on's panel and property names were not checked. Treat them as leads to look up, not as names to type.
