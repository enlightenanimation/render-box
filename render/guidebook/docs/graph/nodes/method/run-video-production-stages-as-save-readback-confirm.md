# Run video production stages as save, read back, confirm

Method · `method:run-video-production-stages-as-save-readback-confirm`

Produce a story video in stages (script, assets, storyboard, frames, clips); each stage reads only confirmed inputs, saves its result to the project canvas, reads it back to check, shows it, and waits for the user; a chat summary never stands in for a saved result and a started task is not a finished media file.

- Source: https://github.com/hbai-ltd/toonflow-app/blob/4c38a988cf15864603b322baa1cf23be2e4f1bad/packages/skills/v118workflow/SKILL.md
- First published 2026-01-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/HBAI-Ltd/Toonflow-app)
- Also called: novel to video pipeline, staged video production agent, toonflow workflow

## When to use

An agent turns an idea, novel or script into a short drama or animation for a non-expert user.

## Decide

Classify the input (task, idea, novel, script) first; lock style as one fixed text block; guide with options and examples rather than open questions.

## Inputs

User idea or text, confirmed style block, available image and video models.

## Method

For each stage: read confirmed inputs; do the stage; save to the designated canvas; read back and check; present; wait for confirmation; write text storyboards by beats with subject, visible action, shot size, motion, sound and duration, separating user facts, additions and open items.

## Expected artifact

Script, asset and per-episode canvases with confirmed nodes and media.

## Check

Read-back matches what was presented; media nodes hold finished files.

## Failure clue

Claiming images or clips exist after only starting a job; guessing missing story facts as fact.

## Provenance

hbai-ltd/toonflow-app packages/skills/workflow/SKILL.md, v118workflow/SKILL.md, teams/storyboardTeam/skills/storyboard/SKILL.md

## Links

- part of [Toonflow](../repo/hbai-ltd--toonflow-app.md) (`repo:hbai-ltd/toonflow-app`): method:run-video-production-stages-as-save-readback-confirm provenance names 'hbai ltd toonflow app'
