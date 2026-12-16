# Simulate a machine as one HTML page with solver-driven parts

Method · `method:simulate-a-machine-as-one-html-page-with-solver-driven-parts`

From one line naming a machine, build one self-contained Three.js page at real scale and materials whose motion and displayed numbers come from a small solver, with explode, cutaway, x-ray and break modes, plus a short film.

- Source: https://github.com/AirsupHQ/machine-skill/blob/e0bd066ac5beaf48512935de2fc0f0e55636853a/SKILL.md
- First published 2026-10-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/AirsupHQ/machine-skill)
- Also called: how it works 3d, interactive engine model, machine simulation

## When to use

Someone asks to show how a machine, engine or device works in 3D or as a video.

## Decide

Every displayed number must be computed; cutaways show solid section caps; nothing floats or intersects.

## Inputs

One-line machine name, the bundled kit, reference examples.

## Method

Read the reference example end to end. Model parts at real size in metres with PBR materials on a studio floor. Write a solver for the machine's governing quantities and drive motion from it. Add explode, cutaway with caps, x-ray, slow and break modes and live labels. Record a 20 to 30 second film with the record script and check its first frame.

## Expected artifact

One HTML file and an MP4 film.

## Check

Eval prompts with expected outputs (realistic magnitudes, required parts, working modes) and a scan of the film.

## Failure clue

Missing parts a mechanic expects, hollow shells in the cutaway, hardcoded numbers.

## Provenance

AirsupHQ/machine-skill SKILL.md, evals/evals.json

## Links

- alternative to [Build a coded cutaway from one reference with a graded still loop](build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop.md) (`method:build-a-coded-cutaway-from-one-reference-with-a-graded-still-loop`): adds a numeric solver and interaction modes to the cutaway
- part of [Machine Skill](../repo/airsuphq--machine-skill.md) (`repo:airsuphq/machine-skill`): method:simulate-a-machine-as-one-html-page-with-solver-driven-parts provenance names 'airsuphq machine skill'
- uses [three](../tool/three.md) (`tool:three`): method:simulate-a-machine-as-one-html-page-with-solver-driven-parts summary names 'three'
