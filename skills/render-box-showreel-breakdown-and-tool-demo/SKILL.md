---
name: render-box-showreel-breakdown-and-tool-demo
description: Cut existing work into a reel, a shot breakdown or a tool demo - best shot first, cut to one track, slates at both ends; passes of one shot wiped from wireframe to final; a parameter sweep, a variant grid and a hero result. Use it for "cut my best work into a 45-second reel", "a breakdown of this shot from plate to final", "show how this generator works with a few variants", "a before-and-after wipe of the render passes", "a demo clip for the add-on I wrote". Not for making the shots themselves, a narrated tutorial or a product launch.
---

# Showreel, breakdown and tool demo

Use it when the material exists and the job is to present it. Make the shots themselves with the skill for their kind; send a narrated tutorial to `render-box-explainer` and a product launch to `render-box-app-and-website-demo`.

## What done looks like

- **Reel:** 30 to 60 seconds, the best shot first and the second-best last, cut to one track, a slate with name, role and contact at both ends, each shot marked with what the maker did. 16:9 at 1080p or higher.
- **Breakdown:** 10 to 40 seconds a shot; the same frame range as plate or wireframe, clay, passes and final, with wipes or holds of about a second each.
- **Tool demo:** 10 to 30 seconds; the controls change and the result follows; a grid of variants; one hero result; the parameter names visible.
- Checks passed: cuts where the beat plan put them (`measure.cuts`); no clip appears twice; the passes of a breakdown align to the pixel; slate and credit text passes `measure.layout`.

## Define the look first

- **Who will watch** (a studio that does one kind of work, a client, a community) and what they should conclude in the first 20 seconds.
- **The list of clips** with a score for each; only the top ones go in.
- **Style** for slates and credit text only: Motion graphics, Kinetic typography or Flat vector, kept quiet.
- **Music** with clear beats. For a breakdown, which passes exist. For a tool demo, which three parameters tell the story.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics, sub-look Liquid motion: goal: A 45-second reel of supplied clips with titles, labels and an end card in Motion graphics · look: palette: dark ground, light ink, one accent; Camera and format: virtual 2D camera, 4 % push; Motion: expo out 500 ms, staggers; Animate on a paused timeline; Order: best shot first, 1 to 3 s a clip, 45 to 75 s in all, no clip twice · fixed: what the person supplied (product, logo, footage, words, data) · checks: `measure.cuts` finds every planned hard cut within 2 frames; label text passes `measure.layout` in the layout file; nothing is static for more than 2 seconds; then seen: it reads at phone size and nothing looks unfinished · judge at: every planned cut, and seconds 1 and 10 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-showreel-breakdown-and-tool-demo`; the style file, here `docs/styles/motion-graphics.md`; `render-box-vision-measure` (for `measure.cuts`, `measure.layout`); `render-studio-shots` (for `ffmpeg.run`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with showreel, breakdown and tool demo"}`; `docs_list {q: "what number passes for showreel, breakdown and tool demo"}`; `docs_list {q: "what should I do first on showreel, breakdown and tool demo"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/cuts.json` · `src/conform.json` · `src/labels/index.html` · `src/layout.json` · `assets/shots/`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `ffmpeg.run` with the conform arguments kept in `src/conform.json` as saved in the recipe; it writes the plain conform. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At every planned cut, and seconds 1 and 10: `measure.cuts`: every planned hard cut within 2 frames; `measure.layout` on `src/layout.json` for the labels. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: best shot first; cut times approved · 2 one look frame in Motion graphics, approved before motion, check: labels pass layout; approved before motion · 3 a breakdown wipe through render passes (lookup), check: the wipe shows each pass for 12 frames or more · 4 music scored to the cuts with `score.from_cuts` (lookup), check: cuts within 2 frames of the score accents · 5 secondary motion and overshoot on every entrance (lookup), check: nothing static for more than 2 seconds. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: it presents finished real work. Not for a generator.

## Steps

