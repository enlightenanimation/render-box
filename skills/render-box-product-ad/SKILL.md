---
name: render-box-product-ad
description: Make a product film of 6, 15 or 30 seconds from one scene - orbit, macro detail, exploded view, feature callouts, held pack shot - in 16:9, 1:1 and 9:16, with type, music and designed sounds. Use it for "a 15-second ad for this bottle", "3D product animation from these photos", "hero shots of our headphones on a dark background", "an exploded view with feature callouts", "three aspect ratios of the same product film". Not for software and websites, a hook-first vertical clip with a presenter, or one still.
---

# Product ad

Use it when a physical product is the star. Send software and websites to `render-box-app-and-website-demo`, a vertical hook-first clip with captions and a presenter to `render-box-social-short-with-captions`, and one still to `render-box-key-art-poster-and-cover-still`.

## What done looks like

- A film of 6, 15 or 30 seconds in 16:9, 1:1 and 9:16 from one scene, 24 or 30 frames a second, ending on a held pack shot (product, logo, one line) of at least 1.5 seconds.
- Checks passed: label art and brand colours match the references; all type passes `measure.layout` and sits inside each platform's safe area; no visible noise in glass or liquid; the cuts fall where the beat plan put them (`measure.cuts`).

## Define the look first

- **The one thing** the viewer should remember: a feature, a feeling or an offer.
- **Style:** usually Photoreal 3D, Glass and liquid gloss, Abstract 3D motion design or Motion graphics. Copy that style file's answers into `look.md`.
- **Product source:** CAD or a mesh if supplied; otherwise model it to measured proportions from photos. Label art as a flat image.
- **Shot list** of five to eight moves: slow orbit, macro detail, exploded view, feature callout, in-use moment, pack shot.
- **Backdrop and light:** seamless dark, seamless light or a simple set; a large soft key, a rim, a top fill.
- **Music and the beat plan.** Write the bed with `music.render` at a known tempo so beat times are arithmetic, or read the beats of a supplied track in a `sandbox.run` script. The cut list is built from those times.
- **From the person:** the logo as vector, exact colours, label art, the line of copy.

Keep every script and input named below as source in one project world (`render-box-worlds`): write only source into a version, render once per version, and judge each render against its parent before the next change. Read the chosen style's file (`docs/styles/<style-slug>.md`) before the first render and again at the look step.

## Loop

