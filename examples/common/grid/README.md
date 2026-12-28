# Worked sources for the project skills and styles

Small, complete source sets: the smallest useful version of a project type, or the first test of a style. Each folder
holds the files a world would start from and a README with the calls to send, in order.

**Most of these were not run** (four build-20 takes were, as their READMEs say). They were written from reading the operations and the public pages each README names, and
every README marks what is unconfirmed. Treat a first render from one as a test, not a result. They are not example
films: they have no `build.py` and no expected numbers.

A folder that holds a `world.render.json` is a whole source-only world: that recipe, the files it lists under `src/` (and a root `index.html` for a page), and nothing derived. Its README is beside the world, not part of it.

`timeline.js` is shared by the page examples: copy it beside the page as the README says.

Sources that run inside Blender are not here: a file that imports `bpy` is GPL-3.0-or-later and lives in
[render-box-blender](https://github.com/enlightenanimation/render-box-blender).

| Folder | For | Files |
| --- | --- | --- |
| [`2d-cut-out-and-rigged-puppet/`](2d-cut-out-and-rigged-puppet/) | style `docs/styles/2d-cut-out-and-rigged-puppet.md` | `make_parts.py`, `rig.json`, `wave.curves.jsonl` |
| [`2d-sprite-tileset-and-ui-kit/`](2d-sprite-tileset-and-ui-kit/) | skill `render-box-2d-sprite-tileset-and-ui-kit` | `kit.py` |
| [`3d-game-ready-model-and-prop/`](3d-game-ready-model-and-prop/) | skill `render-box-3d-game-ready-model-and-prop` | `src/crate.py`, `src/look.md`, `world.render.json` |
| [`3d-print-and-cad-part/`](3d-print-and-cad-part/) | skill `render-box-3d-print-and-cad-part` | `src/bracket.py`, `src/look.md`, `world.render.json` |
| [`analog-film-and-archive/`](analog-film-and-archive/) | style `docs/styles/analog-film-and-archive.md` | `film.sh` |
| [`app-and-website-demo/`](app-and-website-demo/) | skill `render-box-app-and-website-demo` | `index.html`, `layout.json` |
| [`architecture-and-interior-walkthrough/`](architecture-and-interior-walkthrough/) | skill `render-box-architecture-and-interior-walkthrough` | `src/look.md`, `src/scene.json`, `world.render.json` |
| [`art-deco/`](art-deco/) | style `docs/styles/art-deco.md` | `brief.json`, `draw.py`, `look.json` |
| [`audio-visualizer-and-lyric-video/`](audio-visualizer-and-lyric-video/) | skill `render-box-audio-visualizer-and-lyric-video` | `analyse.sh`, `features.py`, `follow_check.py`, `index.html`, `recipe.json` |
| [`bauhaus-geometric/`](bauhaus-geometric/) | style `docs/styles/bauhaus-geometric.md` | `brief.json`, `draw.py`, `look.json` |
| [`brutalist-web/`](brutalist-web/) | style `docs/styles/brutalist-web.md` | `brief.json`, `draw.py`, `look.json` |
| [`channel-and-broadcast-package/`](channel-and-broadcast-package/) | skill `render-box-channel-and-broadcast-package` | `index.html`, `kit.js` |
| [`character-showcase-and-turnaround/`](character-showcase-and-turnaround/) | skill `render-box-character-showcase-and-turnaround` | `src/look.md`, `src/scene.json`, `world.render.json` |
| [`constructivist-poster/`](constructivist-poster/) | style `docs/styles/constructivist-poster.md` | `brief.json`, `draw.py`, `look.json` |
| [`data-and-documentary-story/`](data-and-documentary-story/) | skill `render-box-data-and-documentary-story` | `clean.py`, `index.html` |
| [`dither-halftone-ascii-and-1-bit/`](dither-halftone-ascii-and-1-bit/) | style `docs/styles/dither-halftone-ascii-and-1-bit.md` | `dither.py` |
| [`environment-and-diorama/`](environment-and-diorama/) | skill `render-box-environment-and-diorama` | `src/look.md`, `src/scene.json`, `world.render.json` |
| [`explainer/`](explainer/) | skill `render-box-explainer` | `beats.json`, `index.html` |
| [`exploded-view-assembly-film/`](exploded-view-assembly-film/) | skill `render-box-exploded-view-assembly-film` | `look.md`, `take.py` |
| [`flat-vector/`](flat-vector/) | style `docs/styles/flat-vector.md` | `index.html` |
| [`game-trailer-and-store-capsule/`](game-trailer-and-store-capsule/) | skill `render-box-game-trailer-and-store-capsule` | `plan.py` |
| [`game-vfx-and-particle-effect/`](game-vfx-and-particle-effect/) | skill `render-box-game-vfx-and-particle-effect` | `src/burst.frag`, `src/look.md`, `world.render.json` |
| [`glitch-crt-and-y2k-screen/`](glitch-crt-and-y2k-screen/) | style `docs/styles/glitch-crt-and-y2k-screen.md` | `crt.frag` |
| [`hand-drawn-sketch-and-doodle/`](hand-drawn-sketch-and-doodle/) | style `docs/styles/hand-drawn-sketch-and-doodle.md` | `clean.html`, `index.html` |
| [`infographic-and-diagram/`](infographic-and-diagram/) | skill `render-box-infographic-and-diagram` | `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json` |
| [`interactive-piece/`](interactive-piece/) | skill `render-box-interactive-piece` | `index.html`, `make_script.py` |
| [`key-art-poster-and-cover-still/`](key-art-poster-and-cover-still/) | skill `render-box-key-art-poster-and-cover-still` | `poster.svg` |
| [`kinetic-typography/`](kinetic-typography/) | style `docs/styles/kinetic-typography.md` | `index.html` |
| [`limited-palette-and-noir/`](limited-palette-and-noir/) | style `docs/styles/limited-palette-and-noir.md` | `palette.sh` |
| [`map-story-and-terrain-flythrough/`](map-story-and-terrain-flythrough/) | skill `render-box-map-story-and-terrain-flythrough` | `look.md`, `take.py` |
| [`memphis-design/`](memphis-design/) | style `docs/styles/memphis-design.md` | `brief.json`, `draw.py`, `look.json` |
| [`mid-century-modern/`](mid-century-modern/) | style `docs/styles/mid-century-modern.md` | `brief.json`, `draw.py`, `look.json` |
| [`molecular-and-cellular-animation/`](molecular-and-cellular-animation/) | skill `render-box-molecular-and-cellular-animation` | `look.md`, `structure.json` |
| [`motion-graphics/`](motion-graphics/) | style `docs/styles/motion-graphics.md` | `index.html` |
| [`museum-object-study/`](museum-object-study/) | skill `render-box-museum-object-study` | `look.md`, `record.json`, `scene.json` |
| [`music-video/`](music-video/) | skill `render-box-music-video` | `beats.py`, `beats.sh`, `plan_cuts.py`, `recipe.json` |
| [`op-art-optical/`](op-art-optical/) | style `docs/styles/op-art-optical.md` | `brief.json`, `draw.py`, `look.json` |
| [`painted-watercolour-and-matte/`](painted-watercolour-and-matte/) | style `docs/styles/painted-watercolour-and-matte.md` | `paint.py` |
| [`pen-and-ink-and-engraving/`](pen-and-ink-and-engraving/) | style `docs/styles/pen-and-ink-and-engraving.md` | `hatch.frag` |
| [`per-lane-mix/`](per-lane-mix/) | the sound skills (`render-box-audio`) | `show.mix.json`, `voice_chain.args.json` |
| [`physics-experiment-explainer/`](physics-experiment-explainer/) | skill `render-box-physics-experiment-explainer` | `look.md`, `take.py` |
| [`pixel-art/`](pixel-art/) | style `docs/styles/pixel-art.md` | `sprite.py` |
| [`playable-game-prototype/`](playable-game-prototype/) | skill `render-box-playable-game-prototype` | `index.html`, `src/look.md`, `src/pack.sh`, `src/win.input.json`, `world.render.json` |
| [`plotter-and-geometric-line-art/`](plotter-and-geometric-line-art/) | style `docs/styles/plotter-and-geometric-line-art.md` | `plot.py` |
| [`product-ad/`](product-ad/) | skill `render-box-product-ad` | `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json` |
| [`rigged-character-and-motion-cycle/`](rigged-character-and-motion-cycle/) | skill `render-box-rigged-character-and-motion-cycle` | `cast.json`, `keys.json`, `options.json`, `shot.json`, `walk.json`, `wave.json` |
| [`scene-with-people/`](scene-with-people/) | skill `render-box-scene-with-people` | `src/look.md`, `src/scene.json`, `world.render.json` |
| [`scientific-dataset-visualization/`](scientific-dataset-visualization/) | skill `render-box-scientific-dataset-visualization` | `look.md`, `take.py` |
| [`screen-or-sign-replacement/`](screen-or-sign-replacement/) | skill `render-box-screen-or-sign-replacement` | `track_and_insert.py` |
| [`seamless-loop-and-generative-artwork/`](seamless-loop-and-generative-artwork/) | skill `render-box-seamless-loop-and-generative-artwork` | `loop.frag` |
| [`shader-and-generative/`](shader-and-generative/) | style `docs/styles/shader-and-generative.md` | `loop.glsl` |
| [`short-film/`](short-film/) | skill `render-box-short-film` | `src/look.md`, `src/scene.json`, `src/shots.md`, `world.render.json` |
| [`showreel-breakdown-and-tool-demo/`](showreel-breakdown-and-tool-demo/) | skill `render-box-showreel-breakdown-and-tool-demo` | `index.html`, `src/look.md`, `src/timeline.js`, `world.render.json` |
| [`simulation-study/`](simulation-study/) | skill `render-box-simulation-study` | `src/drop.xml`, `src/look.md`, `src/question.md`, `world.render.json` |
| [`slide-deck-and-presentation/`](slide-deck-and-presentation/) | skill `render-box-slide-deck-and-presentation` | `index.html`, `src/look.md`, `src/slides.json`, `src/timeline.js`, `world.render.json` |
| [`social-short-with-captions/`](social-short-with-captions/) | skill `render-box-social-short-with-captions` | `cuts.py`, `recipe.yaml` |
| [`swiss-international-grid/`](swiss-international-grid/) | style `docs/styles/swiss-international-grid.md` | `brief.json`, `draw.py`, `look.json` |
| [`talking-presenter/`](talking-presenter/) | skill `render-box-talking-presenter` | `src/look.md`, `src/script.json`, `world.render.json` |
| [`templated-batch-video/`](templated-batch-video/) | skill `render-box-templated-batch-video` | `index.html`, `validate.py` |
| [`title-and-logo-sting/`](title-and-logo-sting/) | skill `render-box-title-and-logo-sting` | `index.html` |
| [`ui-screen-and-design-system/`](ui-screen-and-design-system/) | skill `render-box-ui-screen-and-design-system` | `index.html`, `src/look.md`, `src/timeline.js`, `src/tokens.css`, `world.render.json` |
| [`vfx-shot-on-footage/`](vfx-shot-on-footage/) | skill `render-box-vfx-shot-on-footage` | `src/composite.py`, `src/look.md`, `world.render.json` |
