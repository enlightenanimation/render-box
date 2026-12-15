# Run named acceptance checks on an exported GLB mechanism

Method · `method:run-named-acceptance-checks-on-an-exported-glb-mechanism`

Load the shipped machine GLB in Node, run a list of plan-numbered checks (parts, kinematic relations, size budget) and fail the test with the check's title and detail.

- Source: https://github.com/wixette/leibniz-stepped-reckoner/blob/a6593de85a09389bae9cd855e622e3036cc4cf4c/tests/accept/m2.accept.test.js
- First published 2026-10-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/wixette/leibniz-stepped-reckoner)
- Also called: GLB acceptance test, kinematics fixture, mechanism simulation check

## When to use

A browser simulation of a mechanical device ships a generated 3D asset and its motion.

## Decide

Tie every acceptance check to a numbered requirement and run it on the shipped bytes, not the source scene.

## Inputs

The GLB, a kinematics fixture, the plan's acceptance list.

## Method

Load the asset bytes headless, compute check results once, and generate one test per check ID so a missing or failing check names its requirement. Keep separate simulation tests for counters and gear kinematics against a fixture.

## Expected artifact

A test report with one line per acceptance ID.

## Check

Every listed ID ran and passed on the shipped GLB.

## Failure clue

A check ID silently skipped; checks run on an editor scene that differs from the export.

## Provenance

wixette/leibniz-stepped-reckoner tests/accept/m2.accept.test.js @a6593de

## Links

- part of [leibniz-stepped-reckoner](../repo/wixette--leibniz-stepped-reckoner.md) (`repo:wixette/leibniz-stepped-reckoner`): method:run-named-acceptance-checks-on-an-exported-glb-mechanism provenance names 'wixette leibniz stepped reckoner'
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): method:run-named-acceptance-checks-on-an-exported-glb-mechanism summary names 'glb'
