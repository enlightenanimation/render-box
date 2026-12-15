---
name: render-box-vj-loop-set
description: A pack of tempo-locked visual loops for live performance: each loop a whole number of bars at the set's tempo, seamless at the seam, matched in palette and energy, delivered in the codecs a VJ player reads. Use it for "vj loops", "vj pack", "visuals for a dj set", "club visuals", "concert visuals". Not for: one standalone artwork loop, a music video cut to a song, or a lyric video.
---

# VJ loop set

Use it when someone wants a pack of tempo-locked visual loops for live performance: each loop a whole number of bars at the set's tempo, seamless at the seam, matched in palette and energy, delivered in the codecs a VJ player reads. Not for One standalone artwork loop, a music video cut to a song, or a lyric video.

## What done looks like

- 6 to 20 loops, each 4, 8 or 16 bars at the set's tempo: frames = bars x beats per bar x 60 / bpm x fps, a whole number.
- 1920x1080 at 30 or 60 frames a second, or the LED wall's own size; dark grounds so the wall does not blind.
- Families: build, drop, break and an alpha overlay layer.
- Checks passed: the frame after the last equals the first in every loop; pulses land on the beat; peak brightness under the venue's limit.

## Define the look first

- **`set.json`:** bpm, beats per bar, bars a loop, the families and their energy.
- **From the person:** the tempo range, the screen or LED map, the player, the palette or artist look.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code: goal · look (the style file's palette, line, texture and motion values) · fixed (what the person supplied) · checks (measured, then seen) · judge at (fixed frames or items) · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-vj-loop-set`; the style file; the pages of the ops named here. Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with vj loop set"}`; `docs_list {q: "what number passes for vj loop set"}`; `docs_list {q: "what should I do first on vj loop set"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/set.json` · `src/loop.glsl` or `src/loop.py`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `glsl.render {seconds: <bars x 4 x 60 / bpm>, fps: 30}` on `src/loop.glsl`, or `sandbox.run` drawing frames; time enters only as a phase of the loop. To change a take, edit the source and save a new version, never new arguments.
**Judge.** Per loop: `measure.visual {expect: "same"}` between the frame after the last and the first; pulse frames read from `music.beats` on a click at the tempo; `image.sheet` of every loop's first frame for the family look. Compare with the parent. A fail names its cause and the direction of the next change.
**Ladder.** 1 one loop of 4 bars that closes, check: `measure.visual` same · 2 pulses on the beat, check: pulse frames fall on beat frames · 3 the family: build, drop, break (lookup), check: one palette across the sheet · 4 alpha overlay layers, check: transparent ground kept · 5 variations at other tempos, check: every length a whole number of bars · 6 delivery codecs (lookup), check: `media.verify` each file. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: each loop a whole number of bars, joined without a seam. Not for a generator, whose clips neither lock to tempo nor loop.

## Steps

1. **Fix the tempo** and compute each loop's frame count; refuse a length that is not whole.
2. **Write each loop** as a function of phase 0 to 1 (`glsl.render` or `sandbox.run`), with beat pulses at multiples of 1 / (bars x 4).
3. **Check the seam** with `measure.visual` on the frame after the last against the first.
4. **Sheet the family** with `image.sheet`; keep palette and energy in steps.
5. **Encode** with `media.transcode` in container `mov`: `video: hap` for opaque loops, `hap_alpha` for the overlay
   layers (it keeps the alpha channel), `hap_q` when gradients band in `hap`, or `dxv` for a Resolume-only rig; audio
   `none` unless the loop carries its own sound. Give no `crf` or bitrate (refused: the size follows from the frame
   size). Keep sides at multiples of 4 (DXV's width at 16), or the encode pads them with black or clear pixels.
6. **Verify** each file with `media.verify`: the codec reads `hap` or `dxv` and the tag `Hap1`, `Hap5` or `HapY`;
   frames = bars x beats per bar x 60 / bpm x fps exactly, so the encode dropped none.

## Add complexity in this order

1. One closed loop at the set's tempo.
2. Beat pulses.
3. A family of four energies.
4. Alpha overlays.
5. LED-map versions.
6. Audio-reactive versions driven from `music.beats`.

## Sub-kinds

- **Tunnel and grid:** shader loops for techno.
- **Type loops:** one word pulsing on the bar.
- **Found footage:** archive clips cut to whole bars (`image.film_look`).
- **Glitch breaks:** short datamosh bursts on the break.
- **LED wall map:** the content laid onto the wall's pixel map.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Motion graphics (`motion-graphics`) | core | Through web.capture | none |
| Kinetic typography (`kinetic-typography`) | core | Through web.capture (type timeline) | none |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Through blender.render (soft forms) | none |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | core | Through image.dither | none |
| Shader and generative (`shader-and-generative`) | core | Through glsl.render | none |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | core | Through svg.strokes | none |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | core | Through image.datamosh | none |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Through image.film_look (tape) or web.capture | none |
| Stylized 3D (`stylized-3d`) | works | Through blender.render (EEVEE, on a GPU machine; soft toon light) | none |
| Toon and cel (`toon-and-cel`) | works | Through blender.lineart_svg or drawn flat frames | none |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Through blender.render (low poly, nearest filtering) | none |
| Flat vector (`flat-vector`) | works | Through svg.render | none |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Through blender.render (glass, caustics) | none |
| Pixel art (`pixel-art`) | works | Through image.pixel_clean > image.palette_lock | none |
| Limited palette and noir (`limited-palette-and-noir`) | works | Through image.palette_lut | none |
| Analog film and archive (`analog-film-and-archive`) | works | Through image.film_look | none |
| Footage with VFX (`footage-with-vfx`) | works | Through filmed plate > image.cutout | none |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Through blender.render (hard surface, accent lights) | none |
| Photoreal 3D (`photoreal-3d`) | rare | Through blender.render (Cycles) | none |
| Anime (`anime`) | rare | Through drawn cel frames > image.anime_fx (speed lines, impact frames) | none |
| Isometric and miniature (`isometric-and-miniature`) | rare | Through blender.render (orthographic camera) | none |
| Hand-painted 3D (`hand-painted-3d`) | rare | Through blender.render (painted textures, no lights baked) | none |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Through image.watercolour | none |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Through image.torn_edge (held on twos) | none |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | Through image.boil | none |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Through image.hatch | none |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Through puppet.render | none |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Through splat.camera_path | none |

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Seam | `measure.visual {expect: "same"}` | same |
| Length | frames vs bars | a whole number of bars |
| Beat | `music.beats` on a click track | pulses within 1 frame |
| Files | `media.verify` | size, fps, duration |
| Codec | `media.verify` | hap (tag Hap1, Hap5 or HapY) or dxv in a .mov; frame count unchanged |

## Not available yet

- No op checks brightness limits for an LED wall: read peak values from the frames in the program.

## Ready ISF generators (glsl.render reads ISF)

glsl.render reads an ISF generator (a `/*{...}*/` JSON header, then GLSL with `TIME`, `RENDERSIZE`, `isf_FragNormCoord`): send the `.fs` file as the shader input and drive its inputs with `isf_inputs`, `name=value` to fix one or `name=a..b` to swing it from a to b and back over the clip on a cosine, so the clip loops with no jump. Swing only the inputs, not `TIME`: a shader that reads `TIME` loops only if its own maths does. Pick VIDVOX-credited generators from https://github.com/Vidvox/ISF-Files (MIT; Stripes, Spiral, Star, Lines, Checkerboard, Grid Warp, Sine Warp Gradient) and keep their CREDIT line; read the licence of any port before using it. Check the loop: the first and last frame should match.
