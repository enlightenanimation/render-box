# measure.visual

Render Box operation · `op:measure.visual`

Compares a candidate render with a reference: each of candidate and reference lists one video or the pictures in frame order, decoded at width x height (default 256 x 144).

- Source: ops.py (OPS['measure.visual'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.visual, perceptual similarity, visual difference, 视觉相似度

## Guidance

Compares a candidate render with a reference: each of candidate and reference lists one video or the pictures in frame order, decoded at width x height (default 256 x 144). noise lists a second render of the reference version: the double-render noise floor, so a pixel counts as changed only above pixel_threshold (default 10 of 255) and noise_margin (default 1.5) times that floor. expect same (the default) is the null test: no frame may change more than max_changed (default 0) of its pixels, and SSIM, PSNR and colour difference default to 0.99, 35 dB and 2. expect changed wants an edit to show (some frame changes more than min_changed, default 0.001), so a no-op scores 0. expect match grades likeness for inverse rendering: the score is the mean over frames of SSIM times one minus the colour difference over 30, so the reference itself scores 1. ids lists the reference's object-ID pass (flat colours) and edited the colours of the objects the edit names: a changed pixel on any other object is unexplained, and more than max_unexplained_px (default 0) in a frame fails. A candidate frame that is one flat colour where the reference has a picture fails. lanes picks per-frame readings from ssim, psnr, l2, delta_e (the default four), flip (NVIDIA FLIP, measured only where the image carries it), lpips (LPIPS v0.1 on AlexNet, BSD-2-Clause: a learned perceptual distance, 0 the same picture, about 0.1 a visible change; limit max_lpips) and dino (the cosine of DINOv2 ViT-S/14's image embeddings, Apache-2.0: 1 the same look, it holds through small moves and relights that sink SSIM, and drops when the subject, style or layout changes; limit min_dino); lpips and dino run only when named, and a learned similarity is a minor term beside the pixel lanes, never the only one. Each is a warning against its declared limit, else a reading. Writes out/metrics.json with per-frame stats, the noise floor and changed pixels by object, and out/heatmap.png of the worst frame (changed red, unexplained magenta). A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a render against a reference render. Not for text prompts: use measure.text_match.

## Choice

- Best for: a render against a reference render
- Not for: text prompts
- Instead: `measure.text_match`
- Costs: cpu on cpu, start 45.0 s, 1.5 s per input_second (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 1800 s
- Evidence (best_for, row): ops.py OPS['measure.visual'] guidance
- Evidence (costs, estimate): design estimate: FFmpeg decodes both renders to 256x144 RGB, then one pure-Python pass a frame per lane; lpips and dino add one model load, a few seconds, then 
- Evidence (limits, row): ops.py OPS['measure.visual'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.text_match'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.visual: writes out/metrics.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row measure.visual: writes out/heatmap.png

## Linked from

- [Rebuild a photo as readable Blender code](../method/rebuild-a-photo-as-readable-blender-code.md) (`method:rebuild-a-photo-as-readable-blender-code`) uses this
- [Swap a background through a green intermediate](../method/swap-backgrounds-through-a-green-intermediate.md) (`method:swap-backgrounds-through-a-green-intermediate`) uses this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-cinematic-short](../skill/render-box-cinematic-short.md) (`skill:render-box-cinematic-short`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-exploded-view-assembly-film](../skill/render-box-exploded-view-assembly-film.md) (`skill:render-box-exploded-view-assembly-film`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this
- [render-box-join-subtitles-package](../skill/render-box-join-subtitles-package.md) (`skill:render-box-join-subtitles-package`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-map-story-and-terrain-flythrough](../skill/render-box-map-story-and-terrain-flythrough.md) (`skill:render-box-map-story-and-terrain-flythrough`) uses this
- [render-box-molecular-and-cellular-animation](../skill/render-box-molecular-and-cellular-animation.md) (`skill:render-box-molecular-and-cellular-animation`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-museum-object-study](../skill/render-box-museum-object-study.md) (`skill:render-box-museum-object-study`) uses this
- [render-box-natural-talking-head](../skill/render-box-natural-talking-head.md) (`skill:render-box-natural-talking-head`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-product-ad](../skill/render-box-product-ad.md) (`skill:render-box-product-ad`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scientific-dataset-visualization](../skill/render-box-scientific-dataset-visualization.md) (`skill:render-box-scientific-dataset-visualization`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-short-film](../skill/render-box-short-film.md) (`skill:render-box-short-film`) uses this
- [render-box-shots-from-storyboard](../skill/render-box-shots-from-storyboard.md) (`skill:render-box-shots-from-storyboard`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-storyboard-from-character-sheet](../skill/render-box-storyboard-from-character-sheet.md) (`skill:render-box-storyboard-from-character-sheet`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-box-world-tree](../skill/render-box-world-tree.md) (`skill:render-box-world-tree`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-cut-out-2d](../skill/render-pipeline-cut-out-2d.md) (`skill:render-pipeline-cut-out-2d`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-print-editorial](../skill/render-pipeline-print-editorial.md) (`skill:render-pipeline-print-editorial`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-vfx-shot](../skill/render-pipeline-vfx-shot.md) (`skill:render-pipeline-vfx-shot`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-anchors](../skill/render-studio-anchors.md) (`skill:render-studio-anchors`) uses this
- [render-studio-assets-matte](../skill/render-studio-assets-matte.md) (`skill:render-studio-assets-matte`) uses this
- [render-studio-edit](../skill/render-studio-edit.md) (`skill:render-studio-edit`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-plate-matchmove](../skill/render-studio-plate-matchmove.md) (`skill:render-studio-plate-matchmove`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Shape assembly loop](../style/bauhaus-geometric--shape-assembly-loop.md) (`style:bauhaus-geometric/shape-assembly-loop`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Marquee and ticker](../style/brutalist-web--marquee-ticker.md) (`style:brutalist-web/marquee-ticker`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Dither, halftone, ASCII and 1-bit](../style/dither-halftone-ascii-and-1-bit.md) (`style:dither-halftone-ascii-and-1-bit`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Footage with VFX](../style/footage-with-vfx.md) (`style:footage-with-vfx`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Limited-animation cartoon](../style/mid-century-modern--limited-animation-cartoon.md) (`style:mid-century-modern/limited-animation-cartoon`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Concentric pulse](../style/op-art-optical--concentric-pulse.md) (`style:op-art-optical/concentric-pulse`) uses this
- [Moire overlay](../style/op-art-optical--moire-overlay.md) (`style:op-art-optical/moire-overlay`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Grid build motion](../style/swiss-international-grid--grid-build-motion.md) (`style:swiss-international-grid/grid-build-motion`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this
- [dinov2-small](../tool/dinov2-small.md) (`tool:dinov2-small`) uses this
- [lpips-alex-lin](../tool/lpips-alex-lin.md) (`tool:lpips-alex-lin`) uses this
- [torchvision-alexnet](../tool/torchvision-alexnet.md) (`tool:torchvision-alexnet`) uses this
- [Blender reference visual-match checklist (8 of 10 categories)](../verifier/blender-reference-visual-match-checklist.md) (`verifier:blender-reference-visual-match-checklist`) alternative to this
- [Pixel compare of two live WebGL pages under a held frame loop](../verifier/held-frame-loop-pixel-compare.md) (`verifier:held-frame-loop-pixel-compare`) alternative to this
- [SSIM](../verifier/ssim.md) (`verifier:ssim`) alternative to this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NVIDIA FLIP evaluation implementation](https://github.com/NVlabs/flip) · Reviewed 2026-12-12 · measure.visual defines an optional flip lane for mean FLIP error on low-dynamic-range frames. max_flip sets a warning limit when the evaluator is present.
  **Limit** · The documented images omit flip_evaluator. A requested lane then reports not_measured. Other visual checks can still run.
- [Wang et al. structural similarity paper](https://www.cns.nyu.edu/pub/lcv/wang03-reprint.pdf) · Reviewed 2026-12-12 · measure.visual computes block SSIM on luminance. With expect set to match, it combines a nonnegative structural score with a CIE76 color penalty and averages over frames.
  **Limit** · The block implementation and composite match score are local choices. A threshold from a different SSIM implementation needs recalibration.
- [Learned perceptual image patch similarity paper](https://arxiv.org/abs/1801.03924) · Reviewed 2026-12-12 · measure.visual can compare reference and candidate frames using LPIPS v0.1 on AlexNet. Lower distance indicates greater similarity and max_lpips can flag a large frame error.
  **Limit** · The optional weights must be present. Human patch judgments in the paper cannot set a universal threshold for a whole rendered shot.
- [DINOv2 visual representation paper](https://arxiv.org/abs/2304.07193) · Reviewed 2026-12-12 · measure.visual can compare DINOv2 ViT-S/14 image embeddings by cosine similarity. min_dino can warn on a low similarity frame.
  **Limit** · This optional representation can miss local pixel changes. Downstream benchmark results do not certify an edit or establish identity.
