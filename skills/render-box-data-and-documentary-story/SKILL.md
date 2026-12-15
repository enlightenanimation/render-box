---
name: render-box-data-and-documentary-story
description: Tell one claim with data or archive - an animated chart, a bar chart race, a map with a route, a timeline, a single statistic, or a documentary chapter from stills - where every number traces to the supplied data and every picture has a source line. Use it for "animate this spreadsheet as a bar chart race", "show the route on a map with dates", "a timeline of the company from 2010 to now", "a two-minute documentary piece from these archive photos", "make this statistic into a 15-second video". Not for teaching a concept with characters, one static chart or a per-user recap.
---

# Data and documentary story

Use it when the evidence is the story. Send a concept taught with characters or diagrams to `render-box-explainer`, one static chart to `render-box-documents-diagrams`, and a recap made per user from a template to `render-box-templated-batch-video`. Charts are pages (`render-box-pages`) or Manim scenes (`render-box-manim`).

## What done looks like

- 30 to 90 seconds for a single claim, 3 to 10 minutes for a documentary chapter; 16:9, with a 9:16 cut for the key chart; 30 fps.
- Every number on screen traces to a row of the supplied data; every picture and figure has a source line.
- Checks passed: axes, units and labels pass `measure.layout` (no overlap, no clipping, minimum size); values drawn equal values in the data within 1 percent; the narration and the highlighted element change within 3 frames of each other.

## Define the look first

