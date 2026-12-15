# Reveal dither and ASCII ink under the pointer

Method · `method:dither-ascii-ink-hover`

Intersect a small fixed repeating ink plate with a soft pointer-centred CSS mask aperture so marks read as print already present, with one diagonal inspection pass on entry.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/dither-ascii-ink-hover/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: dither hover

## When to use

An illustration wants a printed, holographic inspection hover.

## Decide

Keep the plate fixed and move only the aperture.

## Inputs

Illustration, dither/ASCII plate, CSS masks.

## Method

Build plate; build radial aperture mask; intersect masks; run one 1.3-1.55 s diagonal pass on entry; clear on exit.

## Expected artifact

A CSS mask hover effect.

## Check

Marks stay registered while the aperture moves.

## Failure clue

Plate moving with the pointer (reads as sticker).

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/dither-ascii-ink-hover/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:dither-ascii-ink-hover provenance names 'mengto skills'
