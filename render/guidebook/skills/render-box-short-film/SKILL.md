---
name: render-box-short-film
description: Make a short animated film of 20 to 90 seconds (or a channel pilot of 2 to 5 minutes) - story, previs, board and animatic, one look frame, animation, final frames, sound, cut and a vertical cut-down. Use it for "a 30-second animated short about a robot who finds a plant", "turn this script into a short film", "a pilot episode for my animation channel", "animate this scene with two characters and sound", "a one minute mood piece with no dialogue". Not for one shot with no story, a film cut to a song or a film that sells something.
---

# Short film

Use it when a story is the point. Send one shot with no story to `render-box-scene-with-people` or `render-box-environment-and-diorama`, a film cut to a song to `render-box-music-video`, and a film that sells something to `render-box-product-ad`. This skill is the plan; `render-studio` and its stage skills carry each stage in depth, and `render-box-cinematic-short` runs a dialogue scene as a team on one world.

## What done looks like

- One film of 20 to 90 seconds (a channel pilot: 2 to 5 minutes), 16:9 at 1920x1080 and 24 fps, H.264 with stereo sound, plus a vertical 9:16 cut-down of 15 to 30 seconds.
- A board and an animatic that match the final cut.
- Checks passed: every planned cut lands within one frame (`measure.cuts`); the mix is at its profile's level with true peak under -1 dBTP (`mix.build` metrics); no shot shorter than 12 frames unless planned; first and last frames are not black by accident; the look is the same in every shot.

## Define the look first

Write these before any render:

- **Logline** in one sentence, and the single feeling the last shot should leave.
- **Style:** one column of the grid; read its file and copy its "Define the look first" answers into `look.md`.
- **Scope:** one location, one or two characters, 6 to 12 shots. Refuse a larger scope for a first version and say why.
- **Shot list:** for each shot a number, length in frames, framing, action, sound.
- **Sound:** dialogue or none, the music bed, three to six cues. Choose the music before animation, because it sets timing.
- **From the person:** script or premise, any character or brand references, voices if they must be specific.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Stylized 3D, sub-look Feature-animation character look: goal: A 60-second short in Stylized 3D: one character, one place, one change · look: palette: 4 to 6 hues and an accent; Camera and format: 35 to 85 mm, slightly high; Motion: smooth, eased, 24 fps; Exaggerate proportions, bevel every edge, use gradient ramps in place of photo textures, warm key and sky-blue fill; Palette: one colour script: a swatch row per scene, built from the sheet's palette · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.cuts` finds every planned hard cut within 2 frames; `mix.build` passes the film profile (-27 LUFS); every material uses a palette hue within delta E 5; then seen: it reads at phone size and nothing looks unfinished · judge at: every planned cut and the midpoint of each shot (frames 1 and 720 always) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-short-film`; the style file, here `docs/styles/stylized-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-cinematic-short` (for `mix.build`); `render-box-cutout-inpaint` (for `video.hand_check`, `video.hand_repair`); `render-box-vision-measure` (for `measure.cuts`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with short film"}`; `docs_list {q: "what number passes for short film"}`; `docs_list {q: "what should I do first on short film"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/film.py` · `src/shots.json` · `src/script.txt`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/film.py", frame_start: 1, frame_end: 720, samples: 8}` as saved in the recipe; it writes frames of the grey cut. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At every planned cut and the midpoint of each shot (frames 1 and 720 always): `measure.cuts`: every planned hard cut within 2 frames; `mix.build` passes the film profile at -27 LUFS; every material within delta E 5 of a palette hue. On a filmed or generated shot with a visible hand, run `video.hand_check`; if it lists stills to look at, run `video.hand_repair` on the whole shot (never repair one still) and read `hand_check_after` and `flicker.steady` in its report. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: the story reads from the grey cut alone · 2 one look frame in Stylized 3D, approved before motion, check: palette delta E 5; approved before motion · 3 a second character and dialogue (lookup), check: lines sync; eyelines hold · 4 a score written to the cut with `score.from_cuts` (lookup), check: score cues land on their cuts within 2 frames · 5 a rim light and a painted backdrop (lookup), check: characters separate from the backdrop in every shot. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for characters, performances, plates and shots: generate each shot from the character sheet and its storyboard frame. Not for titles, credits, the cut, the mix or a shot that must hold exact blocking: use the code route (edit, type, Blender previs). Hosted route: character sheet > storyboard frames (image from references) > shots (video from references or first and last frames) > voice > music > cut, type and mix in Render Box. Chain: [render-box-storyboard-from-character-sheet](../render-box-storyboard-from-character-sheet/SKILL.md).