**Look brief.** Fill `src/look.md` before any code; replace any line that would fit every request. Worked for Stylized 3D, sub-look Feature-animation character look: goal: A 15-second ad for one supplied product in Stylized 3D, ending on logo and call to action · look: palette: 4 to 6 hues and an accent; Camera and format: 35 to 85 mm, slightly high; Motion: smooth, eased, 24 fps; Exaggerate proportions, bevel every edge, use gradient ramps in place of photo textures, warm key and sky-blue fill; Palette: the product's own colours are fixed · fixed: what the person supplied (product, logo, footage, words, data) · checks: label art matches the supplied reference (`measure.visual`, expect match, score at least 0.8); end-card text passes `measure.layout` inside a 5 % safe margin; every material uses a palette hue within delta E 5; then seen: it reads at phone size and nothing looks unfinished · judge at: frames 1, 96, 192, 288 and 360 · trial limit: 3 branches a rung, 12 renders.
**Lookups.** `docs_list` then `docs_get` for: `render-box-product-ad`; the style file, here `docs/styles/stylized-3d.md`; `render-box-blender` (for `blender.preview`); `render-box-vision-measure` (for `measure.layout`, `measure.visual`). Again at each rung marked (lookup), and when a receipt is an hour old. **Ask when unsure.** Unsure of a creative choice, a setting or a tool, or you do not remember? Ask the index in plain words before you guess: the answer's `facts` hold the fact, its source and its page. Ready: `docs_list {q: "what goes wrong with product ad"}`; `docs_list {q: "what number passes for product ad"}`; `docs_list {q: "what should I do first on product ad"}`.
**Sources.** `world.render.json` · `src/look.md` · `src/build_scene.py` · `src/shots.json` · `src/endcard/index.html` · `assets/product.glb` · `assets/label.png` · `assets/logo.svg`. Never in the world: frames, video, audio renders, sheets, reports, caches, baked files.
**Trigger.** `blender.preview {script: "src/build_scene.py", frame_start: 1, frame_end: 360, samples: 8}` as saved in the recipe; it writes frames; final quality is the same recipe with the render operation on the tagged winner. Use preview quality while judging; one pull has not been timed yet. To change a take, edit the source and save a new version, never new arguments.
**Judge.** At frames 1, 96, 192, 288 and 360: `measure.visual` of the label crop at frame 360 against `assets/label.png`, 0.8 or more; `measure.layout` on the end card inside a 5 percent safe margin. Then look, and listen where there is sound. Compare with the parent at the same times. A fail names its cause and the direction of the next change.
**Ladder.** 1 grey shapes with final timing and framing, check: framing and cut times approved · 2 one look frame in Stylized 3D, approved before motion, check: label 0.8, palette delta E 5; approved before motion · 3 exploded view or feature callouts (lookup), check: each callout readable at phone size · 4 a simulated element (pour, cloth or particles) (lookup), check: nothing passes through anything; 24 fps cadence holds · 5 a rim light and a painted backdrop (lookup), check: the product still separates from the ground. Use the lowest rung that meets the request; go up one rung at a time, and down one when a check fails twice. Hosted: [frontier first](../render-box-generators/SKILL.md#hosted-frontier-first); maker decision **mixed**. Best for scenes, light and motion around the product, sent with the product photos as references. Not for the label, logo or exact model, which a generator can redraw: measure the label against the reference; when it fails, use the code route (the 3D product from its model). Hosted route: product photos > hero stills (image from references) > shots (first and last frames) > label check against the reference > end card in code.

## Steps

1. **Model or import.** `cad.build` for hard-surface products, or import the mesh; `blender.check` for scale and missing textures. If the proportions are off against the photos, fix them before anything else.
2. **Materials.** Build from named real materials (`material.synth` for tileable surfaces, `render-box-materials`). Apply the label as an image, never as 3D text. Give glass and liquid real thickness: index of refraction 1.33 for water, 1.45 to 1.52 for glass.
3. **Look frame.** One still of the pack shot with final light: `blender.preview`, then `blender.render`. Compare a front-on still, cropped to the label, with the brand reference using `measure.visual` (it reads at most 640 px wide). Light and material changes happen here.
4. **Camera moves.** Parent the camera to an empty at the product's centre; key eased moves of 2 to 4 seconds each, for example a pull-back with a full turn over 48 frames at 24 fps. Preview every shot at low samples.
5. **Render** the shots as items of one `blender.render` call. Reframe the camera per aspect ratio; never crop. `blender.render` writes frames: join each shot with `ffmpeg.run`.
6. **Type.** Callouts, price and logo live in a page rendered with `web.capture`, which writes video with no alpha. Either play the rendered shot inside the page as its background, or capture a white-on-black matte page as well and merge it with `ffmpeg.run` (`alphamerge`). The page's script also writes its text boxes as a `render.layout.v1` JSON for `measure.layout`, which never reads a PNG.
7. **Cut and sound.** (A mix that must match a reference spot or song: `audio.master_match`, then compare with the mix.) Join with `media.concat {clips, width, height}` (hard cuts only; set the size on every call or it pads to 1080x1920). Add the music and two or three designed sounds (`sound.design`), balance with `mix.build`, lay the WAV under the picture with `ffmpeg.run`, and run `media.verify`.

A worked source-only world for the smallest version is in `examples/common/grid/product-ad/` (written from reading, not run).

## Add complexity in this order

1. Correct shape and label.
2. One lit pack shot.
3. The orbit.
4. Macro details.
5. An exploded view or feature callouts.
6. An environment or an abstract world.
7. Simulated elements: liquid, cloth, particles.
8. Type and sound.
9. The grade.

## Simulated elements that work today

- **Liquid at rest or a splash:** `blender.render {liquid: true}` bakes a liquid domain the script sets up and stops the call when volume drifts more than 10 percent. Inflow emitters are refused, so a splash starts as a block of liquid. Simulate at 120 samples a second and play at 24 to 30 for slow motion; do not interpolate frames of a splash.
- **Condensation and droplets:** scattered instanced spheres flattened on the surface, three sizes, denser near the top, a few merged runs.
- **A pour without a solver:** an animated curve given thickness and a noise displacement.
- **Steam over a cup:** a noise-driven volume shader on a stretched cone, lit from behind.
- **A robot arm handles the product:** an armature with inverse kinematics keyed in the Blender script, its target following the product from the grasp frame; read `docs/systems/fixed-base-arm-and-gripper.md` for the joints and limits of real arms, and use the `render-box-robot-or-mechanism-model` skill only when the motion must be physically true.
- **A silk reveal:** Blender's cloth modifier pinned along one edge whose pin is animated away, 50 settle frames.
- **A carton that opens:** hinged panels as rigid bodies with hinge constraints.
- **Ice or a shell breaking away:** fracture the shell in the script, small pieces near the impact, pieces start deactivated, then slow motion.
- Light liquid from behind with one large soft source and a dark card each side so the edges read.

## Sub-kinds

- **3D product film:** all of the above.
- **E-commerce product video:** supplied photos or footage, simple moves on cut-outs (`image.remove_background`, `image.cutout`), price and offer type; no 3D.
- **Short video ad:** 6 seconds, one move, one line, vertical first.
- **Exploded or cutaway view:** parts separated along one axis with labels; needs a real part hierarchy.
- **Packaging reveal:** the box opens or assembles.
- **Product on a filmed plate:** see `render-box-vfx-shot-on-footage`: a solved or locked camera, a shadow catcher under the product set up by the script, and black level, edge softness and grain matched by measurement. `blender.render {passes: true}` writes depth and object-ID files only.

## Styles it meets

| Style | Fit | How it goes | Missing today |
| --- | --- | --- | --- |
| Photoreal 3D (`photoreal-3d`) | core | Label art, colour and proportions must match the real product; text stays a crisp overlay, never 3D. | nothing |
| Stylized 3D (`stylized-3d`) | core | Friendlier, cheaper variant: exaggerate proportions slightly, keep brand colours exact. | nothing |
| Motion graphics (`motion-graphics`) | core | For products without a physical form: one message per shot, cut on the beat. | nothing |
| Kinetic typography (`kinetic-typography`) | core | Sound-off feed ads: the offer is the picture; product appears as cut-out stills between words. | nothing |
| Abstract 3D motion design (`abstract-3d-motion-design`) | core | Product sits in a soft abstract world; ingredients or features become simulated shapes. | nothing |
| Glass and liquid gloss (`glass-and-liquid-gloss`) | core | Bottles, cosmetics and drinks: noise in glass and liquid is the common failure; raise samples there. | no caustics or dispersion preset |
| Footage with VFX (`footage-with-vfx`) | core | Supplied product footage with tracked callouts and a clean end card. | nothing |
| Toon and cel (`toon-and-cel`) | works | Works as a stylised campaign variant; keep the pack shot readable. | no packaged toon shader and outline preset |
| Low poly, voxel and PS1 retro (`low-poly-voxel-and-ps1-retro`) | works | Works as a stylised campaign variant; keep the pack shot readable. | no vertex-snap and affine-warp shader preset |
| Isometric and miniature (`isometric-and-miniature`) | works | Works as a stylised campaign variant; keep the pack shot readable. | nothing |
| Paper, collage, clay and stop-motion (`paper-collage-clay-and-stop-motion`) | works | Works as a stylised campaign variant; keep the pack shot readable. | no paper and clay texture kit |
| Hand-drawn sketch and doodle (`hand-drawn-sketch-and-doodle`) | works | Works as a stylised campaign variant; keep the pack shot readable. | no line-boil helper |
| Flat vector (`flat-vector`) | works | Works as a stylised campaign variant; keep the pack shot readable. | nothing |
| Shader and generative (`shader-and-generative`) | works | Works as a stylised campaign variant; keep the pack shot readable. | multi-buffer shaders are not supported |
| Glitch, CRT and Y2K screen (`glitch-crt-and-y2k-screen`) | works | Works as a stylised campaign variant; keep the pack shot readable. | datamosh needs a bitstream edit that `ffmpeg.run` may not allow; not verified |
| Limited palette and noir (`limited-palette-and-noir`) | works | Works as a stylised campaign variant; keep the pack shot readable. | nothing |
| Analog film and archive (`analog-film-and-archive`) | works | Works as a stylised campaign variant; keep the pack shot readable. | nothing |
| Anime (`anime`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | face shadow map and on-twos retime are not packaged |
| Hand-painted 3D (`hand-painted-3d`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | brushstroke extension is not in the image |
| Painted, watercolour and matte (`painted-watercolour-and-matte`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | no watercolour pigment simulation |
| Pen-and-ink and engraving (`pen-and-ink-and-engraving`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | hatching post-process is not in the image |
| 2D cut-out and rigged puppet (`2d-cut-out-and-rigged-puppet`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | nothing |
| Pixel art (`pixel-art`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | nothing |
| Dither, halftone, ASCII and 1-bit (`dither-halftone-ascii-and-1-bit`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | no dither operation; the pass is hand-written each time |
| Plotter and geometric line art (`plotter-and-geometric-line-art`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | nothing |
| Splat and scanned reality (`splat-and-scanned-reality`) | rare | Novelty treatment for one campaign; keep the product itself undistorted. | no camera-path helper for splat scenes |
| Retro 80s and 90s broadcast (`retro-80s-and-90s-broadcast`) | works | Local-ad title card sub-look as a joke or homage. | nothing |
| Sci-fi and hard surface (`sci-fi-and-hard-surface`) | core | Industrial sub-look; exploded view on rung 3. | nothing |

## Sound

A short music cue with a clear ending hit, designed product sounds (clicks, pours, whooshes), optional voiceover over a ducked bed; -14 social, -23 or -24 broadcast.

## Numbers that hold

| Check | Tool | Limit |
| --- | --- | --- |
| Label and brand colour | `measure.visual` on the cropped label | matches the reference |
| Type | `measure.layout` on the layout file | safe margin, contrast, minimum font size |
| Cuts on the plan | `measure.cuts {cuts, tolerance_frames: 2}` | hard cuts only; a flash of one or two frames reads as a cut |
| Liquid volume | `blender.render {liquid: true}` | drift at most 10 percent |
| Pack shot | shot list | held at least 1.5 s |
| Delivery files | `media.verify` | size, frame rate, duration |

## Not available yet

- A pour from an emitter, meshing a particle simulation into a liquid surface, and a contact solver for apparel and soft packaging. `particles.batch` returns particles and measures, not a surface a film can show.
- A beat-reading operation: beats come from a known tempo or a script.
- Measured-metal shaders and a brand colour pipeline beyond Blender's own colour management.
- Blender EEVEE on GPU machines is being built; `blender.render` draws with Cycles today.

Procedure in the world tree: `procedure.md` beside this page.
