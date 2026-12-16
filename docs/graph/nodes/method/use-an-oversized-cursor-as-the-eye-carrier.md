# Use an oversized cursor as the eye carrier

Method · `method:use-an-oversized-cursor-as-the-eye-carrier`

Animate a deliberately large pointer that enters, walks the eye to the next point of interest, clicks to cause the next change and leaves, using transform-only tweens.

- Source: https://github.com/heygen-com/hyperframes/blob/f2aa3c60e2860f37228a0c7b0405189e52304f60/.agents/skills/oversized-cursor/SKILL.md
- First published 2026-03-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/heygen-com/hyperframes)
- Also called: click ignition, oversized cursor, pointer-led action

## When to use

A UI or launch scene that reads static or needs a visible cause for a transition.

## Decide

Size around 7 percent of container width full-frame (smaller only inside mocks); one SVG; movement on transforms only.

## Inputs

Scene layout, target points, the action each click triggers.

## Method

Enter from off-frame, travel on eased paths to each target, press (scale dip) on the causing frame, start the effect on that same frame, exit; reuse the cursor as a carrier across cuts when possible.

## Expected artifact

Cursor element with timed path in the composition.

## Check

Effects begin on the click frame; cursor visible at video scale.

## Failure clue

Actual-size cursor that vanishes; effects starting after the click.

## Provenance

heygen-com/hyperframes .agents/skills/oversized-cursor/SKILL.md

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`): method:use-an-oversized-cursor-as-the-eye-carrier provenance names 'heygen com hyperframes'
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): method:use-an-oversized-cursor-as-the-eye-carrier provenance names 'hyperframes'
