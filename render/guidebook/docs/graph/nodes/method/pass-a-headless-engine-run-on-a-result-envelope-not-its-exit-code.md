# Pass a headless engine run on a result envelope plus a log scan

Method · `method:pass-a-headless-engine-run-on-a-result-envelope-not-its-exit-code`

When an agent drives a game engine or DCC headless, pass a step only on a machine-readable result envelope the script prints plus a scan of the console log, because scripts with parse errors can exit 0 and editor panels miss errors.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/game-engines/godot/scenario-godot-expert/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/scenario-labs/skills)
- Also called: agent result envelope, engine exit code lies, headless godot check

## When to use

Any headless engine job run by an agent (import, script, export, test).

## Decide

Trust the process's own console output and a printed envelope, never the exit code alone or an editor output panel scraped through MCP.

## Inputs

Engine binary, job script, budget for the stage.

## Method

Set the stage budget; run the binary headless with the job script; have the script print one structured result line; capture stdout/stderr; fail on a missing envelope or any error pattern in the log; look at a rendered screenshot before advancing.

## Expected artifact

A passing envelope, a clean log and a screenshot for the stage.

## Check

Envelope present with ok status and zero error lines in the log.

## Failure clue

Run reported success with exit 0 while the log shows a parse error and no envelope.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/skills/game-engines/godot/scenario-godot-expert/SKILL.md

## Links

- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`): method:pass-a-headless-engine-run-on-a-result-envelope-not-its-exit-code provenance names 'scenario labs skills'
- uses [godot](../tool/godot.md) (`tool:godot`): method:pass-a-headless-engine-run-on-a-result-envelope-not-its-exit-code provenance names 'godot'
