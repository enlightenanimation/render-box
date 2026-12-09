# Engine-native gameplay tests per generated mechanic

Verifier · `verifier:engine-native-mechanic-tests`

Each generated mechanic ships tests in its own engine's harness (Playwright for three.js, UE automation, Unity test assemblies, Godot scenes) that the pipeline runs as the authority.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/engine_adapters/
- Also called: gameplay tests, playwright game test, ue automation tests

## Links

- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`)
- requires [godot](../tool/godot.md) (`tool:godot`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
- requires [Unity](../tool/unity.md) (`tool:unity`)
- requires [Unreal Engine](../tool/unreal-engine.md) (`tool:unreal-engine`)

## Linked from

- [Generate engine code from a task packet, then repair from structured failures](../method/generate-engine-code-from-a-task-packet-then-repair-from-structured-failures.md) (`method:generate-engine-code-from-a-task-packet-then-repair-from-structured-failures`) verifies this
