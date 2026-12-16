# Test an engine editor by scripted input and screenshots

Method · `method:drive-an-engine-editor-by-scripted-input-and-screenshots`

Run the built engine with a test script that loads a prelude, sends scripted keyboard and mouse input to editor panels, and saves screenshots; smoke scripts assert behaviour and shot scripts produce images to review.

- Source: https://github.com/torquegameengines/torque2d/blob/e7b0011a913793fabb5e564549b3d3ddb3913fe9/CLAUDE.md
- First published 2020-05-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/TorqueGameEngines/Torque2D)
- Also called: editor smoke tests, screenshot tests, scripted gui input

## When to use

An agent changes an engine’s editor or GUI code that unit tests cannot see.

## Decide

Pair each GUI change with a smoke script and a shot; keep C++ unit tests for pure logic.

## Inputs

Built executable, test scripts, input scripts.

## Method

1. Build. 2. Run the smoke runner with a script name. 3. The script drives the panel through the input helper. 4. Assert state and save a screenshot. 5. Review shots after changes.

## Expected artifact

Pass/fail per smoke script and PNG shots.

## Check

Smoke suite passes and shots show the changed panel correctly.

## Failure clue

Shot is blank: the test ran before the editor finished loading.

## Provenance

torquegameengines/torque2d CLAUDE.md, tests/

## Links

- part of [Torque2D](../repo/torquegameengines--torque2d.md) (`repo:torquegameengines/torque2d`): method:drive-an-engine-editor-by-scripted-input-and-screenshots provenance names 'torquegameengines torque2d'
