# Run a game-building agent from an append-only event log

Method · `method:run-a-game-building-agent-from-an-append-only-event-log`

The in-app agent's state is an append-only log of everything said, done, seen and changed; its prompt is rebuilt from the log each round, it works pinned to one game folder.

- Source: https://github.com/genex-games/genex-desktop/blob/5a10fa89267e1995404c021d0c4121cd12c4ad64/src/harness-seed/prompts/identity.md
- First published 2026-10-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/genex-games/genex-desktop)
- Also called: append-only state, event log agent, game studio agent

## When to use

Building a long-running agent that edits a project with a user and must survive interruption.

## Decide

Recover from the saved log after interruption instead of replaying unfinished work; be honest about what was and was not checked.

## Inputs

Game folder, event log, preview tools (reload, press keys, look, click, screenshot, console log).

## Method

Rebuild the prompt from the log each round; act in the pinned folder; look at the user's stills in place; use only licensed assets; verify in the preview with input and screenshots; for a harness defect write a reproducing incident row, see it fail, fix, run the harness gate.

## Expected artifact

A game folder whose index.html runs in the preview, and a complete event log.

## Check

The preview loads with the screenshot flag and shows the change; the incident row passes after the fix.

## Failure clue

Claiming success without checking the preview; copying references into the project.

## Provenance

genex-games/genex-desktop src/harness-seed/prompts/*.md, src/game-template/CLAUDE.md, .agents/skills/harness-incident-fix/SKILL.md

## Links

- part of [Genex Desktop](../repo/genex-games--genex-desktop.md) (`repo:genex-games/genex-desktop`): method:run-a-game-building-agent-from-an-append-only-event-log provenance names 'genex games genex desktop'
