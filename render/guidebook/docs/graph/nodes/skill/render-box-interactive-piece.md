# render-box-interactive-piece

Render Box skill · `skill:render-box-interactive-piece`

Make something a visitor plays with in a browser - a web toy that follows the pointer, a shader with sliders, a seeded generative piece that changes on a click, a one-screen micro-game, an interactive chart or map, a scroll-driven explainer or a small Godot build - as a self-contained build that runs offline, proved by a headless play that repeats exactly from its seed, with a short capture and a poster. Use it for "a little web toy where the particles follow my mouse", "a shader I can play with", "a tiny browser game with arrow keys", "an interactive version of this chart", "art that changes each time you click". Not for a video of something that only looks interactive, a loop nobody touches, or game assets alone.

- Source: skills/render-box-interactive-piece/SKILL.md
- Also called: Interactive piece, browser game, click to, click to regenerate, clickable, clickable animation, configurator, embed on my site, html5, i can drag, interactive, interactive art, interactive chart, interactive demo, interactive map, interactive website, interative, mini game, orbit controls, people can click, playable, playable demo, prototype game, quiz, react component, responds to the mouse, scroll animation site, scroll driven, scroll-driven, scrollytelling, simulator in the browser, small game prototype, something you can play, three.js scene, toy i can, user can drag, web experience, web toy, webgl site, with the mouse, you can play
- 'interactive demo' also names, in rank order: `skill:render-box-interactive-simulation-demo`
- 'playable demo' also names, in rank order: `skill:render-box-playable-game-prototype`
- 'scrollytelling' also names, in rank order: `method:build-a-pop-up-papercraft-scrollytelling-diorama`, `method:turn-a-long-story-into-a-scroll-driven-page-with-one-renderer`, `method:draw-a-scroll-story-as-a-pure-function-of-scroll-position`

## Links

