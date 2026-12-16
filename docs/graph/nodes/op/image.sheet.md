# image.sheet

Render Box operation · `op:image.sheet`

Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side by side as one sheet for an agent or a person to look at, to out/sheet.png (or .jpg) and out/sheet.json.

- Source: ops.py (OPS['image.sheet'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: contact sheet, image.sheet, thumbnail grid, 缩略图集
- 'contact sheet' also names, in rank order: `verifier:animation-contact-hook-phone-sheet-qa`, `method:cut-a-mod-showcase-video-from-contact-sheets`, `method:read-a-screen-capture-through-its-contact-sheet-and-transcript`

## Guidance

Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side by side as one sheet for an agent or a person to look at, to out/sheet.png (or .jpg) and out/sheet.json. Every cell has the same box: cell px wide (default 256) and as tall as the tallest picture's shape; each picture is fitted whole and centred, never cropped or stretched, with a thin grey edge. labels, one per picture, are drawn under the cells on two lines, the first filled before the second, in DejaVu Sans Bold, or in Noto Sans CJK Bold for every label once any has Chinese, Japanese or Korean. Before the run each label is laid out as it will be drawn, from tables of the two fonts' advance widths: one that cannot fit its two lines whole is refused, saying how many characters to cut, and so is one with an emoji. At cell 256 two lines hold about 67 characters of lowercase text (81 in the CJK font) or 38 Chinese, Japanese or Korean; at 64, 22 (27) or 12. A character beyond Latin, Latin-1, Latin Extended-A, common punctuation and CJK counts as the widest glyph, so a label with one can be refused though it would fit. Kerning, which the tables leave out, can widen a line by a pixel or two: a label that close to the edge can still be cut with an ellipsis, and out/sheet.json marks it label_cut true. columns defaults to min(8, pictures). mode pairs takes an even count in (before, after) order and keeps each pair on one row: columns must be even and defaults to 4 (two pairs a row), with a wider gap between pairs and between rows. A sheet wider than 4096 px is refused before it runs; one taller fails by name. out/sheet.json gives the sheet's size and each cell's box and picture box by its input and label. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for contact sheets of pictures to look at. Not for game sprite atlases: use sprite.pack.

## Choice

- Best for: contact sheets of pictures to look at
- Not for: game sprite atlases
- Instead: `sprite.pack`
- Costs: cpu on cpu, start 45.0 s, 0.1 s per image (estimate)
- Limits: Lays 1 to 64 pictures (PNG, JPEG, WebP, BMP, GIF or TIFF inputs named in images, in that order) side by side as one sheet for an agent or a ; one that cannot fit its two lines whole is refused, saying how many characters to cut, and so is one with an emoji; A character beyond Latin, Latin-1, Latin Extended-A, common punctuation and CJK counts as the widest glyph, so a label with one can be refus; wall 300 s
- Evidence (best_for, row): ops.py OPS['image.sheet'] guidance
- Evidence (costs, estimate): design estimate: Pillow decodes and fits each picture, about a tenth of a second
- Evidence (limits, row): ops.py OPS['image.sheet'] params and guidance
- Evidence (instead, row): ops.py OPS['sprite.pack'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Linked from

- [Grade agent-built effects from filmstrips with a second agent](../method/grade-agent-built-vfx-from-filmstrips.md) (`method:grade-agent-built-vfx-from-filmstrips`) uses this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-3d-game-ready-model-and-prop](../skill/render-box-3d-game-ready-model-and-prop.md) (`skill:render-box-3d-game-ready-model-and-prop`) uses this
- [render-box-3d-print-and-cad-part](../skill/render-box-3d-print-and-cad-part.md) (`skill:render-box-3d-print-and-cad-part`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-character-sheet-from-references](../skill/render-box-character-sheet-from-references.md) (`skill:render-box-character-sheet-from-references`) uses this
- [render-box-character-showcase-and-turnaround](../skill/render-box-character-showcase-and-turnaround.md) (`skill:render-box-character-showcase-and-turnaround`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-game-vfx-and-particle-effect](../skill/render-box-game-vfx-and-particle-effect.md) (`skill:render-box-game-vfx-and-particle-effect`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-procedural](../skill/render-box-procedural.md) (`skill:render-box-procedural`) uses this
- [render-box-rigged-character-and-motion-cycle](../skill/render-box-rigged-character-and-motion-cycle.md) (`skill:render-box-rigged-character-and-motion-cycle`) uses this
- [render-box-scene-with-people](../skill/render-box-scene-with-people.md) (`skill:render-box-scene-with-people`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-storyboard-from-character-sheet](../skill/render-box-storyboard-from-character-sheet.md) (`skill:render-box-storyboard-from-character-sheet`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [render-box-vfx-shot-on-footage](../skill/render-box-vfx-shot-on-footage.md) (`skill:render-box-vfx-shot-on-footage`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-art](../skill/render-pipeline-game-art.md) (`skill:render-pipeline-game-art`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Game skeletal character](../style/2d-cut-out-and-rigged-puppet--game-skeletal-character.md) (`style:2d-cut-out-and-rigged-puppet/game-skeletal-character`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Chibi and super-deformed](../style/anime--chibi-and-super-deformed.md) (`style:anime/chibi-and-super-deformed`) uses this
- [Model sheet and line art](../style/anime--model-sheet-and-line-art.md) (`style:anime/model-sheet-and-line-art`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Deco fan pattern](../style/art-deco--deco-fan-pattern.md) (`style:art-deco/deco-fan-pattern`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Hand-painted game texture](../style/hand-painted-3d--hand-painted-game-texture.md) (`style:hand-painted-3d/hand-painted-game-texture`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Memphis pattern background](../style/memphis-design--memphis-pattern-background.md) (`style:memphis-design/memphis-pattern-background`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Atomic textile pattern](../style/mid-century-modern--atomic-textile-pattern.md) (`style:mid-century-modern/atomic-textile-pattern`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Broadcast package](../style/motion-graphics--broadcast-package.md) (`style:motion-graphics/broadcast-package`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Pixel art](../style/pixel-art.md) (`style:pixel-art`) uses this
- [Console 8-bit](../style/pixel-art--console-8-bit.md) (`style:pixel-art/console-8-bit`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Pillow font advances and kerning](https://pillow.readthedocs.io/en/stable/reference/ImageFont.html) · Reviewed 2026-12-12 · image.sheet fits 1 to 64 ordered images into cells. Label wrapping uses the larger of tabulated widths and getlength measurements, with two lines per label and label_cut in sheet.json.
  **Limit** · Pairs need even counts and even columns. A borderline label can still be truncated because kerning changes advance width.
