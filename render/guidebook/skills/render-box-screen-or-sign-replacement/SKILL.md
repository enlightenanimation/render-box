---
name: render-box-screen-or-sign-replacement
description: Pin a flat picture or clip to a flat surface in filmed footage - an app recording on a hand-held phone, a new dashboard on a laptop or monitor, different content on a background TV, a new ad on a billboard or shop sign, another poster on a wall - so that it does not slide, fingers stay in front, the glass still reflects, and focus, blur and black level match the shot. Use it for "put my app's screen recording on the phone in this video", "replace what's on the laptop", "change the billboard to our ad", "swap the poster on the wall". Not for adding a 3D object or effect, a device rendered entirely in the computer, or a label on a curved bottle.
---

# Screen or sign replacement

Use it when one flat surface in a filmed shot gets new content. Send an added 3D object or effect, and a label wrapped round a bottle or can (a curved surface), to `render-box-vfx-shot-on-footage`; send a demo made entirely in the computer with a rendered device to `render-box-app-and-website-demo`.

## What done looks like

- The same clip with the same length, rate and size, with the new content on the surface.
- The insert does not slide against the bezel (under half a pixel), and its corners meet the surface's corners, rounded ones included.
- Fingers and objects in front stay in front. Reflections or glare on the surface are still there.
- The insert's blacks are no darker than the plate's; focus and motion blur match frame by frame; text in the insert is readable where it has to be read.
- Outside the surface nothing changed.

## Define the look first

1. **The surface:** phone, laptop, monitor, TV, billboard, poster, shop sign, wall. One plane per insert.
2. **The insert:** a still, a screen recording or an animation; its aspect against the surface's; whether it must play in step with a tap or a gesture.
3. **Plate facts,** from sampled frames: the screen filmed on, off, or with tracking markers; whether it leaves the frame; whether anything crosses it; how much the camera or device moves; whether it is in focus.
4. **The track source:** the bezel and its corners first; content on a lit screen second; markers if present. A blank, switched-off screen with a thin bezel is the hard case.
5. **Reflections:** keep the real ones (screen filmed off) or make them (screen filmed on).
6. **The style:** Footage with VFX by default; Flat vector or Motion graphics when the insert is designed content; Glitch, CRT and Y2K screen when the surface is an old monitor.
7. **From the person:** the plate, and the insert at the surface's resolution or higher.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Flat vector, sub-look App on a phone: goal: A filmed phone shows our app while a thumb scrolls · look: interface stays locked to the bezel; Thumb passes in front of the interface; Screen keeps a faint real reflection; Interface responds on the thumb's touch frames; Blacks on the screen are dark grey, not pure black · fixed: what the person supplied (product, logo, footage, words, data) · checks: corner slide under 1 px; no insert pixels over the thumb; insert black level above 0.02; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 30, 60, 90 and the last · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-screen-or-sign-replacement`; the style file, here `docs/styles/flat-vector.md`; `render-box-lottie-thorvg` (for `sandbox.run`); `render-box-vision-measure` (for `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with screen or sign replacement"}`; `docs_list {q: "what number passes for screen or sign replacement"}`; `docs_list {q: "what should I do first on screen or sign replacement"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/track_and_insert.py` · `src/corners.json` · `src/insert/index.html` · `assets/plate.mp4`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `sandbox.run {entry: "src/track_and_insert.py"}` as saved in the recipe; it writes the composite and a slide report. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 30, 60, 90 and the last: `measure.visual` of the plate away from the screen, expect same, min_ssim 0.99; corner slide under 1 px from the report. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 corner track with a grid insert, check: corner slide under 1 px with a grid insert · 2 page animation timed to touches, check: touches land within 2 frames · 3 thumb matte (lookup), check: no insert pixel over the thumb · 4 glare and black lift (lookup), check: insert black level above 0.02; glare kept · 5 blur and grain (lookup), check: the insert is as soft and as grainy as the plate. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: the new screen content must be exact and pinned to the surface. Not for a generator, which redraws text.

## Steps

1. **Ingest.** `media.probe`, then `video.frames` for 8 to 12 stills. Pick the reference frame: the surface at its largest, sharpest and uncovered.
2. **Mark the four corners** on the reference frame, in order, at the true corners of the display area (inside the bezel).
3. **Track the plane.** `video.planar_track` does this from the four corners and fails the call on drift; `video.corner_pin` then lays the insert on its track. For a surface it cannot hold, a `sandbox.run` script with OpenCV detects features inside and just round the surface, matches frame to frame, fits a homography with outlier rejection and chains it both ways from the reference frame. Prefer points on the bezel and on fixed marks; avoid moving reflections. Save one 3 by 3 matrix a frame, and the residuals.
4. **Test the track before using it.** Warp the plate by the inverse matrices (the surface must sit still in that check clip) or pin a checkerboard, and sample frames. Drift: re-mark on a second reference frame and blend, or restrict features to the bezel. High residuals on a bending surface mean it is not a plane.
5. **Prepare the insert.** Make it from a page with `web.capture` or `web.snapshot` when it is designed here. Convert to linear light, fit it to the surface aspect by cropping (never stretching), and retime it so taps line up with the finger: list the finger-down frames first.
6. **Warp and matte.** In the same kind of script, warp the insert by each frame's matrix and matte it to the display shape, with the corner radius measured on the plate and a feather of half a pixel to one pixel.
7. **Occluders.** `video.segment` on fingers, hands or objects crossing the surface; soften the mask; lay the plate back over the insert through it.
8. **Reflections and glare.** Screen filmed off: take the plate's surface region, subtract its base black, and add it over the insert at 10 to 30 percent. Screen filmed on: make soft streaks and a broad gradient, move them with the inverse transform so they slide against the surface's motion, and add them inside the matte.
9. **Match the camera.** Blur the insert to the plate's focus; give it motion blur from the change in the matrix between frames; lift its blacks to the plate's screen black (never zero on a lit display); put a faint glow on the bezel and nearby skin (2 to 5 percent, wide blur); grain goes last.
10. **Look and measure.** Sample the start, middle, end and the fastest frame. `measure.visual` against the plate should show change only inside the surface. Encode with `media.transcode` and run `media.verify`.

