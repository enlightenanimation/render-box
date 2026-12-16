# Wrap a GUI application as an agent-native CLI harness

Method · `method:wrap-a-gui-app-as-an-agent-native-cli-harness`

Turn a desktop creative app into a stateful command line an agent can drive: JSON project state, --json output, a REPL, generated native scripts run by the real backend, tests and a generated SKILL.md.

- Source: https://github.com/hkuds/cli-anything/blob/34f519533bc175d2fe287ab8316b0dd99bb9cc43/CONTRIBUTING.md
- First published 2026-03-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/CLI-Anything)
- Also called: agent native cli, app harness, cli-anything, gui to cli, headless app wrapper
- 'cli anything' also names, in rank order: `repo:hkuds/cli-anything`

## When to use

An agent must operate a GUI-only or GUI-first app (editor, DAW, CAD, image tool) repeatably and headless.

## Decide

Keep the real application as the renderer; the harness only holds project state and emits the app's own script or file format. Never reimplement the renderer.

## Inputs

Path or repo of the app; its scripting/batch entry points; native file format.

## Method

1) Analyse the app's source/API and native format. 2) Design command groups (project, objects, materials, export...) over a JSON project file. 3) Implement with --json on every command plus a REPL. 4) Generate the backend script (e.g. a bpy script) and run the real binary to produce outputs. 5) Write unit tests on synthetic state and e2e tests that call the real backend and inspect produced files. 6) Generate SKILL.md from the CLI's help. 7) Track phases in a progress file; do not advance a phase until the previous one passes.

## Expected artifact

A pip-installable cli-anything-<app> package, tests/TEST.md, and skills/SKILL.md.

## Check

Full e2e tests produce real files from the real backend and their headers/sizes are checked; SKILL.md matches --help.

## Failure clue

Outputs produced by a toy renderer instead of the app; e2e tests that skip when the app is missing and still report green.

## Provenance

https://github.com/HKUDS/CLI-Anything/tree/34f519533bc175d2fe287ab8316b0dd99bb9cc43/codex-skill/SKILL.md; cli-anything-plugin/guides/

## Links

- part of [CLI-Anything](../repo/hkuds--cli-anything.md) (`repo:hkuds/cli-anything`): method:wrap-a-gui-app-as-an-agent-native-cli-harness expected_artifact names 'cli anything'
- uses [blender](../tool/blender.md) (`tool:blender`): read in hkuds/cli-anything at 34f519533bc1: CONTRIBUTING.md names 'blender'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in hkuds/cli-anything at 34f519533bc1: README.md names 'ffmpeg'

## Linked from

- [CLI harness tests: synthetic unit tier plus real-backend e2e tier](../verifier/cli-harness-unit-plus-real-backend-e2e-tests.md) (`verifier:cli-harness-unit-plus-real-backend-e2e-tests`) verifies this
- [Task-registry eval runner for a tool harness](../verifier/task-registry-eval-runner-for-a-tool-harness.md) (`verifier:task-registry-eval-runner-for-a-tool-harness`) verifies this
