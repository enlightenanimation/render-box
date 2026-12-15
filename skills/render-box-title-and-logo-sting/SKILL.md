---
name: render-box-title-and-logo-sting
description: Animate a supplied logo or a film title into a 3 to 8 second sting - anticipation, one idea move, landing, clean hold - with a sound hit on the landing frame, a transparent version and the final frame as a still. Use it for "animate our logo for the start of our videos", "a 5 second intro with the channel name", "a title card for the film", "a logo reveal with a glitch", "the logo animation with a transparent background". Not for a full kit of intro, outro and transitions, a trailer, or words set to a whole song.
---

# Title and logo sting

Use it when someone wants one short animation of a logo or a title. Send a full kit to `render-box-channel-and-broadcast-package`, a trailer to `render-box-game-trailer-and-store-capsule`, and words set to a whole song or speech to `render-box-audio-visualizer-and-lyric-video` or `render-box-social-short-with-captions`.

## What done looks like

- 3 to 8 seconds, 5 by default; 16:9 at 1920x1080 and 1:1 at 1080x1080, 9:16 on request; 30 frames a second, 60 on request.
- A version on the brand ground, a PNG sequence with transparency, and the final frame as a PNG.
- A sound hit that lands with the main move, and a version without sound.
- Checks passed: the final frame matches the supplied logo in shape and colour; the logo holds clean and still for at least 1 second at the end; it sits inside a 10 percent margin; the landing and the sound hit are within 1 frame; the move lands by 60 percent of the length.

## Define the look first

- **`brand/logo.svg`:** the person's real file. Never redraw the mark from a picture when a vector exists. If only a raster exists, trace it with `svg.trace` and show the trace against the original before going on.
- **`brand/colours.json`:** exact hex values from the file.
- **`plan.json`:** the one idea (see the sub-kinds), the style, the length, four time marks (anticipation start, main move start, landing, hold start), the sound hit time and the ground.
- **From the person:** the logo, brand colours, the font and tagline if any, and where the sting will be used.
- **The idea comes from the mark's own shapes:** a circle can roll or ripple, a letter can draw on, separate parts can assemble.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, sub-look Geometric abstract flat: goal: Reveal a logo from simple shapes in 3 seconds · look: shapes are circles, squares and lines only; 4 colours or fewer; Logo complete by 60% of the length; Hold of 1 s or more; Nothing moves in the hold · fixed: what the person supplied (product, logo, footage, words, data) · checks: hold frame matches the logo (`measure.visual` under 0.02); last second is still; colour count 5 or fewer; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 30, 54, 72 and 90 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-title-and-logo-sting`; the style file, here `docs/styles/flat-vector.md`; `render-box-vision-measure` (for `measure.visual`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with title and logo sting"}`; `docs_list {q: "what number passes for title and logo sting"}`; `docs_list {q: "what should I do first on title and logo sting"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 3}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 30, 54, 72 and 90: `measure.visual` of the hold frame against the logo, max_l2 0.02; the last second is still; 5 colours or fewer. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 flat logo still on the ground colour (the hold frame), check: the hold frame matches the logo under 0.02 · 2 timing blocks: build, landing at 60%, hold, check: the landing sits at 60 percent of the length · 3 main reveal move (lookup), check: one move carries the reveal; the hold is unchanged · 4 secondary accents on the landing (lookup), check: accents end before the hold · 5 material, texture or effect pass, off by the hold (lookup), check: the effect is off by the hold; the hold still matches · 6 sound hit on the landing frame (lookup), check: the hit lands within 1 frame of the landing. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the logo and title must be exact. Not for a generator, which redraws marks: a generated sound effect may suit the hit.

## Steps

