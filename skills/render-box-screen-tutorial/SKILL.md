---
name: render-box-screen-tutorial
description: Make a polished step-by-step how-to on real software, one to ten minutes: one action a step, the cursor and a zoom on the control used, numbered step captions, a voice from the script and chapters. Use it for "a tutorial on how to set up X in our app", "a help center video", "onboarding training for our software", "a screencast with zooms on each click". Not for a short promotional walkthrough (render-box-app-and-website-demo) or an animated lesson on an idea (render-box-explainer).
---

# Screen tutorial

Use it when a viewer must be able to repeat every step afterwards. A short promotional tour goes to `render-box-app-and-website-demo`; an idea taught with pictures to `render-box-explainer`.

## What done looks like

- One film at 1920x1080, 30 fps, every step numbered and matching `src/steps.json` in order.
- Each click lands on the named control; the zoom holds the control at least 1 second before and after the click.
- Captions and step titles pass the layout check; chapter times listed in `chapters.txt`.
- The interface stays as it is: real labels, no invented controls, private data replaced.

## Define the look first

1. **`brief.md`:** who is learning, the task they finish, the software version, the length.
2. **`steps.json`:** one entry a step: the screen, the control, the action, the line said.
3. **`look.json`:** the frame around the screen, caption style, cursor size, zoom limit (at most 2.5x).
4. **From the person:** captures or the screens rebuilt as HTML, test data, brand colours.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, a five-step setup: goal: a new user connects an account in five steps without pausing · look: screen on a pale frame, numbered step badge top left, captions bottom centre in one sans at 2 sizes, cursor 1.5x, zooms at most 2x with eased moves · fixed: the real labels and the step order · checks: `measure.layout` on every step frame with a 5 % margin, 28 px captions, contrast 4.5; `media.verify` for length; then seen: each click is visible · judge at: the middle second of every step · trial limit: 3 branches a rung, 10 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-screen-tutorial`; the style file, here `docs/styles/flat-vector.md`; `render-box-pages` (for `web.capture`); `render-box-speech` (for `audio.speak`); `render-box-vision-measure` (for `measure.layout`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with screen tutorial"}`; `docs_list {q: "what number passes for screen tutorial"}`; `docs_list {q: "what should I do first on screen tutorial"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/steps.json` · `src/tutorial/index.html` · `src/tutorial/screens/` · `src/script.md` · `assets/brand.json`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture` of the page in `src/tutorial/` for the whole length, as saved in the recipe; the page plays the steps, cursor and zooms from `src/steps.json`. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At the middle second of every step (for a five-step setup 3, 9, 15, 21 and 27 seconds): `measure.layout` on the step frame (margin, overlap, minimum caption size, contrast, the step title expected); the step order read back equals `src/steps.json`; `media.verify` for length and sound. Then look. Compare with the parent at the same seconds. A fail names its cause and the direction of the next change.
**Ladder.** 1 screens in order with step titles, no motion, check: every step of `src/steps.json` appears once, in order · 2 cursor and clicks, check: each click lands on the named control · 3 zooms and holds (lookup), check: zoom at most the stated limit; 1 second holds · 4 captions and voice, check: `measure.layout` passes on every step frame · 5 frame, intro and chapter cards in the style (lookup), check: the interface itself is unchanged · 6 chapters and end summary, check: chapter times match the step starts. Use the lowest rung that meets the request; go up one at a time. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: real software, one action a step. Not for a generator.

## Steps

1. **List the steps** in `src/steps.json` from a real run of the task; one action each.
2. **Rebuild each screen** as HTML from the captures, real labels, test data in place of private data.
3. **Script the voice** one line a step; time it with `audio.speak` and `audio.align`.
4. **Drive the cursor and zoom** in the page from the step list; ease every move.
5. **Check every step frame** with `web.snapshot` and `measure.layout`.
6. **Capture** with `web.capture`; mix voice with `mix.build`; join chapters with `media.concat`; check with `media.verify`.

## Add complexity in this order

1. Screens in order with step titles.
2. Cursor and clicks.
3. Zooms with holds.
4. Captions and voice.
5. Frame, intro and chapter cards.
6. Chapters, summary and a vertical cut.

## Sub-kinds

- **Quick how-to:** under 90 seconds, one task.
- **Onboarding course:** chapters a few minutes each, a recap card each.
- **Release tutorial:** only what changed, before and after.
- **Developer tutorial:** terminal and editor screens, code typed at reading speed.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | A main route: the interface stays crisp, the style frames it. Style step: svg.render. | nothing |
| Motion graphics (`motion-graphics`) | core | A main route: the interface stays crisp, the style frames it. Style step: web.capture (eased motion page). | nothing |
| Stylized 3D (`stylized-3d`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: blender.render (stylized materials). | nothing |
| Isometric and miniature (`isometric-and-miniature`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: kit.isometric. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: image.torn_edge. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: image.boil. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: web.capture (type moved on word times). | nothing |
| Pixel art (`pixel-art`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: image.pixel_clean. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: image.datamosh. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: image.palette_lock. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: video.corner_pin (graphics tracked onto supplied footage). | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Works for the frame, intro and chapter cards; the interface itself stays as it is. Style step: glsl.render (scanlines and bloom). | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (lit studio scene). | nothing |
| Toon and cel (`toon-and-cel`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (toon shading). | nothing |
| Anime (`anime`) | rare | Rare for this project type; no worked example was found. Style step: image.anime_fx on the rendered frames. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (low-poly, nearest-neighbour textures). | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Rare for this project type; no worked example was found. Style step: model.bake > blender.render. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Rare for this project type; no worked example was found. Style step: image.watercolour. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Rare for this project type; no worked example was found. Style step: image.hatch. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Rare for this project type; no worked example was found. Style step: puppet.render. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (abstract forms). | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (glass and liquid shaders). | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Rare for this project type; no worked example was found. Style step: image.dither. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Rare for this project type; no worked example was found. Style step: glsl.render. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Rare for this project type; no worked example was found. Style step: svg.strokes. | nothing |
| Analog film and archive (`analog-film-and-archive`) | rare | Rare for this project type; no worked example was found. Style step: image.film_look. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Rare for this project type; no worked example was found. Style step: splat.camera_path. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | rare | Rare for this project type; no worked example was found. Style step: blender.render (hard-surface). | nothing |

## Sound

A calm voice at -16 LUFS; a soft click on each click; music only on intro and outro.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Caption size | `measure.layout` `min_font_px` | 28 px at 1080p |
| Zoom | page setting | at most 2.5x |
| Hold on the control | page timing | 1 second before and after |
| Contrast | `measure.layout` `min_contrast` | at least 4.5 |

## Not available yet

- A click-landing check from the video itself: today the page's own step log states where the cursor went.
- Recording a live desktop app: screens are rebuilt as HTML.