- uses [interactive.play](../op/interactive.play.md) (`op:interactive.play`): skills/render-box-interactive-piece/SKILL.md:8 names interactive.play
- uses [measure.visual](../op/measure.visual.md) (`op:measure.visual`): skills/render-box-interactive-piece/lessons.md:31 names measure.visual
- uses [media.verify](../op/media.verify.md) (`op:media.verify`): skills/render-box-interactive-piece/SKILL.md:30 names media.verify
- uses [puppet.export](../op/puppet.export.md) (`op:puppet.export`): skills/render-box-interactive-piece/SKILL.md:60 names puppet.export
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): skills/render-box-interactive-piece/SKILL.md:149 names sandbox.run
- uses [sprite.pack](../op/sprite.pack.md) (`op:sprite.pack`): skills/render-box-interactive-piece/SKILL.md:100 names sprite.pack
- uses [story.compile](../op/story.compile.md) (`op:story.compile`): skills/render-box-interactive-piece/SKILL.md:8 names story.compile
- uses [web.capture](../op/web.capture.md) (`op:web.capture`): skills/render-box-interactive-piece/SKILL.md:40 names web.capture
- uses [web.capture.gpu](../op/web.capture.gpu.md) (`op:web.capture.gpu`): skills/render-box-interactive-piece/SKILL.md:40 names web.capture.gpu
- uses [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`): skills/render-box-interactive-piece/SKILL.md:40 names web.snapshot
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): skills/render-box-interactive-piece/SKILL.md:70 names Chrome
- uses [d3](../tool/d3.md) (`tool:d3`): skills/render-box-interactive-piece/SKILL.md:88 names d3
- uses [godot](../tool/godot.md) (`tool:godot`): skills/render-box-interactive-piece/SKILL.md:3 names godot
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-box-interactive-piece/SKILL.md:70 names HyperFrames
- uses [kaplay](../tool/kaplay.md) (`tool:kaplay`): skills/render-box-interactive-piece/SKILL.md:147 names kaplay
- uses [pixi-dragonbones-runtime](../tool/pixi-dragonbones-runtime.md) (`tool:pixi-dragonbones-runtime`): skills/render-box-interactive-piece/SKILL.md:60 names pixi-dragonbones-runtime
- uses [pixi.js](../tool/pixi-js.md) (`tool:pixi-js`): skills/render-box-interactive-piece/SKILL.md:60 names pixi.js
- uses [spark](../tool/spark.md) (`tool:spark`): skills/render-box-interactive-piece/SKILL.md:64 names spark
- uses [three](../tool/three.md) (`tool:three`): skills/render-box-interactive-piece/SKILL.md:40 names three.js
- uses [three.meshline](../tool/three-meshline.md) (`tool:three-meshline`): skills/render-box-interactive-piece/SKILL.md:62 names three.meshline
- uses [three-module](../tool/three-module.md) (`tool:three-module`): skills/render-box-interactive-piece/SKILL.md:64 names three-module

## In each style

- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`): fit works. Route: rig runtime in a page > interactive.play > puppet.export > page with vendor/dragonbones (PixiJS player). Gap: none. A character that reacts to pointer or keys; avatars.
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`): fit works. Route: three.js build > interactive.play > web.capture.gpu (Chrome on an L4, renderer proved hardware first). Gap: none. Satisfying physics toys.
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`): fit rare. Route: web build > interactive.play. Gap: none. Rare.
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (2.39:1 crop, teal and warm split tone, horizontal flare streak, grain 2 %) > measure.grade. Gap: none. The cinema frame and grade laid over the project's own render. For interactive piece: an unusual choice; use when the request names it.
- [Anime](../style/anime.md) (`style:anime`): fit rare. Route: web build > interactive.play. Gap: none. Visual-novel style pieces; ink stories fit here.
- [Art deco](../style/art-deco.md) (`style:art-deco`): fit rare. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: mirror symmetry, gold line bundles and sunbursts on black, spaced capitals centred.
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture; finish: image.palette_lut (litho inks). Gap: none. Works well in this look: ornamental frames, muted litho inks, brown keylines and display lettering.
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: circles, squares, triangles and bars only, the three primaries each 5% or more, moves in 90 degree steps.
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`): fit core. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: system type, 2 to 4 px black borders, radius 0, hard offset shadows, instant state changes.
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`): fit works. Route: three.js toon material build > interactive.play; finish: image.dither (Ben-Day screen of the six inks). Gap: none. Works well in this look: keylines, six process inks and dot tints; panels and balloons carry the words.
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: red and black on cream along a 30 to 45 degree diagonal, red at least 20%, hard-stop thrusts.
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`): fit works. Route: canvas build with rough strokes > interactive.play; finish: image.boil (crayon redraw on threes). Gap: none. Works well in this look: waxy broken strokes, paper showing through and a crayon-box palette.
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`): fit works. Route: canvas or WebGL build with a dither or glyph pass > interactive.play. Gap: none. ASCII camera and dither toys ranked high on r/creativecoding this year.
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`): fit core. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture. Gap: none. Interactive charts, maps and explainers; test with click and hover steps and dom assertions.
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`): fit rare. Route: web build with video element > interactive.play. Gap: none. Video playback on interactive.play's test clock has not been run yet.
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`): fit rare. Route: three.js build > interactive.play. Gap: none. Refraction is heavy on CPU capture; keep the canvas small.
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`): fit works. Route: canvas build with a CRT pass > interactive.play. Gap: none. Fake desktops and terminals to click around.
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`): fit works. Route: canvas build with rough strokes > interactive.play. Gap: none. Drawing toys and sketchy interactive diagrams.
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`): fit rare. Route: three.js build > interactive.play. Gap: none. Rare.
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (white sweep clipped above luma 0.92, soft contact shadow 28 %, saturation under 10 %) > measure.grade. Gap: none. The project's subject isolated on clipped white. For interactive piece: an unusual choice; use when the request names it.
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`): fit rare. Route: canvas build > interactive.play; finish: image.palette_lut (manuscript pigments and gold). Gap: none. Possible but unusual in this look: vellum, blackletter, an illuminated capital and glinting gold.
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`): fit rare. Route: three.js build > interactive.play > web.capture > image.segment (vegetation) > sandbox.run (foliage to magenta, sky to deep blue, halation, grain 3 %) > measure.grade. Gap: none. The channel map applied to the project's own pictures, with vegetation in frame. For interactive piece: an unusual choice; use when the request names it.
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`): fit works. Route: canvas or three.js orthographic build > interactive.play. Gap: none. Clickable dioramas and tiny city toys.
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`): fit works. Route: page with text that reacts to input > interactive.play. Gap: none. Type toys: variable-font axes bound to the pointer.
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`): fit rare. Route: web build > interactive.play. Gap: none. Text adventures with two-tone art; ink engine.
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`): fit works. Route: three.js or Godot build > interactive.play. Gap: none. Retro 3D micro-games; low cost to draw.
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: black-outlined pastel and primary shapes, pattern fills and confetti on white, bouncy pops.
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`): fit core. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: warm faded palette on cream, offset fills, grain 2 to 4, drawings on twos.
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture; finish: image.palette_lut (mid-century inks). Gap: none. Works well in this look: off-register flat colour with dry brush, angular figures and limited animation.
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`): fit works. Route: page with scroll or key driven timelines > interactive.play > web.capture. Gap: none. Scroll-driven stories and click-through animated slides.
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (lights accumulated over the exposure window by lighten blend, bloom 3 px, wet reflection) > measure.grade. Gap: none. The project's subject in a dark frame drawn by moving light. For interactive piece: an unusual choice; use when the request names it.
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`): fit rare. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: regular black and white stripes or rings bent by one distortion field, words on a plate or knocked out.
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`): fit rare. Route: canvas build > interactive.play. Gap: none. Watercolour simulations that respond to the pointer were admired on Reddit, but are niche.
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`): fit rare. Route: canvas build > interactive.play. Gap: none. Paper-layer parallax that follows the pointer.
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`): fit rare. Route: canvas build > interactive.play. Gap: none. Rare.
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`): fit rare. Route: three.js build > interactive.play > web.capture.gpu (Chrome on an L4, renderer proved hardware first). Gap: none. Product configurators; real-time photoreal is heavy for a page.
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`): fit core. Route: canvas build (fixed step, pixelated scaling) > interactive.play > web.capture > sprite.pack > page with vendor/pixi.min.mjs. Gap: none. The micro-game: one screen, one mechanic, sprites from the 2D sprite row.
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`): fit works. Route: p5.js or canvas build with seed and SVG export button > interactive.play. Gap: none. Generators a visitor can reseed and download as SVG.
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`): fit works. Route: interactive.play (shader grid or attract screen that reacts to input). Gap: none. Attract-screen sub-look.
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`): fit works. Route: model.bake (bevel normals onto the low model) > interactive.play (three.js model viewer or interface page). Gap: none. Bake normals; keep real bevels modest.
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (grey night mode, a third of the size, barrel 0.18, timestamp overlay, 12 fps hold, JPEG quality 22) > measure.grade. Gap: none. The project's scene as a fixed surveillance camera records it. For interactive piece: an unusual choice; use when the request names it.
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`): fit core. Route: WebGL shader build with inputs as uniforms > interactive.play (checkpoints) > web.capture. Gap: none. The web toy and steerable shader: seeded, looks good untouched, parameters in the link.
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`): fit works. Route: splat file > page with vendor/spark (SplatMesh in three.js) > web.capture. Gap: none. A scanned place the visitor can orbit.
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`): fit works. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture; finish: image.palette_lut (jewel colours and lead). Gap: none. Works well in this look: jewel cells, thick black leads and a back-lit glow.
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`): fit rare. Route: web build > interactive.play; finish: image.palette_lut (spray colours over the wall). Gap: none. Possible but unusual in this look: cut stencil layers with overspray and drips on a textured wall.
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (left eye to red, right eye to green and blue, parallax 6 to 24 px, luma contrast raised first) > measure.grade. Gap: none. The project's subject as a red-cyan stereo pair. For interactive piece: an unusual choice; use when the request names it.
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`): fit works. Route: three.js or Babylon.js build > interactive.play > web.capture. Gap: none. Small 3D toys and viewers with orbit control.
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`): fit core. Route: SVG and D3 build > interactive.play (DOM steps) > web.capture > measure.grade (the page's readings). Gap: none. Test with click and hover steps and DOM assertions. Keep: text left edges on the column grid, baselines on 8 px, black, white and one red.
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`): fit rare. Route: three.js build > interactive.play > web.capture > sandbox.run (heat or density field to a seven-stop ironbow ramp, 9 Hz sensor hold, scale bar and readout) > measure.grade. Gap: none. The project's own scene rendered as an instrument would see it. For interactive piece: an unusual choice; use when the request names it.
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`): fit works. Route: three.js toon material build > interactive.play. Gap: none. Toon-shaded web toys.
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`): fit rare. Route: canvas build > interactive.play; finish: image.palette_lut (woodblock inks). Gap: none. Possible but unusual in this look: keyblock outline, flat inks, one bokashi and wood grain.
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`): fit works. Route: p5.js or canvas build with seed and SVG export button > interactive.play > glsl.render or sandbox.run (one phosphor colour on black, 1 px lines, 2 px halo, afterglow 0.6) > measure.grade. Gap: none. The project's shapes drawn as glowing lines on black. For interactive piece: works when the brief asks for it.

## Linked from

- [Game art production pipeline](../pipeline/game-art.md) (`pipeline:game-art`) serves this
- [ascii-art](../repo/0xsero--ascii-art.md) (`repo:0xsero/ascii-art`) serves this
- [comfyui-mcp](../repo/artokun--comfyui-mcp.md) (`repo:artokun/comfyui-mcp`) serves this
- [webgl-noise (with psrdnoise)](../repo/ashima--webgl-noise.md) (`repo:ashima/webgl-noise`) serves this
- [cesartevisual/threejs-skills](../repo/cesartevisual--threejs-skills.md) (`repo:cesartevisual/threejs-skills`) serves this
- [threejs-skills](../repo/cloudai-x--threejs-skills.md) (`repo:cloudai-x/threejs-skills`) serves this
- [threejs-devtools-mcp](../repo/dmitriygolub--threejs-devtools-mcp.md) (`repo:dmitriygolub/threejs-devtools-mcp`) serves this
- [DragonBones runtime](../repo/dragonbones--dragonbonesjs.md) (`repo:dragonbones/dragonbonesjs`) serves this
- [vfx-js](../repo/fand--vfx-js.md) (`repo:fand/vfx-js`) serves this
- [Awesome GameDev Agent Skills](../repo/gamedev-skills--awesome-gamedev-agent-skills.md) (`repo:gamedev-skills/awesome-gamedev-agent-skills`) serves this
- [glsl-studies](../repo/gokayfem--glsl-studies.md) (`repo:gokayfem/glsl-studies`) serves this
- [Shader Skills](../repo/gokayfem--shader-skills.md) (`repo:gokayfem/shader-skills`) serves this
- [three-live](../repo/google--three-live.md) (`repo:google/three-live`) serves this
- [gsap-skills](../repo/greensock--gsap-skills.md) (`repo:greensock/gsap-skills`) serves this
- [datasets](../repo/huggingface.co--datasets.md) (`repo:huggingface.co/datasets`) serves this
- [vie-agentic-skills](../repo/huytran1120--vie-agentic-skills.md) (`repo:huytran1120/vie-agentic-skills`) serves this
- [web-animation-skills](../repo/iart-ai--web-animation-skills.md) (`repo:iart-ai/web-animation-skills`) serves this
- [manim-slides](../repo/jeertmans--manim-slides.md) (`repo:jeertmans/manim-slides`) serves this
- [LivLiv Player](../repo/livliv-dev--player.md) (`repo:livliv-dev/player`) serves this
- [dotlottie-web](../repo/lottiefiles--dotlottie-web.md) (`repo:lottiefiles/dotlottie-web`) serves this
- [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`) serves this
- [canvas-sketch](../repo/mattdesl--canvas-sketch.md) (`repo:mattdesl/canvas-sketch`) serves this
- [TalkingHead](../repo/met4citizen--talkinghead.md) (`repo:met4citizen/talkinghead`) serves this
- [ModernGL](../repo/moderngl--moderngl.md) (`repo:moderngl/moderngl`) serves this
- [Open 3D Skills](../repo/moh4696--open-3d-skills.md) (`repo:moh4696/open-3d-skills`) serves this
- [Three.js](../repo/mrdoob--three.js.md) (`repo:mrdoob/three.js`) serves this
- [motion-anything](../repo/nexu-io--motion-anything.md) (`repo:nexu-io/motion-anything`) serves this
- [pixelfx](../repo/patch-gg--pixelfx.md) (`repo:patch-gg/pixelfx`) serves this
- [phaserjs/phaser](../repo/phaserjs--phaser.md) (`repo:phaserjs/phaser`) serves this
- [PixiJS](../repo/pixijs--pixijs.md) (`repo:pixijs/pixijs`) serves this
- [game-creator](../repo/playableintelligence--game-creator.md) (`repo:playableintelligence/game-creator`) serves this
- [wgpu-shadertoy](../repo/pygfx--shadertoy.md) (`repo:pygfx/shadertoy`) serves this
- [Dither3D](../repo/runevision--dither3d.md) (`repo:runevision/dither3d`) serves this
- [ProcThreeTree](../repo/samg-coder--procthreetree.md) (`repo:samg-coder/procthreetree`) serves this
- [Shader Park](../repo/shader-park--shader-park-core.md) (`repo:shader-park/shader-park-core`) serves this
- [Spark](../repo/sparkjsdev--spark.md) (`repo:sparkjsdev/spark`) serves this
- [swyxio/skills](../repo/swyxio--skills.md) (`repo:swyxio/skills`) serves this
- [thi.ng/umbrella](../repo/thi-ng--umbrella.md) (`repo:thi-ng/umbrella`) serves this
- [awesome-glsl](../repo/vanrez-nez--awesome-glsl.md) (`repo:vanrez-nez/awesome-glsl`) serves this
- [fontbm](../repo/vladimirgamalyan--fontbm.md) (`repo:vladimirgamalyan/fontbm`) serves this
- [AI-All-Round-Bench](../repo/wendystar0628--ai-all-round-bench.md) (`repo:wendystar0628/ai-all-round-bench`) serves this