1. **Prepare the mark.** Flatten transforms and strokes in the SVG to plain filled paths and split it into named parts (icon, each letter, tagline), one `<g id>` each. Render it with `svg.render` at delivery size as `ref/final.png`: the reference frame.
2. **Storyboard four stills:** start, mid-move, landing, hold. Send them as `web.snapshot` items and tile them with `image.sheet`. Get the person's yes on the idea. If the idea does not read in four stills, try another idea here; do not polish a move that has no idea.
3. **Animate.** A page (`render-box-pages`) with the inline SVG and one seekable timeline: anticipation of 0.3 to 0.5 s (a small counter-move or a gather); the main move of 0.5 to 1 s ending in an overshoot of 3 to 6 percent; a settle of 4 to 6 frames; an accent on the landing (a burst, a glint sweep, a ripple); then the hold. The tagline enters 6 to 10 frames after the landing with a simpler move.
4. **Check the hold.** `web.snapshot` at the hold; compare it with `ref/final.png` using `measure.visual {expect: "same"}`. A difference beyond anti-aliasing means the mark was distorted or an effect is still running: fix it before capturing.
5. **Line-art marks drawn on as strokes:** order the paths first with `vpype` in a `sandbox.run` bash entry (`vpype read mark.svg linemerge linesort reloop write mark-ordered.svg`, with `stat` before and after), so the reveal follows the shape instead of jumping; compare the ordered SVG with the original at the hold with `measure.visual {expect: "same"}`.
6. **Capture** with `web.capture` on the brand ground. For transparency, give the page a transparent ground and send `web.snapshot` with one item per frame time; deliver the PNG sequence.
7. **Sound.** Read the hit time from the landing frame (`at_s = landing_frame / fps`) into `sound.cues`. Build the hit in `sound.design` from four layers: a riser of 0.5 to 1.5 s placed by its end so it peaks on the landing; an attack under 30 ms on the landing frame; a tonal body of 200 to 600 ms in the brand's key; a low sine drop from about 80 to 40 Hz over 300 ms; then a tail that ends before the hold does. Add one chord or a three-note mnemonic with `music.render` if the brand has one. Balance with `mix.build` and lay the WAV under the picture with `ffmpeg.run`.
8. **Deliver** each ratio by laying the page out again (centre the mark, same timings), never by cropping. Run `media.verify` on each file.
9. **Type that zooms or moves in a shader.** When the wordmark is set in a font and the move scales it far (a push-in, a 3D fly-through, a WebGL sting), make the letters a distance-field font with `font.msdf` (`size` 32 to 48, `pxrange` 4, `field: "mtsdf"` when you want an outline or glow) and draw them in the shader from `out/font.png` and `out/font.fnt`, never from a bitmap that blurs. Read `out/font.json`: `draw_back.min_iou` of at least 0.9 at size 32 means every glyph's field matches its outline; keep the drawn size above a quarter of the field's size or the edges break up.

A worked source for the smallest version is in `examples/common/grid/title-and-logo-sting/` (written from reading, not run).

## Add complexity in this order

1. A fade and a scale from 96 to 100 percent into a hold, with the sound hit. This already passes for conservative brands.
2. One idea move on the icon: draw-on, assemble, morph or roll in.
3. A letter stagger for the wordmark, 30 to 50 ms apart.
4. Overshoot and settle.
5. An accent on the landing.
6. A background event (gradient shift, shader ripple, particles) at low contrast.
7. A longer tail and a chord under the hit.
8. Dimensional or lit versions in Blender, only if the brief asks.

## Sub-kinds

- **Draw-on:** outlines draw at constant speed, then fills fade in over 6 frames. Make stroke paths from the outline of each shape. A wordmark set in a font the person sent (not a vector logo) becomes paths with `vendor/opentype.min.js` in the page: `font.getPath(...)` per letter, `toPathData()` into one `<path>` each, then draw on with `stroke-dasharray`.
- **Assemble:** parts fly or rotate in from 100 to 300 px away with a stagger and land together.
- **Morph:** a related shape (a dot, a product silhouette) becomes the icon. It needs matched point counts.
- **Shader reveal:** a noise or distance-field wipe uncovers the mark: `glsl.render` draws the matte and `ffmpeg.run` composites it with `alphamerge`.
- **Glitch reveal:** 6 to 10 frames of slice offsets and channel splits, then clean. Key the effect fully off by the landing.
- **3D object:** the mark imported as curves, extruded 5 to 10 percent of its width, bevelled, with a light sweep (`blender.render`). End on a readable angle.
- **Paper layers:** extrude the paths 1 to 2 mm, space the layers 1 to 3 cm, soft top light, no motion blur, held on twos; `material.synth` gives paper fibre at a normal strength of 0.1 to 0.2; flicker the lamp 2 to 3 percent per held frame.
- **Light and glint:** a soft highlight band crosses the mark over 12 frames after the landing.
- **Film or episode title:** type only; a slow fade or track-out over 2 to 4 s; hold 2 s; style from the film's own sheet.
- **Kinetic wordmark:** a variable font's weight or width resolves into the final form.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Stylized 3D (`stylized-3d`) | core | The store category 3D object: extruded mark, soft light, a bounce or turn into place. | nothing |
| Flat vector (`flat-vector`) | core | The default: the real vector paths draw on, assemble or morph, then hold clean. | no SVG flattening tool; no morph helper |
| Motion graphics (`motion-graphics`) | core | Store categories corporate and abstract: shapes gather into the mark with a hit. | no transitions in the library |
| Kinetic typography (`kinetic-typography`) | core | Wordmarks and film titles: letters resolve into the final setting. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | core | Store category glitch: six to ten frames of break-up, then clean. | no shader post pass over a clip |
| Photoreal 3D (`photoreal-3d`) | works | The mark as a real object in metal, glass or stone with a light sweep. | nothing |
| Toon and cel (`toon-and-cel`) | works | Cartoon channel idents with squash and stretch. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Game studio idents: the mark built from voxels or with PS1 wobble. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Ink or watercolour spreading to reveal the mark is a common template look. | no watercolour bleed mattes in the library |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-paper letters assembling on twos. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Scribble draw-on that resolves into the clean mark. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Soft bodies or particles forming the mark. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | A glass mark with caustics; current trend for tech brands. | nothing |
| Pixel art (`pixel-art`) | works | Game idents: the mark drawn on a small grid, appearing pixel by pixel. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | The mark resolving out of a dither or glyph field. | nothing |
| Shader and generative (`shader-and-generative`) | works | Noise or distance-field reveals; the mark should be a distance field inside the shader. | `glsl.render` takes no texture, so the mark cannot enter the shader |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Construction lines draw, then the mark is left. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Film-leader and old-studio idents; store category grunge. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | A title set into or over a filmed plate. | nothing |
| Anime (`anime`) | rare | Impact frames and speed lines around a title card. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | The mark as a small building or diorama. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare outside film titles. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Heritage brands. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | A mascot walks in and presents the logo. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | Film title cards in two tones. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Uncommon. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Network ident sub-look, 3 to 5 seconds. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | 3 to 5 seconds; accent lights on the last beat. | nothing |

