# Test an engine editor by scripted input and screenshots

Method · `method:drive-an-engine-editor-by-scripted-input-and-screenshots`

Run the built engine with a test script that loads a prelude, sends scripted keyboard and mouse input to editor panels, and saves screenshots; smoke scripts assert behaviour and shot scripts produce images to review.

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

- part of [Torque2D](../repo/torquegameengines--torque2d.md) (`repo:torquegameengines/torque2d`)

## Linked from

- [Drive a 3D scene over MCP with revisioned batches and look before render](drive-a-3d-scene-over-mcp-with-revisioned-batches-and-look-before-render.md) (`method:drive-a-3d-scene-over-mcp-with-revisioned-batches-and-look-before-render`) alternative to this
- [Run an Ebitengine game headless as a vmhost guest](run-an-ebitengine-game-headless-as-a-vmhost-guest.md) (`method:run-an-ebitengine-game-headless-as-a-vmhost-guest`) alternative to this
- [Test a mod by driving the real game windowed with screenshots](test-a-mod-by-driving-the-real-game-windowed-with-screenshots.md) (`method:test-a-mod-by-driving-the-real-game-windowed-with-screenshots`) alternative to this