1. **Inventory.** `media.evidence` on every clip; `video.frames` and `image.sheet` to see all of them at once. Rank them. Fewer than five strong clips means a shorter reel, never weaker shots.
2. **Beat plan.** Read the track's beats and sections in a `sandbox.run` script and use the measured beat times, never 60 divided by the tempo. When the music is written for the reel instead, `score.from_cuts {fps, hits}` solves a tempo map from the cut frames for `music.render`.
3. **Cut list.** Strongest first, a rise in pace, the strongest remaining last. Retime a clip by up to +20 or -10 percent (`media.transcode {speed}`) to land an action on a beat.
4. **Assemble** with `media.concat {clips, width, height}` (hard cuts only; set the size on every call). Slates and credit text are pages rendered with `web.capture`, joined as their own clips or laid over with `ffmpeg.run`.
5. **Breakdown shots.** Render or collect the passes for the same frames: wireframe and clay as override materials in `blender.render`, depth and object-ID with `passes: true`. Build the wipes with `ffmpeg.run`. Prove alignment with a full-size difference in `sandbox.run`; `measure.visual` reads at most 640 px wide and only catches gross misalignment.
6. **Tool demo.** Run the generator for a sweep of each chosen parameter and for a grid of seeds as items of one call; present the sweep as a clip with the value on screen as a credit-style label, the grid with `image.sheet`, then the hero render.
7. **Check** with `measure.cuts {cuts, tolerance_frames: 2}` and `media.verify`. Make a version per audience by swapping clips, never by re-editing everything.

A worked source-only world for the smallest version is in `examples/common/grid/showreel-breakdown-and-tool-demo/` (written from reading, not run).

## Add complexity in this order

1. A beat-cut of the best clips with slates.
2. Credit text on each shot.
3. Retimes.
4. One breakdown.
5. Split-screen comparisons.
6. A tool sweep and a variant grid.
7. A tailored version per audience.

## Sub-kinds

- **Showreel:** the default.
- **Shot breakdown:** one shot, layer by layer.
- **Before and after:** two states wiped side to side (grade, cleanup, relight); `image.sheet {mode: "pairs"}` gives the still version.
- **Tool or generator demo:** sweep, grid, hero. Makers who share the file or the tool get the widest response.
- **Progress montage:** the same piece at dated stages; honest and popular.
- **Year in review:** twelve months of work in order, 60 to 90 seconds.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | Tool demo: parameter names and values drawn as a simple overlay while the result changes. | nothing |
| Motion graphics (`motion-graphics`) | core | Slates, shot labels and wipes are the only new graphics; keep them quiet so the work leads. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Name, role and contact at both ends; each shot labelled with what the maker did. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | Breakdown wipes from plate to passes to final, each held about a second. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Stylized 3D (`stylized-3d`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | no vertex-snap and affine-warp shader preset |
| Isometric and miniature (`isometric-and-miniature`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | no line-boil helper |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | no caustics or dispersion preset |
| Pixel art (`pixel-art`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | no dither operation; the pass is hand-written each time |
| Shader and generative (`shader-and-generative`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | multi-buffer shaders are not supported |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as the look of the clips; the reel adds only slates and labels in a neutral style. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Applies only if the reel's own work is in this look. | no packaged toon shader and outline preset |
| Anime (`anime`) | rare | Applies only if the reel's own work is in this look. | face shadow map and on-twos retime are not packaged |
| Hand-painted 3D (`hand-painted-3d`) | rare | Applies only if the reel's own work is in this look. | brushstroke extension is not in the image |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Applies only if the reel's own work is in this look. | no watercolour pigment simulation |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Applies only if the reel's own work is in this look. | no paper and clay texture kit |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Applies only if the reel's own work is in this look. | hatching post-process is not in the image |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Applies only if the reel's own work is in this look. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Applies only if the reel's own work is in this look. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | As packaging for a reel. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Breakdowns are how this look is sold. | nothing |

## Sound

One music track cut on the beat with stop-downs for key shots, wipe sounds on breakdown passes, optional voiceover; -14. Balance with `mix.build` (profile social is -14 LUFS) and lay the WAV under the picture with `ffmpeg.run`.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Cuts on the plan | `measure.cuts {cuts, tolerance_frames: 2}` | hard cuts only; wipes and dissolves are not seen |
| Pass alignment | full-size difference in `sandbox.run` | zero offset |
| Slate and credit text | `measure.layout` on an SVG frame or a `render.layout.v1` JSON | safe margin, contrast, minimum font size |
| Retime | `media.transcode {speed}` | within +20 and -10 percent |
| Delivery file | `media.verify` | size, frame rate, duration |

## Not available yet

- A beat-reading operation: beats come from a script.
- Ready-made shader wipes, and clean per-object mattes as an operation: set up extra view layers and the scene's own compositor in the Blender script.
- A tool that turns an existing node tree into a script that can be swept: write generators as code from the start (`render-box-procedural`).
