# render-box-environment-and-diorama

Render Box skill · `skill:render-box-environment-and-diorama`

Build a place with no characters - a landscape, a forest clearing, a street, a room as a mood piece, a floating island or a bounded diorama block - as one hero still and one slow camera move or seamless loop. Use it for "a cosy forest cabin scene with a slow push", "a floating island diorama that loops", "a desert canyon at sunset for my title background", "a low-poly city block I can orbit", "a moody alley at night". Not for a building shown to a client, a place that only serves a story, a single prop, 2D tile sets or a scanned real place.

- Source: skills/render-box-environment-and-diorama/SKILL.md
- Also called: Environment and diorama, backdrop, background scene, biome, cave, city scene, city street scene, cityscape, cozy room, cozy room scene, desert scene, enviroment, environment, establishing shot, fantasy environment, fantasy landscape, forest, forest scene, game level art, garden scene, island, landscape, level environment, little island, make a world, matte painting, medieval town, misty, mountain scene, mountains, nature render, room render, room scene, scenery, sci-fi corridor, set design, skybox, space scene, street scene, terrain, underwater scene, valley, village, world building
- 'cozy room' also names, in rank order: `style:stylized-3d/cozy-room-and-soft-pastel`
- 'forest scene' also names, in rank order: `style:photoreal-3d/natural-environment`
- 'landscape' also names, in rank order: `style:photoreal-3d/natural-environment`
- 'matte painting' also names, in rank order: `style:painted-watercolour-and-matte`, `op:matte.render`
- 'skybox' also names, in rank order: `method:3d-sky-background`
- 'terrain' also names, in rank order: `method:erode-a-noise-heightmap-with-simulated-droplets`

## Links

- uses [blender.preview](../op/blender.preview.md) (`op:blender.preview`): skills/render-box-environment-and-diorama/SKILL.md:33 names blender.preview
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-environment-and-diorama/SKILL.md:49 names blender.render
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-environment-and-diorama/SKILL.md:49 names ffmpeg.run
- uses [glsl.render](../op/glsl.render.md) (`op:glsl.render`): skills/render-box-environment-and-diorama/SKILL.md:79 names glsl.render
- uses [image.calibrate](../op/image.calibrate.md) (`op:image.calibrate`): skills/render-box-environment-and-diorama/SKILL.md:41 names image.calibrate
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-box-environment-and-diorama/SKILL.md:78 names image.pixel_clean
- uses [material.synth](../op/material.synth.md) (`op:material.synth`): skills/render-box-environment-and-diorama/SKILL.md:46 names material.synth
- uses [matte.render](../op/matte.render.md) (`op:matte.render`): skills/render-box-environment-and-diorama/SKILL.md:77 names matte.render
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-environment-and-diorama/SKILL.md:32 names measure.visual
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-environment-and-diorama/SKILL.md:32 names media.probe
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-box-environment-and-diorama/SKILL.md:50 names media.verify
- uses [mix.build](../op/mix.build.md) (`op:mix.build`): skills/render-box-environment-and-diorama/SKILL.md:119 names mix.build
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-environment-and-diorama/SKILL.md:80 names sandbox.run
- uses [sound.design](../op/sound.design.md) (`op:sound.design`): skills/render-box-environment-and-diorama/SKILL.md:119 names sound.design
- uses [sound.patch](../op/sound.patch.md) (`op:sound.patch`): skills/render-box-environment-and-diorama/SKILL.md:119 names sound.patch
- uses [svg.render](../op/svg.render.md) (`op:svg.render`): skills/render-box-environment-and-diorama/SKILL.md:41 names svg.render
- uses [video.grade_match](../op/video.grade_match.md) (`op:video.grade_match`): skills/render-box-environment-and-diorama/lessons.md:36 names video.grade_match
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-environment-and-diorama/SKILL.md:77 names web.capture
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-environment-and-diorama/SKILL.md:139 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-environment-and-diorama/SKILL.md:42 names boxes
- uses [geocalib](../tool/geocalib.md) (`tool:geocalib`): skills/render-box-environment-and-diorama/lessons.md:38 names geocalib

## In each style

- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`): fit works. Route: web.capture (parallax layers) or puppet.render. Gap: none. Layered parallax backgrounds for cut-out shows; flat pieces at several depths.
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`): fit works. Route: blender.preview > blender.render > ffmpeg.run. Gap: none. Invented terrains of soft shapes and repeating forms; satisfying loops.
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`): fit works. Route: blender.preview > blender.render > ffmpeg.run > ffmpeg.run (grain, halation). Gap: none. Liminal and nostalgic places shot as if on old film or tape.
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`): fit works. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > sandbox.run (2.39:1 crop, teal and warm split tone, horizontal flare streak, grain 2 %) > measure.grade > ffmpeg.run > media.verify. Gap: none. The cinema frame and grade laid over the project's own render. For environment and diorama: works when the brief asks for it.
- [Anime](../style/anime.md) (`style:anime`): fit works. Route: blender.preview > blender.render (easy_clouds volumes, looks.cel_material) > image.palette_lut (posterise the sky to cel tones) > ffmpeg.run. Gap: none. Anime-film backgrounds: towering clouds, saturated greens, painted light.
- [Art deco](../style/art-deco.md) (`style:art-deco`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: mirror symmetry, gold line bundles and sunbursts on black, spaced capitals centred.
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render; finish: image.palette_lut (litho inks). Gap: none. Works well in this look: ornamental frames, muted litho inks, brown keylines and display lettering.
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`): fit rare. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: circles, squares, triangles and bars only, the three primaries each 5% or more, moves in 90 degree steps.
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`): fit rare. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: system type, 2 to 4 px black borders, radius 0, hard offset shadows, instant state changes.
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`): fit works. Route: blender.preview > blender.render (cycles_tooner Toon BSDF and hull outline, stepped_animation for twos) > ffmpeg.run; finish: image.dither (Ben-Day screen of the six inks). Gap: none. Works well in this look: keylines, six process inks and dot tints; panels and balloons carry the words.
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`): fit rare. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: red and black on cream along a 30 to 45 degree diagonal, red at least 20%, hard-stop thrusts.
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`): fit rare. Route: blender.render (passes) > image.hatch (tone to line) > svg.trace; finish: image.boil (crayon redraw on threes). Gap: none. Possible but unusual in this look: waxy broken strokes, paper showing through and a crayon-box palette.
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`): fit works. Route: blender.preview > blender.render > ffmpeg.run > glsl.render or ffmpeg.run (dither). Gap: none. One-bit landscapes with ordered dither; strong as loops.
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render. Gap: none. Flat landscape illustrations with parallax; common as website hero loops.
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`): fit works. Route: video.camera_solve > blender.render (set extension, holdouts, transparent film) > ffmpeg.run (overlay on the plate) > video.grade_match. Gap: none. Set extension: a filmed foreground with a built or painted environment behind.
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`): fit rare. Route: blender.preview > blender.render > ffmpeg.run (liquid: true for water). Gap: none. Caustics are slow; liquid bakes were checked on dam-break style setups, so test a new setup at low resolution first.
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`): fit rare. Route: blender.preview > blender.render > ffmpeg.run > glsl.render (screen pass). Gap: none. Retro-future grids and wireframe horizons seen through a monitor.
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`): fit rare. Route: blender.render (passes) > image.hatch (tone to line) > svg.trace. Gap: none. Location sketches from a blocked scene; mostly stills.
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`): fit works. Route: model.bake (diffuse and AO onto the low model) > image.paint (repaints the baked texture once, so strokes hold still) > blender.preview > blender.render > ffmpeg.run. Gap: none. Game-art scenes shown unlit so painted light is the look.
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`): fit no. Route: none. Gap: No: the look removes the surroundings, and this work is about them. Nearest style that can: Photoreal 3D.. Not a use of this project type.
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`): fit works. Route: blender.render (passes) > glsl.render or sandbox.run (hatch, stipple) > svg.render > svg.strokes; finish: image.palette_lut (manuscript pigments and gold). Gap: none. Works well in this look: vellum, blackletter, an illuminated capital and glinting gold.
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`): fit core. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > image.segment (vegetation) > sandbox.run (foliage to magenta, sky to deep blue, halation, grain 3 %) > measure.grade > ffmpeg.run > media.verify. Gap: none. The channel map applied to the project's own pictures, with vegetation in frame. For environment and diorama: a natural home for this look.
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`): fit core. Route: procgen.blocks (rows of heights) > blender.preview > blender.render > ffmpeg.run (orthographic camera, base block, turntable). Gap: none. The diorama block itself: a bounded scene on a cut base, often looping.
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`): fit no. Route: none. Gap: This look is words in motion and leaves no room for the subject the work is about. Nearest style that can: Motion graphics.. A place is not made of type.
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`): fit works. Route: blender.preview > blender.render > ffmpeg.run > ffmpeg.run (grade). Gap: none. Night alleys and fogged streets in two or three colours.
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`): fit core. Route: blender.preview > blender.render > ffmpeg.run (flat shading; PS1: 320x240, emission textures, nearest upscale) > looks.py retro_snap > looks.py affine_uv. Gap: none. Low-poly islands and retro-console streets; a large, steady audience.
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`): fit rare. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: black-outlined pastel and primary shapes, pattern fills and confetti on white, bouncy pops.
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: warm faded palette on cream, offset fills, grain 2 to 4, drawings on twos.
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render; finish: image.palette_lut (mid-century inks). Gap: none. Works well in this look: off-register flat colour with dry brush, angular figures and limited animation.
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`): fit rare. Route: web.capture or lottie.render. Gap: none. Environments reduced to moving shapes as backgrounds for titles.
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`): fit works. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > sandbox.run (lights accumulated over the exposure window by lighten blend, bloom 3 px, wet reflection) > measure.grade > ffmpeg.run > media.verify. Gap: none. The project's subject in a dark frame drawn by moving light. For environment and diorama: works when the brief asks for it.
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`): fit rare. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: regular black and white stripes or rings bent by one distortion field, words on a plate or knocked out.
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`): fit works. Route: matte.render > blender.render (looks.project_painting onto simple geometry) > ffmpeg.run. Gap: none. Matte-painted vistas with slight parallax from projected layers.
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`): fit works. Route: blender.preview > blender.render > ffmpeg.run (stepped keys, no motion blur) or web.capture (layered cut-outs). Gap: none. Paper-layer landscapes and clay sets; depth comes from real layer spacing.
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`): fit works. Route: blender.render (passes) > glsl.render or sandbox.run (hatch, stipple) > svg.render > image.hatch. Gap: none. Engraved landscapes and map-like vistas; tone from line density.
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`): fit core. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > ffmpeg.run > media.verify. Gap: none. Terrain, scatter and atmosphere carry it; variation and scale decide realism.
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`): fit core. Route: blender.render (orthographic or side view, low resolution) > image.pixel_clean, or web.capture (parallax pixel layers) > image.palette_lock. Gap: none. Pixel forest roads and parallax scenes score very high on Reddit.
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`): fit works. Route: sandbox.run (height-field ridge lines with hidden-line removal) > svg.render. Gap: none. Ridge-line terrain plots and contour maps as single-weight vector lines.
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`): fit works. Route: blender.render (emission grid plane, sun disc, silhouettes). Gap: none. Synthwave landscape in 3D.
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`): fit core. Route: blender.preview > blender.render (module kit instanced with Geometry Nodes). Gap: none. Megastructure or bay.
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`): fit rare. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > sandbox.run (grey night mode, a third of the size, barrel 0.18, timestamp overlay, 12 fps hold, JPEG quality 22) > measure.grade > ffmpeg.run > media.verify. Gap: none. The project's scene as a fixed surveillance camera records it. For environment and diorama: an unusual choice; use when the request names it.
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`): fit core. Route: glsl.render (ray-marched terrain, clouds, water). Gap: none. Whole landscapes written as one fragment shader; a native form of this row.
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`): fit works. Route: splat.train > splat.camera_path > real2sim.fit_light (light for added meshes) > blender.render (splats, added meshes) > ffmpeg.run. Gap: none. Splats keep their baked light; added meshes take the fitted light.
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render; finish: image.palette_lut (jewel colours and lead). Gap: none. Works well in this look: jewel cells, thick black leads and a back-lit glow.
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`): fit works. Route: blender.preview > blender.render > ffmpeg.run > ffmpeg.run (grade); finish: image.palette_lut (spray colours over the wall). Gap: none. Works well in this look: cut stencil layers with overspray and drips on a textured wall.
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`): fit works. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > sandbox.run (left eye to red, right eye to green and blue, parallax 6 to 24 px, luma contrast raised first) > measure.grade > ffmpeg.run > media.verify. Gap: none. The project's subject as a red-cyan stereo pair. For environment and diorama: works when the brief asks for it.
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`): fit core. Route: procgen.terrain or procgen.blocks > blender.preview > blender.render > ffmpeg.run. Gap: none. The top-voted kind on Reddit: huts, islands and villages with pushed shapes and soft light.
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`): fit works. Route: svg.render or web.capture (layered vector scene) > lottie.render > measure.grade (the page's readings). Gap: none. A layered flat scene with parallax for hero loops. Keep: text left edges on the column grid, baselines on 8 px, black, white and one red.
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`): fit works. Route: procgen.terrain (eroded ground, scattered trees and rocks) > blender.preview > blender.render > sandbox.run (heat or density field to a seven-stop ironbow ramp, 9 Hz sensor hold, scale bar and readout) > measure.grade > ffmpeg.run > media.verify. Gap: none. The project's own scene rendered as an instrument would see it. For environment and diorama: works when the brief asks for it.
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`): fit works. Route: blender.preview > blender.render (cycles_tooner Toon BSDF and hull outline, stepped_animation for twos) > ffmpeg.run. Gap: none. Foliage shaded as one mass with transferred normals; skies as flat gradients.
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`): fit works. Route: matte.render > blender.render (looks.project_painting onto simple geometry) > ffmpeg.run; finish: image.palette_lut (woodblock inks). Gap: none. Works well in this look: keyblock outline, flat inks, one bokashi and wood grain.
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`): fit works. Route: sandbox.run (height-field ridge lines with hidden-line removal) > svg.render > glsl.render or sandbox.run (one phosphor colour on black, 1 px lines, 2 px halo, afterglow 0.6) > measure.grade. Gap: none. The project's shapes drawn as glowing lines on black. For environment and diorama: works when the brief asks for it.

## Linked from

- [3D animated film pipeline](../pipeline/animated-3d-film.md) (`pipeline:animated-3d-film`) serves this
- [Blender-Python-Procedural-Level-Generation](../repo/aaronjolson--blender-python-procedural-level-generation.md) (`repo:aaronjolson/blender-python-procedural-level-generation`) serves this
- [awesome-blender](../repo/agmmnn--awesome-blender.md) (`repo:agmmnn/awesome-blender`) serves this
- [ahujasid/blender-mcp](../repo/ahujasid--blender-mcp.md) (`repo:ahujasid/blender-mcp`) serves this
- [blender-mcp](../repo/ahujasid--mcp-for-blender.md) (`repo:ahujasid/mcp-for-blender`) serves this
- [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`) serves this
- [cinematic-skills](../repo/austinz21--cinematic-skills.md) (`repo:austinz21/cinematic-skills`) serves this
- [nodebpy](../repo/bradyajohnston--nodebpy.md) (`repo:bradyajohnston/nodebpy`) serves this
- [generative-media-skills](../repo/calesthio--generative-media-skills.md) (`repo:calesthio/generative-media-skills`) serves this
- [GeoCalib](../repo/cvg--geocalib.md) (`repo:cvg/geocalib`) serves this
- [3d-resources](../repo/devanshutak25--3d-resources.md) (`repo:devanshutak25/3d-resources`) serves this
- [BlenderProc](../repo/dlr-rm--blenderproc.md) (`repo:dlr-rm/blenderproc`) serves this
- [procedural-art](../repo/dogum--procedural-art.md) (`repo:dogum/procedural-art`) serves this
- [agent-skills](../repo/edhahn--agent-skills.md) (`repo:edhahn/agent-skills`) serves this
- [blender-kiln](../repo/elithril--blender-kiln.md) (`repo:elithril/blender-kiln`) serves this
- [blender-qc-audit](../repo/eltiga--blender-qc-audit.md) (`repo:eltiga/blender-qc-audit`) serves this
- [open-robotics-plugin](../repo/eust-w--open-robotics-plugin.md) (`repo:eust-w/open-robotics-plugin`) serves this
- [3dcodeverse](../repo/gaoypeng--3dcodeverse.md) (`repo:gaoypeng/3dcodeverse`) serves this
- [robotics-antigravity-plugin](../repo/google-deepmind--robotics-antigravity-plugin.md) (`repo:google-deepmind/robotics-antigravity-plugin`) serves this
- [Awesome-3D-Coding](../repo/halley-lab--awesome-3d-coding.md) (`repo:halley-lab/awesome-3d-coding`) serves this
- [blenderwright](../repo/holdmybeer-gg--blenderwright.md) (`repo:holdmybeer-gg/blenderwright`) serves this
- [datasets](../repo/huggingface.co--datasets.md) (`repo:huggingface.co/datasets`) serves this
- [usd_chunks](../repo/huginstudios--usd_chunks.md) (`repo:huginstudios/usd_chunks`) serves this
- [Trees-With-Geometry-Nodes-Blender](../repo/ircss--trees-with-geometry-nodes-blender.md) (`repo:ircss/trees-with-geometry-nodes-blender`) serves this
- [Awesome-Gaussian-Skills](../repo/jaccen--awesome-gaussian-skills.md) (`repo:jaccen/awesome-gaussian-skills`) serves this
- [Pyroomacoustics](../repo/lcav--pyroomacoustics.md) (`repo:lcav/pyroomacoustics`) serves this
- [agent-master-skills](../repo/leoyeai--agent-master-skills.md) (`repo:leoyeai/agent-master-skills`) serves this
- [SpriteKiln](../repo/lucasjramos--spritekiln.md) (`repo:lucasjramos/spritekiln`) serves this
- [blender-film-making](../repo/manfye--blender-film-making.md) (`repo:manfye/blender-film-making`) serves this
- [Stylized-Rock-Blender](../repo/mertnizamoglu--stylized-rock-blender.md) (`repo:mertnizamoglu/stylized-rock-blender`) serves this
- [GaussianSplats3D](../repo/mkkellogg--gaussiansplats3d.md) (`repo:mkkellogg/gaussiansplats3d`) serves this
- [MCprep](../repo/moo-ack-productions--mcprep.md) (`repo:moo-ack-productions/mcprep`) serves this
- [awesome-3D-gaussian-splatting](../repo/mrnerf--awesome-3d-gaussian-splatting.md) (`repo:mrnerf/awesome-3d-gaussian-splatting`) serves this
- [claude-blender-skills](../repo/mromidev--claude-blender-skills.md) (`repo:mromidev/claude-blender-skills`) serves this
- [gsplat](../repo/nerfstudio-project--gsplat.md) (`repo:nerfstudio-project/gsplat`) serves this
- [Awesome-Gaussian-Splatting-Artists](../repo/nixliuxin--awesome-gaussian-splatting-artists.md) (`repo:nixliuxin/awesome-gaussian-splatting-artists`) serves this
- [supersplat](../repo/playcanvas--supersplat.md) (`repo:playcanvas/supersplat`) serves this
- [Infinigen](../repo/princeton-vl--infinigen.md) (`repo:princeton-vl/infinigen`) serves this
- [blender-cli](../repo/renezander030--blender-cli.md) (`repo:renezander030/blender-cli`) serves this
- [cc-blender-skill](../repo/roble3--cc-blender-skill.md) (`repo:roble3/cc-blender-skill`) serves this
- [ProcThreeTree](../repo/samg-coder--procthreetree.md) (`repo:samg-coder/procthreetree`) serves this
- [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`) serves this
- [raea](../repo/shinyobjectz--raea.md) (`repo:shinyobjectz/raea`) serves this
- [agentic-awesome-skills](../repo/sickn33--agentic-awesome-skills.md) (`repo:sickn33/agentic-awesome-skills`) serves this
- [vfx-agent-toolkit](../repo/sideshowroberto--vfx-agent-toolkit.md) (`repo:sideshowroberto/vfx-agent-toolkit`) serves this
- [Pedalboard](../repo/spotify--pedalboard.md) (`repo:spotify/pedalboard`) serves this
- [py360convert](../repo/sunset1995--py360convert.md) (`repo:sunset1995/py360convert`) serves this
- [Modeling Cloth (Blender add-on)](../repo/the3dadvantage--modeling-cloth.md) (`repo:the3dadvantage/modeling-cloth`) serves this
- [LayoutGPT](../repo/ucsb-ai--layoutgpt.md) (`repo:ucsb-ai/layoutgpt`) serves this
- [b3dsdf](../repo/williamchange--b3dsdf.md) (`repo:williamchange/b3dsdf`) serves this