## Steps

1. **Story.** Write the script and shot list as one story source and run `story.compile {story}`. Read its problems list. Cut shots until the film fits its length.
2. **Previs.** Write the set, marks, lenses and lights as a previs scene and run `previs.render {scene, frames}` for each shot. Judge framing, eyelines and screen direction. When a shot does not read, move the camera, not the characters.
3. **Board and animatic.** `board.from_previs`, then join the board frames to scratch sound with `media.concat`. Watch it at speed. Reorder or drop shots now; after this step the cut is locked.
4. **Look frame.** One final-quality still of the hardest shot in the chosen style: `blender.preview`, then `blender.render`, or `web.capture` for 2D looks. Change the look here, never after animation.
5. **Animate.** Blocking in stepped keys, then spline, then secondary motion. Body motion can come from `motion.match` and `motion.retarget`, faces from `face.from_audio`, 2D characters from `puppet.render`. Render low-cost previews of every shot and replace the animatic clips with them.
6. **Final frames.** `blender.render` (or the style's route) per shot, as items of one call where shots are independent; join each with `ffmpeg.run`.
7. **Sound.** The cue sheet with `sound.cues`; music with `score.from_cuts` and `music.render`, or a library track; voices with `audio.speak` or `audio.direct`; then `mix.build`.
8. **Cut and deliver.** `media.concat` the shots, lay the mix under them with `ffmpeg.run`, check with `measure.cuts` and `media.verify`. Make the vertical cut by reframing each shot, never by a blind centre crop.

A worked source-only world for the smallest version is in `examples/common/grid/short-film/` (written from reading, not run).

## Add complexity in this order

1. Story beats that read as board frames.
2. Cameras and timing.
3. Blocking.
4. One look frame.
5. Lighting on every shot.
6. Materials.
7. Secondary motion: hair, cloth.
8. Effects.
9. Sound cues, then music.
10. Grade.

Stop as soon as the brief is met.

## Sub-kinds

- **Silent mood piece:** no dialogue; music and one visual motif carry it; steps 1 to 3 shrink.
- **Dialogue scene:** record or synthesise the voices before animation; `render-box-cinematic-short` and `render-box-speech` cover faces and lip sync. For 2D mouths, Rhubarb Lip Sync runs inside `sandbox.run`.
- **Channel pilot:** build a reusable cast (`human.build`), two or three sets and a title card first; later episodes skip look development.
- **Gag short:** one setup, one payoff, 10 to 20 seconds; the timing of the payoff matters more than polish.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | Scope is the risk: one set, two characters, under 90 seconds; lock the animatic before final frames. | nothing |
| Stylized 3D (`stylized-3d`) | core | The usual indie choice: simple faces avoid the uncanny look and Eevee keeps frame times short. | nothing | (GPU machines only.)
| Toon and cel (`toon-and-cel`) | core | Outline weight and shadow shape must hold across every shot; set them once in a shared file. | no packaged toon shader and outline preset |
| Anime (`anime`) | core | Characters on twos, camera on ones; save impact frames for one or two hits. | face shadow map and on-twos retime are not packaged |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | core | Hold poses on twos at 12 fps and jitter slightly; the handmade feel carries a thin story. | no paper and clay texture kit |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Build a reusable cast and three sets first; every later episode reuses them. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works when the look is set once and shared by every shot. | no vertex-snap and affine-warp shader preset |
| Hand-painted 3D (`hand-painted-3d`) | works | Works when the look is set once and shared by every shot. | brushstroke extension is not in the image |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works when the look is set once and shared by every shot. | no watercolour pigment simulation |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works when the look is set once and shared by every shot. | no line-boil helper |
| Flat vector (`flat-vector`) | works | Works when the look is set once and shared by every shot. | nothing |
| Pixel art (`pixel-art`) | works | Works when the look is set once and shared by every shot. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works when the look is set once and shared by every shot. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works when the look is set once and shared by every shot. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works when the look is set once and shared by every shot. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | Possible as a short mood piece; little demand. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Possible as a short mood piece; little demand. | hatching post-process is not in the image |
| Motion graphics (`motion-graphics`) | rare | Possible as a short mood piece; little demand. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Possible as a short mood piece; little demand. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Possible as a short mood piece; little demand. | no caustics or dispersion preset |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Possible as a short mood piece; little demand. | no dither operation; the pass is hand-written each time |
| Shader and generative (`shader-and-generative`) | rare | Possible as a short mood piece; little demand. | multi-buffer shaders are not supported |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Possible as a short mood piece; little demand. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Possible as a short mood piece; little demand. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Best as a framed section inside a film. | a whole film in this look tires quickly |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Build one kit of parts and reuse it across shots. | long renders for dense scenes |

No fit: Kinetic typography, Plotter and geometric line art.

A toon look on Cycles uses the Toon BSDF with Freestyle lines; on-twos timing is made by holding frames when the shots are joined.

## Sound

Dialogue lane, scored music that follows the cut (`score.from_cuts`), foley and ambience in every shot; film profile -27 LUFS, true peak -2 dBTP; -14 for a web release.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Cuts | `measure.cuts {cuts, tolerance_frames: 1}` | every planned cut within one frame |
| Previs | `previs.render` metrics | lens, framing, line, eyelines, exposure pass |
| Board | `board.from_previs` metrics | every board check passes |
| Mix | `mix.build` metrics | film profile -27 LUFS, true peak at most -2 dBTP; -14 for a web release |
| Shot length | shot list | no shot under 12 frames unless planned |
| Delivery file | `media.verify` | size, frame rate, duration |

## Not available yet

- Building a control rig on a new character mesh by operation; smear-frame and spring-motion extensions; a retimer that re-keys animation on twos.
- Cloth is Blender's own modifier in the scene script; there is no contact solver for tight clothing.
- Matching a rendered element to filmed footage for mixed-media shots beyond what `render-box-vfx-shot-on-footage` lists.
- Blender EEVEE on GPU machines is being built; `blender.render` draws with Cycles today.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the story and `look.md` · check: the target is written first, for example a 60 s film that tells its story with no text; `world_files` lists every path the recipe names · search: "short film", "short film"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: one look frame in `look.md` · search: "define the look", "look frame"
3. **Story and board** · ops `board.from_previs` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the board tells the story · search: "story", "board"
4. **Shots** · ops `blender.render` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each shot renders · search: "shots", "render"
5. **Lay out the parts on trunk** · ops `media.concat` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `blender.render` · world `world_branch {world_id, name}` per part: `shot-01`, `shot-02`, `sound` · check: `shot-01` writes `shots/01.py` (shot 1); `shot-02` writes `shots/02.py` (shot 2); `sound` writes `sound/cues.json` (cues); each passes its own check alone · search: "animated short", "story"
7. **Assemble by merge** · ops `media.concat` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge shots"
8. **Branch and compare** · ops `blender.render` · world `world_branch {world_id, name}` per alternative (two cuts), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "cut"
9. **Verify** · ops `measure.cuts`, `mix.build` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `media.concat` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "short film delivery", "delivery"
### Assemble by merge
Merge shots in cut order, then sound. Type `edit/timeline.json` `timeline` in `world.types.json`: clips merge by id, and two clips overlapping on one exclusive lane is a clash. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the cut is trunk's: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two cuts) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
## A named film stock (color.film_lut, then video.grade)

When the look names a stock (Vision3 250D printed on 2393, Portra 400, Eterna 500), bake it with `color.film_lut` (`stocks`: [negative] or [negative, print]; `input`: the footage's encoding) and apply `out/film.cube` with `video.grade` (`lut`), instead of hand-tuning curves toward a memory of the stock. Grade exposure and white balance first, at the LUT's `exposure` and `kelvin`, not after it. Check: `out/film.json`'s `ramp_largest_fall` is 0 and its `mean_distance_from_identity` is the look's strength; compare two candidate stocks by that number and a still of each, then keep one. Pitfalls: a LUT built for ITU-R BT.709 on log footage crushes it (name the log encoding); a stock LUT
adds no grain, halation or weave (add those after, with `image.film_look`).
