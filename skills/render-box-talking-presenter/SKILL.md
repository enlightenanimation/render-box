---
name: render-box-talking-presenter
description: Make a piece where one presenter talks to the lens - a founder explaining a product, a host reading a script in a designed voice, a filmed take cleaned, tightened and captioned, a recorded presenter in a second language with the mouth following, a still portrait that performs a line, or a 3D or drawn mascot that presents - with one face and one voice start to end and the words exactly the script's. Use it for "a 60-second founder video", "make this portrait say the line", "tighten my take and caption it", "a mascot that presents the update". Not for several characters acting, or a cut of other footage where the speaker is only heard.
---

# Talking presenter

Use it when one person or character speaks to the viewer. Send several characters acting to `render-box-scene-with-people`, and a cut made mostly of other footage with the speaker as voice only to `render-box-social-short-with-captions`.

## What done looks like

- One face and one voice, start to end: `video.face_match` worst still above 0.363 and `audio.speaker_match` above 0.25 on every 3 s window, when the presenter is filmed.
- The words are the script's: `audio.line_check` passes; caption timing comes from `audio.transcribe` word times.
- The mouth follows the sound: `face.readback` lag within 1 frame, or the `video.lip_sync` report without a warning.
- The cut is tight: no pause over about half a second, and a visual change (cut, punch-in or insert) every few seconds. Speech at -14 LUFS with true peak at or under -1 dBTP for social.
- Consent is held for the face and the voice; the piece is published as altered when either was changed; no real person is made to say what they did not say.

## Define the look first

1. **The presenter's kind:** a filmed person, a still portrait made to perform, a built 3D figure, or a 2D puppet.
2. **The script,** as lines of at most two sentences. Mark the hook (the first 5 s state the topic and leave a question open) and mark where inserts cover the speaker.
3. **The frame size,** before anything is made: 9:16 keeps the face in the upper middle and leaves the lower third for captions.
4. **The style:** one style of the grid; the footage styles for a filmed person, the drawn and 3D styles for a mascot.
5. **The voice:** the presenter's own recording, or a designed voice from `audio.speak`. A dubbed line is spoken by a designed voice or a consented voice actor and brought to the presenter's recorded reference with `audio.voice_convert`, with consent from both.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Footage with VFX, sub-look Synthetic host series: goal: One host says one point to camera in under 20 seconds · look: filmed plate keeps its own grain and light; any changed face matches the plate's grain and colour; no edge shimmer around the changed region; the host is framed chest-up with eyes on the upper third line; captions sit in the lower middle, clear of the face · fixed: what the person supplied (product, logo, footage, words, data) · checks: `face.readback` offset within 1 frame (or cue within 1 frame for sprite mouths); `measure.layout`: captions outside top 14, bottom 35, side 6 per cent; `audio.speaker_match` at or above 0.25 against the approved voice take; then seen: it reads at phone size and nothing looks unfinished · judge at: the first frame of each sentence and frames 1, 120 and 240 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-talking-presenter`; the style file, here `docs/styles/footage-with-vfx.md`; `render-box-blender` (for `blender.preview`); `render-box-identity` (for `audio.speaker_match`); `render-box-speech` (for `face.readback`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with talking presenter"}`; `docs_list {q: "what number passes for talking presenter"}`; `docs_list {q: "what should I do first on talking presenter"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/host.py` · `src/script.txt` · `src/cast.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/host.py", frame_start: 1, frame_end: 360, samples: 8}` as saved in the recipe; it writes frames. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At the first frame of each sentence and frames 1, 120 and 240: `face.readback` offset within 1 frame; `measure.layout`: captions outside top 14, bottom 35, side 6 percent; `audio.speaker_match` 0.25 or more against the approved take. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change. Pass the line's transcript to `face.readback`: its closure hit rate says whether the lips close on p, b and m, which holds for a whisper where the loudness measure does not.
**Ladder.** 1 script and voice take, check: the take is approved; speaker match 0.25 or more · 2 grey host with jaw only, check: the jaw opens on every stressed syllable · 3 full face curves or mouth sprites, blinks (lookup), check: readback within 1 frame; a blink every 2 to 6 s · 4 framing, light and the style pass (lookup), check: eyes on the upper third; the face reads at phone size · 5 captions and inserts (lookup), check: captions in the safe area · 6 mix and checks (lookup), check: the mix passes its profile; readback still within 1 frame. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **generator first**. Best for an invented presenter: generate the whole performance (head turns, eyes, shoulders, hands) speaking the line. Not for a still portrait with animated lips, which reads as fake, nor for a real person without consent: lip-sync operations only repair words on footage that already moves. Hosted route: character sheet > presenter shot speaking the line (video from references) > voice alignment > lip-sync repair only where words drift > captions in code. Chain: [render-box-natural-talking-head](../render-box-natural-talking-head/SKILL.md).

