---
name: render-box-key-art-poster-and-cover-still
description: Make one finished picture and its crops, usually with a title - a film poster, an album cover, a video thumbnail, a game capsule set, a book cover, a hero render for print - with the title set as a separate layer and each crop checked at phone size. Use it for "a poster for my short film", "an album cover for this track, square and moody", "a YouTube thumbnail that reads at phone size", "the store capsule and header image for my game", "a hero render of this character I can print". Not for a logo animation, a looping artwork, a turntable, a sprite set or a storyboard frame.
---

# Key art, poster and cover still

Use it when the deliverable is one still. Send a logo animation to `render-box-title-and-logo-sting`, a looping artwork to `render-box-seamless-loop-and-generative-artwork`, a turntable or model sheet to `render-box-character-showcase-and-turnaround`, and a sprite set to `render-box-2d-sprite-tileset-and-ui-kit`. `render-studio-look-dev` and `render-studio-grade-deliver` carry the look and the grade.

## What done looks like

- One master still and its crops, each a file, each with the title layer both flattened and separate:
  - poster 2:3 (2000x3000; a 24x36 in print at 150 dpi is 3600x5400);
  - album or single cover 1:1 at 3000x3000;
  - video thumbnail 16:9, at least 1280x720, under 2 MB;
  - game store capsules in the shapes the store lists (wide header, small, main, vertical, a library hero with no logo); confirm every size on the store's current page;
  - book cover 1:1.6 (1600x2560).
- Formats: a PNG master, JPEG or WebP for delivery, PDF for print when asked (`web.pdf` or `typst.compile`), the title as SVG.
- Checks passed on every crop:
  1. Thumbnail read: scaled to 160 px wide, the subject and the title are still identified (`image.detect` finds the subject on the small version).
  2. Squint test: heavily blurred, one clear light or dark focal mass, with a value contrast of at least 0.3 luma between subject and ground.
  3. Title legibility: contrast of at least 4.5 to 1 against what is behind it; text height at least 6 percent of the short side for a thumbnail.
  4. Safe margins: nothing important within 4 percent of an edge; print files carry 3 mm bleed.
  5. The crop keeps the subject's face or key object and the whole title.
  6. The title is spelled as given.
  7. No clipped highlights on skin; the palette is the declared one.

## Define the look first

Write `brief.json` before the first render:

