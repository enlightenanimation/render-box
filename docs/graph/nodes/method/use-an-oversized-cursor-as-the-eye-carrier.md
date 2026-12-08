# Use an oversized cursor as the eye carrier

Method · `method:use-an-oversized-cursor-as-the-eye-carrier`

Animate a deliberately large pointer that enters, walks the eye to the next point of interest, clicks to cause the next change and leaves, using transform-only tweens.

- Source: https://github.com/heygen-com/hyperframes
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

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`)
- requires [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`)
