# Migrate an image or PDF renderer against saved old outputs

Method · `method:migrate-an-image-or-pdf-renderer-against-saved-old-outputs`

Before swapping a rendering library, render every template with fixed sample data, swap, move fonts, delete workarounds for the old library's limits, then re-render and explain each difference.

- Source: https://github.com/kane50613/takumi/blob/ff33d6d5ca6320e387c0236da664d65713cc9a2a/.agents/skills/takumi-migrate/SKILL.md
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/kane50613/takumi)
- Also called: golden before after, puppeteer to takumi, renderer swap, satori migration

## When to use

Image or PDF generation moves from satori, a headless browser or react-pdf to another renderer.

## Decide

Treat the old outputs as the baseline and remove code that only existed to work around the old renderer.

## Inputs

List of templates; fixed sample data; the old renderer still runnable.

## Method

Render and save each template with the old code. Replace the render calls and drop the old dependency. Move every font into the new renderer's font list. Remove helpers that worked around limits the new renderer lacks. Re-render with the same data and compare to the saved outputs; fix each difference or confirm Chromium draws it the same way.

## Expected artifact

Saved before/after renders per template and a smaller render module.

## Check

Every template has a before and after file and each difference is explained or fixed.

## Failure clue

Fonts parsed from Google Fonts CSS by hand left in place; a template never re-rendered after the swap.

## Provenance

kane50613/takumi .agents/skills/takumi-migrate/SKILL.md @ff33d6d5

## Links

- part of [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`): method:migrate-an-image-or-pdf-renderer-against-saved-old-outputs provenance names 'kane50613 takumi'
