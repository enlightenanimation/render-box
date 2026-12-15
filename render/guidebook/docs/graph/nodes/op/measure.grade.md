# measure.grade

Render Box operation · `op:measure.grade`

A picture's grade as numbers and as scopes, in one call.

- Source: ops.py (OPS['measure.grade'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: measure.grade, 调色示波器

## Guidance

A picture's grade as numbers and as scopes, in one call. out/grade.json gives, in per cent of full scale: luma mean and median, black_point and white_point (the 1st and 99th percentiles), contrast (the 90th less the 10th), the shares of pixels clipped to black and to white (and channel, those with one channel at the top that are not white), saturation mean and 95th percentile, and the balance of shadows, mids and highlights as red less green and blue less green, where 0 is neutral. palette gives the colours (colours: 5 bits a channel, each holding 0.1 % of the pixels or more; top: up to 16 with their shares) and texture gives edges (the share of pixels stepping over 8 % luma) and grain (twice the noise's standard deviation away from edges), the readings style pages state. out/scopes.png holds a luma waveform, a red, green and blue parade and a vectorscope side by side, 256 px high. reference names a second picture (the frame before the grade, or the look to match): the report then carries its numbers and how far each moved. It reads the picture's display values as given, up to 3840x2160; for a clip take frames with video.frames and measure the ones that matter. lines (ink: density, width_px, darkness, luma), tone (flat_share, smooth_share, flat_steps: the cel steps) and hues (count of 30-degree sectors, chroma_share) read the traits style pages name. style names a style with a signature (anime, toon-and-cel, flat-vector, 2d-cut-out-and-rigged-puppet, isometric-and-miniature, abstract-3d-motion-design, painted-watercolour-and-matte, photoreal-3d): the report then carries signature {checks: [{id, ok, value, limit, trait}], failed, verdict}, and a take that lacks the style's traits fails. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for a picture's grade numbers and scopes. Not for likeness to a reference render: use measure.visual.

## Choice

- Best for: a picture's grade numbers and scopes
- Not for: likeness to a reference render
- Instead: `measure.visual`
- Costs: cpu on cpu, start 45.0 s, 2 s per call (estimate)
- Limits: up to 16 with their shares) and texture gives edges (the share of pixels stepping over 8 % luma) and grain (twice the noise's standard devia; It reads the picture's display values as given, up to 3840x2160; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 300 s
- Evidence (best_for, row): ops.py OPS['measure.grade'] guidance
- Evidence (costs, estimate): design estimate, not a live call: histograms of one picture in numpy
- Evidence (limits, row): ops.py OPS['measure.grade'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.visual'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.grade: writes out/grade.json
- uses [PNG](../format/png.md) (`format:png`): ops.py row measure.grade: writes out/scopes.png

## Linked from

- [render-box-broll-and-plates](../skill/render-box-broll-and-plates.md) (`skill:render-box-broll-and-plates`) uses this
- [render-pipeline-anime-studio](../skill/render-pipeline-anime-studio.md) (`skill:render-pipeline-anime-studio`) uses this
- [render-pipeline-archviz](../skill/render-pipeline-archviz.md) (`skill:render-pipeline-archviz`) uses this
- [render-pipeline-commercial](../skill/render-pipeline-commercial.md) (`skill:render-pipeline-commercial`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-game-cinematics](../skill/render-pipeline-game-cinematics.md) (`skill:render-pipeline-game-cinematics`) uses this
- [render-pipeline-hand-drawn-2d](../skill/render-pipeline-hand-drawn-2d.md) (`skill:render-pipeline-hand-drawn-2d`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-pipeline-live-action-film](../skill/render-pipeline-live-action-film.md) (`skill:render-pipeline-live-action-film`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-pipeline-music-video](../skill/render-pipeline-music-video.md) (`skill:render-pipeline-music-video`) uses this
- [render-pipeline-product-viz](../skill/render-pipeline-product-viz.md) (`skill:render-pipeline-product-viz`) uses this
- [render-pipeline-stop-motion](../skill/render-pipeline-stop-motion.md) (`skill:render-pipeline-stop-motion`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [render-studio-lighting](../skill/render-studio-lighting.md) (`skill:render-studio-lighting`) uses this
- [render-studio-review](../skill/render-studio-review.md) (`skill:render-studio-review`) uses this
- [render-studio-virtual-production](../skill/render-studio-virtual-production.md) (`skill:render-studio-virtual-production`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Anamorphic widescreen cinema](../style/anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`) uses this
- [Desert epic](../style/anamorphic-widescreen-cinema--desert-epic.md) (`style:anamorphic-widescreen-cinema/desert-epic`) uses this
- [Modern blockbuster](../style/anamorphic-widescreen-cinema--modern-blockbuster.md) (`style:anamorphic-widescreen-cinema/modern-blockbuster`) uses this
- [Night neon scope](../style/anamorphic-widescreen-cinema--night-neon-scope.md) (`style:anamorphic-widescreen-cinema/night-neon-scope`) uses this
- [Seventies scope drama](../style/anamorphic-widescreen-cinema--seventies-scope-drama.md) (`style:anamorphic-widescreen-cinema/seventies-scope-drama`) uses this
- [Anime](../style/anime.md) (`style:anime`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Skyscraper key art](../style/art-deco--skyscraper-key-art.md) (`style:art-deco/skyscraper-key-art`) uses this
- [Streamline moderne](../style/art-deco--streamline-moderne.md) (`style:art-deco/streamline-moderne`) uses this
- [Art Nouveau and Deco poster](../style/art-nouveau-and-deco-poster.md) (`style:art-nouveau-and-deco-poster`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Comic book and Ben-Day](../style/comic-book-and-ben-day.md) (`style:comic-book-and-ben-day`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Agitprop poster](../style/constructivist-poster--agitprop-poster.md) (`style:constructivist-poster/agitprop-poster`) uses this
- [Photomontage cut-out](../style/constructivist-poster--photomontage-cutout.md) (`style:constructivist-poster/photomontage-cutout`) uses this
- [Crayon and oil pastel](../style/crayon-and-oil-pastel.md) (`style:crayon-and-oil-pastel`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Glass and liquid gloss](../style/glass-and-liquid-gloss.md) (`style:glass-and-liquid-gloss`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [High-key studio white](../style/high-key-studio-white.md) (`style:high-key-studio-white`) uses this
- [E-commerce packshot](../style/high-key-studio-white--e-commerce-packshot.md) (`style:high-key-studio-white/e-commerce-packshot`) uses this
- [Flat lay on white](../style/high-key-studio-white--flat-lay-on-white.md) (`style:high-key-studio-white/flat-lay-on-white`) uses this
- [Floating product](../style/high-key-studio-white--floating-product.md) (`style:high-key-studio-white/floating-product`) uses this
- [High-key portrait](../style/high-key-studio-white--high-key-portrait.md) (`style:high-key-studio-white/high-key-portrait`) uses this
- [Minimal tech keynote](../style/high-key-studio-white--minimal-tech-keynote.md) (`style:high-key-studio-white/minimal-tech-keynote`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Infrared false-colour photo](../style/infrared-false-colour-photo.md) (`style:infrared-false-colour-photo`) uses this
- [Aerochrome colour](../style/infrared-false-colour-photo--aerochrome-colour.md) (`style:infrared-false-colour-photo/aerochrome-colour`) uses this
- [Black and white infrared](../style/infrared-false-colour-photo--black-and-white-infrared.md) (`style:infrared-false-colour-photo/black-and-white-infrared`) uses this
- [Dreamy infrared portrait](../style/infrared-false-colour-photo--dreamy-infrared-portrait.md) (`style:infrared-false-colour-photo/dreamy-infrared-portrait`) uses this
- [False-colour satellite](../style/infrared-false-colour-photo--false-colour-satellite.md) (`style:infrared-false-colour-photo/false-colour-satellite`) uses this
- [Golden infrared](../style/infrared-false-colour-photo--golden-infrared.md) (`style:infrared-false-colour-photo/golden-infrared`) uses this
- [Isometric and miniature](../style/isometric-and-miniature.md) (`style:isometric-and-miniature`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Low poly, voxel and PS1 retro](../style/low-poly-voxel-and-ps1-retro.md) (`style:low-poly-voxel-and-ps1-retro`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Terrazzo backdrop](../style/memphis-design--terrazzo-backdrop.md) (`style:memphis-design/terrazzo-backdrop`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Mid-century modern cartoon](../style/mid-century-modern-cartoon.md) (`style:mid-century-modern-cartoon`) uses this
- [Atomic-age ad](../style/mid-century-modern--atomic-age-ad.md) (`style:mid-century-modern/atomic-age-ad`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Neon night and light trails](../style/neon-night-and-light-trails.md) (`style:neon-night-and-light-trails`) uses this
- [Light painting](../style/neon-night-and-light-trails--light-painting.md) (`style:neon-night-and-light-trails/light-painting`) uses this
- [Neon reflections in rain](../style/neon-night-and-light-trails--neon-reflections-in-rain.md) (`style:neon-night-and-light-trails/neon-reflections-in-rain`) uses this
- [Star trails](../style/neon-night-and-light-trails--star-trails.md) (`style:neon-night-and-light-trails/star-trails`) uses this
- [Steel wool spin](../style/neon-night-and-light-trails--steel-wool-spin.md) (`style:neon-night-and-light-trails/steel-wool-spin`) uses this
- [Traffic trails](../style/neon-night-and-light-trails--traffic-trails.md) (`style:neon-night-and-light-trails/traffic-trails`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Checker bulge](../style/op-art-optical--checker-bulge.md) (`style:op-art-optical/checker-bulge`) uses this
- [Colour vibration](../style/op-art-optical--colour-vibration.md) (`style:op-art-optical/colour-vibration`) uses this
- [Stripe warp](../style/op-art-optical--stripe-warp.md) (`style:op-art-optical/stripe-warp`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Paper, collage, clay and stop-motion](../style/paper-collage-clay-and-stop-motion.md) (`style:paper-collage-clay-and-stop-motion`) uses this
- [Pen-and-ink and engraving](../style/pen-and-ink-and-engraving.md) (`style:pen-and-ink-and-engraving`) uses this
- [Photoreal 3D](../style/photoreal-3d.md) (`style:photoreal-3d`) uses this
- [Plotter and geometric line art](../style/plotter-and-geometric-line-art.md) (`style:plotter-and-geometric-line-art`) uses this
- [Sci-fi and hard surface](../style/sci-fi-and-hard-surface.md) (`style:sci-fi-and-hard-surface`) uses this
- [Security camera footage](../style/security-camera-footage.md) (`style:security-camera-footage`) uses this
- [Bodycam](../style/security-camera-footage--bodycam.md) (`style:security-camera-footage/bodycam`) uses this
- [Daytime colour CCTV](../style/security-camera-footage--daytime-colour-cctv.md) (`style:security-camera-footage/daytime-colour-cctv`) uses this
- [Doorbell camera](../style/security-camera-footage--doorbell-camera.md) (`style:security-camera-footage/doorbell-camera`) uses this
- [Multi-camera grid](../style/security-camera-footage--multi-camera-grid.md) (`style:security-camera-footage/multi-camera-grid`) uses this
- [Night-mode CCTV](../style/security-camera-footage--night-mode-cctv.md) (`style:security-camera-footage/night-mode-cctv`) uses this
- [Splat and scanned reality](../style/splat-and-scanned-reality.md) (`style:splat-and-scanned-reality`) uses this
- [Stained glass and mosaic](../style/stained-glass-and-mosaic.md) (`style:stained-glass-and-mosaic`) uses this
- [Stencil and spray paint](../style/stencil-and-spray-paint.md) (`style:stencil-and-spray-paint`) uses this
- [Stereo anaglyph 3D](../style/stereo-anaglyph-3d.md) (`style:stereo-anaglyph-3d`) uses this
- [Dubois colour anaglyph](../style/stereo-anaglyph-3d--dubois-colour-anaglyph.md) (`style:stereo-anaglyph-3d/dubois-colour-anaglyph`) uses this
- [Grey anaglyph](../style/stereo-anaglyph-3d--grey-anaglyph.md) (`style:stereo-anaglyph-3d/grey-anaglyph`) uses this
- [Pop-out title](../style/stereo-anaglyph-3d--pop-out-title.md) (`style:stereo-anaglyph-3d/pop-out-title`) uses this
- [Wiggle stereo](../style/stereo-anaglyph-3d--wiggle-stereo.md) (`style:stereo-anaglyph-3d/wiggle-stereo`) uses this
- [Stylized 3D](../style/stylized-3d.md) (`style:stylized-3d`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Concrete numerals](../style/swiss-international-grid--concrete-numerals.md) (`style:swiss-international-grid/concrete-numerals`) uses this
- [Thermal and X-ray imaging](../style/thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`) uses this
- [Ironbow thermal](../style/thermal-and-x-ray-imaging--ironbow-thermal.md) (`style:thermal-and-x-ray-imaging/ironbow-thermal`) uses this
- [Night-vision green](../style/thermal-and-x-ray-imaging--night-vision-green.md) (`style:thermal-and-x-ray-imaging/night-vision-green`) uses this
- [Rainbow scientific heat map](../style/thermal-and-x-ray-imaging--rainbow-heat-map.md) (`style:thermal-and-x-ray-imaging/rainbow-heat-map`) uses this
- [White-hot monochrome](../style/thermal-and-x-ray-imaging--white-hot-monochrome.md) (`style:thermal-and-x-ray-imaging/white-hot-monochrome`) uses this
- [X-ray radiograph](../style/thermal-and-x-ray-imaging--x-ray-radiograph.md) (`style:thermal-and-x-ray-imaging/x-ray-radiograph`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this
- [Vector display wireframe](../style/vector-display-wireframe.md) (`style:vector-display-wireframe`) uses this
- [Colour vector](../style/vector-display-wireframe--colour-vector.md) (`style:vector-display-wireframe/colour-vector`) uses this
- [Green phosphor](../style/vector-display-wireframe--green-phosphor.md) (`style:vector-display-wireframe/green-phosphor`) uses this
- [Oscilloscope music](../style/vector-display-wireframe--oscilloscope-music.md) (`style:vector-display-wireframe/oscilloscope-music`) uses this
- [Radar sweep](../style/vector-display-wireframe--radar-sweep.md) (`style:vector-display-wireframe/radar-sweep`) uses this
- [White-blue arcade](../style/vector-display-wireframe--white-blue-arcade.md) (`style:vector-display-wireframe/white-blue-arcade`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [NumPy percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html) · Reviewed 2026-12-13 · measure.grade reports black and white points, contrast and saturation as percentiles of the picture's pixels, beside its scopes.
  **Limit** · The numbers describe one picture's pixels as stored. They do not say whether the grade suits the scene, and no display transform is applied.