## Steps

1. **Script and voice.** `audio.speak` from the direction file (takes, a seed, a preset voice or a design in words), or the person's own recording through `audio.clean`. Check with `audio.line_check`; branch the takes.
2. **Hold a designed voice to one timbre.** Convert every line to one approved reference take with `audio.voice_convert` (a target with 3 s or more of speech). Read the timing report and listen.
3. **The face,** by kind:
   - *Filmed:* cut the take at pauses read from the transcript, with `media.concat` clips that carry in and out times.
   - *New line on a filmed take:* two routes. Light: `video.lip_sync`, mouth drawn at 256 px, in the image, measured speed; use it when the face is under about 500 px wide (a medium shot) and to try lines. Sharp: `video.lip_sync.sharp`, mouth drawn at 512 px, for a close-up where the light take's report is clean but teeth and lips look soft; its 4.7 GiB of weights are pulled on the first call (an engine without them answers `WEIGHTS_NOT_MIRRORED:latentsync-1.6`: stay on the light route), it runs on a hosted GPU worker only, and its speed is not yet measured. Try the line on the light route first; on the sharp one read `join_flicker` (about 1 is steady) and, with a transcript, `closure`. Both need the consent of the person shown and of the voice.
   - *Soft face after the light route:* `video.face_restore {video, consent}` restores the face on every frame of the clip and reports sharpness and flicker; it needs the same consent record, it is refused `WEIGHTS_NOT_MIRRORED` until its weights are pinned and mirrored, and no real run has measured it. Never restore one still and call the shot done.
   - *Still portrait:* film a driving performance that starts on a face at rest, then `video.portrait_animate`; read its identity, expression and flicker figures.
   - *3D figure:* `face.from_audio` curves on a `human.build` head, then `blender.render`.
   - *2D puppet:* `face.from_audio` into `puppet.render`. The mouth opens by amount: map jaw-open to three sprites (closed under 0.08, half under 0.3, open above) and hold each at least two frames. Named mouth cues can come from the `rhubarb` program in a `sandbox.run` script.
