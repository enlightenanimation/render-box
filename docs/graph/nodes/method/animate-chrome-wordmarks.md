# Animate a liquid-chrome wordmark with shaders

Method · `method:animate-chrome-wordmarks`

Grow a supplied transparent wordmark from beads of metal, blend a ribbon distance field into the rounded letter field, settle onto the exact lettering and hold readable; add wet beads by refracting a dry chrome pass.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/animate-chrome-wordmarks/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: chrome logo, liquid metal wordmark, sdf logo animation

## When to use

A logo end card or game trailer needs a retro liquid-chrome reveal.

## Decide

The supplied lettering is the final silhouette; secondary type fades in as its own layer.

## Inputs

Transparent wordmark, its signed distance field, a timeline of beats.

## Method

Build distance field from the alpha; animate pools merging and counters opening; blend ribbon distance into letters then onto the exact field; render dry chrome then add anchored droplets via a height field refraction; time subtitle and highlights.

## Expected artifact

A chrome wordmark animation ending on an exact readable hold.

## Check

Compare the final mark to the source alpha; inspect a bead before merging, first counter opening, and a mobile-size still.

## Failure clue

Final lettering drifting from the source; dirty transparent edges over light backgrounds.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/procedural-film/animate-chrome-wordmarks/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:animate-chrome-wordmarks provenance names 'mengto skills'
