# Drive a mechanism simulator from one real-dimensioned input

Method · `method:drive-a-mechanism-simulator-from-one-real-dimensioned-input`

Build a machine explainer where one physical input (crank angle, stroke, wind) poses every part and feeds every gauge from real dimensions, rendered by a pure function of time and checked on frame sheets.

- Source: repo:elvarofficial/teardown SKILL.md
- Also called: kinematic explainer, machine cutaway simulator, teardown

## When to use

An interactive or filmed explainer of a real engine, gear train, linkage or landing gear.

## Decide

Start from a reference photo or drawing and real dimensions; never keyframe parts by hand.

## Inputs

Reference images; bore, stroke, tooth counts or link lengths; a one-line tour script.

## Method

Split the machine into a pure maths module (one input to every pose and readout), a geometry module built from code, a stage, an overlay that reads the same state, and a film script; make render(t) pure with seeded randomness and pre-simulated agents; put every beat in a timeline JSON that the sound score also reads; fix collisions by changing numbers, not the camera.

## Expected artifact

Offline HTML page under 1 MB plus a 1080p film with a timeline-synced score.

## Check

Render one still per timeline beat and read each: touching parts touch, nothing interpenetrates, panel numbers match the pose; final check on frames decoded from the encoded file.

## Failure clue

Gauges disagree with motion, parts drift between film and live page, or a NaN pixel blacks out bloom frames.

## Provenance

repo:elvarofficial/teardown SKILL.md

## Links

- part of [teardown](../repo/elvarofficial--teardown.md) (`repo:elvarofficial/teardown`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
- requires [three](../tool/three.md) (`tool:three`)
- uses [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`)

## Linked from

- [Frame-sheet review per timeline beat](../verifier/frame-sheet-review-per-timeline-beat.md) (`verifier:frame-sheet-review-per-timeline-beat`) verifies this
