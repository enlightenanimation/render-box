# Report changed pixels to prove a scoped sprite edit

Method · `method:report-changed-pixels-to-prove-a-scoped-sprite-edit`

Keep editable source beside each sprite PNG and, after an agent edit, report which pixels changed so you can prove the edit stayed inside its cell.

## When to use

Agents editing one cell or region of a sprite sheet.

## Decide

Accept the edit only if the changed-pixel set lies inside the intended region.

## Inputs

Before and after PNG, the intended region, the text-grid or code source.

## Method

Regenerate the PNG from source; diff against the previous PNG; list changed pixel coordinates; compare against the target region.

## Expected artifact

Edited PNG plus changed-pixel report.

## Check

No changed pixel outside the target cell.

## Failure clue

Quantization on import changes untouched pixels.

## Provenance

repo:chenamel/deterministic-pixel-art; post:2121173728302186658

## Links

- uses [deterministic-pixel-art](../repo/chenamel--deterministic-pixel-art.md) (`repo:chenamel/deterministic-pixel-art`)

## Linked from

- [Scope an edit to existing pixel art](scope-an-edit-to-existing-pixel-art.md) (`method:scope-an-edit-to-existing-pixel-art`) uses this
- [Pixel-art render contract flags](../verifier/pixel-art-render-contract-flags.md) (`verifier:pixel-art-render-contract-flags`) alternative to this
