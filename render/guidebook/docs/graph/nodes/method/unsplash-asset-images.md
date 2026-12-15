# Pick Unsplash images at the right ratio

Method · `method:unsplash-asset-images`

Choose Unsplash photos for avatars, portraits, backgrounds and wallpapers and deliver page URLs plus resizing instructions for common ratios.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/unsplash-asset-images/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: stock photo ratios, unsplash

## When to use

A design needs real photos at specific ratios.

## Decide

Avoid Unsplash+ unless asked; prefer calm backgrounds behind text.

## Inputs

Image needs and target ratios (1:1, 4:5, 3:4, 16:9, 9:16).

## Method

Search, pick candidates, output canonical page URL and a sized image URL with crop parameters per ratio.

## Expected artifact

A list of image URLs with ratio-specific variants.

## Check

URLs open the intended photo at the requested size.

## Failure clue

Busy or licence-restricted images.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/media/unsplash-asset-images/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:unsplash-asset-images provenance names 'mengto skills'
