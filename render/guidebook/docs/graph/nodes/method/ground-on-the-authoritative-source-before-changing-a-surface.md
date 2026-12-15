# Ground on the authoritative source before changing a surface

Method · `method:ground-on-the-authoritative-source-before-changing-a-surface`

Before searching or editing, locate which source is the truth for the surface (code, schema, migration, current doc) and reconcile sources that disagree instead of taking the first hit.

- Source: https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/grounding/SKILL.md
- First published 2021-02-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/gridaco/grida)
- Also called: grounding, reconcile docs and code, source of truth

## When to use

A doc, memory or older file disagrees with current code, or several definitions exist.

## Decide

Follow the source-of-truth order; current code and schema beat docs and memory.

## Inputs

Search tools, docs index.

## Method

Name the surface; find every definition; rank by the hierarchy; check that the winner is current; note and fix stale sources.

## Expected artifact

A short grounding note naming the authoritative source.

## Check

The change matches the authoritative definition.

## Failure clue

An edit follows an archived doc.

## Provenance

https://github.com/gridaco/grida/blob/fb79534ce451bb954a3dcc30d11eae1cc7a2bc44/.agents/skills/grounding/SKILL.md

## Links

- part of [grida](../repo/gridaco--grida.md) (`repo:gridaco/grida`): method:ground-on-the-authoritative-source-before-changing-a-surface provenance names 'gridaco grida'
