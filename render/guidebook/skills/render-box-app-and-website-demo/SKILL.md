---
name: render-box-app-and-website-demo
description: Make a demo or launch video for software - screens rebuilt as clean layers with real text, an eased cursor, press states, zooms to the active region, captions timed from a voice, music and interface sounds - in 16:9 with a square or vertical cut. Use it for "a launch video for our app", "a 30-second walkthrough of the dashboard", "turn these screenshots into a product demo", "the three main features with a cursor clicking through", "an App Store preview video". Not for a physical product, a concept explained with characters or diagrams, or a clip built around a person talking.
---

# App and website demo

Use it when software is the subject. Send a physical product to `render-box-product-ad`, a concept explained with characters or diagrams to `render-box-explainer`, and a clip built around a person talking to `render-box-talking-presenter`. The pages themselves follow `render-box-pages`, `render-box-web-motion-libraries` and `render-box-timefunc`.

## What done looks like

- 20 to 60 seconds; 16:9 for the site and a 1:1 or 9:16 cut for stores and feeds; 30 or 60 fps; captions in the picture; music under.
- Every screen is rebuilt as clean layers, never a raw recording. Interface text is readable at phone size: at least 28 px tall at 1080 wide.
- Checks passed: `measure.layout` on each scene's layout file; a caption for every spoken line, timed from the voice; no more than one feature a shot; a clear call to action held 2 seconds.

## Define the look first

- **Audience and the single promise** of the product, as one hook line for the first two seconds.
- **Three to five moments** worth seeing, each as: the screen, the control that is used, what changes.
- **Style:** Flat vector, Motion graphics, Kinetic typography, Glass and liquid gloss, or Isometric and miniature.
- **Frame:** a device frame or frameless; a light or dark interface; brand colours and fonts.
- **Voice or no voice;** the music.
- **From the person:** screenshots or the page's own HTML and assets, the logo, fonts, the call to action.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics, sub-look Liquid motion: goal: A 30-second demo of three features of a supplied app in Motion graphics · look: palette: dark ground, light ink, one accent; Camera and format: virtual 2D camera, 4 % push; Motion: expo out 500 ms, staggers; Animate on a paused timeline; Interface text: real interface text stays crisp and readable, at least 3 % of frame height, whatever the style does around it · fixed: what the person supplied (product, logo, footage, words, data) · checks: every interface label in the layout file passes `measure.layout` (min contrast 4.5); a caption appears within 3 frames of each spoken line; nothing is static for more than 2 seconds; then seen: it reads at phone size and nothing looks unfinished · judge at: seconds 0.5, 5, 10, 15 and 19.5 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-app-and-website-demo`; the style file, here `docs/styles/motion-graphics.md`; `render-box-vision-measure` (for `measure.layout`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with app and website demo"}`; `docs_list {q: "what number passes for app and website demo"}`; `docs_list {q: "what should I do first on app and website demo"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/timeline.js` · `src/layout.json` · `assets/screens/`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 20}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At seconds 0.5, 5, 10, 15 and 19.5: `measure.layout` on `src/layout.json`, min_contrast 4.5, for every interface label. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: framing and cut times approved · 2 one look frame in Motion graphics, approved before motion, check: labels pass contrast 4.5; approved before motion · 3 cursor, press states and zooms (lookup), check: the cursor lands inside each target; the press state shows within 3 frames · 4 voice with captions timed by `audio.transcribe` (lookup), check: a caption within 3 frames of each spoken line · 5 secondary motion and overshoot on every entrance (lookup), check: nothing static for more than 2 seconds. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: product screens must be the real software. Not for a generator: use screens rebuilt as HTML from captures.

## Steps

1. **Bring the interface in.** A worker has no internet and `web.snapshot` renders only a page built from the call's own files, so a live site cannot be visited or recorded. The screens arrive as screenshots or as HTML and assets, and are rebuilt as HTML with real text.
2. **Script.** One sentence a step, about 2.5 words a second. If there is a voice, make it first with `audio.speak` and time it with `audio.transcribe`.
3. **Scenes.** One composition per moment: the screen, an eased cursor path to the control, a press state, the result, a zoom to the active region and a short label. The cursor, the zooms and the screen changes all live in one page timeline.
4. **Look pass.** Render one scene with `web.capture` and judge size, contrast and pace. If text is small, zoom further or simplify the screen; never shrink the frame. The page's script also writes its text boxes as a `render.layout.v1` JSON, because `measure.layout` never reads a PNG.
5. **Render all scenes** with the caption text timed from the word times, then join with `media.concat {clips, width, height}`.
6. **Sound.** Music and two or three interface sounds from `sound.design`, balanced with `mix.build`, laid under the picture with `ffmpeg.run`. Check with `media.verify`.

