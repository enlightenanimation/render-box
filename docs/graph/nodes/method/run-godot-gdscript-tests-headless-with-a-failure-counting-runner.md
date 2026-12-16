# Run Godot GDScript tests headless with a failure-counting runner

Method · `method:run-godot-gdscript-tests-headless-with-a-failure-counting-runner`

Godot's exit code reflects only what the runner passes to quit(), so a SceneTree script counts failures itself and ends with quit(1 if failed else 0); import the project headless first on fresh checkouts and never fail tests with bare assert.

- Source: https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/godot/godot-gdscript-headless-testing/SKILL.md
- First published 2026-06-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/gamedev-skills/awesome-gamedev-agent-skills)
- Also called: exit code, gdscript ci, godot headless test, scenetree runner

## When to use

GDScript tests must gate CI, or a headless run hangs or exits 0 despite script errors.

## Decide

Count failures in a helper; do not rely on assert, push_error or SCRIPT ERROR lines to set the exit code.

## Inputs

Godot 4 binary, project path, test scripts.

## Method

Check the binary with a headless version call. Run a headless import on each fresh checkout so class names and imported assets resolve. Write the runner as a SceneTree script whose initialise hook runs the tests, counts failures through a helper and calls quit with 1 or 0. Run it with headless, the project path and the script path, and read the exit code.

## Expected artifact

A CI step whose exit status means pass or fail.

## Check

Deliberately failing test makes the process exit 1; a clean run exits 0 without hanging.

## Failure clue

Process never exits (a debug-build assert stopped before quit) or exits 0 with errors printed.

## Provenance

https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/38c4a0267b7fc7e454a53186992ba30d209f04ac/skills/godot/godot-gdscript-headless-testing/SKILL.md

## Links

- part of [Awesome GameDev Agent Skills](../repo/gamedev-skills--awesome-gamedev-agent-skills.md) (`repo:gamedev-skills/awesome-gamedev-agent-skills`): method:run-godot-gdscript-tests-headless-with-a-failure-counting-runner provenance names 'gamedev skills awesome gamedev agent skills'
- requires [godot](../tool/godot.md) (`tool:godot`): method:run-godot-gdscript-tests-headless-with-a-failure-counting-runner inputs names 'godot'
