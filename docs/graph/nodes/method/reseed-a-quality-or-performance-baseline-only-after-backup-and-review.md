# Re-seed a quality or performance baseline only after backup and review

Method · `method:reseed-a-quality-or-performance-baseline-only-after-backup-and-review`

When a reference video or benchmark baseline must change, back up the current reference, regenerate on the same hardware lane, have a person compare before and after, and only then overwrite, with the reason recorded.

- Source: https://github.com/hao-ai-lab/FastVideo/blob/4c41c999980f4597d768342d5be3dd7dcd5d25b9/.agents/skills/reseed-ssim-references/SKILL.md
- First published 2024-10-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/hao-ai-lab/FastVideo)
- Also called: performance baseline reseed, reseed reference videos, update golden baseline

## When to use

An SSIM or performance test fails because of an intentional change (new kernel, dependency, hardware).

## Decide

Re-seed only for a reviewed intentional shift; a failure without one is a regression.

## Inputs

The failing test, its hardware lane, the change that caused the shift.

## Method

Back up the current references locally; regenerate on the pinned lane; show before/after to a person; overwrite the stored references only after approval; for performance, re-seed from reviewed normalized JSON results.

## Expected artifact

Updated reference artifacts with a backup and an approval note.

## Check

Test passes against the new reference and the reviewer saw both versions.

## Failure clue

Baseline silently moved to absorb a real regression.

## Provenance

https://github.com/hao-ai-lab/FastVideo/blob/main/.agents/skills/reseed-ssim-references/SKILL.md ; seed-ssim-references/SKILL.md ; reseed-performance-baseline/SKILL.md

## Links

- part of [FastVideo](../repo/hao-ai-lab--fastvideo.md) (`repo:hao-ai-lab/fastvideo`): method:reseed-a-quality-or-performance-baseline-only-after-backup-and-review provenance names 'hao ai lab fastvideo'
- uses [SSIM regression against per-device reference videos](../verifier/ssim-regression-against-per-device-reference-videos.md) (`verifier:ssim-regression-against-per-device-reference-videos`): read in hao-ai-lab/fastvideo at 585fd84bf20f: .agents/skills/reseed-performance-baseline/SKILL.md
