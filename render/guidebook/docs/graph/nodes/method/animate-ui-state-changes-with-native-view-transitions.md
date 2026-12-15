# Animate UI state changes with native view transitions

Method · `method:animate-ui-state-changes-with-native-view-transitions`

Declare what animates with a view-transition component and names, trigger when with transitions or deferred values, and style the old/new snapshots with view-transition pseudo-elements.

- Source: https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/react-view-transitions/SKILL.md
- First published 2025-12-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/vercel-labs/agent-skills)
- Also called: react animation, shared element transition, view transitions
- 'shared element transition' also names, in rank order: `method:animate-layout-changes-with-flip-projection-deltas`

## When to use

Smooth page or list state changes in a web UI.

## Decide

Use the browser's native transition API; name shared elements; keep CSS on pseudo-elements.

## Inputs

Component tree, state change.

## Method

Wrap elements; give shared elements names; trigger updates inside a transition; add CSS for enter, exit and shared morphs; check reduced motion.

## Expected artifact

Animated UI transitions.

## Check

Transitions play and respect reduced motion.

## Failure clue

Updates outside a transition skip the animation.

## Provenance

https://github.com/vercel-labs/agent-skills/blob/5a37a6329fbad3666c3207392a6a7c0110e92efb/skills/react-view-transitions/SKILL.md

## Links

- part of [Vercel agent skills](../repo/vercel-labs--agent-skills.md) (`repo:vercel-labs/agent-skills`): method:animate-ui-state-changes-with-native-view-transitions provenance names 'vercel labs agent skills'
