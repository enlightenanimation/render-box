# Render eyewear and lens distortion in first person

Method · `method:render-eyewear-and-lens-distortion`

Model glasses as a held object with two apertures and separately shaped lens surfaces, and tune the refraction against a straight background line as the lenses seat.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/render-eyewear-and-lens-distortion/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: glasses pov, lens refraction

## When to use

Putting on glasses should visibly change the view through the lenses.

## Decide

Small bend near the rim, quiet centre; settle the bend as the lens seats.

## Inputs

Frame geometry, lens profiles, a straight reference line in the background.

## Method

Build bridge, hinges, rims and temples; shape front and back lens surfaces; refract the background; tune against a mullion; keep brightness to see the edge.

## Expected artifact

First-person lens distortion shot.

## Check

A straight background line bends plausibly near the rim and stays straight at the centre.

## Failure clue

Uniform fisheye across the whole lens.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/render-eyewear-and-lens-distortion/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:render-eyewear-and-lens-distortion provenance names 'mengto skills'
