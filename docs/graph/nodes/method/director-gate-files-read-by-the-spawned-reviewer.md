# Keep review-gate prompts in files the spawned reviewer reads

Method · `method:director-gate-files-read-by-the-spawned-reviewer`

Store each director or lead review gate (trigger, context fields, prompt, verdict words) in its own file; the calling skill passes only the path and the named context, and the reviewer agent reads the gate in its own context.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/director-gates.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: director gates, gate id, review gate index

## When to use

Many skills need the same sign-off review (art, technical, scope, QA) and inline copies of the prompt drift apart.

## Decide

One file per gate ID with a fixed verdict vocabulary; the parent session never loads the gate text.

## Inputs

Gate ID, the context fields that gate lists, the artifact under review.

## Method

1. Keep an index of gate IDs by owning agent prefix. 2. Each gate file states trigger, context to pass, prompt and allowed verdicts. 3. The skill spawns the director with the file path and only the listed context. 4. The director returns a verdict word plus reasons. 5. The skill branches on the verdict.

## Expected artifact

A verdict (approve / concerns / reject style) from the named director, recorded against the artifact.

## Check

Grep skills for inline gate prompts: none should duplicate a gate file; every spawn names a gate path.

## Failure clue

Two skills disagree on what a gate checks: a prompt was copied inline.

## Provenance

donchitos/claude-code-game-studios .claude/docs/director-gates.md and director-gates/*.md

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:director-gate-files-read-by-the-spawned-reviewer provenance names 'donchitos claude code game studios'
