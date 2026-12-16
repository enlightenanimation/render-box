# Shade a glass button press with a release wave

Method · `method:shade-glass-button-press`

Treat contact, activation and release as separate events: store fingertip position on press, deform locally while held, and send a refractive wave from the contact point on release, all on one clock.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/shade-glass-button-press/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: button press shader

## When to use

A glass button needs tactile press feedback.

## Decide

The native button owns activation and keyboard semantics; the shader only gets contact and clock.

## Inputs

Button element, shader layer, pointer events.

## Method

Store contact on pointerdown; deform locally while held; on release run a crest-and-wake displacement with brief RGB split; share the clock with icon and text; replace previous wave on a new tap.

## Expected artifact

A shader-driven button press effect.

## Check

Test off-centre press, long hold, double tap, keyboard activation and pointer cancel.

## Failure clue

Wave hiding the label; keyboard activation missing the effect.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/ui/shade-glass-button-press/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:shade-glass-button-press provenance names 'mengto skills'
