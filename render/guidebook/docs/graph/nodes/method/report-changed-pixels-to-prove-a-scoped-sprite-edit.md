# Report changed pixels to prove a scoped sprite edit

Method · `method:report-changed-pixels-to-prove-a-scoped-sprite-edit`

Keep editable source beside each sprite PNG and, after an agent edit, report which pixels changed so you can prove the edit stayed inside its cell.

- Source: https://github.com/Chenamel/deterministic-pixel-art/blob/7c63ebca06b279531918d04fa8c5e64609d163a6/CHANGELOG.md
- First published 2026-10-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/Chenamel/deterministic-pixel-art)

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

repo:chenamel/deterministic-pixel-art; saved reference

## Links

- uses [deterministic-pixel-art](../repo/chenamel--deterministic-pixel-art.md) (`repo:chenamel/deterministic-pixel-art`): method:report-changed-pixels-to-prove-a-scoped-sprite-edit provenance names 'chenamel deterministic pixel art'
