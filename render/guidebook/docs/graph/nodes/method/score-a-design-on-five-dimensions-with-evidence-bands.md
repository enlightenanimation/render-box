# Score a design on five independent dimensions with evidence bands

Method · `method:score-a-design-on-five-dimensions-with-evidence-bands`

Review a generated HTML artifact on five separately scored axes (direction consistency, hierarchy, detail, function, innovation), cite evidence per score, and end with Keep / Fix / Quick-win lists.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/examples/critique/example.html
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: 5 dimension review, design audit, design critique
- 'design audit' also names, in rank order: `method:audit-ai-design-slop`, `method:audit-a-game-concept-for-dominant-policies-and-unreachable-goals`
- 'design critique' also names, in rank order: `method:critique-a-ui-with-isolated-design-review-and-detector-passes`

## When to use

An agent has produced a deck, page or prototype and must self-check it, or a user asks what is wrong with a design.

## Decide

Score each dimension 0-10 on its own band (broken, functional, strong, exceptional) and never average a failure away; for agent self-review, fix findings in the same turn and stop after about three passes.

## Inputs

The rendered artifact and its source; the active design system if any.

## Method

1) Name the artifact and its declared direction. 2) For each dimension, gather concrete evidence (elements, pages, lines) and assign a banded score. 3) Give one keep, fix or quick-win per dimension. 4) Merge into Keep, Fix (P0/P1) and Quick-wins (5-15 minute tweaks). 5) Draw a radar of the five scores in inline SVG.

## Expected artifact

One self-contained HTML report with radar chart, five evidence cards and three action lists.

## Check

Every score cites at least one specific element; a dimension below 5 has at least one Fix entry; the report renders standalone.

## Failure clue

Scores cluster at 7 with generic evidence; the review praises innovation while hierarchy is broken.

## Provenance

nexu-io/open-design design-templates/critique/SKILL.md and plugins/_official/atoms/critique-theater/SKILL.md @cfd8c4fa

## Links

- part of [huashu-design](../repo/alchaincyf--huashu-design.md) (`repo:alchaincyf/huashu-design`): read in nexu-io/open-design at cfd8c4fa3a1e: plugins/_official/examples/critique/example.html names 'alchaincyf huashu design'
- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:score-a-design-on-five-dimensions-with-evidence-bands provenance names 'nexu io open design'

## Linked from

- [Weighted design jury panel with adapter conformance](../verifier/weighted-design-jury-panel.md) (`verifier:weighted-design-jury-panel`) verifies this
