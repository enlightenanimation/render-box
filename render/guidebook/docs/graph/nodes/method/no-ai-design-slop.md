# Keep generic AI design defaults out while building UI

Method · `method:no-ai-design-slop`

Act as a passive quality gate during UI work: keep the chosen direction, run compact gates whenever a section, component, effect or state is added, and remove generic defaults and established defects.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/no-ai-design-slop/ARTICLE.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: design quality gate, no ai slop
- 'design quality gate' also names, in rank order: `verifier:design-critique-axis-rubric`

## When to use

Any UI creation or revision where slop should be prevented as you go.

## Decide

Judge the visible result, not authorship; fix only the requested surface on narrow edits.

## Inputs

The design in progress, compact gate list, long-form catalogue for full reviews.

## Method

Before adding an element, ask what it does; run the compact gates on each new section/state; for full pages consult the catalogue; remove rather than decorate.

## Expected artifact

UI without generic defaults or broken states.

## Check

Compact gates pass for each added section or state.

## Failure clue

Gradient blobs, fake proof, decorative effects with no job, widened scope.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/no-ai-design-slop/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:no-ai-design-slop provenance names 'mengto skills'
