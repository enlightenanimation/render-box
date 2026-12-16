# svg.render

Render Box operation · `op:svg.render`

Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg.

- Source: ops.py (OPS['svg.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: SVG to PNG, rasterize vector, svg.render, 矢量图栅格化

## Guidance

Rasterises an SVG to out/image.png with resvg (width, height or zoom), or converts it to out/image.pdf with librsvg. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for rasterising one SVG to PNG or PDF. Not for animated vectors: use svg.morph.

## Choice

- Best for: rasterising one SVG to PNG or PDF
- Not for: animated vectors
- Instead: `svg.morph`
- Costs: cpu on cpu, start 45.0 s, 1 s per image (estimate)
- Limits: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['svg.render'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['svg.render'] params and guidance
- Evidence (instead, row): ops.py OPS['svg.morph'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [librsvg](../tool/librsvg.md) (`tool:librsvg`): ops.py row svg.render: its guidance names librsvg
- uses [resvg](../tool/resvg.md) (`tool:resvg`): ops.py row svg.render: its guidance names resvg

## Linked from

- [SVG](../format/svg.md) (`format:svg`) uses this
- [vsketch](../repo/abey79--vsketch.md) (`repo:abey79/vsketch`) uses this
- [picosvg](../repo/googlefonts--picosvg.md) (`repo:googlefonts/picosvg`) uses this
- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-architecture-and-interior-walkthrough](../skill/render-box-architecture-and-interior-walkthrough.md) (`skill:render-box-architecture-and-interior-walkthrough`) uses this
- [render-box-assembly-and-instruction-guide](../skill/render-box-assembly-and-instruction-guide.md) (`skill:render-box-assembly-and-instruction-guide`) uses this
- [render-box-brand-identity-and-style-guide](../skill/render-box-brand-identity-and-style-guide.md) (`skill:render-box-brand-identity-and-style-guide`) uses this
- [render-box-card-game-deck](../skill/render-box-card-game-deck.md) (`skill:render-box-card-game-deck`) uses this
- [render-box-comic-page-and-webtoon-strip](../skill/render-box-comic-page-and-webtoon-strip.md) (`skill:render-box-comic-page-and-webtoon-strip`) uses this
- [render-box-documents-diagrams](../skill/render-box-documents-diagrams.md) (`skill:render-box-documents-diagrams`) uses this
- [render-box-environment-and-diorama](../skill/render-box-environment-and-diorama.md) (`skill:render-box-environment-and-diorama`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-image-convert-vector](../skill/render-box-image-convert-vector.md) (`skill:render-box-image-convert-vector`) uses this
- [render-box-infographic-and-diagram](../skill/render-box-infographic-and-diagram.md) (`skill:render-box-infographic-and-diagram`) uses this
- [render-box-investor-pitch-film](../skill/render-box-investor-pitch-film.md) (`skill:render-box-investor-pitch-film`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-motion-comic](../skill/render-box-motion-comic.md) (`skill:render-box-motion-comic`) uses this
- [render-box-music-video](../skill/render-box-music-video.md) (`skill:render-box-music-video`) uses this
- [render-box-packaging-and-label-design](../skill/render-box-packaging-and-label-design.md) (`skill:render-box-packaging-and-label-design`) uses this
- [render-box-route-and-journey-map](../skill/render-box-route-and-journey-map.md) (`skill:render-box-route-and-journey-map`) uses this
- [render-box-screen-tutorial](../skill/render-box-screen-tutorial.md) (`skill:render-box-screen-tutorial`) uses this
- [render-box-seamless-loop-and-generative-artwork](../skill/render-box-seamless-loop-and-generative-artwork.md) (`skill:render-box-seamless-loop-and-generative-artwork`) uses this
- [render-box-sticker-and-emoji-pack](../skill/render-box-sticker-and-emoji-pack.md) (`skill:render-box-sticker-and-emoji-pack`) uses this
- [render-box-title-and-logo-sting](../skill/render-box-title-and-logo-sting.md) (`skill:render-box-title-and-logo-sting`) uses this
- [render-box-title-sequence-and-credits](../skill/render-box-title-sequence-and-credits.md) (`skill:render-box-title-sequence-and-credits`) uses this
- [render-box-vj-loop-set](../skill/render-box-vj-loop-set.md) (`skill:render-box-vj-loop-set`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-data-infographic](../skill/render-pipeline-data-infographic.md) (`skill:render-pipeline-data-infographic`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-print-editorial](../skill/render-pipeline-print-editorial.md) (`skill:render-pipeline-print-editorial`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-look-dev](../skill/render-studio-look-dev.md) (`skill:render-studio-look-dev`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [render-studio-storyboard](../skill/render-studio-storyboard.md) (`skill:render-studio-storyboard`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Trailer title card](../style/anamorphic-widescreen-cinema--trailer-title-card.md) (`style:anamorphic-widescreen-cinema/trailer-title-card`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Deco fan pattern](../style/art-deco--deco-fan-pattern.md) (`style:art-deco/deco-fan-pattern`) uses this
- [Gold on black title](../style/art-deco--gold-on-black-title.md) (`style:art-deco/gold-on-black-title`) uses this
- [Liner travel poster](../style/art-deco--liner-travel-poster.md) (`style:art-deco/liner-travel-poster`) uses this
- [Skyscraper key art](../style/art-deco--skyscraper-key-art.md) (`style:art-deco/skyscraper-key-art`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Art Nouveau panel](../style/art-nouveau-and-deco-poster--art-nouveau-panel.md) (`style:art-nouveau-and-deco-poster/art-nouveau-panel`) uses this
- [Constructivist poster](../style/art-nouveau-and-deco-poster--constructivist-poster.md) (`style:art-nouveau-and-deco-poster/constructivist-poster`) uses this
- [National park screen print](../style/art-nouveau-and-deco-poster--national-park-screen-print.md) (`style:art-nouveau-and-deco-poster/national-park-screen-print`) uses this
- [Psychedelic concert poster](../style/art-nouveau-and-deco-poster--psychedelic-concert-poster.md) (`style:art-nouveau-and-deco-poster/psychedelic-concert-poster`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Bauhaus poster](../style/bauhaus-geometric--bauhaus-poster.md) (`style:bauhaus-geometric/bauhaus-poster`) uses this
- [Neoplastic grid](../style/bauhaus-geometric--neoplastic-grid.md) (`style:bauhaus-geometric/neoplastic-grid`) uses this
- [Primitive-built mascot](../style/bauhaus-geometric--primitive-mascot.md) (`style:bauhaus-geometric/primitive-mascot`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Pop-art blow-up](../style/comic-book-and-ben-day--pop-art-blow-up.md) (`style:comic-book-and-ben-day/pop-art-blow-up`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Agitprop poster](../style/constructivist-poster--agitprop-poster.md) (`style:constructivist-poster/agitprop-poster`) uses this
- [Photomontage cut-out](../style/constructivist-poster--photomontage-cutout.md) (`style:constructivist-poster/photomontage-cutout`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Flat character animation](../style/flat-vector--flat-character-animation.md) (`style:flat-vector/flat-character-animation`) uses this
- [Drawn effects on footage](../style/footage-with-vfx--drawn-effects-on-footage.md) (`style:footage-with-vfx/drawn-effects-on-footage`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Glitch, CRT and Y2K screen](../style/glitch-crt-and-y2k-screen.md) (`style:glitch-crt-and-y2k-screen`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Scribble fill and marker doodle](../style/hand-drawn-sketch-and-doodle--scribble-fill-and-marker-doodle.md) (`style:hand-drawn-sketch-and-doodle/scribble-fill-and-marker-doodle`) uses this
- [Whiteboard explainer](../style/hand-drawn-sketch-and-doodle--whiteboard-explainer.md) (`style:hand-drawn-sketch-and-doodle/whiteboard-explainer`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Gothic book of hours](../style/illuminated-manuscript-and-gold-leaf--gothic-book-of-hours.md) (`style:illuminated-manuscript-and-gold-leaf/gothic-book-of-hours`) uses this
- [Insular knotwork page](../style/illuminated-manuscript-and-gold-leaf--insular-knotwork.md) (`style:illuminated-manuscript-and-gold-leaf/insular-knotwork`) uses this
- [Medieval map](../style/illuminated-manuscript-and-gold-leaf--medieval-map.md) (`style:illuminated-manuscript-and-gold-leaf/medieval-map`) uses this
- [Persian miniature](../style/illuminated-manuscript-and-gold-leaf--persian-miniature.md) (`style:illuminated-manuscript-and-gold-leaf/persian-miniature`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Screen print and risograph](../style/limited-palette-and-noir--screen-print-and-risograph.md) (`style:limited-palette-and-noir/screen-print-and-risograph`) uses this
- [Silhouette and backlight](../style/limited-palette-and-noir--silhouette-and-backlight.md) (`style:limited-palette-and-noir/silhouette-and-backlight`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Memphis object still](../style/memphis-design--memphis-object-still.md) (`style:memphis-design/memphis-object-still`) uses this
- [Memphis pattern background](../style/memphis-design--memphis-pattern-background.md) (`style:memphis-design/memphis-pattern-background`) uses this
- [Terrazzo backdrop](../style/memphis-design--terrazzo-backdrop.md) (`style:memphis-design/terrazzo-backdrop`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Atomic-age advertising](../style/mid-century-modern-cartoon--atomic-age-advertising.md) (`style:mid-century-modern-cartoon/atomic-age-advertising`) uses this
- [Atomic-age ad](../style/mid-century-modern--atomic-age-ad.md) (`style:mid-century-modern/atomic-age-ad`) uses this
- [Atomic textile pattern](../style/mid-century-modern--atomic-textile-pattern.md) (`style:mid-century-modern/atomic-textile-pattern`) uses this
- [Mid-century travel poster](../style/mid-century-modern--mid-century-travel-poster.md) (`style:mid-century-modern/mid-century-travel-poster`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Flow-field line plots](../style/plotter-and-geometric-line-art--flow-field-line-plots.md) (`style:plotter-and-geometric-line-art/flow-field-line-plots`) uses this
- [Hatched plots](../style/plotter-and-geometric-line-art--hatched-plots.md) (`style:plotter-and-geometric-line-art/hatched-plots`) uses this
- [Map and terrain lines](../style/plotter-and-geometric-line-art--map-and-terrain-lines.md) (`style:plotter-and-geometric-line-art/map-and-terrain-lines`) uses this
- [String art and spirographs](../style/plotter-and-geometric-line-art--string-art-and-spirographs.md) (`style:plotter-and-geometric-line-art/string-art-and-spirographs`) uses this
- [Retro 80s and 90s broadcast](../style/retro-80s-and-90s-broadcast.md) (`style:retro-80s-and-90s-broadcast`) uses this
- [Memphis pattern and teen-show opener](../style/retro-80s-and-90s-broadcast--memphis-pattern-and-teen-show-opener.md) (`style:retro-80s-and-90s-broadcast/memphis-pattern-and-teen-show-opener`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Gothic rose window](../style/stained-glass-and-mosaic--gothic-rose-window.md) (`style:stained-glass-and-mosaic/gothic-rose-window`) uses this
- [Modern geometric glass](../style/stained-glass-and-mosaic--modern-geometric-glass.md) (`style:stained-glass-and-mosaic/modern-geometric-glass`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Throw-up bubble letters](../style/stencil-and-spray-paint--throw-up-bubble-letters.md) (`style:stencil-and-spray-paint/throw-up-bubble-letters`) uses this
- [Wildstyle piece](../style/stencil-and-spray-paint--wildstyle-piece.md) (`style:stencil-and-spray-paint/wildstyle-piece`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Pop-out title](../style/stereo-anaglyph-3d--pop-out-title.md) (`style:stereo-anaglyph-3d/pop-out-title`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Swiss poster](../style/swiss-international-grid--swiss-poster.md) (`style:swiss-international-grid/swiss-poster`) uses this
- [Wayfinding signage](../style/swiss-international-grid--wayfinding-signage.md) (`style:swiss-international-grid/wayfinding-signage`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Great wave and weather](../style/ukiyo-e-and-japanese-woodblock--great-wave-and-weather.md) (`style:ukiyo-e-and-japanese-woodblock/great-wave-and-weather`) uses this
- [Surimono greeting print](../style/ukiyo-e-and-japanese-woodblock--surimono-greeting.md) (`style:ukiyo-e-and-japanese-woodblock/surimono-greeting`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this
- [Colour vector](../style/vector-display-wireframe--colour-vector.md) (`style:vector-display-wireframe/colour-vector`) uses this
- [Green phosphor](../style/vector-display-wireframe--green-phosphor.md) (`style:vector-display-wireframe/green-phosphor`) uses this
- [White-blue arcade](../style/vector-display-wireframe--white-blue-arcade.md) (`style:vector-display-wireframe/white-blue-arcade`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [resvg static SVG rasterization](https://github.com/linebender/resvg) · Reviewed 2026-12-12 · svg.render uses resvg for default PNG output. The wrapper points resources at the working directory and accepts width or height sizing, or zoom alone.
  **Limit** · Zoom cannot be combined with explicit dimensions. PDF uses a different renderer, so compare fonts and filters separately.
- [librsvg rsvg-convert PDF backend](https://github.com/GNOME/librsvg/blob/main/rsvg_convert/src/main.rs) · Reviewed 2026-12-12 · svg.render with format pdf invokes rsvg-convert -f pdf on the supplied SVG. The worker forwards the chosen size or zoom.
  **Limit** · The PDF path has no animation controls or selectable export backend. A PDF can contain rasterized content.
