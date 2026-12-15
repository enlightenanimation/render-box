# Write code comments for two readers by item visibility

Method · `method:write-code-comments-for-two-readers-by-item-visibility`

Public items are documented for the library user (what it is for, when to use, what to pass); private items for the maintainer (purpose, why built this way, what it costs); neither repeats what the code says.

- Source: https://github.com/splashdust/bevy_voxel_world/blob/f64d98616f0660cae1ef6aaac5def74254b2be61/.claude/skills/comment-writing/SKILL.md
- First published 2023-10-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/splashdust/bevy_voxel_world)
- Also called: agent written comments, comment style, doc comments
- 'agent written comments' also names, in rank order: `method:trim-chain-of-thought-leakage-from-committed-prose`

## When to use

An agent writes or reviews code comments.

## Decide

Pick the reader by visibility; state purpose, reasoning and cost, not line-by-line behaviour.

## Inputs

Diff with comments, item visibility.

## Method

For each comment decide the reader from visibility. Say what the item returns or decides, why the obvious alternative fails (in present tense), and what its cost grows with. Leave out planning history and measured timings.

## Expected artifact

Comments a stranger can act on.

## Check

Review the diff: each comment states purpose or reason, none narrates code.

## Failure clue

Comments that refer to plans the reader never saw.

## Provenance

splashdust/bevy_voxel_world .claude/skills/comment-writing/SKILL.md

## Links

- part of [bevy_voxel_world](../repo/splashdust--bevy_voxel_world.md) (`repo:splashdust/bevy_voxel_world`): method:write-code-comments-for-two-readers-by-item-visibility provenance names 'splashdust bevy voxel world'
