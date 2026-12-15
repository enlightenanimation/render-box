# blender.preview

Render Box operation · `op:blender.preview`

Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend input, from a Python script run on...

- Source: ops.py (OPS['blender.preview'])
- Status: offered
- State: world_derived
- Operation version 2
- Eligible workers in preference order · g4, l4, cpu
- Also called: blender, playblast, viewport preview, 视口预览
- 'blender' also names, in rank order: `tool:blender`, `repo:blender/blender`

## Guidance

Blender Cycles (on a GPU where the machine has one: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN.png a frame: a scene from a .blend input, from a Python script run on Blender's factory startup scene (its cube, camera and light; clear them first for an empty one), or a script applied to the .blend. Send the whole range as one call: a range longer than 24 frames splits into items of 24 frames, each rendered on its own machine at once. engine chooses the renderer: CYCLES (the default) or BLENDER_EEVEE, Blender 5.3's EEVEE, where samples is its render samples. EEVEE draws on a GPU machine only: the call waits for one and never runs on a CPU machine, an engine that offers no GPU machine refuses it before any machine starts (BLENDER_ENGINE_NEEDS_GPU), and a GPU machine whose EEVEE cannot start fails EEVEE_UNAVAILABLE, never a Cycles frame in its place. The result's run record keeps the engine with the call's params. Workbench is not offered. extensions: the image's Blender extensions your script may call, by id, as blender.render lists them. When the look is right, send the same inputs and the same engine to blender.render for the final frames. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for fast low-sample Blender frames to check a scene. Not for final frames: use blender.render.

## Choice

- Best for: fast low-sample Blender frames to check a scene
- Not for: final frames
- Instead: `blender.render`
- Costs: cpu on g4, l4, cpu, start 45.0 s, 7 s per frame (estimate), 6 GiB VRAM
- Limits: the hosted engine asks for an NVIDIA L4 and falls back to 16 vCPU), at most 16 samples, one out/frame_NNNN; the call waits for one and never runs on a CPU machine, an engine that offers no GPU machine refuses it before any machine starts (BLENDER_E; wall 1800 s
- Evidence (best_for, row): ops.py OPS['blender.preview'] guidance
- Evidence (costs, estimate): design estimate: one 1080p Cycles frame at 16 samples on 16 vCPU
- Evidence (limits, row): ops.py OPS['blender.preview'] params and guidance
- Evidence (instead, row): ops.py OPS['blender.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [blender](../tool/blender.md) (`tool:blender`): ops.py row blender.preview: its guidance names Blender

## Linked from

- [Match a reference image in Blender by written analysis and screenshot convergence](../method/match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence.md) (`method:match-a-reference-image-in-blender-by-written-analysis-and-screenshot-convergence`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-manim](../skill/render-box-manim.md) (`skill:render-box-manim`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-layout](../skill/render-studio-layout.md) (`skill:render-studio-layout`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-previs](../skill/render-studio-previs.md) (`skill:render-studio-previs`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Painterly animation (stroke-shaded 3D)](../style/hand-painted-3d--painterly-animation-stroke-shaded-3d.md) (`style:hand-painted-3d/painterly-animation-stroke-shaded-3d`) uses this
- [Stylised PBR with painted detail](../style/hand-painted-3d--stylised-pbr-with-painted-detail.md) (`style:hand-painted-3d/stylised-pbr-with-painted-detail`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Blender asset QA ship verdict with required screenshot angles](../verifier/blender-asset-qa-ship-verdict-with-required-angles.md) (`verifier:blender-asset-qa-ship-verdict-with-required-angles`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Blender Cycles render sample properties](https://raw.githubusercontent.com/blender/blender/main/intern/cycles/blender/addon/properties.py) · Reviewed 2026-12-12 · blender.preview uses Cycles render samples over an inclusive frame_start to frame_end interval. Supply a blend or script and a samples value from 1 to 16.
  **Limit** · The preview is a rendered frame. The viewport preview sample setting is separate. Sampling noise can conceal thin geometry.
