# Lead a game build through an agent team with reviewer gates

Method · `method:lead-a-game-build-through-an-agent-team-with-reviewer-gates`

An orchestrator plans a multi-stage game build, delegates to persistent teammates (designer, artist, programmer, player, reviewer) and supervises through task state and hooks instead of implementing itself.

- Source: https://github.com/tettethu/vibegame/blob/bbfbe80789c2dc777ce3c397138ebfa39c1273e8/src/skills/vibegame-build/SKILL.md
- First published 2026-08-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/tettethu/VibeGame)
- Also called: agent team game dev, orchestrator teammates, vibegame team

## When to use

A game must be built or reworked over hours by several agents.

## Decide

The lead plans and supervises; teammates implement; a reviewer gate closes each stage; edits to an existing game reuse the same build flow after a baseline commit.

## Inputs

User request captured verbatim to goal.md; GDD; module and skeleton catalogues; engine spec.

## Method

1. Capture the verbatim goal. 2. Explore codebase, module catalogue and genre skeletons in parallel. 3. Have the designer fill mechanics gaps in the GDD before splitting tasks. 4. Split into stages with contracts per pattern; delegate. 5. Teammates self-test and hand evidence; reviewer gates each stage. 6. For a rework, record the static check and commit a baseline first, then fold companion changes (controls, animation, collision, UI) into one plan.

## Expected artifact

A playable game plus task records, evidence folders and an updated GDD.

## Check

Run each topic's regression test.sh against the live runtime and read screenshots and snapshots.

## Failure clue

Lead starts implementing; a native goal loop wakes the lead while teammates work; mechanics changed without their controls or feedback.

## Provenance

tettethu/VibeGame src/skills/vibegame-build, vibegame-edit, vibegame-start, src/.claude/settings.json

## Links

- part of [VibeGame](../repo/tettethu--vibegame.md) (`repo:tettethu/vibegame`): method:lead-a-game-build-through-an-agent-team-with-reviewer-gates provenance names 'tettethu vibegame'