4. **Liveliness.** After the mouth: blinks every 2 to 6 s and before each line, eyes leading the head by 2 to 4 frames, a small nod on stressed words, a 4 s breath cycle. Without these a correct mouth still looks dead.
5. **Tighten.** An edit list in the world goes to `media.concat`; punch-ins are `ffmpeg.run` crops (a slow push, or a 10 to 20 percent jump on a new idea). Check `measure.cuts` against the list.
6. **Captions and inserts.** A page reads the transcript's word times; `web.snapshot` at key moments, then `web.capture` once. `measure.layout` keeps text inside the safe band.
7. **Sound.** For a generated or cloned voice, mark the dialogue stem first with `audio.watermark {audio, message}` (16 bits pointing at the project's record; the call reads it back as written and as MP3). Then `mix.build` (dialogue, music ducked under speech), then `sound.measure`, and read the delivered file with `audio.watermark {mode: "read"}`.
8. **Close.** Face and voice matches across the whole piece, `media.verify`, the consent record and the altered label saved with it.

A worked source-only world for the smallest version is in `examples/common/grid/talking-presenter/` (written from reading, not run).

## Add complexity in this order

1. A clean filmed take with captions.
2. Tightening and punch-ins.
3. Inserts over the speaker.
4. A designed voice.
5. A still portrait performing.
6. A replaced line or a second language.

## Sub-kinds

- **Founder to camera:** steps 1, 3 (filmed), 5 to 8.
- **Explainer host:** a designed voice and a 3D figure or puppet.
- **Dubbed presenter:** a converted voice and `video.lip_sync`.
- **Portrait performing a line:** `video.portrait_animate` with a filmed driving clip.
- **3D host:** a `human.build` figure; a supplied head needs face shapes first.
- **Mascot puppet:** `puppet.render`. On Anime, Toon and cel and 2D cut-out, change the mouth no more often than every 2 frames and show a shape 1 to 2 frames before its sound; `face.readback` is unreliable there, so check mouth changes against the transcript's word starts.
- **Screen recording with a corner presenter:** the presenter is an inset; see `render-box-app-and-website-demo`.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | A 3D host from text: voice, curves, render, captions. | nothing |
| Toon and cel (`toon-and-cel`) | core | Mascot host; hold curves on twos. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | The cheapest presenter: puppet, visemes, captions, all on CPU after the voice. | nothing |
| Flat vector (`flat-vector`) | core | Flat avatar host for explainers. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | Filmed or still-portrait presenter; consent for face and voice. | mouth drawn at 256 px on the light route (512 px on `video.lip_sync.sharp`, unmeasured); no sound-driven portrait; no voice clone inside the engine |
| Anime (`anime`) | works | Virtual-host look; three mouth shapes are enough. | no anime figure base |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Two-state mouth from loudness. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | As stylized 3D with painted textures. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-out host with replacement mouths. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Doodle host over a whiteboard explainer. | nothing |
| Motion graphics (`motion-graphics`) | works | Voice with graphics; the presenter is a small corner avatar or absent. | nothing |
| Pixel art (`pixel-art`) | works | Pixel host with two or three mouth frames. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Filmed presenter with an archive treatment. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | A host in close-up shows every weakness; use footage instead. | built figures do not hold a photoreal close-up |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | A painted portrait that speaks. | the portrait model is trained on human faces; painted faces may not be found |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | An engraved portrait with a hinged jaw. | nothing |
| Kinetic typography (`kinetic-typography`) | rare | Voice only; the words are the picture. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Treatment over a filmed presenter. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Treatment over a filmed presenter. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Graded filmed presenter. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Cable news sub-look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Use the hologram sub-look as overlay graphics. | nothing |

No fit: Isometric and miniature, Abstract 3D motion design, Glass and liquid gloss, Shader and generative, Plotter and geometric line art, Splat and scanned reality.

## Sound

One clean voice (denoise, de-ess, level riding), a quiet bed 18 to 22 dB under it or none, almost no effects; -16 streaming, -14 social.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| One face | `video.face_match` | worst still above 0.363 |
| One voice | `audio.speaker_match` | above 0.25 on every 3 s window |
| Words | `audio.line_check` | pass |
| Mouth with sound | `face.readback` | lag within 1 frame |
| Pauses | the transcript's word gaps | none over about 0.5 s |
| Loudness | `sound.measure` | -14 LUFS, true peak at or under -1 dBTP |

The sync figure follows loudness and reads low on a whispered line: watch that take with its sound. The engine marks nothing as altered; the label is the publisher's duty.

## Label the delivered file

Sign the finished file last, with `media.credentials` (mode sign), after the final transcode, loudness pass and crop: any later byte change breaks the hash. Pass the brand's own PEM chain (signer first, its CA above; a self-signed signer is refused) and key, and name how it was made: `source_type` trainedAlgorithmicMedia when a generative model made the face or voice, compositeWithTrainedAlgorithmicMedia when such a part sits in filmed footage, digitalCapture for an untouched camera take. Check: out/credentials.json says intact true and names the signer you expect; read the delivered copy back with mode read after upload or hand-off, and treat intact false as a changed file. Pitfalls: a platform that re-encodes on upload strips or breaks the credential, so keep the signed master; signingCredential.untrusted only means the reader's trust list lacks the brand's root, not damage; the credential labels the file and does not survive a screenshot.

## Marking the finished still
- Last step, after every check has passed and the pixels are final: `image.watermark {image, payload}` puts an invisible TrustMark mark in the still. `payload` is up to 8 letters, digits, `-` or `_` (a release or project code); `payload_bits` (up to 61 zeros and ones) carries a hash prefix that points at a record you keep. Ship `out/marked.png` (or `format: jpeg`), not the input.
- Read `out/watermark.json`: `survives` should list `as_written`, `jpeg_75` and `half_size`, and `psnr_db` should be above 40. A flat, empty picture carries the mark weakly: if `jpeg_75` is missing, raise `strength` to 1.3 and mark again from the unmarked file, never mark a marked file twice.
- Any later edit (crop, text, grade) can break the mark: edit first, mark last. A crop that keeps most of the picture still reads; a picture more than twice as long as it is wide is marked only in its centre square, so keep that square when cropping.
- To check a copy that came back from a platform, `image.watermark_read {image}`: `found` true with the same `payload`. `found` false means not read, not proof it was never marked.
- The mark holds 61 bits and no signature: it says which record a picture came from, not who signed it.
## Not available yet

- A typed script in a real person's own voice.
- A still that performs from sound alone, with no driving clip.
- Face shapes for a supplied or stylized 3D head; mouth sprites picked by named cue in the puppet operation.
- A lip-sync score independent of loudness, a measured run of `video.face_restore`, a measured speed for the sharp 512 px route, and an invisible watermark written by the engine.

## A presenter from one still and one voice sample

When there is no filmed presenter, two operations make one from a person's own still and voice, each with its consent record (the `render-box-identity` skill shows the record): `audio.voice_clone` speaks the script in the person's voice from a 5.5 to 30 s sample, a paragraph at a time, and `video.portrait_speak` makes the still speak each line. Check every line before you cut: `audio.line_check` for the words, `audio.speaker_match` for the voice, `face.readback` for the mouth. Neither operation has run on a real machine yet.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).

