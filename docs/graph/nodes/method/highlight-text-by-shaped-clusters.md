# Highlight text by shaped clusters

Method · `method:highlight-text-by-shaped-clusters`

Keep text highlights attached to the characters they describe even when shaping combines them into a glyph group.

- Source: docs/methods-typography-layout.md#highlight-text-by-shaped-clusters
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#highlight-text-by-shaped-clusters)

## Decide

When a highlight follows text over time, keep the original character ranges and the shaper’s cluster mapping to positioned glyphs. Snap a proposed partial range to a whole visible cluster when splitting it would mark a glyph ambiguously.

## Expected artifact

Read source offsets and glyph clusters after shaping. Verify that each marked group matches an intended logical substring, that no combining glyph is left behind, and that the original text and caption timing are unchanged. If the font lacks the test ligature, select a documented fixture font.

## Check

With a pinned font that shapes a ligature and a combining mark, use a short excerpt containing both. Request a highlight over an interior character or mark. A wrong implementation advances one painted glyph per input character.

## Failure clue

A wrong implementation advances one painted glyph per input character.

## Provenance

[harfbuzz/harfbuzz at pinned source](https://github.com/harfbuzz/harfbuzz/blob/acc06653f77124e95cc4db0a9a605f8fb01e3195/docs/usermanual-clusters.xml) · [Terms](https://github.com/harfbuzz/harfbuzz/blob/acc06653f77124e95cc4db0a9a605f8fb01e3195/COPYING) (Old MIT; review file-specific notices).
