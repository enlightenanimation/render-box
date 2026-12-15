# Audit a UI for AI-design slop with evidence

Method · `method:audit-ai-design-slop`

Run a diagnostic audit of a site, app or mockup for generic generated defaults, invented proof and established UI defects, and propose the smallest set of removals using a removal test.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/audit-ai-design-slop/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ai slop review, design audit, removal test
- 'design audit' also names, in rank order: `method:score-a-design-on-five-dimensions-with-evidence-bands`, `method:audit-a-game-concept-for-dominant-policies-and-unreachable-goals`
- 'removal test' also names, in rank order: `verifier:design-removal-test`

## When to use

Someone wants evidence-backed design feedback or an anti-slop review without a redesign.

## Decide

Never guess whether AI made it; flag only visible, evidenced faults; prefer removal over addition.

## Inputs

The live page or screenshots, design code.

## Method

Inspect the artifact; list clichés, fake metrics/testimonials/logos, and broken UI states with evidence; apply the removal test to each element; produce a prioritised removal-first plan.

## Expected artifact

An audit report with evidence and a removal list.

## Check

Each finding cites visible evidence; the removal test shows the page improves without the element.

## Failure clue

Speculative redesign; style-policing the chosen art direction.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/audit-ai-design-slop/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:audit-ai-design-slop provenance names 'mengto skills'

## Linked from

- [Design removal test](../verifier/design-removal-test.md) (`verifier:design-removal-test`) verifies this