Branch the feature region and the reference frame when the track drifts, the matte when corners fringe, and the reflection strength when it looks stuck on.

A worked source for the smallest version is in `examples/common/grid/screen-or-sign-replacement/` (written from reading, not run).

## Add complexity in this order

1. Corners on one frame and the insert pinned there.
2. The track through the shot, tested with a checkerboard.
3. A matte with rounded corners.
4. Occluders.
5. Black level and brightness.
6. Focus and motion blur.
7. Reflections and glare.
8. Glow spill and grain.

A background TV needs steps 1 to 6; a hand-held hero phone needs all eight.

## Sub-kinds

- **Hand-held phone:** fast motion, crossing fingers, rounded corners, strong reflections. The full path.
- **Laptop or monitor on a desk:** a locked or slow camera; watch the keyboard's reflection and darken the far edge by 5 to 15 percent for viewing-angle fall-off.
- **TV in the background:** out of focus; blur and black lift matter more than track precision.
- **Billboard or shop sign:** daylight and perspective, sometimes partly hidden; match the plate's contrast and keep cast shadows by multiplying a shadow matte.
- **Poster or wall art:** a matte surface with no reflections; the wall's texture and light gradient multiply through.
- **Tracking-marker screen:** track the markers, then cover them fully.
- **Content synced to a gesture:** the insert's timing is edited so the scroll follows the finger, before any warp.

**Track, then pin.** `video.planar_track` follows the surface from four corners and fails the call when the track drifts past `max_drift_px`; `video.corner_pin` lays the insert on that track and reads its last frame back. The pin is the warp and blend only: anything crossing the surface needs its own matte laid back over, and edges of that matte are hard today.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | App and website screens on phones and laptops: the main commercial use. | finger mattes are hard-edged: no soft matting operation |
| Motion graphics (`motion-graphics`) | core | Animated ads on billboards and designed content on monitors. | nothing |
| Footage with VFX (`footage-with-vfx`) | core | The home cell: the insert must be invisible as an effect. | no soft matting operation for occluders |
| Photoreal 3D (`photoreal-3d`) | works | A photoreal render shown on the filmed screen; match its black level. | nothing |
| Stylized 3D (`stylized-3d`) | works | Game or app footage in a stylised 3D look on a device. | nothing |
| Toon and cel (`toon-and-cel`) | works | A cartoon playing on the TV in a real room. | nothing |
| Anime (`anime`) | works | Same as toon; keep the insert's flat colours after the black lift. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | works | Posters and framed art: matte surface, so no reflections but wall light multiplies through. | nothing |
| Kinetic typography (`kinetic-typography`) | works | Moving words on signs; size type for the surface's on-screen size. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | works | Glossy interface demos on devices; the real screen glare must sit above the fake glass. | nothing |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Old monitors and TVs: the insert carries scanlines and the tube's curve. | Curved tube glass needs a slight bulge warp, not a pure plane. |
| Analog film and archive (`analog-film-and-archive`) | works | Replacing signs or posters in old footage. | Gate weave must be tracked as well as the surface. |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | rare | A retro game on a filmed screen; pair with a CRT layer for old sets. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | Little demand. | nothing |
| Hand-painted 3D (`hand-painted-3d`) | rare | Little demand. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | rare | Little demand. | nothing |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | rare | A sketch animating on a filmed notebook or whiteboard. | nothing |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Text or drawings replaced on a filmed page. | nothing |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Little demand. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | rare | Screensaver-like loops on background screens. | nothing |
| Pixel art (`pixel-art`) | rare | Keep hard pixels through the warp only when the screen is large in frame. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | E-ink and terminal screens; watch for moiré after the warp. | nothing |
| Shader and generative (`shader-and-generative`) | rare | Generative art on gallery screens. | nothing |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Little demand. | nothing |
| Limited palette and noir (`limited-palette-and-noir`) | rare | The plate's grade applies to the insert as well. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | A television in shot showing an old channel. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Interface read-outs as the screen content. | nothing |

No fit: Splat and scanned reality.

## Sound

Keep the production sound unchanged; add the screen's own audio only if it plays, band-limited and placed in the room.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Slide against the bezel | corner drift in the check clip | under half a pixel |
| Change outside the surface | `measure.visual` against the plate | none |
| Matte feather | the script | 0.5 to 1 pixel |
| Reflection strength | the script | 10 to 30 percent |
| File | `media.probe`, `media.verify` | length, rate and size equal to the plate's |

No shot was made for this skill: the track script and every limit are untested here, and OpenCV in the sandbox is taken from reading, not from a run.

## Not available yet

- A planar track and corner pin as one operation with its own drift check; `ffmpeg.run` does not offer the perspective filter, so even a locked shot is warped in a script.
- Soft mattes for fingers and hair (`video.segment` mattes are hard-edged).
- Point tracks and a mesh warp for a thin bezel, a hidden corner or a bending surface.

Procedure in the world tree: `procedure.md` beside this page.
