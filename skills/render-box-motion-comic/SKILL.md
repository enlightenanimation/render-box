---
name: render-box-motion-comic
description: Drawn comic panels brought to life: layered art with parallax camera moves, balloons timed to a voice or read pace, panel transitions, sound and score. Use it for "motion comic", "animated comic", "comic with camera moves", "parallax comic", "comic book video". Not for: a static comic page or strip, a fully animated short, or a slideshow of photos.
---

# Motion comic

Use it when someone wants drawn comic panels brought to life: layered art with parallax camera moves, balloons timed to a voice or read pace, panel transitions, sound and score. Not for a static comic page or strip, a fully animated short, or a slideshow of photos.

## What done looks like

- 60 seconds to 5 minutes, 16:9 at 1920x1080 or 9:16 at 1080x1920, 24 frames a second.
- Each panel split into 3 to 6 depth layers (sky, background, characters, foreground, balloons) so the camera can move between them.
- Every balloon on screen long enough to read: at least 0.3 s a word plus 1 s, or the length of its spoken line.
- Checks passed: balloon text at least 32 px at 1080 lines, inside a 5 percent safe area, no balloon over another or over a face; no layer edge shows during a move.

## Define the look first

- **`script.md`:** panels in order, each with its balloons, captions, sound and the camera move (push, pan, parallax, shake).
- **`panels/<n>/`:** one layered file a panel, layers named back to front.
- **`voice/`** (optional): one take a line; without it, timing comes from the read pace.
- **From the person:** the pages or the script, the art if it exists, the voices if any, and where it will play.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-motion-comic`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with motion comic"}`; `docs_list {q: "what number passes for motion comic"}`; `docs_list {q: "what should I do first on motion comic"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/script.md` · `src/panels.json` · `src/index.html` · `src/timeline.js`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 24, seconds: <length>}` on `src/index.html`: every panel a set of layers on one seekable timeline. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At the middle of each balloon's time: `measure.layout` on the frame's balloon layout, `min_font_px: 32`, `safe_margin: 0.05`; `measure.visual` between the layered panel at rest and the flat panel (`expect: "same"`) so the split lost nothing. A fail names its cause and the direction of the next change.
**Ladder.** 1 flat panels cut on a read-pace timeline, check: every balloon passes `measure.layout` · 2 layers and one camera move a panel (lookup), check: no layer edge shows at the move's extreme · 3 balloons that pop in with the voice or read pace, check: each balloon on screen at least its read time · 4 panel transitions (wipe along the gutter, zoom through a panel), check: no cut lands inside a line · 5 limited animation inside panels: blinks, mouths, hair, rain (lookup), check: moving parts stay inside their panel · 6 sound, voice and score (lookup), check: `sound.measure` loudness and peaks. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for panel art made from the character sheet. Not for balloons, lettering, parallax layers or timing: use the code route. Hosted route: character sheet > panel art (image from references) > layers, balloons and camera in code. Chain: [render-box-character-sheet-from-references](../render-box-character-sheet-from-references/SKILL.md).

## Steps

1. **Break down the script** into panels and beats; give each beat a camera move and a length from its words.
2. **Split the art** into depth layers. Drawn flat art goes through `image.depth_layers` (`layers: 3` to `6`): it estimates depth (or takes the artist's depth picture as `depth`), cuts the panel into bands from far to near, gives the back plate a whole picture with the hidden part filled by LaMa, and carries each nearer layer `reveal` pixels under the layer in front so a move shows no hole. Check `report.json`: `reassembled_max_abs_diff` must be 0. Keep a character in one piece: if a band cuts through it, pass a painted depth picture rather than more layers. New art is drawn in layers from the start.
3. **Build the page** (`render-box-pages`): each panel a stack of layers at depths 0 to 1; a camera move shifts each layer by depth times the move, so near layers travel further.
4. **Set the balloons** as live text in the page, never baked into the art, so `measure.layout` can read them and a translation is one file.
5. **Check one frame a balloon** with `web.snapshot` and `measure.layout`; fix size, position and overlap before capture.
6. **Capture** with `web.capture`; lay voice and sound with `sound.cues`, `sound.design` and `mix.build`; join with `ffmpeg.run`; `media.verify` each delivery.

## Add complexity in this order

1. Flat panels cut in order with balloons and a read-pace timeline.
2. A slow push on every panel.
3. Layers and parallax.
4. Balloons timed to voices.
5. Panel-to-panel transitions.
6. Limited animation (blinks, mouths, weather).
7. Sound design and a score.
8. 3D-assisted backgrounds for long moves (`blender.render`).

## Sub-kinds

- **Manga page to vertical video:** read right to left, one panel a screen, 9:16.
- **Dubbed comic:** voices lead; every balloon's time is its line's time.
- **Silent comic:** captions and sound only; longer holds.
- **Horror reveal:** a slow push with a held beat before the turn of the page.
- **Comic trailer:** 30 to 60 seconds of the strongest panels cut to music (`music.beats`).

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Toon and cel (`toon-and-cel`) | core | Through blender.lineart_svg or drawn flat frames; a soft or Cycles render gets its tones and ink from image.cel_ink | none |
| Anime (`anime`) | core | Through drawn cel frames, or a render through image.cel_ink, > image.anime_fx (speed lines, impact frames) | none |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | Through image.watercolour | none |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Through image.boil | none |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | core | Through image.hatch | none |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | core | Through puppet.render | none |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | core | Through image.dither | none |
| Limited palette and noir (`limited-palette-and-noir`) | core | Through image.palette_lut | none |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE, on a GPU machine; soft toon light) | none |
| Isometric and miniature (`isometric-and-miniature`) | works | Through blender.render (orthographic camera) | none |
| Hand-painted 3D (`hand-painted-3d`) | works | Through blender.render (painted textures, no lights baked) | none |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Through image.torn_edge (held on twos) | none |
| Flat vector (`flat-vector`) | works | Through svg.render | none |
| Kinetic typography (`kinetic-typography`) | works | Through web.capture (type timeline) | none |
| Pixel art (`pixel-art`) | works | Through image.pixel_clean > image.palette_lock | none |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Through image.datamosh | none |
| Analog film and archive (`analog-film-and-archive`) | works | Through image.film_look | none |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Through blender.render (hard surface, accent lights) | none |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Through image.film_look (tape) or web.capture | none |
| Photoreal 3D (`photoreal-3d`) | rare | Through blender.render (Cycles) | none |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Through blender.render (low poly, nearest filtering) | none |
| Motion graphics (`motion-graphics`) | rare | Through web.capture | none |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Through blender.render (glass, caustics) | none |
| Shader and generative (`shader-and-generative`) | rare | Through glsl.render | none |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Through svg.strokes | none |
| Footage with VFX (`footage-with-vfx`) | rare | Through filmed plate > image.cutout | none |
| Abstract 3D motion design (`abstract-3d-motion-design`) | no | This look has no characters or panels by design, and the work tells a drawn story. | not a use |
| Splat and scanned reality (`splat-and-scanned-reality`) | no | A scanned scene has no drawn panels to layer. | not a use |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Balloon text | `measure.layout` at 1080 lines | at least 32 px, inside 5 percent |
| Read time | `src/panels.json` times | 0.3 s a word plus 1 s |
| Layer split | `image.depth_layers` `report.json`, then `measure.visual` rest frame vs flat panel | `reassembled_max_abs_diff` 0; `expect: "same"` |
| Loudness | `sound.measure` | -16 LUFS online, true peak -1 dBTP |

## Not available yet

- No balloon tail placer: aim each tail at the speaker by hand in `src/panels.json`.

## Procedure in the world tree
Search the index by keywords at any step, `docs_list {q}` then `docs_get {path}`; nothing here locks it. How the tree works: `render-box-world-tree`; settling a clash: `render-box-merge`.
1. **Create the world with its target** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_create {files, idempotency_key}` with `world.render.json`, the pages and `look.md` · check: the target is written first, for example every panel's balloon is readable for its read time; `world_files` lists every path the recipe names · search: "motion comic", "motion comic"
2. **Define the look first** · ops `sandbox.run` (a short script of yours reads the written files and asserts the check) · world `world_change {world_id, write, if_version}` · check: the look is fixed: palette, line and panel layout in `look.md` · search: "define the look", "panels"
3. **Layers** · ops `image.depth_layers` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: each panel has depth layers · search: "depth layers", "parallax"
4. **Camera and balloons** · ops `web.capture` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: the camera moves and balloons time · search: "balloons", "camera move"
5. **Lay out the parts on trunk** · ops `sound.design` (rerun for the check) · world `world_change {world_id, write, if_version}` · check: a stub per part that runs or renders alone, and `owners.json` giving each part's path to its branch; trunk still passes the step before · search: "owners.json", "assemble by merge"
6. **Build the parts on branches** · ops `web.capture` · world `world_branch {world_id, name}` per part: `panels`, `balloons`, `sound` · check: `panels` writes `comic/panels.json` (panel layout); `balloons` writes `comic/balloons.json` (balloons); `sound` writes `sound/cues.json` (sound); each passes its own check alone · search: "panels", "parallax"
7. **Assemble by merge** · ops `sound.design` (rerun for the check) · world `world_merge {world_id, theirs, if_head}` per part, in the order below · check: `merged`: rerun the step before on the head before the next merge; `conflicted`: settle with `render-box-merge`, then `world_promote` the merge branch · search: "merge parts", "merge panels"
8. **Branch and compare** · ops `web.capture` · world `world_branch {world_id, name}` per alternative (two reading paces), then `world_compare {world_id, candidates, verifiers}` or `world_render_diff {world_id, version, to_world, to_version, frames, idempotency_key}` · check: both alternatives ran with one op, one seed and one set of params; the better is promoted with `world_promote` · search: "compare alternatives", "pace"
9. **Verify** · ops `measure.layout`, `measure.visual` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}` · check: every item of Numbers that hold above passes · search: "how it is verified", "numbers that hold"
10. **Finish and tag** · ops `sound.design` · world `world_call {world_id, schema, op, op_version, params, idempotency_key}`, then `world_tag {world_id, version, name, checks}` · check: the tag names the version delivered and every check that passed · search: "motion comic delivery", "delivery"
### Assemble by merge
Merge panels, then balloons, then sound; type `comic/panels.json` `panels` so panels merge by id. Caches, bakes, renders and audio never merge: after the last merge the session reruns what derives from the merged sources on trunk (`recompute`). Clash rule: a panel both changed is `escalate`. Nothing merges by itself: the session merges, in this order, and settles each clash.
### Branch to compare
Branch the alternatives (two reading paces) from one version; run each with the same op, seed and params; `world_compare` ranks them when each holds its measure report, `world_render_diff` shows pictures side by side; keep one with `world_promote`. Picking one of two is not a merge.
