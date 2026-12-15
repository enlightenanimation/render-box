---
name: render-box-scene-with-people
description: Make a directed scene with one or more people in it - a two-person dialogue, a figure who walks through a set and reacts, a small crowd behind a hero, a filmed take with one line replaced and the mouth following, or a cleared performer's face standing in for a stand-in's - with each person the same in every shot, each line heard back as written, and bodies that stand on the ground. Use it for "two characters talk across a table", "she walks in, sees it and stops", "replace this line and fix the mouth", "fill the street behind him". Not for one person talking to the lens, a vertical cut of existing footage, or a set with nobody in it.
---

# Scene with people

Use it when people act in a scene. Send one person talking to the lens to `render-box-talking-presenter`, a vertical cut of existing footage to `render-box-social-short-with-captions`, a figure shown for its own sake to `render-box-character-showcase-and-turnaround`, and a walk or run cycle to `render-box-rigged-character-and-motion-cycle`.

## What done looks like

- Every person is the same person in every shot: `video.face_match` median at or above 0.363 against the approved still for filmed or generated faces, and one figure file per character for 3D.
- Every line is heard back as written (`audio.line_check`), by the same voice (`audio.voice_consistency`), and the mouth moves with it: `face.readback` lag within 1 frame.
- Bodies stand on the ground: `measure.motion` skate, penetration and jerk inside the retarget report's limits.
- Hands have five fingers and stay inside joint ranges in every key frame, looked at on a sheet. On filmed or generated footage run `video.hand_check` on the shot; if it lists stills to look at, run `video.hand_repair` on the whole shot (never repair one still) and read `hand_check_after` and `flicker.steady` in its report.
- A consent record exists for every real face or voice used, and the published file is labelled as altered when a real person's face or voice was changed.

## Define the look first

1. **The route for each person,** because the route fixes the tools: a built figure (`human.build`; the 3D and toon styles), a drawn puppet (`puppet.render`; the 2D styles), or a filmed person (the footage styles).
2. **One line per shot:** who, where, lens, what they do, what they say.
3. **The style:** one style of the grid, applied to figures and set together. Never restyle people after the picture is lit.
4. **From the person:** the script, and a consent record for every real face or voice. A real person's voice comes only through `audio.voice_convert` from a consented recording of a performer; other voices are designed with `audio.speak`.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Photoreal 3D, sub-look Dialogue two-shot: goal: Two people exchange two lines and the second one's answer lands · look: soft key from one side with visible falloff on the face; skin shows subsurface warmth at the ears, not plastic; depth of field holds both eyes sharp; both figures stay on their own side of frame across the cut; the listener blinks and shifts once while the other speaks · fixed: what the person supplied (product, logo, footage, words, data) · checks: `face.readback` offset within 1 frame for each speaker; `measure.cuts`: each cut within 2 frames of a line start; `sound.measure`: dialogue at -16 LUFS within 1; then seen: it reads at phone size and nothing looks unfinished · judge at: each cut and the first frame of each line (frames 1 and 240 always) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-scene-with-people`; the style file, here `docs/styles/photoreal-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-identity` (for `video.face_swap`); `render-box-sound-synthesis` (for `sound.measure`); `render-box-speech` (for `face.readback`); `render-box-vision-measure` (for `measure.cuts`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with scene with people"}`; `docs_list {q: "what number passes for scene with people"}`; `docs_list {q: "what should I do first on scene with people"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/scene.py` · `src/script.txt` · `src/cast.json` · `src/shots.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/scene.py", frame_start: 1, frame_end: 240, samples: 8}` as saved in the recipe; it writes frames. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At each cut and the first frame of each line (frames 1 and 240 always): `face.readback` offset within 1 frame for each speaker; `measure.cuts`: each cut within 2 frames of a line start; `sound.measure`: dialogue at -16 LUFS within 1. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change. For a two-shot or a group, `video.people_track` follows up to eight people at once with hands and feet, an id each (`video.pose_track` reads one). Before a hero frame with a visible hand is approved, run `video.hand_check` with `expect_hands`; a still it reports as `implausible` or `not_read` is a wrong hand until looked at.
**Ladder.** 1 grey figures, two cameras, timed lines as beeps, check: eyelines and screen direction hold across cuts · 2 real voices and blocking poses, check: poses read in silhouette; line times fixed · 3 face curves and blinks (lookup), check: readback within 1 frame; a blink every 2 to 6 s · 4 hands, cloth and hair (lookup), check: no finger, cloth or hair passes through a body · 5 lights, materials and the style pass (lookup), check: faces readable at phone size · 6 mix and checks (lookup), check: dialogue at -16 LUFS within 1. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **generator first**. Best for people who act, move and speak: generate the performance with head, body and hands from the character sheet. Not for a crowd that must be counted, exact choreography or a real person without consent: use built 3D figures or filmed footage. Hosted route: character sheet > performance shot (video from references, speech in the prompt) > voice alignment > cut. Chain: [render-box-natural-talking-head](../render-box-natural-talking-head/SKILL.md).

