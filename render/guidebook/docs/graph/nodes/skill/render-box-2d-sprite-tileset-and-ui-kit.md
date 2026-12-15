# render-box-2d-sprite-tileset-and-ui-kit

Render Box skill · `skill:render-box-2d-sprite-tileset-and-ui-kit`

Make a 2D game asset pack - character animation frames, a packed atlas with its data file, a tileset on a strict grid with a sample map, icons, and a UI kit with nine-slice pieces and button states - in one pixel size and one palette. Use it for "a pixel art character with idle, walk and attack", "a 16x16 tileset for a forest level", "a sprite sheet and JSON atlas for my Phaser game", "icons for 20 inventory items in one style", "a UI kit with buttons and a health bar". Not for 3D models, a playable game, a trailer or one illustration.

- Source: skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md
- Also called: 16x16, 2D sprite, tileset and UI kit, 2d game assets, 32x32, 9-slice, asset pack, asset pack 2d, autotile, buildings pack, buttons, buttons and panels, character sprite, character sprites, effect frames, emoji set, game assets, game buttons and panels, game sprites, game ui, health bar, hud, icon set, icons, icons pack, inventory icons, item icons, pixel art assets, pixel sprite, platformer assets, portrait icons, rpg tiles, sprite, sprite sheat, sprite sheet, sprites, spritesheet, sticker pack, texture atlas, tile set, tilemap, tiles, tileset, ui kit, ui kit for a game
- '16x16' also names, in rank order: `style:pixel-art`
- '32x32' also names, in rank order: `style:pixel-art`
- 'asset pack' also names, in rank order: `skill:render-box-3d-game-ready-model-and-prop`
- 'autotile' also names, in rank order: `method:build-a-lineless-16-tile-wang-autotile-and-check-atlas-seams`, `method:chain-autotiling-terrain-tilesets-pair-by-pair`
- 'game assets' also names, in rank order: `method:run-a-local-2d-game-asset-pipeline-with-style-guide-and-qa-repair`
- 'hud' also names, in rank order: `style:glitch-crt-and-y2k-screen`
- 'icon set' also names, in rank order: `method:design-an-icon-set-from-one-reference-icon-and-object-actions`
- 'sprite sheet' also names, in rank order: `method:deliver-gif-and-apng-with-shared-palette-and-decoded-output-checks`, `method:make-a-pixel-explosion-sprite-sheet-and-relight-the-background`, `repo:hoanglong256/spritefx`, `method:fit-generated-art-to-engine-ready-sprite-sheets`, `method:redraw-a-game-camera-3d-guide-into-a-true-size-sprite`
- 'sticker pack' also names, in rank order: `skill:render-box-sticker-and-emoji-pack`
- 'tileset' also names, in rank order: `method:make-seamless-tiles-by-text-edge-check-and-3x3-stamp`

## Links

