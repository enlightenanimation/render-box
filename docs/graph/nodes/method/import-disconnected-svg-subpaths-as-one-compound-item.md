# Import disconnected SVG subpaths as one compound item

Method · `method:import-disconnected-svg-subpaths-as-one-compound-item`

A single SVG path element can contain several editable contours. A single-contour constructor can connect them during import.

- Source: docs/methods-typography-layout.md#import-disconnected-svg-subpaths-as-one-compound-item
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#import-disconnected-svg-subpaths-as-one-compound-item)

## Decide

Use a constructor that recognizes multiple move commands and constructs a compound path. Preserve the item's shared style and identity while keeping each contour's initial point and segment list addressable.

## Expected artifact

Both contour starts and the shared item paint survive. A pixel on the would-be connecting segment stays transparent. Keep this import check separate from any timing or path-length test on a subsequent stroke reveal.

## Check

Round-trip two open strokes with a visible gap as one path item. Reopen its serialized children and compare the rendered gap with a control where the second move became a line.

## Failure clue

Reopen its serialized children and compare the rendered gap with a control where the second move became a line.

## Provenance

[Paper.js path construction](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/src/path/PathItem.js#L82-L107) · [MIT terms](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/LICENSE.txt)
