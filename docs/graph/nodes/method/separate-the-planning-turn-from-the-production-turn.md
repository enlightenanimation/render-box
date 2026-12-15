# Separate the planning turn from the production turn

Method · `method:separate-the-planning-turn-from-the-production-turn`

For a new deliverable the agent first writes a short plan and a host-supplied production-ready marker and stops; the host starts production in the next turn. Plan-only requests end with the plan and no marker.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/scenarios/od-next-strategy/assets/core-system-prompt.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: plan then build, production marker

## When to use

An agent harness must not build the wrong thing on an ambiguous request, yet must not ask needless confirmation questions.

## Decide

Distinguish a plan as the requested final answer from planning to build; 'just do it' authorises production but does not skip the planning turn.

## Inputs

The user request, current task scope, host marker text.

## Method

1) Classify the request: answer, direct edit, plan-only, or new deliverable. 2) For a new deliverable write goal, deliverables, direction, steps and assumptions in the user's language, then the marker, then stop. 3) The host verifies the marker and opens a production turn. 4) Never repeat a completed planning turn.

## Expected artifact

A plan message with or without a production marker; files only in the production turn.

## Check

Plan-only requests leave no files and no marker; production files appear only after a marker turn.

## Failure clue

Files written in the planning turn; a travel itinerary request gets a production marker.

## Provenance

nexu-io/open-design packages/contracts/src/prompts/od-next-production-marker.ts and plugins/_official/scenarios/od-next-strategy/assets/core-system-prompt.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:separate-the-planning-turn-from-the-production-turn provenance names 'nexu io open design'