- uses [blender.render](../op/blender.render.md) (`op:blender.render`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:48 names blender.render
- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:52 names ffmpeg.run
- uses [image.palette_lock](../op/image.palette_lock.md) (`op:image.palette_lock`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:39 names image.palette_lock
- uses [image.pixel_clean](../op/image.pixel_clean.md) (`op:image.pixel_clean`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:48 names image.pixel_clean
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:36 names image.sheet
- uses [interactive.play](../op/interactive.play.md) (`op:interactive.play`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:84 names interactive.play
- uses [lottie.render](../op/lottie.render.md) (`op:lottie.render`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:141 names lottie.render
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:36 names measure.visual
- uses [puppet.export](../op/puppet.export.md) (`op:puppet.export`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:140 names puppet.export
- uses [puppet.render](../op/puppet.render.md) (`op:puppet.render`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:49 names puppet.render
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:36 names sandbox.run
- uses [svg.render](../op/svg.render.md) (`op:svg.render`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:78 names svg.render
- uses [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`): skills/render-box-2d-sprite-tileset-and-ui-kit/lessons.md:34 names web.snapshot
- uses [blender](../tool/blender.md) (`tool:blender`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:137 names Blender
- uses [boxes](../tool/boxes.md) (`tool:boxes`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:69 names boxes
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-box-2d-sprite-tileset-and-ui-kit/lessons.md:36 names godot
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:107 names Lottie
- uses [pillow](../tool/pillow.md) (`tool:pillow`): skills/render-box-2d-sprite-tileset-and-ui-kit/SKILL.md:47 names Pillow

## In each style

- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`): fit core. Route: parts and rig > puppet.render (frames) > pack; or export skeleton data > puppet.export (format dragonbones). Gap: none. Skeletal 2D characters: parts atlas plus bone animation, or baked frames.
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`): fit no. Route: none. Gap: This look has no subject by design, and the work needs a recognisable one. Nearest style that can: Stylized 3D.. Not a use of this project type.
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`): fit no. Route: none. Gap: This look is a film finish laid over moving pictures, not a way to build the asset; add it at the edit if wanted. Nearest style that can: Limited palette and noir.. Not a use of this project type.
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`): fit no. Route: none. Gap: No: a 2.39:1 cinema frame and grade has no use in a piece read as a flat sheet or a working screen. Nearest style that can: Photoreal 3D.. Not a use of this project type.
- [Anime](../style/anime.md) (`style:anime`): fit works. Route: drawn or rendered frames > pack in sandbox.run. Gap: none. Portraits and character sprites for visual novels.
- [Art deco](../style/art-deco.md) (`style:art-deco`): fit rare. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: mirror symmetry, gold line bundles and sunbursts on black, spaced capitals centred.
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack; finish: image.palette_lut (litho inks). Gap: none. Works well in this look: ornamental frames, muted litho inks, brown keylines and display lettering.
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: circles, squares, triangles and bars only, the three primaries each 5% or more, moves in 90 degree steps.
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`): fit core. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: system type, 2 to 4 px black borders, radius 0, hard offset shadows, instant state changes.
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`): fit works. Route: blender.render (toon) > sprite.pack; finish: image.dither (Ben-Day screen of the six inks). Gap: none. Works well in this look: keylines, six process inks and dot tints; panels and balloons carry the words.
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`): fit rare. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: red and black on cream along a 30 to 45 degree diagonal, red at least 20%, hard-stop thrusts.
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`): fit works. Route: svg or canvas drawing with rough strokes > svg.render > pack; finish: image.boil (crayon redraw on threes). Gap: none. Works well in this look: waxy broken strokes, paper showing through and a crayon-box palette.
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`): fit works. Route: sandbox.run (1-bit drawing with pattern fills) > image.edit > pack. Gap: none. 1-bit packs are a store niche: two colours, pattern shading.
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`): fit core. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack. Gap: none. Mobile-game art, icons and UI kits; nine-slice panels and button states.
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`): fit no. Route: none. Gap: This look starts from filmed footage, which the work does not have. Nearest style that can: Pixel art.. Not a use of this project type.
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`): fit rare. Route: blender.render or SVG > pack. Gap: none. Glossy UI kits.
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`): fit rare. Route: sandbox.run > pack. Gap: none. Retro desktop UI kits.
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`): fit works. Route: svg or canvas drawing with rough strokes > svg.render > pack. Gap: none. Doodle-style game art and UI.
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`): fit rare. Route: blender.render > pack. Gap: none. Rare.
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`): fit rare. Route: blender.render (orthographic turnaround) > image.sheet > sandbox.run (white sweep clipped above luma 0.92, soft contact shadow 28 %, saturation under 10 %) > measure.grade > sprite.pack. Gap: none. The project's subject isolated on clipped white. For 2d sprite, tileset and ui kit: an unusual choice; use when the request names it.
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`): fit rare. Route: sandbox.run drawing > pack; finish: image.palette_lut (manuscript pigments and gold). Gap: none. Possible but unusual in this look: vellum, blackletter, an illuminated capital and glinting gold.
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`): fit no. Route: none. Gap: No: the look exists only where living plants and sky are in the picture to change colour. Nearest style that can: Photoreal 3D.. Not a use of this project type.
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`): fit core. Route: blender.render (orthographic at 2 to 1) or sandbox.run drawing > image.pixel_clean > sprite.pack > sprite.tilemap (isometric). Gap: none. Isometric tiles and buildings on a diamond grid.
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`): fit rare. Route: sandbox.run (bitmap font sheet) > pack > font.bitmap. Gap: none. Bitmap fonts and distance-field font atlases for games.
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`): fit works. Route: sandbox.run (palette of 2 to 4) > image.pixel_clean > pack. Gap: none. Handheld-console palettes; overlaps Pixel art with a stricter palette.
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`): fit works. Route: blender.render (voxel model slices or low-poly turnaround) > pack > sprite.slices (MagicaVoxel model to sprite-stack slices). Gap: none. Sprite stacking: horizontal slices of a voxel model drawn offset.
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: black-outlined pastel and primary shapes, pattern fills and confetti on white, bouncy pops.
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: warm faded palette on cream, offset fills, grain 2 to 4, drawings on twos.
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack; finish: image.palette_lut (mid-century inks). Gap: none. Works well in this look: off-register flat colour with dry brush, angular figures and limited animation.
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`): fit rare. Route: lottie.render (the clip, or still_frame per pose) > video.frames > sprite.pack. Gap: none. Animated UI elements exported as strips or Lottie.
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`): fit rare. Route: blender.render (orthographic turnaround) > image.sheet > sandbox.run (lights accumulated over the exposure window by lighten blend, bloom 3 px, wet reflection) > measure.grade > sprite.pack. Gap: none. The project's subject in a dark frame drawn by moving light. For 2d sprite, tileset and ui kit: an unusual choice; use when the request names it.
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`): fit rare. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: regular black and white stripes or rings bent by one distortion field, words on a plate or knocked out.
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`): fit works. Route: painted layers > image.remove_background > pack. Gap: none. Painted backgrounds and parallax layers for 2D games.
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`): fit rare. Route: drawn or photographed parts > image.remove_background > image.torn_edge (paper rim) > sprite.pack. Gap: none. Paper-craft game art.
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`): fit rare. Route: sandbox.run drawing > pack. Gap: none. Rare.
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`): fit rare. Route: blender.render (orthographic turnaround) > image.sheet > sprite.pack. Gap: none. Pre-rendered realistic sprites for strategy games; uncommon now.
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`): fit core. Route: spec > sandbox.run (Pillow, palette mode) or image.pixel_clean > image.edit > media.transcode (GIF previews) > sprite.pack. Gap: none. The main cell: fixed grid and palette, walk and attack cycles, tiles that join, a packed atlas with data.
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`): fit rare. Route: svg drawing > svg.render > pack. Gap: none. Vector-display style game art (thin glowing lines).
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`): fit works. Route: svg.render or web.capture (title-screen kit, lower-third kit) > image.pixel_clean. Gap: none. 16-bit sub-look.
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`): fit works. Route: svg.render (interface kit) or blender.render (sprites from models) > image.pixel_clean. Gap: none. Interface kit suits the hologram sub-look.
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`): fit no. Route: none. Gap: No: a degraded fixed-camera picture hides exactly what this work must show clearly. Nearest style that can: Photoreal 3D.. Not a use of this project type.
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`): fit works. Route: sandbox.run or glsl.render (effect frames, seamless textures) > image.sheet > pack. Gap: none. Procedural effect strips (fire, smoke, magic) and tiling textures made by code.
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`): fit no. Route: none. Gap: This look shows a captured real place or object, which the work neither has nor needs. Nearest style that can: Stylized 3D.. Not a use of this project type.
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`): fit works. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack; finish: image.palette_lut (jewel colours and lead). Gap: none. Works well in this look: jewel cells, thick black leads and a back-lit glow.
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`): fit works. Route: sandbox.run (palette of 2 to 4) > image.pixel_clean > pack; finish: image.palette_lut (spray colours over the wall). Gap: none. Works well in this look: cut stencil layers with overspray and drips on a textured wall.
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`): fit rare. Route: blender.render (orthographic turnaround) > image.sheet > sandbox.run (left eye to red, right eye to green and blue, parallax 6 to 24 px, luma contrast raised first) > measure.grade > sprite.pack. Gap: none. The project's subject as a red-cyan stereo pair. For 2d sprite, tileset and ui kit: an unusual choice; use when the request names it.
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`): fit works. Route: blender.render (orthographic, 8 directions) > image.remove_background > sprite.pack. Gap: none. Pre-rendered 3D sprites: one model gives every direction and animation.
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`): fit core. Route: SVG drawing > svg.render at 1x and 2x > sprite.pack > measure.grade (the page's readings). Gap: none. Pack icons, panels and button states at 1x and 2x with nine-slice margins. Keep: text left edges on the column grid, baselines on 8 px, black, white and one red.
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`): fit no. Route: none. Gap: No: an instrument picture has no place in a flat kit, a working screen or a deck page. Nearest style that can: Photoreal 3D.. Not a use of this project type.
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`): fit works. Route: blender.render (toon) > sprite.pack. Gap: none. Cartoon game characters rendered from a rig.
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`): fit works. Route: painted layers > image.remove_background > pack; finish: image.palette_lut (woodblock inks). Gap: none. Works well in this look: keyblock outline, flat inks, one bokashi and wood grain.
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`): fit rare. Route: svg drawing > svg.render > glsl.render or sandbox.run (one phosphor colour on black, 1 px lines, 2 px halo, afterglow 0.6) > measure.grade > pack. Gap: none. The project's shapes drawn as glowing lines on black. For 2d sprite, tileset and ui kit: an unusual choice; use when the request names it.