## Sound

One designed gesture of 3 to 6 seconds: riser, hit on the logo frame, tail; peak control matters more than loudness, true peak -1 dBTP. Leave 100 ms of silence before the first sound, keep the hit 6 to 8 dB above the riser and nothing louder after it, and keep one key for every sting of the brand.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Hold frame equals the logo | `measure.visual` against `ref/final.png` | `expect: "same"` |
| Hit on the landing | `audio.measure {start_s, end_s}` over 60 ms at the landing time | the file's highest short-term level is there |
| Peak | `sound.measure {max_true_peak_dbtp: -1}` | at or under -1 dBTP |
| Hold | frame times in `plan.json` | at least 1 s, clean and still |
| Delivery files | `media.verify` | size, frame rate and duration as asked |

## Not available yet

- A video file with an alpha channel (ProRes 4444): `media.transcode` has no pixel-format parameter. Deliver the PNG sequence.
- Tools that reduce any SVG to plain filled paths, boolean path operations, morphing between unrelated shapes and path-length readers: do this work in the page's own script or by hand in the SVG.
- Ready-made shader transitions: `glsl.render` takes one shader and no input textures.
- Stretching a sound to a fixed length without changing its pitch: `sound.resample` changes pitch with length, so move the landing to fit the sound instead.

Flat-vector marks that reshape into each other go through `svg.morph` (shapes pair by size, rings start where they
lie closest, so nothing twists): give it the two SVG states, `frames` and `ease`, then lay `out/morph.mp4` into the
edit. `out/flat_from.svg` is the same mark flattened to plain straight-edged paths with transforms applied.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the logo and `look.md` · check: the target is written first, for example a 5 s sting with a clean hold; `world_files` lists every path the recipe names · search: "logo sting", "logo sting"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: motion idea in `look.md` · search: "define the look", "sting"
3. **Trace the logo** · ops `svg.trace` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the logo traces clean · search: "trace logo", "vector"
4. **Animate** · ops `svg.morph`, `web.capture` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the landing holds clean · search: "animate logo", "landing"
5. **Lay out the parts on trunk** · ops `ffmpeg.run` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `svg.morph`, `web.capture` · world `world_branch {world_id, name}` per part: `logo`, `motion`, `sound` · check: `logo` writes `sting/logo.json` (the logo); `motion` writes `sting/motion.json` (the move); `sound` writes `sting/sound.json` (the hit); each passes its own check alone · search: "title", "animation"
7. **Assemble by merge** · ops `ffmpeg.run` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge motion"
8. **Branch and compare** · ops `svg.morph`, `web.capture` · world `world_branch {world_id, name}` per alternative (two motion ideas), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "motion idea"
9. **Verify** · ops `measure.visual`, `media.verify` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `ffmpeg.run` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "logo sting delivery", "delivery"
### Assemble by merge
Merge logo, then motion, then sound. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: the logo is never changed: `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two motion ideas) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
