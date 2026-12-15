---
name: render-box-channel-and-broadcast-package
description: Make a matched graphics kit for a channel, show or stream - opener, outro or end screen, name straps in two sizes, transitions, subscribe or alert animation, stream frames and loops - all sharing one set of fonts, colours and one motion idea. Use it for "an intro and outro for my YouTube channel", "a lower-third pack in our brand colours", "stream overlays and a starting-soon screen", "transitions that match our logo animation", "an opener for our weekly show". Not for one logo animation, captions for one video or a whole edited episode.
---

# Channel and broadcast package

Use it when someone wants a kit of matching pieces rather than one video. Send a single logo animation to `render-box-title-and-logo-sting`, captions for one video to `render-box-social-short-with-captions`, and a list of names to fill into one template to `render-box-templated-batch-video`.

## What done looks like

- A kit: an opener of 3 to 5 seconds; an outro or end screen of 10 to 20 seconds with empty slots for video cards; name straps (lower thirds) in two sizes; three to five transitions of 0.5 to 1 second; a subscribe or alert animation; for streamers, frame graphics, a starting-soon loop and a webcam border.
- Every piece at 1920x1080 and 1080x1920, 30 or 60 frames a second, as a video on the brand ground, as a PNG sequence with transparency, and as an editable page template with text variables.
- Checks passed: all pieces share the same two fonts, three colours and one easing curve; the longest expected name fits each name strap (`measure.layout`); edges are clean on a checkerboard and on bright footage; loops are seamless; one contact sheet shows the whole kit together.

## Define the look first

