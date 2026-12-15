---
name: render-box-investor-pitch-film
description: Make a 60 to 120 second fundraising film - problem, product, traction, team, the ask - with charts drawn exactly from the supplied numbers, a voice from the script, captions and an end card. Use it for "a pitch video for our seed round", "a demo day video", "a crowdfunding video", "an investor update film". Not for a deck presented live (render-box-slide-deck-and-presentation), a software walkthrough (render-box-app-and-website-demo) or a product commercial (render-box-product-ad).
---

# Investor pitch film

Use it when the film must persuade an investor or backer in under two minutes. A deck someone presents goes to `render-box-slide-deck-and-presentation`; a walkthrough of the software to `render-box-app-and-website-demo`; a product commercial to `render-box-product-ad`.

## What done looks like

- One film of 60 to 120 seconds at 1920x1080 (and 1080x1920 when asked), H.264 with AAC, loudness -16 LUFS.
- The five beats in order - problem, product, traction, team, ask - each stated in one sentence on screen or in the voice.
- Every number on screen equals `src/data.json`, with its source and date in small type; charts start at zero.
- The ask (amount, use of funds, contact) holds on the end card for at least 4 seconds.

## Define the look first

1. **`brief.md`:** the round, the amount, the audience (angel, fund, crowd), where it is shown, the length.
2. **`script.md`:** the voice line by line, each line tagged with its beat.
3. **`data.json`:** traction numbers exactly as supplied, with source and date.
4. **`look.json`:** the style, brand colours (at most 5, one meaning each), one type family in 3 sizes.
5. **From the person:** logo, product screens or photos, team photos with consent, the exact ask.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics: goal: an investor understands the problem, the product and the ask in 90 seconds · look: brand navy and one accent, one sans family in 3 sizes, charts that grow on the word that names them · fixed: the supplied numbers, names and the ask · checks: `measure.chart_truth` on every chart, `measure.layout` with a 5 % safe margin and 4.5 contrast on each card, `media.verify` for length and sound; then seen: the ask is clear without the voice · judge at: 3, 20, 45, 70 and 88 seconds · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-investor-pitch-film`; the style file, here `docs/styles/motion-graphics.md`; `render-box-pages` (for `web.capture`); `render-box-speech` (for `audio.speak`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with investor pitch film"}`; `docs_list {q: "what number passes for investor pitch film"}`; `docs_list {q: "what should I do first on investor pitch film"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/script.md` · `src/data.json` · `src/film/index.html` · `src/film/traction.svg` · `assets/logo.svg` · `assets/team/`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture` of the page in `src/film/` for the film's length, as saved in the recipe; it writes the film without sound, and the voice is mixed after. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At 3, 20, 45, 70 and 88 seconds: `measure.chart_truth` on `src/film/traction.svg` against `src/data.json` (every bar within 1 percent, every value printed); `measure.layout` on each card (margin, overlap, minimum size, contrast); `media.verify` for length, size and sound. Then look and listen. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey cards with the five beat sentences and the voice, check: every beat is stated; length within 10 percent · 2 real numbers and charts in one colour, check: `measure.chart_truth` passes · 3 palette, type and logo (lookup), check: `measure.layout` passes on every card · 4 product and team pictures, check: faces have consent; text still passes · 5 motion on word times, check: each chart grows on the word that names it · 6 music and final mix, check: -16 LUFS, voice above music by 10 dB. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for b-roll and illustrative scenes. Not for traction numbers, the ask or product screens: use the code route (charts, type, screens). Hosted route: illustrative shots (video from text) > narration > numbers and screens in code.

## Steps

1. **Write the five beats** as five sentences before any picture; the ask is a number.
2. **Write the script** to those beats at about 150 words a minute; time it with `audio.speak`.
3. **Draw each chart** as SVG from `src/data.json` in a page; zero baselines, direct labels, the source line.
4. **Lay out the cards** in `src/film/` with `web.snapshot` at the judging seconds and check them with `measure.layout`.
5. **Animate on word times** from `audio.align`; capture with `web.capture`.
5a. **Chart morphs** (market to segment, one year's bars to the next): Vizzu in the page (`vendor/vizzu/`),
   seeked, not played.
6. **Check the charts** with `measure.chart_truth` against the data file.
7. **Mix** voice and music with `mix.build`; join with `media.concat`; check with `media.verify`.

## Add complexity in this order

1. Five beat sentences in grey with the voice.
2. True charts in one colour.
3. Palette, type and logo.
4. Product shots or screens.
5. Team pictures.
6. Motion on word times.
7. Music and the vertical cut.

## Sub-kinds

- **Seed or demo day film:** 60 to 90 seconds, the ask in the last 10.
- **Crowdfunding film:** founder on camera plus product, rewards on the end card.
- **Investor update:** quarter numbers against the last update, same scales.
- **Story-led pitch:** one customer's problem told first, numbers second.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | A main route: clear charts and cards carry the numbers. Style step: blender.render (lit studio scene). | nothing |
| Stylized 3D (`stylized-3d`) | core | A main route: clear charts and cards carry the numbers. Style step: blender.render (stylized materials). | nothing |
| Isometric and miniature (`isometric-and-miniature`) | core | A main route: clear charts and cards carry the numbers. Style step: kit.isometric. | nothing |
| Flat vector (`flat-vector`) | core | A main route: clear charts and cards carry the numbers. Style step: svg.render. | nothing |
| Motion graphics (`motion-graphics`) | core | A main route: clear charts and cards carry the numbers. Style step: web.capture (eased motion page). | nothing |
| Kinetic typography (`kinetic-typography`) | core | A main route: clear charts and cards carry the numbers. Style step: web.capture (type moved on word times). | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | A main route: clear charts and cards carry the numbers. Style step: image.palette_lock. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | A main route: clear charts and cards carry the numbers. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Toon and cel (`toon-and-cel`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: blender.render (toon shading). | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: image.watercolour. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: image.torn_edge. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: image.boil. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: image.hatch. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: puppet.render. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: blender.render (abstract forms). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: blender.render (glass and liquid shaders). | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: svg.strokes. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: image.film_look. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: blender.render (hard-surface). | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Works when the brand asks for it; numbers stay solid and legible. Style step: glsl.render (scanlines and bloom). | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. Style step: image.anime_fx on the rendered frames. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| Pixel art (`pixel-art`) | rare | Rare for this project type; no worked example was found. Style step: image.pixel_clean. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Rare for this project type; no worked example was found. Style step: image.dither. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. Style step: glsl.render. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | rare | Rare for this project type; no worked example was found. Style step: image.datamosh. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. Style step: splat.camera_path. | nothing |

## Sound

A voice from the script at -16 LUFS, music 10 dB under it, one soft hit when the ask appears.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Length | `media.verify` `duration_s` | 60 to 120 seconds |
| Chart values | `measure.chart_truth` | every bar within 1 percent |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |
| Ask on screen | end card | at least 4 seconds |

## Not available yet

- A truth check for line and pie charts: `measure.chart_truth` reads bars only.
- A reading of whether the story persuades: that stays a person's look.
