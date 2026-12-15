# Write a motion thesis before animating an interface

Method · `method:write-a-motion-thesis-before-animating-an-interface`

Find the few places motion earns its place (acknowledge action, explain a state change, keep continuity, direct attention), write a short plan naming the focal moment, then implement with reduced-motion alternatives and review.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/.claude/skills/impeccable/reference/animate.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: motion design, reduced motion, ui animation plan
- 'motion design' also names, in rank order: `style:motion-graphics`, `method:map-the-twelve-animation-principles-to-a-context-with-numeric-ranges`

## When to use

A UI needs animation or its motion feels scattered.

## Decide

One rehearsed focal sequence beats repeated section reveals; operate surfaces keep transitions fast; native follows platform motion rules.

## Inputs

Existing motion language, interaction states, target devices, performance budget.

## Method

Inventory motion jobs; write the thesis (focal moment, continuity, feedback, timing and easing); implement with exponential ease-out from a visible default; provide prefers-reduced-motion behaviour that keeps state change; review with a motion reviewer.

## Expected artifact

Motion code plus a short motion plan.

## Check

No layout-thrash properties in hot paths; reduced-motion keeps meaning; reviewer passes the focal moment.

## Failure clue

Identical entrance on every section; a global 0.01ms kill that removes feedback.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/animate.md; .claude/agents/impeccable-motion-reviewer.md

## Links

- alternative to [Decide an animation in order from purpose to exit](decide-an-animation-in-order-from-purpose-to-exit.md) (`method:decide-an-animation-in-order-from-purpose-to-exit`): same purpose-first motion decision, framed as a written thesis plus a reviewer sub-agent
- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:write-a-motion-thesis-before-animating-an-interface provenance names 'pbakaus impeccable'