- **Brand inputs:** the logo as vector, two fonts, three colours. If any is missing, propose it and get a yes.
- **One motion idea** used everywhere: a wipe direction, a shape, a bounce.
- **Style:** usually Motion graphics, Flat vector, Kinetic typography, Glitch, CRT and Y2K screen, Abstract 3D motion design or Glass and liquid gloss. For an analog tape or broadcast look on a finished clip, `sandbox.run` can call ntsc-rs-cli (ntsc-rs 0.9.7, which loads the image's GStreamer plug-ins, gstreamer, at run time).
- **The list of pieces** and the text fields each takes.
- **Where it will be used** (an editor, streaming software); that decides the formats.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Motion graphics, sub-look Liquid motion: goal: A channel kit in Motion graphics: 4-second opener, one lower third, one transition, one end screen · look: palette: dark ground, light ink, one accent; Camera and format: virtual 2D camera, 4 % push; Motion: expo out 500 ms, staggers; Animate on a paused timeline; System: two fonts, three colours and one easing curve shared by every piece · fixed: what the person supplied (product, logo, footage, words, data) · checks: the longest name (28 characters) fits the lower third in the layout file; all pieces use only the three declared colours within delta E 5; nothing is static for more than 2 seconds; then seen: it reads at phone size and nothing looks unfinished · judge at: seconds 0.5, 2, 4 and 5.5 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-channel-and-broadcast-package`; the style file, here `docs/styles/motion-graphics.md`; `render-box-vision-measure` (for `measure.layout`); `render-box-web-motion-libraries` (for `web.capture`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with channel and broadcast package"}`; `docs_list {q: "what number passes for channel and broadcast package"}`; `docs_list {q: "what should I do first on channel and broadcast package"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/index.html` · `src/kit.js` · `src/timeline.js` · `src/layout.json` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `web.capture {fps: 30, seconds: 6}` on `src/index.html` as saved in the recipe; it writes the page as video. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At seconds 0.5, 2, 4 and 5.5: `measure.layout` with the 28-character name in the lower third; every colour within delta E 5 of the three declared. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: framing and timing approved · 2 one look frame in Motion graphics, approved before motion, check: three colours only; approved before motion · 3 alert and subscribe animations (lookup), check: the alert reads at 320 px wide · 4 sound hits from `sound.design` on opener and transition (lookup), check: each hit within 1 frame of its move · 5 secondary motion and overshoot on every entrance (lookup), check: nothing static for more than 2 seconds. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **code first**. Best for the code route: a matching kit of type, layout and timing reused across many videos. Not for a generator, which cannot keep the kit identical: a generated texture may be one of its sources.

## Steps

1. **Tokens.** Write `kit.json`: colours, fonts, sizes, corner radius, one easing curve, in and out durations (for example 12 frames in, 8 out). Every page reads it.
2. **The move, then the opener.** Decide the kit's move on the name strap, the piece used most (step 3), then build the opener from it as a page (`render-box-pages`) and render with `web.capture {fps, seconds}`; the page sets its own size and length and reads its libraries from `vendor/`. Change the idea here; every later piece copies it.
3. **Name straps.** Set the type first, in two weights. A line or box draws on over 1 to 1.5 seconds with eased keys; the name slides out from behind it under a matte; the role follows a few frames later; the exit is the entrance reversed. Parent every layer to one control so the piece moves and scales as one. The template sizes its plate to the text. Send `web.snapshot` items for the shortest and the longest name. `measure.layout` reads an SVG frame or a `render.layout.v1` JSON, never a PNG, so the page's script also writes its text boxes as a layout file for the longest-name check.
4. **Transitions.** Full-frame wipes with a transparent hole that opens; the cut happens under the covered frame. Mark the cut frame in the kit's notes.
5. **End screen, alerts, frames and loops.** Reuse the tokens; leave safe areas for the platform's own elements. Check each loop's seam with `measure.visual {expect: "same"}` on the frame after the last against the first.
6. **Export.** `web.capture` writes video with no alpha. Deliver transparency as PNG sequences: `web.snapshot` with one item per frame time on a page with a transparent ground, or `blender.render` frames for 3D pieces. Deliver simple vector motion as Lottie JSON too and prove it plays with `lottie.render`.
7. **Contact sheet.** `image.sheet` of the mid-frames of every piece, once on a checkerboard and once on a photo. Judge the kit as a set.

A worked source for the smallest version is in `examples/common/grid/channel-and-broadcast-package/` (written from reading, not run).

## Add complexity in this order

1. Static plates with correct type.
2. In and out animation.
3. The shared motion idea on every piece.
4. Transparent exports.
5. Long-text handling.
6. Sound hits for the opener and the alerts (`sound.design`).
7. A 3D or glass treatment.
8. Vertical versions, laid out again, never cropped.

## Sub-kinds

- **Creator pack:** opener, end screen, name strap, subscribe prompt.
- **Streamer pack:** frame graphics, alerts, starting-soon and be-right-back loops, webcam border, a stinger transition with a marked cut frame.
- **Show or podcast pack:** an episode title card with number and guest fields, segment bumpers.
- **News or sports pack:** tickers, score bugs, full-screen stats. The text changes constantly, so the templates matter most.
- **Event pack:** opener, plus speaker name straps from a list (`render-box-templated-batch-video` runs the batch).
- **3D news opener:** reduce the look to primitives, build a grid of tiles whose pivot sits on one edge, and sweep a falloff across the grid so the tiles flip in a wave and uncover the channel mark. Render with `blender.render` and join the frames with `ffmpeg.run`.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Flat vector (`flat-vector`) | core | Lower thirds and end screens as vector templates with text variables; test the longest name. | nothing |
| Motion graphics (`motion-graphics`) | core | Every piece shares one easing curve, two fonts and three colours; export each with alpha. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Openers built from the channel name and tagline; three to five seconds. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Rendered 3D opener plus matching 2D pieces that borrow its colours and shapes. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Glass lower thirds need live blur of the video behind; deliver as a template, not baked alpha. | no caustics or dispersion preset |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | core | Gaming and music channels; apply glitch in short bursts on cuts and keep text readable. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Stylized 3D (`stylized-3d`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | nothing |
| Toon and cel (`toon-and-cel`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | no packaged toon shader and outline preset |
| Anime (`anime`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | face shadow map and on-twos retime are not packaged |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | no vertex-snap and affine-warp shader preset |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | no paper and clay texture kit |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | no line-boil helper |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | nothing |
| Pixel art (`pixel-art`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | no dither operation; the pass is hand-written each time |
| Shader and generative (`shader-and-generative`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | multi-buffer shaders are not supported |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as a themed kit; keep timing and fonts identical across pieces. | nothing |
| Photoreal 3D (`photoreal-3d`) | rare | A niche theme; the kit still needs clean alpha and text room. | nothing |
| Isometric and miniature (`isometric-and-miniature`) | rare | A niche theme; the kit still needs clean alpha and text room. | nothing |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | A niche theme; the kit still needs clean alpha and text room. | no watercolour pigment simulation |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | A niche theme; the kit still needs clean alpha and text room. | hatching post-process is not in the image |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | A niche theme; the kit still needs clean alpha and text room. | nothing |
| Footage with VFX (`footage-with-vfx`) | rare | A niche theme; the kit still needs clean alpha and text room. | nothing |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | core | The style's home ground. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | works | Hologram sub-look as a package. | nothing |

No fit: Hand-painted 3D, Splat and scanned reality.

## Sound

A sonic logo of 2 to 4 seconds in one key, matching short stings and transition whooshes as a family; -23 or -24 broadcast, -14 online. Make the hits with `sound.design`, the notes with `music.render`, and set levels with `mix.build`; check with `sound.measure`. For an online package that must match the channel's
existing music, `audio.master_match` the bed to one of its released tracks.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Longest name fits | `measure.layout` on the layout file | no overflow, inside the safe margin, at least the minimum font size |
| Loop seam | `measure.visual` | `expect: "same"` |
| A Lottie piece plays | `lottie.render` | renders every frame |
| Hard cuts where planned | `measure.cuts {cuts, tolerance_frames: 2}` | hard cuts only; it does not see wipes or dissolves |
| Delivery files | `media.verify` | size, frame rate and duration as asked |

## Not available yet

- A video file with an alpha channel (ProRes 4444 or VP9 with alpha): `media.transcode` has no pixel-format parameter. Deliver PNG sequences. Whether a page's transparent ground survives into a `web.snapshot` PNG needs one test before a kit promises it.
- Ready-made shader transitions, per-glyph text splitting libraries and burst libraries are not in the image unless the page ships them in `vendor/`.
- Blender EEVEE on GPU machines is being built; `blender.render` draws with Cycles today.
