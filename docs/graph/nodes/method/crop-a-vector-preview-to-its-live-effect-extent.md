# Crop a vector preview to its live effect extent

Method · `method:crop-a-vector-preview-to-its-live-effect-extent`

An editable path, its stroke and the live effect that draws outside them can each have a different extent.

- Source: docs/methods-color-image.md#crop-a-vector-preview-to-its-live-effect-extent
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-color-image.md#crop-a-vector-preview-to-its-live-effect-extent)

## Decide

Use the visible effect envelope for the preview crop. Preserve the editable item's geometry and use its original hit area when the editor's selection contract follows the source path. Evaluate the output extent again when the effect is disabled.

## Expected artifact

The effect-aware crop includes both bands. A point in the extension can paint in the preview while the source hit still misses. Reopening with the effect disabled shrinks the preview extent and preserves the source hit behavior.

## Check

Add an outward offset to a stroked vector item. Compare a crop based on source bounds with one based on the painted preview. Click one point in the effect-only band and one on the source stroke.

## Provenance

[Paper.js effect bounds and hit test](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/test/tests/Effect.test.js#L268-L286) · [MIT terms](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/LICENSE.txt)
