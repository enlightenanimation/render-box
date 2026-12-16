# Decide an animation in order from purpose to exit

Method · `method:decide-an-animation-in-order-from-purpose-to-exit`

Build UI motion by deciding in a fixed order: should it animate, what purpose, which tool, which properties, which curve and duration, how it is interrupted, how it exits.

- Source: https://github.com/emilkowalski/skills/blob/f2a50de0df80919bea4a498af1c7d2b38bce5ebf/skills/animate-expo/SKILL.md
- First published 2026-03-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/emilkowalski/skills)
- Also called: animation decision order, motion design checklist

## When to use

Asked to animate a UI element or add a transition.

## Decide

Skip motion when it has no purpose or is on a frequent keyboard action.

## Inputs

Component, interaction, platform.

## Method

Answer each question in order; pick transform/opacity; choose spring or easing with duration; make it interruptible; design exit; implement.

## Expected artifact

Implemented animation with stated choices.

## Check

Interrupt mid-animation and check it retargets; check reduced-motion fallback.

## Failure clue

Animation on every keypress; exit missing; width/height animated.

## Provenance

emilkowalski/skills skills/animate/SKILL.md; animate-expo/SKILL.md

## Links

- part of [Emil Kowalski skills](../repo/emilkowalski--skills.md) (`repo:emilkowalski/skills`): method:decide-an-animation-in-order-from-purpose-to-exit provenance names 'emilkowalski skills'

## Linked from

- [Write a motion thesis before animating an interface](write-a-motion-thesis-before-animating-an-interface.md) (`method:write-a-motion-thesis-before-animating-an-interface`) alternative to this