## Steps

1. **Cast.** Write `cast/<who>.json` (body, proportions, clothes) and build with `human.build`. Look at the figure's turnaround on an `image.sheet`. One branch per character; body or outfit variants as items of one call.
2. **Voice.** A direction file of lines (text, direction, voice or design, seed) goes to `audio.direct`, or `audio.speak` with 1 to 8 takes; then `audio.line_check` and `audio.dialogue_time` for word error and turn timing. Keep approved takes and resend only a changed line.
3. **Face.** The approved take goes to `face.from_audio` (an identity, 30 or 60 fps, an emotion key file), which writes 52 face curves for a `human.build` head. Check with `face.readback`: lag and correlation.
4. **Body.** From a path and marks: `motion.match`, then `motion.retarget`. From a filmed reference: `video.mocap` (one person, whole body, still camera, at most 10 s) or `video.pose_track` (up to 300 s, no fingers). Read `measure.motion` and the refusal names (`MOCAP_FOOT_SLIDE_HIGH` and the rest). On a stylized figure, scale root travel by leg length and lock the feet.
5. **Clothes.** Only after the body motion is approved: one loose layer (cape, skirt, coat tail, scarf) gets Blender's Cloth modifier in the `blender.render` script. Start from a rest pose with arms away from the body, hold 50 settle frames, blend into the action over 10 to 20 frames; collide against a slightly fattened low-polygon copy of the body and pin the waistband or collar with a vertex group. Tight or layered clothing stays skinned to the body: `mesh.skin_transfer` gives it the body's weights (check `max_edge_jump` and `parts_without_match` in its `transfer.json`).
6. **Hands and props.** Fingers come from a small pose set (relaxed, fist, point, grip, flat), never from capture. A held prop is constrained to the hand for the span, then baked.
7. **Previs and light.** `previs.render` for blocking, then `blender.preview` and `blender.render`. Look at a frame sheet for hands and eyelines; branch the lens and the light.
8. **Filmed people (footage styles only).** Cut at shot changes first and send only the shot being changed. `video.face_replace` takes a donor clip and a matte from `video.segment`; `video.lip_sync` fits a mouth to a new line; `video.portrait_animate` moves a still from a driving clip. With no filmed donor, `video.face_swap` puts a person's own face (one clear picture) on the whole shot, never on one still: read the `render-box-identity` skill first, hold the consent record of that person and of the person in the clip, and read `identity.median_cosine_after` and `flicker.steady` in its report. Keep replaced regions inside the face and off the hairline (the mattes are hard-edged), and keep a re-voiced face under about 500 px wide or frame wider. Read each report's own checks and warnings.
9. **Sound and mix.** `sound.cues` for footsteps and room, `mix.build`, one `ffmpeg.run` to lay the mix under the picture.
10. **Close.** `world_perf_check` on the timeline, `video.face_match` across shots, `media.verify`; save the label and the consent record with the film.

