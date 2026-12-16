# Keep font feature source editable through a shaped title proof

Method · `method:keep-font-feature-source-editable-through-a-shaped-title-proof`

A bitmap title can hide which font lookup or script feature produced its displayed alternate forms.

- Source: docs/methods-typography-layout.md#keep-font-feature-source-editable-through-a-shaped-title-proof
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-typography-layout.md#keep-font-feature-source-editable-through-a-shaped-title-proof)

## Decide

Keep editable feature definitions alongside the compiled font. Prove intended behavior with a fixed witness string and known script and language settings.

## Expected artifact

The shaped witness exposes the expected glyph selection while the text string remains intact and editable.

## Check

Use one repeated letter pair whose substitution is intentionally different in two defined language contexts. Compare enabled and disabled feature branches.

## Failure clue

Use one repeated letter pair whose substitution is intentionally different in two defined language contexts.

## Provenance

[Pinned upstream reference](https://github.com/simoncozens/fontFeatures/blob/4b88ce1980b387cd7570794d6a0a3d2a719c969d/README.md#L19) · [Upstream terms](https://github.com/simoncozens/fontFeatures/blob/4b88ce1980b387cd7570794d6a0a3d2a719c969d/LICENSE#L1) (BSD-3-Clause).
