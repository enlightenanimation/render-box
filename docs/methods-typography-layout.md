# Verified Methods: Typography, SVG & Vector Layout

Six meaning-checked, permissively licensed methods for progressive stroke reveals, fill rules, mirrored SVG gradients, shaped-cluster text highlights, compound paths, and OpenType feature proofs.

Every method below was read in full, checked for meaning and test/verify consistency, and linked to a pinned permissive upstream source.

## Carry contour breaks through a progressive stroke reveal

A multi-contour mark contains pen-lift discontinuities that can be lost when revealing by one running distance.

### Choose

Build a cumulative visible length from per-contour lengths and keep the move between contours undrawn.

### Test

Reveal a logo made of two strokes with a large spatial gap. Inspect one frame before and after the reveal advances to the second contour.

### Verify

No diagonal ink appears between strokes and the first segment of each contour begins at the correct point.

[Pinned upstream reference](https://github.com/google/skia/blob/e8d9441f43455aff87f1b6e3b6367fa7c18400a0/include/core/SkPathMeasure.h#L69) · [Upstream terms](https://github.com/google/skia/blob/e8d9441f43455aff87f1b6e3b6367fa7c18400a0/LICENSE) (BSD-3-Clause).

## Choose the fill rule for a nested vector emblem

Two identical outlines can encode different interiors under parity and winding rules.

### Choose

Declare the intended fill rule with the original path. Check intended voids and filled regions after tessellation or SVG export.

### Test

Draw nested closed contours with the same winding and prepare a second version that reverses the inner contour. Inspect center and ring patches under both rules.

### Verify

Parity preserves the inner void in both orientations. Nonzero winding fills the center for equal winding and leaves a hole for opposite winding. Keep the path and rule together.

[nical/lyon pinned source](https://github.com/nical/lyon/blob/2b484f04b017caaba7a3a6c00f523bc5237330a2/crates/tessellation/src/fill.rs) · [Rights](https://github.com/nical/lyon/blob/2b484f04b017caaba7a3a6c00f523bc5237330a2/LICENSE-MIT) (MIT option)

## Clone a shared box gradient when baking one SVG mirror

Baking one reflection into editable shape coordinates can turn the paint direction into a separate decision. Other shapes can still refer to the same definition.

### Choose

For an axis-aligned mirror of a shape with an untransformed object-bounding-box gradient, clone the gradient under a new identifier. Reflect its normalized endpoint or center coordinates on the mirrored axes and rebind only the edited shape. Check the coordinate system before applying this procedure to another gradient.

### Test

Render two marks with the same left-to-right gradient. Keep one reflected by a retained transform as the reference. Bake the selected mark's reflection into its geometry and compare a private mirrored definition with an in-place edit of the shared definition.

### Verify

Reopen both SVG references and their decoded pixels. The selected mark agrees with the retained-transform reference and the unedited mark keeps its original paint. Reversing the shared resource changes the unedited mark.

[SVG-Edit coordinate remapping](https://github.com/SVG-Edit/svgedit/blob/c44f061d2f9a626d2771cc931298af5a45522d87/packages/svgcanvas/core/coords.js#L95-L143) · [MIT terms](https://github.com/SVG-Edit/svgedit/blob/c44f061d2f9a626d2771cc931298af5a45522d87/LICENSE-MIT.txt)

## Highlight text by shaped clusters

Keep text highlights attached to the characters they describe even when shaping combines them into a glyph group.

### Choose

When a highlight follows text over time, keep the original character ranges and the shaper’s cluster mapping to positioned glyphs. Snap a proposed partial range to a whole visible cluster when splitting it would mark a glyph ambiguously.

### Test

With a pinned font that shapes a ligature and a combining mark, use a short excerpt containing both. Request a highlight over an interior character or mark. A wrong implementation advances one painted glyph per input character.

### Verify

Read source offsets and glyph clusters after shaping. Verify that each marked group matches an intended logical substring, that no combining glyph is left behind, and that the original text and caption timing are unchanged. If the font lacks the test ligature, select a documented fixture font.

[harfbuzz/harfbuzz at pinned source](https://github.com/harfbuzz/harfbuzz/blob/acc06653f77124e95cc4db0a9a605f8fb01e3195/docs/usermanual-clusters.xml) · [Terms](https://github.com/harfbuzz/harfbuzz/blob/acc06653f77124e95cc4db0a9a605f8fb01e3195/COPYING) (Old MIT; review file-specific notices).

## Import disconnected SVG subpaths as one compound item

A single SVG path element can contain several editable contours. A single-contour constructor can connect them during import.

### Choose

Use a constructor that recognizes multiple move commands and constructs a compound path. Preserve the item's shared style and identity while keeping each contour's initial point and segment list addressable.

### Test

Round-trip two open strokes with a visible gap as one path item. Reopen its serialized children and compare the rendered gap with a control where the second move became a line.

### Verify

Both contour starts and the shared item paint survive. A pixel on the would-be connecting segment stays transparent. Keep this import check separate from any timing or path-length test on a subsequent stroke reveal.

[Paper.js path construction](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/src/path/PathItem.js#L82-L107) · [MIT terms](https://github.com/paperjs/paper.js/blob/0d1446a1bb040e3c87533b28bcc384d87663587b/LICENSE.txt)

## Keep font feature source editable through a shaped title proof

A bitmap title can hide which font lookup or script feature produced its displayed alternate forms.

### Choose

Keep editable feature definitions alongside the compiled font. Prove intended behavior with a fixed witness string and known script and language settings.

### Test

Use one repeated letter pair whose substitution is intentionally different in two defined language contexts. Compare enabled and disabled feature branches.

### Verify

The shaped witness exposes the expected glyph selection while the text string remains intact and editable.

[Pinned upstream reference](https://github.com/simoncozens/fontFeatures/blob/4b88ce1980b387cd7570794d6a0a3d2a719c969d/README.md#L19) · [Upstream terms](https://github.com/simoncozens/fontFeatures/blob/4b88ce1980b387cd7570794d6a0a3d2a719c969d/LICENSE#L1) (BSD-3-Clause).
