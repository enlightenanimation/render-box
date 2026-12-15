# Generate the design image first, then code the site to match it

Method · `method:image-to-code`

For visually important web work, generate fresh large section-specific design images, analyse them deeply (text, type, spacing, components, colour), then implement to match while resisting drift, using a combinatorial variation engine to avoid generic designs.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/image-to-code/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: design image first, image to code, screenshot to website

## When to use

A coding agent must build a visually important website and has an image model.

## Decide

Images come first; regenerate fresh section images instead of cropping old boards; extract exact text, type, spacing and colour; fill missing details conservatively.

## Inputs

Brief, image model, references, variation axes (theme, background, type, hero, sections, components, motion).

## Method

Pick one value per variation axis; generate hero and section images large and readable; analyse each in a written extraction (copy, type scale, spacing, components, palette); implement section by section; compare implementation to the image and fix drift; apply hero minimalism and anti-slop rules.

## Expected artifact

A website matching its generated design images plus the extraction notes.

## Check

Side-by-side comparison of rendered sections against their design images; anti-slop and anti-nested-box rules hold.

## Failure clue

Implementation drifting toward generic defaults; cropping tiny boards; cluttered hero; nested boxes.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/image-to-code/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:image-to-code provenance names 'mengto skills'
