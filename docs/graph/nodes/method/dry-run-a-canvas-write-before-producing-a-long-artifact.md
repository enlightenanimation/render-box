# Dry-run a canvas write before producing a long artifact

Method · `method:dry-run-a-canvas-write-before-producing-a-long-artifact`

Before spending effort on a film or large asset that must be placed in a host canvas, make a tiny dry-run insertion against the real target and placement flags so permission or target errors surface first.

- Source: https://github.com/zhongerxin/cowart/blob/38bdafeff47374ddbc11b12bddbc4f1f4cf14587/skills/cowart-film-gen/SKILL.md
- First published 2026-06-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/zhongerxin/Cowart)
- Also called: Cowart film gen, dry run placement, preflight write

## When to use

An agent will produce a long output and write it through a tool that may refuse.

## Decide

Validate the exact target first; if refused, stop and report rather than finding another write path.

## Inputs

Target ids, size, placement flags, a minimal stub document.

## Method

Call the insertion tool with dryRun and the stub using the real arguments; on success produce the full HTML film (seekable, sound synced) and insert it; on refusal keep the produced work in an allowed folder and report the original error.

## Expected artifact

The final artifact placed in the canvas holder at its declared size.

## Check

Dry run succeeds before production starts; final insert uses the same arguments.

## Failure clue

A finished film that cannot be placed because the target or permission was wrong.

## Provenance

Cowart skills/cowart-film-gen/SKILL.md

## Links

- part of [Cowart](../repo/zhongerxin--cowart.md) (`repo:zhongerxin/cowart`): method:dry-run-a-canvas-write-before-producing-a-long-artifact provenance names 'cowart'
