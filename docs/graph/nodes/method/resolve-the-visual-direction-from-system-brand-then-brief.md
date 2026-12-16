# Resolve the visual direction from design system, brand, then brief

Method · `method:resolve-the-visual-direction-from-system-brand-then-brief`

Commit to one visual direction at plan time without asking the user: an active design system wins, then a supplied brand source, else infer from the brief using a library of distinct directions with full palette and type specs.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/apps/daemon/src/prompts/directions.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: art direction, design direction, style picker
- 'art direction' also names, in rank order: `skill:render-studio-look-dev`
- 'design direction' also names, in rank order: `method:design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor`

## When to use

A design or motion task needs a look and the user has not named one.

## Decide

Never ask the user to pick a direction; resolve it in fixed precedence and state it in one line in the plan.

## Inputs

Brief (domain, audience, tone), active DESIGN.md, any brand URL or screenshot, a direction library whose entries carry OKLch palette, font stacks, posture and references.

## Method

1) If a design system is active, bind its tokens and stop. 2) Else parse the supplied brand source. 3) Else choose the closest library direction and read its full spec (never infer colours or fonts from its name). 4) Write the choice into the plan and bind it to CSS :root tokens. 5) Build only against that direction; changing it reopens the plan stage.

## Expected artifact

A plan line naming the direction plus :root tokens set from its spec.

## Check

Generated CSS custom properties match the chosen spec values; no clarification form about style was emitted.

## Failure clue

The agent emits a menu of styles for the user; two library entries are near-identical; colours guessed from a direction's name.

## Provenance

nexu-io/open-design plugins/_official/atoms/direction-picker/SKILL.md and apps/daemon/src/prompts/directions.ts @cfd8c4fa

## Links

- part of [huashu-design](../repo/alchaincyf--huashu-design.md) (`repo:alchaincyf/huashu-design`): read in nexu-io/open-design at cfd8c4fa3a1e: apps/daemon/src/prompts/directions.ts names 'huashu design'
- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:resolve-the-visual-direction-from-system-brand-then-brief provenance names 'nexu io open design'
