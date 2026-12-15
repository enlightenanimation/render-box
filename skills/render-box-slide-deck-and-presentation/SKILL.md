---
name: render-box-slide-deck-and-presentation
description: Make a deck someone presents or sends - a pitch deck, a talk, a report-out, a lesson, a conference poster - as one page a slide from one theme, with speaker notes, every slide snapshotted and measured for text size, density and overflow, and a PDF export. Use it for "a 10-slide pitch deck", "slides for my talk on X", "turn this document into a presentation", "a quarterly review deck", "a conference poster". Not for a narrated video (render-box-explainer), a single figure (render-box-infographic-and-diagram) or many videos from a template (render-box-templated-batch-video).
---

# Slide deck and presentation

Use it when the deliverable is a sequence of slides a person talks over or reads. A narrated film goes to `render-box-explainer`; one figure to `render-box-infographic-and-diagram`.

## What done looks like

- One page a slide at 1920x1080 (or the stated size), all from one theme file, numbered in order.
- A PDF with one slide a page, and a PNG of every slide.
- Speaker notes for every slide in a notes file, and a one-line message a slide.
- Every slide passes the density and layout check: text at least 24 px at 1080p, nothing outside the margin, no overflow.
- A contact sheet of the whole deck that reads as one story from the titles alone.

## Define the look first

1. **`brief.md`:** the audience, the one thing they should do or believe afterwards, the length of the talk, presented live or sent to be read.
2. **`outline.md`:** one line a slide, written as a full-sentence claim, in story order; and the speaker notes.
3. **`theme.json`:** ground, text, one accent; one type family in 3 sizes; the grid and margins; 4 to 6 layouts (title, statement, figure, two-up, quote, close).
4. **From the person:** the source document, brand template, logo, any figures that must appear unchanged.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, a 10-slide pitch: goal: an investor understands the problem, the product and the ask in ten slides · look: white ground, near-black text, one accent; one sans family at 3 sizes; 6 layouts on a 12-column grid with 5 % margins; one idea a slide · fixed: the supplied numbers, logo and product screenshots · checks: `measure.layout` on each slide with text at least 24 px, contrast at least 4.5 and a 5 % safe margin; no more than 40 words a slide; then seen: the titles alone tell the story · judge at: slides 1, 3, 6 and 10 · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-slide-deck-and-presentation`; the style file, here `docs/styles/flat-vector.md`; `render-box-pages` (for `web.snapshot`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with slide deck and presentation"}`; `docs_list {q: "what number passes for slide deck and presentation"}`; `docs_list {q: "what should I do first on slide deck and presentation"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/outline.md` · `src/notes.md` · `src/theme.json` · `src/deck/index.html` · `src/deck/slides.json` · `assets/logo.svg` · `assets/figures/chart.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.snapshot` of the deck page in `src/deck/`, one item a slide (the page shows slide n at n seconds), as saved in the recipe; it writes one PNG a slide. A few seconds a slide by the operation's own estimate, not timed here. To change a take, edit the source and save a new version, never new arguments.
**Judge.** On slides 1, 3, 6 and 10: `measure.layout` passes minimum text size, contrast, margin and overlap; word count within the limit; the titles on one `image.sheet` read as the outline. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. For a .pptx deck, `measure.slides` gives each slide's words, elements and empty share against the limits. For an editable copy, `slides.write` turns the deck's titles, lines, pictures and notes into a .pptx.
**Ladder.** 1 titles only on grey slides in story order, check: the titles alone tell the story; count fits the talk length · 2 layouts with real words, check: word limit and layout check pass on every slide · 3 theme: type, colour, grid (lookup), check: contrast and minimum size pass; one accent · 4 figures and pictures (lookup), check: each figure has one finding and is legible from the back of a room · 5 PDF and notes, check: the PDF has one page a slide in order; every slide has notes · 6 build steps or a recorded run-through (lookup), check: the last frame of each build equals the approved slide. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: type and data. Not for a generator: a generated illustration may sit on a slide.

## Steps

1. **Write the outline as claims:** one full-sentence title a slide. Count slides against the talk length (about one a minute for a talk).
2. **Choose a layout a slide** from the theme's 4 to 6; no one-off layouts.
3. **Build the deck as one page** that shows slide n when sought to n seconds, reading `slides.json` and `theme.json`; text stays text.
4. **Snapshot** every slide in one `web.snapshot` call with items.
5. **Measure** each slide with `measure.layout` and count its words. Over the limit: split the slide, never shrink the type.
6. **Review the contact sheet** (`image.sheet`): rhythm of layouts, titles as a story, one accent.
7. **Export** the PDF with `web.pdf` (one page a slide by the page's own print CSS). A long report or poster can be set with `typst.compile`.
   A text-led deck the person wrote in Markdown can go straight through `slides.marp` (theme, `---` between slides.marp runs marp-cli 4.5.1 with the image's Chrome.
   slides, `format` pdf); check that `out/deck.json` counts the slides you wrote, then `measure.slides` the PDF.
8. **Notes:** what is said goes in `notes.md`, not on the slide.

A worked source-only world for the smallest version is in `examples/common/grid/slide-deck-and-presentation/` (written from reading, not run).

## Add complexity in this order

1. Titles in order.
2. Words in layouts.
3. Theme.
4. Figures (from `render-box-infographic-and-diagram`).
5. Pictures and screenshots.
6. Notes and PDF.
7. Build steps within a slide.
8. A recorded run-through with voice (`render-box-explainer`).

## Sub-kinds

- **Pitch deck:** problem, product, proof, market, ask; about ten slides.
- **Talk slides:** few words, big type; the speaker carries the detail.
- **Report-out or review:** read without a speaker, so one finding a slide stated in the title.
- **Lesson:** one concept a slide, a check question every few slides.
- **Conference poster:** one large page read from two metres; sections on a grid.
- **Document to deck:** claims pulled from the document's headings, figures reused unchanged.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | core | Workshop and lesson decks with sketched figures. | nothing |
| Flat vector (`flat-vector`) | core | The default deck: clean shapes, one accent, big type. | nothing |
| Motion graphics (`motion-graphics`) | core | Slides with build steps; each build is a seekable timeline ending on the still. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Statement slides where the words are the picture. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | Editorial decks in two inks; hierarchy by size and space. | nothing |
| Photoreal 3D (`photoreal-3d`) | works | Product renders as full-bleed slides. | nothing |
| Stylized 3D (`stylized-3d`) | works | 3D hero objects on title and section slides. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Isometric figures for product and system slides. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Storybook and concept decks. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Cut-paper lesson decks. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Scholarly and museum decks with engraved figures. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glossy keynote looks; keep text on solid panels. | nothing |
| Pixel art (`pixel-art`) | works | Game pitch decks. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Halftone photo treatment for editorial decks. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | works | Thin-line technical decks. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Themed tech talks; effects on grounds, never on text. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | History and documentary pitch decks. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Game and film pitch decks with interface-style frames. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Themed talks and event decks. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

None. A recorded run-through takes narration by the explainer skill.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Text size | `measure.layout` `min_font_px` | 24 px at 1080p for a talk, 18 px for a read deck |
| Words a slide | count from `slides.json` | 40 at most for a talk |
| Margin | `measure.layout` `safe_margin` | 5 percent |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |
| PDF | page count | equals the slide count |

## Not available yet

- Keynote files, and a .pptx that keeps a page's styling: `slides.write` carries text, pictures and notes only.
- A density check for a deck built as web pages: `measure.slides` reads a .pptx; for pages, words are counted from the data file and layout measured a slide at a time.
- Presenter view with notes and a timer.
- Reading a supplied brand template file.
