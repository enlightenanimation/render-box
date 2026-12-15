# Place J and L cuts at pauses

Method · `method:place-j-and-l-cuts-at-pauses`

Offset sound from picture where a conversation flows across a cut: the next voice leads in about 0.25 s (J) or a line carries 0.5-1 s over the listener (L), each moved edge inside a pause; keep cuts straight on jump cuts and hard beats.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/split-edits/SKILL.md
- First published 2026-08-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/iterative-computer/powermove)
- Also called: audio lead, j cut, l cut, split edit

## When to use

Cuts between two speakers, into a reaction, or out of b-roll feel abrupt.

## Decide

Use split edits between people and into reactions; keep straight cuts for jump cuts within one head and for punchlines or reveals.

## Inputs

Edit with separable audio and word timing.

## Method

Separate the clip audio onto its own layer; trim it to lead (~0.25 s, 6-8 frames) or trail (0.5-1 s) its picture; place each edge in a pause, never inside a word; use sparingly.

## Expected artifact

Joins where voices lead or trail picture naturally.

## Check

Review: no word cut at the moved edges; count split edits versus joins.

## Failure clue

Split edges landing mid-word; every join offset.

## Provenance

https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/apps/native/crates/agents/skills/split-edits/SKILL.md

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`): method:place-j-and-l-cuts-at-pauses provenance names 'iterative computer powermove'