- **The one claim,** as a sentence a viewer could repeat.
- **The form that proves it:** bar or line for change over time, a bar chart race for ranking over time, a map with a route or fill for place, a timeline for sequence, a big number for a single fact, archive stills for history.
- **Style:** Flat vector, Motion graphics, Kinetic typography, Hand-drawn sketch and doodle, Analog film and archive, or Paper, collage, clay and stop-motion.
- **Order of reveal:** axis, first value, comparison, annotation.
- **Narration or on-screen text.**
- **From the person:** the data file, sources, any pictures and their rights.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics, sub-look Liquid motion: goal: A 60-second story of one dataset in Motion graphics: three chart states and one map · look: palette: dark ground, light ink, one accent; Camera and format: virtual 2D camera, 4 % push; Motion: expo out 500 ms, staggers; Animate on a paused timeline; Marks: data marks keep exact values: the style may roughen outlines but never lengths, areas or positions · fixed: what the person supplied (product, logo, footage, words, data) · checks: drawn values equal the table (re-read from the scene's data file); `measure.layout` finds no overlapping or clipped label; nothing is static for more than 2 seconds; then seen: it reads at phone size and nothing looks unfinished · judge at: seconds 1, 5, 9 and 14 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-data-and-documentary-story`; the style file, here `docs/styles/motion-graphics.md`; `render-box-vision-measure` (for `measure.layout`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with data and documentary story"}`; `docs_list {q: "what number passes for data and documentary story"}`; `docs_list {q: "what should I do first on data and documentary story"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `src/clean.py` · `assets/table.csv`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 15}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At seconds 1, 5, 9 and 14: `measure.layout`: no overlapping or clipped label; drawn values equal the table, re-read from the page data. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: framing and timing approved · 2 one look frame in Motion graphics, approved before motion, check: values equal the table; approved before motion · 3 a route or region map built with D3 geoPath (lookup), check: every place name inside the frame and readable · 4 narration from `audio.speak` with reveals on word times (lookup), check: each reveal within 2 frames of its word · 5 secondary motion and overshoot on every entrance (lookup), check: nothing static for more than 2 seconds. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: numbers, maps and archive must be true. Not for a generator: a generated picture must never stand in for archive or data.

## Steps

1. **Shape the data.** A `sandbox.run` script cleans the file, computes what the chart needs and writes one small JSON per scene. Print the extremes and totals and read them. If the claim does not survive the numbers, tell the person before any chart is made.
2. **Script and voice.** One sentence a reveal. `audio.speak`, then `audio.transcribe` for the times.
3. **Scene code.** Charts bound to the JSON in a page (D3 from `vendor/`, or plain SVG) or a `manim.render` scene; maps from GeoJSON projected with D3's `geoPath` (outlines, routes and fills, no street basemap); timelines as a line that draws on with stops. Each reveal is keyed to a narration time. Every bar, line and timeline is a stroked path revealed by trimming (`stroke-dasharray` and `stroke-dashoffset` driven by the seek time), about 1 second a reveal with eased keys.
4. **Chart states.** Plan 4 to 8 states of one chart from one tidy table (overall, split by group, zoom, re-sort, highlight) and let the marks move between states so the viewer follows each item: key each mark by its data id and interpolate position, size and colour from the seek time. One annotation per state, placed after the move ends; hold each state at least 2 seconds; keep the axes fixed unless the change of scale is the point, and say so on screen.
5. **Still check.** One `web.snapshot` call with one `at` per reveal time. The page's script also writes its text boxes as a `render.layout.v1` JSON per reveal for `measure.layout`, which never reads a PNG. Too many series, long labels or tiny text are fixed by simplifying the chart, never by shrinking type. Read the drawn sizes back from the page at the rest frame and compare them with the scene JSON; refuse a difference over 1 percent.
6. **Render** with `web.capture` or `manim.render`. Archive scenes: a slow push or pan across each still, the date, the source line.
7. **Sound and join.** A music bed, soft ticks or whooshes on reveals (`sound.design`), `mix.build`; join with `media.concat`.

A worked source for the smallest version is in `examples/common/grid/data-and-documentary-story/` (written from reading, not run).

## Add complexity in this order

1. One chart with a heading and its source.
2. Ordered reveals.
3. Annotations and highlights.
4. A second scene for comparison.
5. A map or a timeline.
6. Narration.
7. Archive pictures.
8. Sound.
9. Texture or grain from the chosen style.

## Sub-kinds

- **Single statistic:** one large number counting up in under a second, its unit, its source; 6 to 15 seconds.
- **Chart story:** two or three charts that build one argument.
- **Bar chart race:** interpolate values between data dates (10 to 20 steps a period), rank on the interpolated values, move bars over about 250 ms per rank change, 8 to 12 bars, a fixed colour per item, the date large in a corner, a total.
- **Map story:** one technique a shot: a fly-over, a route drawing itself at constant speed with a head marker, or regions filling by value. Move the camera or the data, never both; label after the move. 10 to 30 seconds a shot. Light one country against a dim base and stack cloud layers at different depths for parallax. Map data from OpenStreetMap needs a visible credit on the frame, and it must arrive as a call input.
- **Timeline:** equal spacing for sequence or true spacing for duration; say which.
- **Archive documentary:** stills and clips with slow moves, dates, narration; cite every item. Clean archive audio with `audio.clean`.
- **Size or scale comparison:** objects side by side on one scale with a moving camera.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | core | Cut-out photos and paper maps on a desk; stepped moves; popular for history channels. | no paper and clay texture kit |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Sketchy charts and arrows suit opinion and history pieces; keep values exact under the rough line. | no line-boil helper |
| Flat vector (`flat-vector`) | core | Charts bound to data so numbers can change; animate axis, first value, comparison, annotation, in that order. | nothing |
| Motion graphics (`motion-graphics`) | core | Maps and timelines: draw the route or line on, then label; never move and label at once. | nothing |
| Kinetic typography (`kinetic-typography`) | core | One number fills the frame with its unit and source; counts up over under a second. | nothing |
| Analog film and archive (`analog-film-and-archive`) | core | Archive documentary: slow push on stills, dated captions, grain; cite every picture. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Stylized 3D (`stylized-3d`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Works if axes, units and sources stay legible in the look. | no watercolour pigment simulation |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Works if axes, units and sources stay legible in the look. | hatching post-process is not in the image |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Pixel art (`pixel-art`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works if axes, units and sources stay legible in the look. | no dither operation; the pass is hand-written each time |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works if axes, units and sources stay legible in the look. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works if axes, units and sources stay legible in the look. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Decorative here; use only when the subject suggests it. | no packaged toon shader and outline preset |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Decorative here; use only when the subject suggests it. | no vertex-snap and affine-warp shader preset |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Decorative here; use only when the subject suggests it. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Decorative here; use only when the subject suggests it. | no caustics or dispersion preset |
| Shader and generative (`shader-and-generative`) | rare | Decorative here; use only when the subject suggests it. | multi-buffer shaders are not supported |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Decorative here; use only when the subject suggests it. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Cable news sub-look. | numbers must stay readable under the tape layer |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Glow off on numerals. | numbers must stay exact under glow |

No fit: Anime, Hand-painted 3D.

## Sound

Narration, archive audio cleaned and levelled, restrained score, soft ticks for chart builds; -16 streaming, -23 or -24 broadcast.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Labels, axes, units | `measure.layout` on each reveal's layout file | no overlap, no clipping, minimum size |
| Values drawn | drawn size read from the page against the scene JSON | within 1 percent |
| Reveal on the word | narration times against reveal times | within 3 frames |
| State hold | timeline | at least 2 seconds |
| Loudness | `sound.measure {target_lufs: -16}` | inside tolerance |

## Not available yet

- A street basemap: there are no map tiles and no internet on a worker.
- Chart libraries that animate between chart types, ranking-race packages and sketchy-chart libraries, unless the page ships them in `vendor/`.
- A tie between each Manim block and its narration line: key the waits from the transcript times.
