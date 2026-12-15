# web.snapshot

Render Box operation · `op:web.snapshot`

One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image with the same page and vendor/ libraries as web.capture.

- Source: ops.py (OPS['web.snapshot'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: browser still, web.snapshot, webpage screenshot, 网页截图

## Guidance

One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image with the same page and vendor/ libraries as web.capture. Fast; use it to iterate before a capture. vendor/infographic.min.js (AntV Infographic 0.2.20, Ant Group, MIT) draws ready infographic layouts as SVG from a short text, about 200 templates in six families (list, sequence, compare, hierarchy, relation, chart): load it with a script tag in a page that declares <meta charset="utf-8"> (the build holds non-ASCII characters and fails to parse as Latin-1), then new AntVInfographic.Infographic({container: '#c', width, height}).render(text), where text is 'infographic <template>' (list-row-simple-horizontal-arrow, sequence-timeline-simple, compare-binary-horizontal-simple-vs, hierarchy-mindmap-branch-gradient-capsule-item and the rest) followed by a data block of indented '- label' and 'desc' lines; editable stays false. Snapshot after it has drawn (at 1 or later). Best for step, list, comparison and hierarchy infographics laid out from data. Not for a chart whose bars are checked against their numbers: draw it with D3 and read it back with measure.chart_truth. The image installs QIJI (齊伋體, Lingdong Huang, OFL-1.1), a face cut from Ming dynasty woodblock printed books, 5,953 characters, traditional and common simplified forms: font-family: 'QIJI', 'Noto Serif CJK SC', serif, so a character it lacks falls back; check the caption's characters before a final. Best for woodblock, classical Chinese and ink-print titles and captions. Not for long body text or small sizes: its worn strokes blur under about 24 px. For several moments or looks, send one call with items, one {at} each, never a call per frame: six frames of a 60 s page as one 6-item call took 2 min 15 s end to end, against 9 min 33 s as six separate calls (measured 11-13). This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for one still of a page to iterate quickly. Not for final video: use web.capture.

## Choice

- Best for: one still of a page to iterate quickly
- Not for: final video
- Instead: `web.capture`
- Costs: cpu on cpu, start 45.0 s, 8 s per call (estimate)
- Limits: wall 600 s
- Evidence (best_for, row): ops.py OPS['web.snapshot'] guidance
- Evidence (costs, estimate): design estimate: scene.frame's measured 6.3 s for one HyperFrames snapshot
- Evidence (limits, row): ops.py OPS['web.snapshot'] params and guidance
- Evidence (instead, row): ops.py OPS['web.capture'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [antv-infographic](../tool/antv-infographic.md) (`tool:antv-infographic`): ops.py row web.snapshot: its guidance names AntV
- uses [d3](../tool/d3.md) (`tool:d3`): ops.py row web.snapshot: its guidance names d3
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): ops.py row web.snapshot: its guidance names HyperFrames

## Linked from

- [Write a browserless social-card render with a fixed canvas and module-level fonts](../method/write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts.md) (`method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts`) alternative to this
- [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`) alternative to this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-app-and-website-demo](../skill/render-box-app-and-website-demo.md) (`skill:render-box-app-and-website-demo`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-data-and-documentary-story](../skill/render-box-data-and-documentary-story.md) (`skill:render-box-data-and-documentary-story`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-game-trailer-and-store-capsule](../skill/render-box-game-trailer-and-store-capsule.md) (`skill:render-box-game-trailer-and-store-capsule`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-pages](../skill/render-box-pages.md) (`skill:render-box-pages`) uses this
- [render-box-screen-or-sign-replacement](../skill/render-box-screen-or-sign-replacement.md) (`skill:render-box-screen-or-sign-replacement`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-showreel-breakdown-and-tool-demo](../skill/render-box-showreel-breakdown-and-tool-demo.md) (`skill:render-box-showreel-breakdown-and-tool-demo`) uses this
- [render-box-slide-deck-and-presentation](../skill/render-box-slide-deck-and-presentation.md) (`skill:render-box-slide-deck-and-presentation`) uses this
- [render-box-social-short-with-captions](../skill/render-box-social-short-with-captions.md) (`skill:render-box-social-short-with-captions`) uses this
- [render-box-talking-presenter](../skill/render-box-talking-presenter.md) (`skill:render-box-talking-presenter`) uses this
- [render-box-templated-batch-video](../skill/render-box-templated-batch-video.md) (`skill:render-box-templated-batch-video`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-ui-screen-and-design-system](../skill/render-box-ui-screen-and-design-system.md) (`skill:render-box-ui-screen-and-design-system`) uses this
- [render-box-web-motion-libraries](../skill/render-box-web-motion-libraries.md) (`skill:render-box-web-motion-libraries`) uses this
- [render-box-worlds](../skill/render-box-worlds.md) (`skill:render-box-worlds`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Art Deco travel poster](../style/art-nouveau-and-deco-poster--art-deco-travel-poster.md) (`style:art-nouveau-and-deco-poster/art-deco-travel-poster`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Universal lower-case type](../style/bauhaus-geometric--universal-lowercase.md) (`style:bauhaus-geometric/universal-lowercase`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Anti-design poster](../style/brutalist-web--anti-design-poster.md) (`style:brutalist-web/anti-design-poster`) uses this
- [Neo-brutalist SaaS](../style/brutalist-web--neo-brutalist-saas.md) (`style:brutalist-web/neo-brutalist-saas`) uses this
- [Raw HTML document](../style/brutalist-web--raw-html-document.md) (`style:brutalist-web/raw-html-document`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Splash page](../style/comic-book-and-ben-day--splash-page.md) (`style:comic-book-and-ben-day/splash-page`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Constructivist chart](../style/constructivist-poster--constructivist-chart.md) (`style:constructivist-poster/constructivist-chart`) uses this
- [Diagonal type stack](../style/constructivist-poster--diagonal-type-stack.md) (`style:constructivist-poster/diagonal-type-stack`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Corporate flat (big-limbed people)](../style/flat-vector--corporate-flat-big-limbed-people.md) (`style:flat-vector/corporate-flat-big-limbed-people`) uses this
- [Geometric abstract flat](../style/flat-vector--geometric-abstract-flat.md) (`style:flat-vector/geometric-abstract-flat`) uses this
- [Gradient flat](../style/flat-vector--gradient-flat.md) (`style:flat-vector/gradient-flat`) uses this
- [Long-shadow and material flat](../style/flat-vector--long-shadow-and-material-flat.md) (`style:flat-vector/long-shadow-and-material-flat`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glassmorphism](../style/glass-and-liquid-gloss--glassmorphism.md) (`style:glass-and-liquid-gloss/glassmorphism`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Squiggle social template](../style/memphis-design--squiggle-social-template.md) (`style:memphis-design/squiggle-social-template`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Shader and generative](../style/shader-and-generative.md) (`style:shader-and-generative`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Concrete numerals](../style/swiss-international-grid--concrete-numerals.md) (`style:swiss-international-grid/concrete-numerals`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Actor and beauty bust](../style/ukiyo-e-and-japanese-woodblock--actor-and-beauty-bust.md) (`style:ukiyo-e-and-japanese-woodblock/actor-and-beauty-bust`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [HyperFrames CLI snapshot command](https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx) · Reviewed 2026-12-12 · web.snapshot takes one PNG from the local index.html composition at the requested time in seconds. The worker checks the time reported by the CLI within 1 ms.
  **Limit** · The at parameter selects one instant. A matching reported timestamp cannot verify that every animation updated its pixels.
