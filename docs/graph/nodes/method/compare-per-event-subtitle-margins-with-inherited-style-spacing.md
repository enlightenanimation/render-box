# Compare per-event subtitle margins with inherited style spacing

Method · `method:compare-per-event-subtitle-margins-with-inherited-style-spacing`

Two events can share a style while one uses its own margin values.

- Source: docs/methods-audio-video.md#compare-per-event-subtitle-margins-with-inherited-style-spacing
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-audio-video.md#compare-per-event-subtitle-margins-with-inherited-style-spacing)

## Decide

Record effective margins and their source for the render. Use a control line without the override to verify inheritance.

## Expected artifact

The first keeps its default placement, the second shifts according to its explicit margin and both preserve glyph geometry.

## Check

Use the same text in two consecutive cues and change only the second cue's intended left margin.

## Provenance

[Pinned upstream reference](https://github.com/TypesettingTools/Aegisub/blob/53c4dc95416f025fe83495e443191f12ab8c4e85/src/ass_dialogue.h#L133) · [Upstream terms](https://github.com/TypesettingTools/Aegisub/blob/53c4dc95416f025fe83495e443191f12ab8c4e85/LICENCE#L4) (BSD-3-Clause for the referenced source header).