- **Goal and where it will be seen** (cinema lobby, phone feed, store page): this sets the size and how bold it must be.
- **Audience and genre signals:** horror is dark and red, comedy is bright and tilted.
- **Style:** one column of the grid; read its file.
- **Formats:** the list of crops. Compose for the tightest crop first.
- **One subject, one idea.** Name the focal point and where the eye goes second.
- **Title text** exactly as it must appear, with tagline, credits and logos; the fonts (library fonts or supplied).
- **Palette** of three to five colours and a value plan: which of subject, ground and title is light, middle and dark.
- **From the person:** the title wording, logos, any likeness, references.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Photoreal 3D, sub-look Product-photography hero: goal: A print-ready poster of a single hero object lit like a studio photograph · look: one subject filling 40 to 60 % of frame height; Key light from upper left, soft shadow falling right; Background a dark gradient with no detail; Top 25 % calm, for the title; Shallow focus: only the subject sharp · fixed: what the person supplied (product, logo, footage, words, data) · checks: 99.9th percentile luma under 0.97; title contrast at least 4.5:1 (`measure.layout` on the title page); subject-to-ground luma difference at least 0.2; then seen: it reads at phone size and nothing looks unfinished · judge at: frame 1 at full size and reduced to 300 px · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-key-art-poster-and-cover-still`; the style file, here `docs/styles/photoreal-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with key art, poster and cover still"}`; `docs_list {q: "what number passes for key art, poster and cover still"}`; `docs_list {q: "what should I do first on key art, poster and cover still"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/hero.py` · `src/title.svg` · `src/layout.json` · `assets/hdri.exr`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/hero.py", frame_start: 1, frame_end: 1, samples: 32}` as saved in the recipe; it writes one still. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frame 1 at full size and reduced to 300 px: `measure.layout` on the title: contrast 4.5 or more; 99.9th percentile luma under 0.97; subject-to-ground luma difference 0.2 or more. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.

**A painted finish.** `image.paint` repaints the finished still as layered brush strokes, large brushes first; raise `error_threshold` to leave more of the broad strokes showing, and judge the painting against the still.
**Ladder.** 1 grey clay render with final camera, check: composition approved at 300 px · 2 key light and HDRI, check: luma under 0.97; the subject separates by 0.2 · 3 materials with wear at the focal point (lookup), check: wear shows at the focal point only · 4 depth of field, bloom and grain (lookup), check: the eye goes to the subject first · 5 title and crops (lookup), check: title contrast 4.5; every crop keeps title and subject. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **generator first**. Best for the hero image, made from references in one shot. Not for the title, credits block or logo: set them in code over the image. Hosted route: hero image (image from references) > mask edits > title and credits set in code.

## Steps

1. **Thumbnails.** Three compositions as simple SVG or HTML blocks (subject mass, horizon, title block), rendered with `svg.render` or `web.snapshot` at 300 px. Look at them small. Branch per candidate; keep the one whose focal mass reads at 160 px.
2. **Build the picture source** by style: a Blender script (3D styles), a page or SVG (vector, type, pixel and line styles), a fragment shader (shader styles), or a matte scene (`matte.render`, painted styles). The source lives in the world; the still is derived.
3. **Preview** with `blender.preview` at 8 to 16 samples, `web.snapshot`, or `glsl.render {still}`, at one third of final size. Check the silhouette, the value plan and the space left for the title. A weak silhouette means a new pose or camera, before any material work.
4. **Light and material pass.** Key, rim and fill; set the view transform. Preview again. If the subject does not separate from the ground in grey, change the light, never the grade.
5. **Final render.** One frame with `blender.render {frame_start, frame_end, resolution_x, resolution_y, samples, denoise}` at final size and 256 to 512 samples; or `web.snapshot` of a page sized to the final pixels; or `glsl.render`. Render wider than the tightest crop so every crop comes from one master.
6. **Finish.** Apply the style's grade once, on the master.
7. **Type.** The title is a separate layer in an HTML page or SVG over the master (`web.snapshot`, `svg.render`): real fonts, tracked and kerned, on a grid. Type is never modelled inside the 3D render and never asked of an image model. Join type and picture with one device: the subject overlapping a letter (a mask from `image.segment` applied with `image.cutout`), a shadow, or a shared texture.
8. **Crops.** Make each format from the master and the title layer with `image.edit {image, ops, overlays}` (crop, resize, then the title as an overlay). Set the title again for each format; never scale one layout.
9. **Check** every crop against the list above and tile them with `image.sheet`. Offer two variants that differ in one decision (colour or composition); makers post two and ask which reads better.
10. **Deliver** the master PNG, the crops, the title SVG, a layered set (background, subject cut-out, title) and `brief.json`.

A worked source for the smallest version is in `examples/common/grid/key-art-poster-and-cover-still/` (written from reading, not run).

## Add complexity in this order

1. Composition in grey blocks that reads at 160 px.
2. Subject silhouette and pose.
3. Value plan and one key light.
4. Palette.
5. Material and detail at the focal point only.
6. Atmosphere and depth: haze, background layers, a matte painting.
7. The title, set properly.
8. Integration of title and picture.
9. Grade and texture.
10. Crops, print bleed and alternates.

## Sub-kinds

- **Film poster:** 2:3; a credit block at the bottom in condensed type; the title in the lower third or across the subject.
- **Album cover:** 1:1; often no text; must work at 64 px. The thumbnail check is the main gate.
- **Video thumbnail:** 16:9; a face or object at 30 to 50 percent of the height, three to five words at most, high saturation; keep the lower right clear for the duration badge.
- **Game capsule set:** one piece of art in five shapes; the logo must read in the smallest capsule, so logo and character are separable layers.
- **Book cover:** 1:1.6; title and author dominate; spine and back are extra pages when print is asked.
- **Hero render or print:** no type; resolution and clean detail matter.
- **Event or product poster:** type leads and the picture supports; build it in a page first.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | The hero render: one subject, studio or HDRI light, 256+ samples at print size. | no 16-bit or print-profile export step; no held LUTs |
| Stylized 3D (`stylized-3d`) | core | Shape language and colour carry it; use the Khronos neutral or Standard view so chosen colours hold. | nothing |
| Toon and cel (`toon-and-cel`) | core | Flat fills and line art suit bold type; title can share the outline weight. | toon shading needs a Cycles recipe (EEVEE is not offered); see research's 'Light-reactive toon shader' |
| Anime (`anime`) | core | Key visual: character over a painted background, diffusion glow, vertical title block. | no anime line and shade recipe for Cycles; research's 'Two-tone anime cel with hull outlines' style is the route to prove |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | core | Classic illustrated poster and book cover; paper white reserved for the title area in watercolour. | `matte.render` cannot read horizon or vanishing points from the painting |
| Flat vector (`flat-vector`) | core | Picture and type are one vector file; deliver SVG and PDF as masters. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Type-led poster: the words are the image; grid, scale contrast and two weights. | nothing |
| Pixel art (`pixel-art`) | core | Draw at 160 to 320 px wide and scale by whole numbers; bitmap font for the title. | nothing |
| Shader and generative (`shader-and-generative`) | core | Generative covers: keep the seed; a series comes from one program. | large frames are slow on CPU WebGL; tile if needed |
| Limited palette and noir (`limited-palette-and-noir`) | core | Two or three inks print cheaply and read from far away; the classic poster constraint. | no palette-LUT builder in the image |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Mock box art and capsule images; nearest-neighbour scaling, no filtering. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | A diorama on a plain ground with tilt-shift blur; title sits in the empty ground. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | works | A still hides stroke swimming, so the screen-space paint filter is safe here. | Brushstroke Tools unproven under Cycles |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-paper layers with real drop shadows; torn edges and halftone photos for collage. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Hand-lettered title drawn with the same stroke as the picture. | no rough-line library vendored; perfect-freehand (research record) would close it |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Book covers and editorial posters; one ink and paper, sometimes one spot colour. | no hatching-from-tone operation; research's Crosshatch style gives a shader route |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Pose the rig for a strong silhouette; a still needs more exaggeration than a held animation frame. | nothing |
| Motion graphics (`motion-graphics`) | works | Usually the best frame of an existing animation, re-composed for the format. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Album covers and wallpapers; soft forms, studio light, often no text. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Product and tech covers; the HDRI choice is the look. | refraction and caustics are slow at print size |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Gig-poster look; choose dot size for the print size, not the screen. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Single-line posters; deliver SVG ready for a pen plotter and a raster preview. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Music and game covers; apply the screen effect to picture and title together. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Film-still posters and retro covers; grain must be sized for the print, then never rescaled. | no stock LUT held; grain and halation are hand-built each time |
| Footage with VFX (`footage-with-vfx`) | works | Poster or thumbnail cut from the film's own frames; harmonise the cut-out with the new background. | a video frame is too small for print; upscaling invents detail |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | A scanned place as the picture; works for thumbnails more than print. | splats take no scene light and soften when enlarged |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Album-cover use. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Spend the samples on one still. | nothing |

## Sound

None.

## Checking the title and the palette

- `measure.layout {layout, expect, min_contrast, min_font_px, safe_margin}` on the title page's SVG or layout file checks the title strings, their contrast and their size. To read the flattened pixels, run tesseract in `sandbox.run`.
- `measure.text_match` does not read text: it scores how well a picture matches a described subject, and fails frames that are mostly words unless `allow_text` is set. Use it for the subject, never for spelling.
- `measure.visual` compares a candidate with a reference. It has no palette reading: count palette adherence and area shares with numpy in `sandbox.run`.

## Marking the finished still

- Last step, after every check has passed and the pixels are final: `image.watermark {image, payload}` puts an invisible TrustMark mark in the still. `payload` is up to 8 letters, digits, `-` or `_` (a release or project code); `payload_bits` (up to 61 zeros and ones) carries a hash prefix that points at a record you keep. Ship `out/marked.png` (or `format: jpeg`), not the input.
- Read `out/watermark.json`: `survives` should list `as_written`, `jpeg_75` and `half_size`, and `psnr_db` should be above 40. A flat, empty picture carries the mark weakly: if `jpeg_75` is missing, raise `strength` to 1.3 and mark again from the unmarked file, never mark a marked file twice.
- Any later edit (crop, text, grade) can break the mark: edit first, mark last. A crop that keeps most of the picture still reads; a picture more than twice as long as it is wide is marked only in its centre square, so keep that square when cropping.
- To check a copy that came back from a platform, `image.watermark_read {image}`: `found` true with the same `payload`. `found` false means not read, not proof it was never marked.
- The mark holds 61 bits and no signature: it says which record a picture came from, not who signed it.

## Not available yet

- A shelf of named looks to apply to a still, film stock looks and palette looks as operations.
- 16-bit and EXR handling outside Blender, and colour-managed print export.
- Harmonising a cut-out subject with a background as an operation; scripted print layout beyond `typst.compile` and `web.pdf`.
- Enlarging a still to print size: render at the final size instead.