## Echoing room (audio.clean method wpe)

A take recorded in an echoing room: run `audio.clean` with method wpe first (wpe_taps 20 to 30 for a long room) and then a second call with deepfilternet3 or ffmpeg_afftdn for the noise; WPE removes late reverberation, never noise, and one channel takes a little of the room away (about 1 to 2 dB of late energy on a 0.6 s room), not all of it. Check by ear on the pauses after phrases. Source: https://github.com/fgnt/nara_wpe (MIT).

## A thin or phone-quality voice (audio.restore)
`audio.restore {audio, input_rate, denoise}` gives a band-limited or noisy speech take back as full-band 48 kHz speech with LavaSR v2 (Apache-2.0, 57 MB, CPU). Set `input_rate` to the band the take truly carries, not its file rate: 8000 for a phone call, 16000 for most voice notes, archive interviews and TTS, 22050 or 24000 for a dull podcast. Read `out/restore.json`: `high_band_gain_db` must be positive (the call fails under 3 dB); then run `audio.transcribe` on the input and on `out/restored.wav` and keep the restore only when the words match. The output is mono, 48 kHz and exactly the input's length, so it replaces the take on a timeline. Best for: phone or Zoom interviews, archive voices and thin TTS lines cut beside studio speech. Not for: music or effects, steady room noise on a full-band take (`audio.clean`), or changing whose voice it is.
