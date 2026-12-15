---
name: render-box-ui-screen-and-design-system
description: Design interface screens and the system behind them - a dashboard, an onboarding flow, a settings page, a mobile app's key screens, a component library with its tokens - as real pages built from one token file, with every screen snapshotted at its target sizes, text and contrast measured, and a specimen sheet as PDF. Use it for "design a dashboard for this data", "three screens for my app", "a design system with buttons, inputs and cards", "a dark mode of this screen", "a style guide from these brand colours". Not for a video of an existing product (render-box-app-and-website-demo) or game HUD art as sprites (render-box-2d-sprite-tileset-and-ui-kit).
---

# UI screen and design system

Use it when the deliverable is the interface itself: screens and the tokens and components they are made of. A film of an existing product goes to `render-box-app-and-website-demo`; game interface art as sprite sheets to `render-box-2d-sprite-tileset-and-ui-kit`.

## What done looks like

- One token file (colour roles, type scale, spacing, radius, shadow) that every page reads; no raw value in a component.
- A component page: each component in each state (rest, hover, focus, pressed, disabled, error).
- The key screens as pages, snapshotted at each target size (for example 390x844 and 1440x900), in light and dark if both are asked for.
- Text and contrast measured on every screen; nothing clipped or overlapping at any target size.
- A specimen sheet as PDF: tokens, components, screens.

## Define the look first

1. **`brief.md`:** who uses it and for what task, the 3 to 5 key screens, the target sizes, the platform conventions to follow.
2. **`tokens.json`:** colour roles (ground, surface, text, muted, accent, danger) not colour names; a type scale of 4 to 6 steps; a spacing scale on a 4 px base; radius and shadow steps.
3. **`content.json`:** real words and numbers for every screen, including the longest strings.
4. **From the person:** brand colours and fonts, an existing screen to match, accessibility level required.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, an analytics dashboard: goal: a dashboard where the week's number and its trend are read first · look: 6 colour roles, one sans family in 5 steps, a 4 px spacing scale, 8 px radius, one accent used only for the primary action and the key number · fixed: the brand accent, the supplied metrics and labels · checks: `measure.layout` with contrast at least 4.5 and text at least 12 px on each screen; no overlap at 390 and 1440 wide; `measure.visual` shows the dark screen differs from light only in colour; then seen: one primary action a screen · judge at: the dashboard, the empty state and the settings screen, each at 390 and 1440 wide · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-ui-screen-and-design-system`; the style file, here `docs/styles/flat-vector.md`; `render-box-pages` (for `web.snapshot`); `render-box-vision-measure` (for `measure.layout`, `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with ui screen and design system"}`; `docs_list {q: "what number passes for ui screen and design system"}`; `docs_list {q: "what should I do first on ui screen and design system"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/tokens.json` · `src/tokens.css` · `src/components/index.html` · `src/screens/dashboard.html` · `src/screens/settings.html` · `src/content.json` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.snapshot` of the screen pages in `src/screens/` at 0 seconds, one item a screen and size, as saved in the recipe; it writes one PNG an item. A few seconds an item by the operation's own estimate, not timed here. To change a take, edit the source and save a new version, never new arguments.
**Judge.** On the dashboard, the empty state and the settings screen at 390 and 1440 wide: `measure.layout` passes minimum text size, contrast, margin and overlap; `measure.visual` against the parent's snapshot shows change only where the edit was meant; the longest strings fit. Then look. Compare with the parent at the same times. A fail names its cause and the direction of the next change. `measure.tokens` on the tokens file and the style sheets lists every colour, font size and spacing written off the tokens, and each role pair's contrast.
**Ladder.** 1 grey wireframes of the key screens with real content, check: the task can be followed screen to screen; longest strings fit · 2 tokens applied: type and spacing scales, check: no raw values in components; layout check passes · 3 colour roles and the accent (lookup), check: contrast at least 4.5; one primary action a screen · 4 component states and the component page, check: every component shows every state · 5 second size and dark mode (lookup), check: no overlap at any target size; dark differs only in colour · 6 specimen PDF and a short demo (lookup), check: the PDF lists every token; the demo's last frame equals the approved screen. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: product screens and components must be real. Not for a generator.

## Steps

1. **List the tasks and screens;** write real content first, with the longest strings.
2. **Write the tokens** as roles and scales in `tokens.json` (W3C `$value` and `$type`), and generate every
   platform's file from it with `tokens.build {tokens: "tokens.json", platforms: ["css", "ios-swift", "android"]}`: tokens.build runs style-dictionary 5.8.0's command line in the image's Node.
   `out/css/variables.css` for the page, Swift and Android resources for the app. Its report must show every
   token once in each file. Write native sizes in rem (`0.25rem`), never `px`, which Style Dictionary multiplies
   by 16 on iOS, Android and Compose; leave durations and font stacks out of Swift and Compose. Components read only tokens.
