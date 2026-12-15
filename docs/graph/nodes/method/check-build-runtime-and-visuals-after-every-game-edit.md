# Check build, runtime and visuals after every game edit

Method · `method:check-build-runtime-and-visuals-after-every-game-edit`

After each agent code change to a browser game, run build, runtime, gameplay, architecture and screenshot checks, and feed failures back for automatic fixes.

- Source: https://github.com/coplaydev/unity-mcp/blob/19b66ecef4ac3a9be22a7a62ea21accb975c39e7/.claude/skills/unity-mcp-skill/references/workflows.md
- First published 2025-03-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/CoplayDev/unity-mcp)

## When to use

An agent iterates on a Phaser or three.js game.

## Decide

Gate every change, not only the final build.

## Inputs

Game project, headless browser, scripted inputs, reference screenshots.

## Method

Build; launch headless; run scripted play for a few seconds; capture frames; check console errors, reachable states and visual sanity; return failures to the agent.

## Expected artifact

Per-change check report with frames.

## Check

All checks green before the next change starts.

## Failure clue

Errors that only appear after input or after several seconds of play.

## Provenance

repo:playableintelligence/game-creator; saved reference

## Links

- part of [unity-mcp](../repo/coplaydev--unity-mcp.md) (`repo:coplaydev/unity-mcp`): graph-locators.json: definition read in coplaydev/unity-mcp at 19b66ecef4ac3a9be22a7a62ea21accb975c39e7, .claude/skills/unity-mcp-skill/references/workflows.md
- uses [game-creator](../repo/playableintelligence--game-creator.md) (`repo:playableintelligence/game-creator`): method:check-build-runtime-and-visuals-after-every-game-edit provenance names 'playableintelligence game creator'

## Linked from

- [Generate engine code from a task packet, then repair from structured failures](generate-engine-code-from-a-task-packet-then-repair-from-structured-failures.md) (`method:generate-engine-code-from-a-task-packet-then-repair-from-structured-failures`) alternative to this
- [Close a visible change only after launching into its scene and reading a screenshot](launch-into-the-touched-scene-capture-and-read-the-screenshot.md) (`method:launch-into-the-touched-scene-capture-and-read-the-screenshot`) alternative to this
