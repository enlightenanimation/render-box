# Verified Methods: Color, Image & Compositing

Six meaning-checked, permissively licensed methods for denoiser guides, filter padding, spatial edits, hue transitions, and vector previews.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Align denoiser guide buffers with the color pass

Keep the denoiser’s evidence about edges registered to the image it cleans.

### Choose

Render color, albedo and normal guides with the same camera, pixel grid and sample policy. Identify any preprocessing independently.

### Test

Make two thin adjacent objects with distinct guide values. Run a correctly aligned guide pair and a control shifted one pixel horizontally while keeping the beauty frame unchanged.

### Verify

Read matched edge probes in the guides and compare boundary error against a clean reference. Keep all inputs editable and claim only the alignment check if the actual denoiser is unavailable.

[RenderKit/oidn at pinned source](https://github.com/RenderKit/oidn/blob/6602ee2ca38a1a2a02135beed8f6e68eed630180/doc/api.md) · [Terms](https://github.com/RenderKit/oidn/blob/6602ee2ca38a1a2a02135beed8f6e68eed630180/LICENSE.txt) (Apache-2.0).

## Allow spatial padding for an on-object filter

Give a glow or blur enough buffer space to extend outside the source shape.

### Choose

Budget enough compositing space around an isolated shape for its glow or blur. Keep the visual geometry and filter radius editable independently of the temporary filter buffer and any intended scene clipping.

### Test

Draw a compact bright mark well inside a larger scene. Compare a buffer tightly clipped to the mark geometry with a padded buffer at the same effect radius. Keep the final scene crop fixed.

### Verify

Sample the falloff just outside the original shape from several directions. The padded render should keep the intended nonzero fringe without a rectangular cut inside the scene. Check that padding leaves the mark center and declared final bounds unchanged.

[pixijs/pixijs at pinned source](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/src/filters/Filter.ts) · [Terms](https://github.com/pixijs/pixijs/blob/5e6694b9b23ba16d0449d3a7a2ff053d8ed9aaa5/LICENSE) (MIT).

## Audit a histogram-blind edit with a shuffled plate

A luminance histogram cannot distinguish frames with the same counts arranged in different ways.

### Choose

Choose the edit detector by intended transition and include a spatially sensitive contrast when composition matters.

### Test

Swap bright and dark sides of a split poster instantly while holding their covered areas equal. Compare histogram correlation with location-matched difference.

### Verify

The histogram remains the same and spatial difference is large. The cut receives a documented witness even if its histogram detector yields zero.

[Pinned upstream reference](https://github.com/Breakthrough/PySceneDetect/blob/ef237135a10d0a9573094f218176ff5a792611b8/scenedetect/detectors/histogram_detector.py#L63) · [Upstream terms](https://github.com/Breakthrough/PySceneDetect/blob/ef237135a10d0a9573094f218176ff5a792611b8/LICENSE) (BSD-3-Clause).

## Choose the hue path through an animated color transition

Choose the direction a changing hue takes around the color wheel.

### Choose

In a motion graphic, treat endpoints and the interpolation space as separate authored decisions. When the hue crosses its wrap point, specify whether the transition should take the short path or visibly travel around the longer arc.

### Test

Choose two nonneutral colors at 350° and 10° in a cylindrical color space. Compare a shortest-hue path with a simple numeric average and a deliberate longer route. Confirm the shortest midpoint lies near red and the direct numeric average lies near the opposite hue.

### Verify

Save original colors, interpolation settings and sample frames. Render both endpoints and a midpoint at the same level and verify the motion’s intended hue route. If the color library is absent, check the angular arithmetic and retain original color-space labels.

[Pinned Color.js interpolation source](https://github.com/color-js/color.js/blob/173312108cb16bc3b868471d444ce8f5491a603f/src/interpolation.js) · [MIT notice](https://github.com/color-js/color.js/blob/173312108cb16bc3b868471d444ce8f5491a603f/LICENSE) · [Color.js hue route options](https://colorjs.io/docs/interpolation)

## Compare denoising after a one-pixel shift before choosing decimation

Downsampling during decomposition can change coefficient selection when a small detail moves by one pixel.

### Choose

Check a shifted input and align the reconstructed outputs before judging stability. Consider an undecimated representation when consistency matters.

### Test

Denoise a stripe plus noise at two neighboring positions. Shift one result back and measure the stripe and edge amplitudes.

### Verify

The intended route keeps target detail and gives similar aligned outputs. A shift-sensitive route shows a position-dependent difference.

[Pinned upstream reference](https://github.com/PyWavelets/pywt/blob/c3cd0a001c33e345219626b46c43d19e7acc0c22/doc/source/ref/swt-stationary-wavelet-transform.rst#L8) · [Upstream terms](https://github.com/PyWavelets/pywt/blob/c3cd0a001c33e345219626b46c43d19e7acc0c22/LICENSE) (project license with MIT grant and separately noted bundled components).

## Crop a vector preview to its live effect extent

An editable path, its stroke and the live effect that draws outside them can each have a different extent.

### Choose

Use the visible effect envelope for the preview crop. Preserve the editable item's geometry and use its original hit area when the editor's selection contract follows the source path. Evaluate the output extent again when the effect is disabled.

### Test

Add an outward offset to a stroked vector item. Compare a crop based on source bounds with one based on the painted preview. Click one point in the effect-only band and one on the source stroke.

### Verify

The effect-aware crop includes both bands. A point in the extension can paint in the preview while the source hit still misses. Reopening with the effect disabled shrinks the preview extent and preserves the source hit behavior.

[Paper.js effect bounds and hit test](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/test/tests/Effect.test.js#L268-L286) · [MIT terms](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/LICENSE.txt)
