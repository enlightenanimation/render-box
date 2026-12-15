# Generate engine code from a task packet, then repair from structured failures

Method · `method:generate-engine-code-from-a-task-packet-then-repair-from-structured-failures`

An outer agent writes game mechanic or UI code inside a packet's write boundary; the pipeline alone builds and tests; repairs take structured failures and make the smallest fix.

- Source: https://github.com/OpenDCAI/GameFactory-3A/blob/7a066e580d9d801379b317933861e9de53c3af03/agent_skills/code_gen/mechanic/prompts/system.md
- First published 2026-07-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/OpenDCAI/GameFactory-3A)
- Also called: generate repair loop, mechanic generation, task packet prompt

## When to use

Agents generate gameplay or UI code for one engine and the result must pass engine-native tests.

## Decide

Split generation, execution and judgement: the agent never runs authoritative builds or declares results; examples teach structure, never the base game.

## Inputs

task packet (requirement, acceptance criteria, asset and motion descriptors, write boundary, read-only paths), engine id, reference roots, repair attempt counter

## Method

System prompt fixes roles and boundaries; task prompt fills the packet template and asks for the smallest set of reference files; the agent publishes a public runtime adapter, a contract JSON and a context-used manifest; the pipeline builds and tests; on failure a repair prompt passes attempt N of M, the structured failures and the previous result, and asks for the minimal coherent fix while preserving workspace, contracts and provenance.

## Expected artifact

mechanic/UI source, engine-native tests, mechanic_contract.json, context_used.json, repair report

## Check

Pipeline-run engine tests pass within the repair budget.

## Failure clue

Agent copying an example's gameplay; repairs rewriting unrelated behaviour; agent declaring success itself.

## Provenance

https://github.com/OpenDCAI/GameFactory-3A@7a066e580d9d agent_skills/code_gen/mechanic/prompts/

## Links

- alternative to [Check build, runtime and visuals after every game edit](check-build-runtime-and-visuals-after-every-game-edit.md) (`method:check-build-runtime-and-visuals-after-every-game-edit`): both loop code edits against build and runtime checks
- part of [GameFactory-3A](../repo/opendcai--gamefactory-3a.md) (`repo:opendcai/gamefactory-3a`): method:generate-engine-code-from-a-task-packet-then-repair-from-structured-failures provenance names 'opendcai gamefactory 3a'
- verifies [Engine-native gameplay tests per generated mechanic](../verifier/engine-native-mechanic-tests.md) (`verifier:engine-native-mechanic-tests`): read in opendcai/gamefactory-3a at 7a066e580d9d: agent_skills/code_gen/mechanic/prompts/repair.md
