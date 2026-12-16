# Print stages 2 and 3: grid, layout and type

The kind owns these stages: no studio stage lays out pages.

**For.** A grid every page follows, and type that prints exactly the approved words. **Takes.** The print spec, the
flatplan, the approved copy.

**Makes.**
1. One Typst document. Page width and height equal trim plus bleed on each side; margins put the safe area inside the
   trim; columns and a baseline set once and reused.
2. Styles for headline, deck, body, caption and folio, set once.
3. One frame per element per page, filled from the copy file, never retyped.

**Operations.** `typst.compile` with format png at 300 ppi; `sandbox.run` (bash) running `tesseract <page>.png - tsv`
for every word's box, then a short script: the copy diff (every approved word read back), no word box inside the edge
zone (bleed plus the safe margin), no two word boxes overlapping. Typst's SVG draws glyphs as paths, so
`measure.layout` on a Typst SVG page finds no text and fails `L00_text_present`; keep `measure.layout` for SVG or
HTML that carries real text elements.

**Settings.** Body 9 pt or more; nothing under 6 pt; small light text on a dark ground avoided because ink spreads into
thin strokes; one size scale for the whole piece.

**Check that ends it.** No text in the edge zone outside the safe area; no overlaps; the copy diff empty; every page of
the flatplan present.

**World holds.** The Typst source, the copy file, the spec and fonts; compiled pages stay outside the world.

**Usual failures.** Copy pasted by hand and changed on the way. A page built at trim size with no room for bleed. Type
set to fit by shrinking below the minimum.

**Hosted.** Code first.

**Ask the index.** How do I set page size with bleed in Typst? How do I measure text overlap on a page?