A worked source-only world for the smallest version is in `examples/common/grid/scene-with-people/` (written from reading, not run).

## Add complexity in this order

1. One figure standing and speaking.
2. A second figure and turn timing.
3. Walking.
4. Hands that hold something.
5. A filmed plate with a replaced line.
6. A face replacement.

Each step adds one check.

## Sub-kinds
- **Dialogue two-shot:** steps 1 to 4, 7, 9.
- **Walk and react:** the body step carries it; the reaction is a held pose and a face key.
- **Crowd background:** `crowd.run` behind a hero figure.
- **Dubbed line on footage:** `video.lip_sync` and the mix only.
- **Stand-in face replacement:** `video.face_replace` with a donor clip, never a still for a close-up.
- **Drawn puppet scene:** `puppet.render`; anime mouths use three shapes (closed, half, open) on twos or threes, taken from the jaw-open curve at thresholds 0.15 and 0.45.
- **Matte painting with people:** `matte.render` behind the figures.

On Toon and cel, Anime, and Paper and stop-motion, hold bodies on twos with a Stepped Interpolation F-curve modifier after retarget; fast actions return to ones.

## Styles it meets
| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | The strongest route: built figures, curves and retargeted motion all exist today. | nothing |
| Toon and cel (`toon-and-cel`) | core | Hold face curves on twos so mouths read as drawn. | no stepped mouth shapes; ARKit curves are smooth |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | `puppet.render` reads the same face and body files as the 3D figures. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | Donor-plate replacement, lip sync and matching on real takes; consent on every person. | no learned face swapper passes the licence gate; no hand repair |
| Photoreal 3D (`photoreal-3d`) | works | Keep shots medium or wide; hands need a look on every key frame. | MakeHuman figures read as game characters in close-up; no skin or hair at film quality |
| Anime (`anime`) | works | Limited mouth shapes suit the style; figure proportions are the gap. | no anime-proportioned figure; MakeHuman faces need a restyle |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Decimate the figure; skip face curves or use two mouth states. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | People are small; body motion matters, faces do not. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | Painted textures on built figures; keep light flat. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | `matte.render` already places people in painted layers. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-out people on twos or threes; replacement mouths. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Puppet with redrawn outlines per held frame. | no line boil on puppets |
| Flat vector (`flat-vector`) | works | Simple-shape characters; visemes beat blendshapes here. | nothing |
| Pixel art (`pixel-art`) | works | Render small, clean to pixels; two mouth frames. | no sprite-sheet operation |
| Limited palette and noir (`limited-palette-and-noir`) | works | Silhouette and hard key hide figure detail; good fit for MakeHuman. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Treatment over filmed or rendered people. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Works as near-still illustrated figures with small moves. | nothing |
| Motion graphics (`motion-graphics`) | rare | People appear as icons or silhouettes only. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | A glass figure as an art piece; no dialogue. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A treatment over a finished scene. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Stick or contour figures drawn from pose landmarks. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | A treatment over a finished scene. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A built figure placed inside a scanned room. | no animated person splat |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | People are footage; the style is the frame around them. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Keep people at mid distance; the machines carry the look. | suits and armour on a built figure are hand-fitted |

No fit: Kinetic typography, Abstract 3D motion design, Shader and generative.

## Sound
Directed voices on one clock, room tone, foley for every contact, light score; -27 film or -16 streaming.

## Numbers that hold
| Check | Tool | Limit |
| --- | --- | --- |
| Same person across shots | `video.face_match` | median at or above 0.363 |
| Line as written, same voice | `audio.line_check`, `audio.voice_consistency` | pass |
| Mouth with voice | `face.readback` | lag within 1 frame |
| Feet and ground | `measure.motion` | inside the retarget report's limits |
| Cloth | a look at the settle frames and a fast move | settled before frame 1; no cloth inside the body |

