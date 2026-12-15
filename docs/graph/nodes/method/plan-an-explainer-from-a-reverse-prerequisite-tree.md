# Plan an explainer from a reverse prerequisite tree

Method · `method:plan-an-explainer-from-a-reverse-prerequisite-tree`

Before animating a concept, recursively ask a model what must be understood first (3-5 necessary prerequisites per node) until reaching foundation concepts, then teach the tree in topological order from foundations up to the target.

- Source: https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/legacy/Math-To-Manim/.claude/plugins/math-to-manim/skills/math-to-manim/references/reverse-knowledge-tree.md
- First published 2025-01-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/HarleyCoops/Math-To-Manim)
- Also called: curriculum from concept, math explainer planning, prerequisite graph, reverse knowledge tree

## When to use

A short request such as "explain X" must become an educational animation for a stated audience.

## Decide

Stop recursion at a depth cap or when a typical high-school graduate already knows the concept; list only necessary prerequisites, most important first.

## Inputs

Target concept, audience level, max depth.

## Method

Analyze the request into core concept, domain, level and goal. Explore: for each node ask for 3-5 essential prerequisites as a JSON list, recurse with caching by concept name. Mark foundations. Topologically order the tree. Enrich each node with its equations and definitions and a visual spec (elements, colours, animations, duration). Compose the scene plan from foundations to target.

## Expected artifact

A knowledge-tree JSON and an ordered scene progression feeding the scene spec.

## Check

Check the order: no concept is shown before any of its prerequisites; every leaf is a foundation; review the tree with a subject expert or a second model.

## Failure clue

Tree explodes with "helpful" rather than necessary prerequisites, or the film starts at the target and never earns it.

## Provenance

https://github.com/HarleyCoops/Math-To-Manim/blob/67c3b4e32994394b131af787bf2c7e4f41631d92/legacy/Math-To-Manim/.claude/plugins/math-to-manim/skills/math-to-manim/references/reverse-knowledge-tree.md

## Links

- part of [Math-To-Manim](../repo/harleycoops--math-to-manim.md) (`repo:harleycoops/math-to-manim`): method:plan-an-explainer-from-a-reverse-prerequisite-tree provenance names 'harleycoops math to manim'
- uses [manim](../tool/manim.md) (`tool:manim`): method:plan-an-explainer-from-a-reverse-prerequisite-tree provenance names 'manim'

## Linked from

- [Specialist chain for Manim films: brief, mathematics, storyboard, scene](specialist-chain-brief-math-storyboard-scene-for-manim-films.md) (`method:specialist-chain-brief-math-storyboard-scene-for-manim-films`) requires this
