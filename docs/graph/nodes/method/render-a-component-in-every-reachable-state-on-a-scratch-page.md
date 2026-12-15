# Render a component in every reachable state on a scratch page

Method · `method:render-a-component-in-every-reachable-state-on-a-scratch-page`

Pick one component, infer from its props and data which stress axes can actually reach it (content length, quantity, states, container, environment), render every scenario side by side on a temporary page and mark what visibly broke.

- Source: https://github.com/genex-games/genex-desktop/blob/f33e5bc13337ac0c086447a86b00eec00d6d9e66/.agents/skills/break/SKILL.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: break skill, component stress test, state matrix
- 'state matrix' also names, in rank order: `method:build-a-design-system-page-with-pinned-states-and-role-paired-colors`

## When to use

A component built against a happy path needs a stress test before real content arrives.

## Decide

One component per run; keep only axes whose cue matches the component; observe, do not judge style.

## Inputs

The component source and its prop types.

## Method

Restate what it accepts and renders; walk the scenario axes and keep matching ones; write the scenarios; build a scratch page rendering each; look once; report breaks named in the vocabulary of the skill that owns the fix.

## Expected artifact

A scrollable visual report page of all states with breaks marked.

## Check

Every kept scenario rendered; each break tied to a visible defect.

## Failure clue

Testing a whole page instead of one component; axes that cannot occur in production.

## Provenance

genex-games/genex-desktop .agents/skills/break/SKILL.md and .claude/skills/break/scenarios.md (vendored from jakubkrehel/skills)

## Links

- alternative to [Stress a UI with worst-case data behind a toggle](stress-a-ui-with-worst-case-data-behind-a-toggle.md) (`method:stress-a-ui-with-worst-case-data-behind-a-toggle`): isolates the component on a scratch page with scenario axes inferred from its props
- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:render-a-component-in-every-reachable-state-on-a-scratch-page provenance names 'genex games genex desktop'
