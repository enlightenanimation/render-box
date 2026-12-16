# Paint ink on a drawing as it scrolls into view

Method · `method:paint-ink-on-scroll`

Give each inked pixel an arrival time following a subject-specific brush path with stable grain on the advancing edge, revealing outlines first, then fine marks, then the dry impression.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/paint-ink-on-scroll/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: ink reveal on scroll

## When to use

A transparent background drawing (map, architecture, illustration) should paint itself on entry.

## Decide

Order follows how a person would draw the subject.

## Inputs

Transparent drawing, a sketched drawing order in normalised coordinates.

## Method

Sketch the path; bake per-pixel arrival times along it; add grain-varied edge; reveal outlines, fine marks, then dry ink; trigger on first entry.

## Expected artifact

An ink-on-scroll reveal.

## Check

Test slow entry, fast jump past, reverse scroll, mid-animation resize; finished linework equals the original.

## Failure clue

Sudden rectangular reveal edges (path needs more points).

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/paint-ink-on-scroll/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:paint-ink-on-scroll provenance names 'mengto skills'