3. **Build components** as plain HTML and CSS on one page, each in every state.
4. **Compose screens** from components; nothing styled on a screen that is not a component.
5. **Snapshot** every screen at every target size in one `web.snapshot` call with items.
6. **Measure** each with `measure.layout` (minimum text, contrast, safe margin, overlap). Compare each change with the parent by `measure.visual`.
7. **Review on one sheet:** `image.sheet` of all screens at one size; check hierarchy, alignment and one primary action a screen.
8. **Specimen:** a page of tokens, components and screens printed with `web.pdf`. A demo film of the screens is `render-box-app-and-website-demo`.

A worked source-only world for the smallest version is in `examples/common/grid/ui-screen-and-design-system/` (written from reading, not run).

## Add complexity in this order

1. Wireframes with real content.
2. Type and spacing scales.
3. Colour roles and one accent.
4. Component states.
5. Empty, loading and error screens.
6. A second size.
7. Dark mode from the same roles.
8. Motion for one transition.

## Sub-kinds

- **Dashboard:** the key number first; charts follow `render-box-infographic-and-diagram`.
- **Mobile app screens:** thumb reach, 44 px targets, safe areas.
- **Onboarding or checkout flow:** one decision a screen; progress shown once.
- **Settings and forms:** labels above fields, errors beside the field.
- **Component library:** the component page and tokens are the deliverable.
- **Brand style guide:** tokens and specimen without screens.
- **Game interface:** screens as pages; sprite export goes to the sprite row.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | The default product interface: clear shapes, one accent, role colours. | nothing |
| Motion graphics (`motion-graphics`) | core | The transitions and micro-interactions of a system, as seekable pages. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Translucent panels over a ground; measure contrast on the worst ground. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | core | Terminal and Y2K interfaces; keep text measurable under the effect. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | core | Monochrome and two-ink interfaces; hierarchy by weight and space. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Fictional interfaces and HUDs: thin lines, readouts, panel frames. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | Retro operating-system and teletext interfaces. | nothing |
| Stylized 3D (`stylized-3d`) | works | 3D icons and hero objects inside flat screens. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Retro game menus. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Isometric illustrations inside empty states and onboarding. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Soft clay-style components. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Sketch wireframes for early review. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | works | Editorial interfaces with engraved illustration. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Type-led landing screens. | nothing |
| Pixel art (`pixel-art`) | works | Game menus and HUDs on a pixel grid. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | 1-bit interfaces for small or e-ink screens. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Rare for this project type; no worked example was found. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | Rare for this project type; no worked example was found. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. | nothing |

## Sound

None.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Text size | `measure.layout` `min_font_px` | 12 px at least |
| Contrast | `measure.layout` `min_contrast` | 4.5 for text |
| Overlap and clipping | `measure.layout` at every target size | none |
| Touch targets | read from the page's own boxes | 44 px on touch screens |
| Change from parent | `measure.visual` | only where the edit was meant |

## Colour tokens by contrast (Leonardo)

Make the design system's colour scales with Leonardo (Apache-2.0) in a `sandbox.run` node entry
(`/opt/tools/nodekit/node_modules/@adobe/leonardo-contrast-colors/index.js`): one `Theme` per mode, the same `ratios`
in light and dark at their own `lightness`, so a token keeps its contrast in both. Write the values as the tokens and
check each text-on-surface pair at 4.5 or more.

## Not available yet

- A token check on the computed page: `measure.tokens` reads the CSS as written, so rem, em and calc values are still checked by a script in the page.
- Words for interface looks in the style columns: styles describe pictures, so interface conventions are stated in the brief.
- Export to design tools and to component code for a framework.
- Interaction testing of flows: `interactive.play` can click through pages, but no flow verifier is written.

## Exact grid sheets as SVG (satori)

For a style-guide sheet, card grid or UI board as vector, run a `sandbox.run` node script that imports satori from `/opt/tools/weblibs/node_modules/satori/dist/index.js`, builds rows of flex boxes with `gap` (satori has flexbox, not CSS grid) and a font read from `/usr/share/fonts` (TTF or OTF), and writes the SVG. Boxes land on whole pixels; check positions in the SVG against the stated grid. Source: https://github.com/vercel/satori (MPL-2.0).
