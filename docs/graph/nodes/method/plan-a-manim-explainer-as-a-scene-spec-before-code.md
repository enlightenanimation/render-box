# Plan a Manim explainer as a scene spec before code

Method · `method:plan-a-manim-explainer-as-a-scene-spec-before-code`

Research the concept and its aha moment, ask about audience, length and depth, then write a scenes.md with each scene's purpose, visuals, narration and transitions before any Manim code; implement with the edition-specific rules.

- Source: https://github.com/adithya-s-k/manim_skill/blob/cef045011722d285692e3381d12d4d637da56e18/skills/manim-composer/SKILL.md
- First published 2026-01-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/adithya-s-k/manim_skill)
- Also called: 3b1b style plan, explainer video plan, manim composer, scenes.md

## When to use

Someone wants a maths or science explainer and has only a vague idea.

## Decide

Plan first; choose ManimCE or ManimGL by imports and CLI and never mix their APIs.

## Inputs

Topic, audience background, target length, style preferences.

## Method

1) Research the topic, the surprising insight and common misconceptions. 2) Find the narrative hook: the question the video answers. 3) Ask targeted questions in rounds (background, length, proof vs intuition, colours, narration). 4) Write scenes.md: per scene goal, on-screen objects, animation beats, narration lines, transition to the next. 5) Hand to the CE or GL best-practice rules to implement.

## Expected artifact

A scenes.md ready to implement, then scene code.

## Check

Every scene in the spec has a stated purpose and a transition; the implementation renders each scene headless.

## Failure clue

Coding before the hook is found; mixing manimlib and manim imports.

## Provenance

https://github.com/adithya-s-k/manim_skill/tree/cef045011722d285692e3381d12d4d637da56e18/skills/manim-composer/SKILL.md

## Links

- part of [manim_skill](../repo/adithya-s-k--manim_skill.md) (`repo:adithya-s-k/manim_skill`): method:plan-a-manim-explainer-as-a-scene-spec-before-code provenance names 'adithya s k manim skill'
- uses [manim](../tool/manim.md) (`tool:manim`): method:plan-a-manim-explainer-as-a-scene-spec-before-code summary names 'manim'
