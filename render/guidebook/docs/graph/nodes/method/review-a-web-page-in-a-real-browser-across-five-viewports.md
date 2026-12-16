# Review a web page in a real browser across five viewports

Method · `method:review-a-web-page-in-a-real-browser-across-five-viewports`

A reviewer agent opens the running page, exercises its flows, screenshots it at 375, 768, 1024, 1440 and 1920 px, checks WCAG AA and console health, and returns ranked findings each backed by an observation.

- Source: https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/a3cceff753ff78e86908584bf1c36e4fbfb4365b/stack/.claude/agents/design-review.md
- First published 2025-11-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/nextlevelbuilder/ui-ux-pro-max-skill)
- Also called: design review agent, playwright review, responsive review, visual QA, wcag audit

## When to use

Any front-end change is about to be called done, or a page must be audited.

## Decide

Observe first, read code only to explain an observed defect; only Blocker and High findings gate merge.

## Inputs

URL of the running page (or file), optional focus area.

## Method

Phase 0 open at 1440x900 and capture a baseline plus console. 1 exercise flows and states. 2 resize through the five tiers and screenshot each. 3 judge spacing, type scale and token discipline. 4 tab through for focus order and traps, check landmarks, labels, alt, contrast, reduced motion. 5 stress long strings, empty and slow states. 6 recheck console and network. Report Blockers, High, Medium, Nits and what works, each as observation, principle, fix with evidence; if no browser opens, say so and run only the heuristic script.

## Expected artifact

A Markdown review with a verdict and evidence screenshots per viewport.

## Check

Every finding cites a screenshot, console line or measured value; no horizontal scroll at any tier.

## Failure clue

Findings invented from reading code, a review that never opened the page, preferences reported as blockers.

## Provenance

nextlevelbuilder/ui-ux-pro-max-skill stack/.claude/agents/design-review.md, stack/CLAUDE.md, stack/examples/juniper-audit

## Links

- part of [ui-ux-pro-max-skill](../repo/nextlevelbuilder--ui-ux-pro-max-skill.md) (`repo:nextlevelbuilder/ui-ux-pro-max-skill`): method:review-a-web-page-in-a-real-browser-across-five-viewports provenance names 'nextlevelbuilder ui ux pro max skill'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in nextlevelbuilder/ui-ux-pro-max-skill at a3cceff753ff: stack/.claude/agents/design-review.md names 'playwright'