A face score is a casting and continuity measure, never proof of identity or of consent.

## Label the delivered file
Sign the finished file last, with `media.credentials` (mode sign), after the final transcode, loudness pass and crop: any later byte change breaks the hash. Pass the brand's own PEM chain (signer first, its CA above; a self-signed signer is refused) and key, and name how it was made: `source_type` trainedAlgorithmicMedia when a generative model made the face or voice, compositeWithTrainedAlgorithmicMedia when such a part sits in filmed footage, digitalCapture for an untouched camera take. Check: out/credentials.json says intact true and names the signer you expect; read the delivered copy back with mode read after upload or hand-off, and treat intact false as a changed file. Pitfalls: a platform that re-encodes on upload strips or breaks the credential, so keep the signed master; signingCredential.untrusted only means the reader's trust list lacks the brand's root, not damage; the credential labels the file and does not survive a screenshot.

## Marking the finished still
- Last step, after every check has passed and the pixels are final: `image.watermark {image, payload}` puts an invisible TrustMark mark in the still. `payload` is up to 8 letters, digits, `-` or `_` (a release or project code); `payload_bits` (up to 61 zeros and ones) carries a hash prefix that points at a record you keep. Ship `out/marked.png` (or `format: jpeg`), not the input.
- Read `out/watermark.json`: `survives` should list `as_written`, `jpeg_75` and `half_size`, and `psnr_db` should be above 40. A flat, empty picture carries the mark weakly: if `jpeg_75` is missing, raise `strength` to 1.3 and mark again from the unmarked file, never mark a marked file twice.
- Any later edit (crop, text, grade) can break the mark: edit first, mark last. A crop that keeps most of the picture still reads; a picture more than twice as long as it is wide is marked only in its centre square, so keep that square when cropping.
- To check a copy that came back from a platform, `image.watermark_read {image}`: `found` true with the same `payload`. `found` false means not read, not proof it was never marked.
- The mark holds 61 bits and no signature: it says which record a picture came from, not who signed it.
## Not available yet
- A rig and face shapes for a supplied character (stylized, anime, creature): only `human.build` heads carry the 52 shapes. Ask for a rigged model.
- A count of fingers (the hand check fits five and cannot see a sixth), a repair of a hand the landmarker never finds, and fingers from capture.
- Named mouth cues for drawn or swapped mouths, soft-edged mattes for hair, point tracks for added clothing on a filmed person.
- Garments made from patterns, a contact solver for tight or layered cloth, and hair that collides with cloth.
- A learned face swapper and a text-to-speech copy of a real voice: neither is offered.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the script and `look.md` · check: the target is written first, for example a two-person dialogue with eyelines that match across the cut; `world_files` lists every path the recipe names · search: "scene with people", "scene with people"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: set, light and lens in `look.md` · search: "define the look", "dialogue scene"
3. **Figures** · ops `human.build` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each figure stands on its mark · search: "figure", "human"
4. **Performance** · ops `puppet.render`, `video.pose_track` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: poses follow the beats · search: "performance", "pose"
5. **Lay out the parts on trunk** · ops `sound.measure` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `puppet.render`, `video.pose_track` · world `world_branch {world_id, name}` per part: `set`, `figures`, `faces` · check: `set` writes `scene/set.py` (the set); `figures` writes `scene/figures.json` (figures and marks); `faces` writes `scene/faces.json` (faces and lines); each passes its own check alone · search: "dialogue", "eyeline"
7. **Assemble by merge** · ops `sound.measure` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge figures"
8. **Branch and compare** · ops `puppet.render`, `video.pose_track` · world `world_branch {world_id, name}` per alternative (two blockings), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "blocking"
9. **Verify** · ops `measure.motion`, `measure.cuts` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `sound.measure` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "scene with people delivery", "delivery"
### Assemble by merge
Merge set, then figures, then faces. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: marks are trunk's; else `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two blockings) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
