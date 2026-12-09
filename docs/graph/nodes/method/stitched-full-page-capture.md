# Stitched full-page capture of lazy and scroll-animated pages

Method · `method:stitched-full-page-capture`

Warm the page by scrolling once, return to top, then capture settled viewport screenshots step by step and stitch them, instead of trusting a one-shot fullPage screenshot that comes out blank on lazy or WebGL pages.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/stitched-full-page-capture/SKILL.md
- Also called: full page screenshot, lazy load capture, stitch screenshots

## When to use

Full-page screenshots are blank, grey or sparse on Framer, WebGL or reveal-heavy pages.

## Decide

Use settled viewport captures stitched together, never the browser fullPage flag alone.

## Inputs

Real page URL, viewport size.

## Method

Open the actual page; scroll top to bottom to mount lazy media; return to top; scroll by viewport height, wait for settle, capture; stitch; derive section crops from the stitched image.

## Expected artifact

A trustworthy tall page image and crops.

## Check

Compare stitched image against a scroll video: every section present and non-blank.

## Failure clue

Mostly white tall image, repeated sticky headers in every tile.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/stitched-full-page-capture/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`)
- requires [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`)
- uses [image.sheet](../op/image.sheet.md) (`op:image.sheet`)
- uses [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`)