## Linked from

- [Game art production pipeline](../pipeline/game-art.md) (`pipeline:game-art`) serves this
- [Game art production pipeline](../pipeline/game-art.md) (`pipeline:game-art`) uses this
- [blender-skills (arjun988)](../repo/arjun988--blender-skills.md) (`repo:arjun988/blender-skills`) serves this
- [cesartevisual/threejs-skills](../repo/cesartevisual--threejs-skills.md) (`repo:cesartevisual/threejs-skills`) serves this
- [marketingskills](../repo/coreyhaines31--marketingskills.md) (`repo:coreyhaines31/marketingskills`) serves this
- [blender-sprite-render](../repo/dbarton-uk--blender-sprite-render.md) (`repo:dbarton-uk/blender-sprite-render`) serves this
- [Aseprite MCP Tools](../repo/diivi--aseprite-mcp.md) (`repo:diivi/aseprite-mcp`) serves this
- [hue](../repo/dominikmartn--hue.md) (`repo:dominikmartn/hue`) serves this
- [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`) serves this
- [Awesome GameDev Agent Skills](../repo/gamedev-skills--awesome-gamedev-agent-skills.md) (`repo:gamedev-skills/awesome-gamedev-agent-skills`) serves this
- [Gamezxz/pixel-art-studio](../repo/gamezxz--pixel-art-studio.md) (`repo:gamezxz/pixel-art-studio`) serves this
- [spine-animation-ai](../repo/genielabsopensource--spine-animation-ai.md) (`repo:genielabsopensource/spine-animation-ai`) serves this
- [datasets](../repo/huggingface.co--datasets.md) (`repo:huggingface.co/datasets`) serves this
- [web-animation-skills](../repo/iart-ai--web-animation-skills.md) (`repo:iart-ai/web-animation-skills`) serves this
- [autotiler](../repo/itsjavi--autotiler.md) (`repo:itsjavi/autotiler`) serves this
- [GodotPrompter](../repo/jame581--godotprompter.md) (`repo:jame581/godotprompter`) serves this
- [star-vector](../repo/joanrod--star-vector.md) (`repo:joanrod/star-vector`) serves this
- [dotlottie-web](../repo/lottiefiles--dotlottie-web.md) (`repo:lottiefiles/dotlottie-web`) serves this
- [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`) serves this
- [tiled](../repo/mapeditor--tiled.md) (`repo:mapeditor/tiled`) serves this
- [pixel-search-zh](../repo/nativejie--pixel-search-zh.md) (`repo:nativejie/pixel-search-zh`) serves this
- [motion-anything](../repo/nexu-io--motion-anything.md) (`repo:nexu-io/motion-anything`) serves this
- [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`) serves this
- [lottie-animator-skill](../repo/obeskay--lottie-animator-skill.md) (`repo:obeskay/lottie-animator-skill`) serves this
- [OmniSVG](../repo/omnisvg--omnisvg.md) (`repo:omnisvg/omnisvg`) serves this
- [Pixelorama](../repo/orama-interactive--pixelorama.md) (`repo:orama-interactive/pixelorama`) serves this
- [phaserjs/phaser](../repo/phaserjs--phaser.md) (`repo:phaserjs/phaser`) serves this
- [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`) serves this
- [agentic-awesome-skills](../repo/sickn33--agentic-awesome-skills.md) (`repo:sickn33/agentic-awesome-skills`) serves this
- [awesome-pixel-art](../repo/siilwyn--awesome-pixel-art.md) (`repo:siilwyn/awesome-pixel-art`) serves this
- [awesome-design-for-agents](../repo/spacezephyr--awesome-design-for-agents.md) (`repo:spacezephyr/awesome-design-for-agents`) serves this
- [Image-to-Pixel](../repo/tezumie--image-to-pixel.md) (`repo:tezumie/image-to-pixel`) serves this
- [Game-Dev-Agentic-Skills](../repo/thedivergentai--game-dev-agentic-skills.md) (`repo:thedivergentai/game-dev-agentic-skills`) serves this
- [thorvg](../repo/thorvg--thorvg.md) (`repo:thorvg/thorvg`) serves this
- [fontbm](../repo/vladimirgamalyan--fontbm.md) (`repo:vladimirgamalyan/fontbm`) serves this
- [Aseprite AI Artist](../repo/with-pebbly--aseprite-ai-artist.md) (`repo:with-pebbly/aseprite-ai-artist`) serves this
- [ai-game-art-pipeline-skill](../repo/ybuild-ai--ai-game-art-pipeline-skill.md) (`repo:ybuild-ai/ai-game-art-pipeline-skill`) serves this
- [design-dna](../repo/zanwei--design-dna.md) (`repo:zanwei/design-dna`) serves this
- [SVGenius](../repo/zju-real--svgenius.md) (`repo:zju-real/svgenius`) serves this
