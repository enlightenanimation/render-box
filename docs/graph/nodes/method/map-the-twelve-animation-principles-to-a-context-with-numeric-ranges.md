# Apply the twelve animation principles to a context with concrete parameter ranges

Method · `method:map-the-twelve-animation-principles-to-a-context-with-numeric-ranges`

Pick a lens (domain, UI element, animation type, duration band, tool, problem) and map each classic animation principle to concrete durations, easing curves, squash amounts, stagger and accessibility cuts.

- Source: https://github.com/dylantarre/animation-principles/tree/HEAD/skills/
- Also called: disney principles, easing, motion design, ui animation timing

## When to use

Designing or fixing motion in UI, data viz, games, video or 3D.

## Decide

Duration band by purpose (instant under 100 ms to dramatic over 2 s); scale exaggeration and squash to brand and velocity; remove overshoot and parallax where vestibular risk exists.

## Inputs

The motion task and its context.

## Method

Choose the matching lens skill; go principle by principle to set values; implement in the chosen tool's easing and spring primitives; check against reduced-motion and the problem checklists.

## Expected artifact

Motion specs with explicit timings and easing per element.

## Check

Timings fall within the band for the context; reduced-motion path exists.

## Failure clue

Uniform linear timing everywhere, or bouncy overshoot on navigation.

## Provenance

https://github.com/dylantarre/animation-principles/tree/HEAD/skills/

## Links

- part of [animation-principles](../repo/dylantarre--animation-principles.md) (`repo:dylantarre/animation-principles`)

## Linked from

- [Vestibular motion-safety checklist](../verifier/vestibular-motion-safety-checklist.md) (`verifier:vestibular-motion-safety-checklist`) verifies this
