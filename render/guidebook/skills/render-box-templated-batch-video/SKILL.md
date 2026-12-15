---
name: render-box-templated-batch-video
description: Make one template and many outputs, each from one data record - personal recaps, catalogue or listing videos, article-to-video, photo slideshows, event name cards, localised versions - with the data validated, the worst cases tested first, a sample approved and every output checked. Use it for "a year-in-review video for each of our 2,000 users", "a video per product from this feed", "turn each blog post into a 30-second clip", "speaker cards for all 40 talks", "a slideshow from each customer's photos". Not for one bespoke video or a kit a person edits by hand.
---

# Templated batch video

Use it when the same design must be rendered for many records. Send one bespoke video to the skill for its kind, and a kit of reusable graphics a person edits by hand to `render-box-channel-and-broadcast-package`. The template is a page: `render-box-pages` and `render-box-timefunc`.

## What done looks like

- One template and N outputs, each made from one data record, with a manifest listing record id, output file, duration and checks passed.
- Outputs of 6 to 60 seconds in the aspect ratios asked for: identical design, different words, numbers, pictures and sometimes length.
- Checks on every output: it decodes fully (`media.verify`); it has the expected duration; no text overflows or overlaps (`measure.layout` at the key frames); no image is missing.
- Checks on the batch: a contact sheet of the extremes (longest name, largest number, empty optional fields) is looked at before the full run; failed records are listed, never silently skipped.

## Define the look first

- **The record schema:** every field, its type and limits (maximum characters, number ranges), which are optional, and what the video does when one is missing.
- **Scenes** and which fields drive each; whether the duration is fixed or follows the content (words at about 2.5 a second).
- **Style:** Flat vector, Motion graphics or Kinetic typography. Heavier looks are rendered once as backplates and reused.
- **Cost:** seconds of machine time per output times N. Quote it before the full run (`render-box-planning`).
- **From the person:** the data, brand tokens, the pictures themselves (a worker has no internet), and consent to use personal data in a video.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics, sub-look Liquid motion: goal: A 10-second card template in Motion graphics rendered for five worst-case records · look: palette: dark ground, light ink, one accent; Camera and format: virtual 2D camera, 4 % push; Motion: expo out 500 ms, staggers; Animate on a paused timeline; Text fitting: every text slot shrinks or wraps to its box · fixed: what the person supplied (product, logo, footage, words, data) · checks: `media.verify` decodes all five outputs at the expected duration; `measure.layout` passes on the longest-name record; nothing is static for more than 2 seconds; then seen: it reads at phone size and nothing looks unfinished · judge at: seconds 1, 5 and 9 of the longest-name record · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-templated-batch-video`; the style file, here `docs/styles/motion-graphics.md`; `render-box-vision-measure` (for `measure.layout`); `render-box-web-motion-libraries` (for `web.capture`); `render-studio-shots` (for `media.verify`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with templated batch video"}`; `docs_list {q: "what number passes for templated batch video"}`; `docs_list {q: "what should I do first on templated batch video"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `src/validate.py` · `assets/records.csv`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 10}` on `src/index.html` as saved in the recipe; it writes one record as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At seconds 1, 5 and 9 of the longest-name record: `media.verify` decodes all five outputs at the expected duration; `measure.layout` passes on the longest-name record. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: framing and timing approved on one record · 2 one look frame in Motion graphics, approved before motion, check: longest and shortest names pass layout · 3 pictures with safe cropping from `image.detect` (lookup), check: no face or product is cropped · 4 per-record voice from `audio.speak` (lookup), check: each voice take within 0.3 s of its slot · 5 secondary motion and overshoot on every entrance (lookup), check: nothing static for more than 2 seconds. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: one template filled from a table must stay identical. Not for a generator per record: use the template route.

## Steps

1. **Validate.** A `sandbox.run` script reads the records against the schema and writes `records.clean.json`, a report of rejected rows and the extremes. Fix the data or the schema before designing.
2. **Template.** One page whose every word, number, image and duration comes from a record passed as variables. Text boxes measure their content and shrink or wrap within set limits. The page's script also writes its text boxes as a `render.layout.v1` JSON, because `measure.layout` never reads a PNG.
3. **Extremes first.** Render five or six worst-case records with `web.capture`; send `web.snapshot` items at each scene's settle time; run `measure.layout` on each layout file. Redesign the template until every extreme passes.
4. **Sample.** Render 20 random records and tile their mid-frames with `image.sheet`. Get the person's yes, with the quote for the rest.
5. **Full run.** Records as items of one `web.capture` call, in chunks, or as calls started together; each item takes its own machine. Check each output with `media.verify`; retry a failure once, then list it.
6. **Deliver** the outputs, the manifest and the list of failures with reasons.

A worked source for the smallest version is in `examples/common/grid/templated-batch-video/` (written from reading, not run).

## Add complexity in this order

1. Static cards with correct text fitting.
2. Transitions between cards.
3. Number count-ups and charts from the record.
4. Pictures with safe cropping (`image.detect` finds faces to keep in frame).
5. A voice per record (`audio.speak`).
6. Music length per record.
7. Several aspect ratios, each laid out, none cropped.

## Sub-kinds

- **Personal recap:** a user's own numbers, ranked lists and a closing share card; privacy matters most here.
- **Catalogue or listing video:** product or property photos, the price, three facts.
- **Article to video:** the headline, three to five pulled sentences, images; the length follows the text.
- **Slideshow:** photos with gentle moves and their caption lines; order and durations from the record.
- **Event cards:** one short clip or still per person, name and role from the list.
- **Localised versions:** one video in many languages; text length varies most here, so every language is an extreme to test.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | Every word, number and image comes from the record; shapes resize to fit text. | nothing |
| Motion graphics (`motion-graphics`) | core | One composition, many records as items of one call; durations follow content length. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Personal recaps: the person's own numbers as large type; fit text by measuring, not guessing. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | no paper and clay texture kit |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | no line-boil helper |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | no caustics or dispersion preset |
| Pixel art (`pixel-art`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | no dither operation; the pass is hand-written each time |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works as a fixed backdrop or treatment under data-driven text and images. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | nothing |
| Stylized 3D (`stylized-3d`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | no packaged toon shader and outline preset |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | no vertex-snap and affine-warp shader preset |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | no watercolour pigment simulation |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | multi-buffer shaders are not supported |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Costly per render; pre-render the 3D once and vary only overlays. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Title cards batch well. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Use EEVEE on GPU machines for batches. | render time per item |

No fit: Anime, Hand-painted 3D, Pen-and-ink and engraving, Splat and scanned reality.

## Sound

One licensed bed that loops and ends cleanly at any length, a fixed effect kit, optional synthetic voice per item; -14, identical across the batch. Check each output with `sound.measure` so the batch stays at one level.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Every output decodes | `media.verify {duration_s, width, height, fps}` | as the manifest says |
| Text fit | `measure.layout {max_overlap_px2, safe_margin, min_font_px}` | no overflow, no overlap |
| Extremes | 5 or 6 worst-case records | all pass before the sample |
| Sample | 20 random records on one `image.sheet` | approved by the person |
| Failures | manifest | retried once, then listed with a reason |

## Not available yet

- A second template engine built for automation, and a Python compositor for batches that want no browser.
- Exact text measurement before the render outside the page itself.
- One-step loudness normalisation across a batch: balance each output with `mix.build`.