A worked source for the smallest version is in `examples/common/grid/app-and-website-demo/` (written from reading, not run).

## Add complexity in this order

1. Static screens in sequence with labels.
2. Cursor and press states.
3. Zooms.
4. Transitions that carry an element from one screen to the next.
5. A device frame or a 3D tilt.
6. Glass or depth effects.
7. Voice.
8. Sound.

## Sub-kinds

- **Launch video:** hook, problem, three features, proof, call to action.
- **Narrated click-through:** every step in order; also exported as a written guide with stills (`web.snapshot` items, `web.pdf`).
- **Store preview:** no voice, 15 to 30 seconds, the platform's size rules.
- **Website hero loop:** 6 to 10 seconds, silent and seamless (`render-box-seamless-loop-and-generative-artwork`).
- **Feature announcement:** one feature, 10 to 15 seconds, for social feeds.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Isometric and miniature (`isometric-and-miniature`) | core | Screens float as tilted cards in an orthographic scene; good for showing several surfaces at once. | nothing |
| Flat vector (`flat-vector`) | core | Screens rebuilt as clean layers; only the active control moves; text must read at phone size. | nothing |
| Motion graphics (`motion-graphics`) | core | Cursor path eased and exaggerated; zoom to each active region; one feature per shot. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Benefit lines carry the video; screens appear as proof between lines. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Panels refract a colourful backdrop; keep interface text sharp above the glass layer. | no caustics or dispersion preset |
| Stylized 3D (`stylized-3d`) | works | Works as a frame or backdrop around clean, readable screens. | nothing |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works as a frame or backdrop around clean, readable screens. | no vertex-snap and affine-warp shader preset |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works as a frame or backdrop around clean, readable screens. | no line-boil helper |
| Abstract 3D motion design (`abstract-3d-motion-design`) | works | Works as a frame or backdrop around clean, readable screens. | nothing |
| Shader and generative (`shader-and-generative`) | works | Works as a frame or backdrop around clean, readable screens. | multi-buffer shaders are not supported |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works as a frame or backdrop around clean, readable screens. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works as a frame or backdrop around clean, readable screens. | nothing |
| Footage with VFX (`footage-with-vfx`) | works | Works as a frame or backdrop around clean, readable screens. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | A brand-led exception; the interface itself stays crisp. | nothing |
| Toon and cel (`toon-and-cel`) | rare | A brand-led exception; the interface itself stays crisp. | no packaged toon shader and outline preset |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | A brand-led exception; the interface itself stays crisp. | no paper and clay texture kit |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | A brand-led exception; the interface itself stays crisp. | nothing |
| Pixel art (`pixel-art`) | rare | A brand-led exception; the interface itself stays crisp. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | A brand-led exception; the interface itself stays crisp. | no dither operation; the pass is hand-written each time |
| Analog film and archive (`analog-film-and-archive`) | rare | A brand-led exception; the interface itself stays crisp. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | rare | Do not put the tape layer on the app. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | The app stays untreated on a screen. | nothing |

No fit: Anime, Hand-painted 3D, Painted, watercolour and matte, Pen-and-ink and engraving, Plotter and geometric line art, Splat and scanned reality.

## Sound

Voiceover or none, light electronic bed, small interface sounds (tap, toggle, success) on each action; -14 to -16.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Interface text size | `measure.layout {min_font_px}` on the layout file | at least 28 px at 1080 wide |
| Contrast and safe margin | `measure.layout {min_contrast, safe_margin}` | pass on every scene |
| Voice pace | script | about 2.5 words a second |
| Call to action | timeline | held 2 seconds |
| Delivery files | `media.verify` | size, frame rate, duration |

## Not available yet

- Recording a live site or app: there is no screen recording and no internet on a worker.
- Motion-planning pattern libraries, a second code-first scene engine, element morph libraries, ready-made shader transitions and per-glyph headline libraries, unless the page ships them in `vendor/`.
