# Truthful rigged actor packages with a validated manifest

Method · `method:build-rigged-game-assets`

Build each character or monster as one package (model, skeleton, animation library, sockets, collision contract, separate equipment, optimised runtime files, catalog media, moveset inspector) declared in a manifest that a validator checks before and after building.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-rigged-game-assets/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: asset manifest, moveset inspector, rigged game assets
- 'asset manifest' also names, in rank order: `verifier:export-round-trip-reimport-report`

## When to use

Generating or importing FBX/GLB game actors with equipment and movesets.

## Decide

Classify actor as character or monster; keep equipment separate; mark claims verified only after evidence.

## Inputs

Source image or model, loader, skeleton conventions, budgets.

## Method

Inspect repo truth; write the manifest; run the validator; build model, rig and clips; split gear; optimise runtime files; render catalog media; add an inspector; rerun validator with shipped-file and verified checks.

## Expected artifact

Actor package with manifest and inspector route.

## Check

Manifest validator passes with shipped files and verified flags; asset tests, build and lint pass.

## Failure clue

Equipment baked into the body, manifest claiming unverified clips.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/game-development/build-rigged-game-assets/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:build-rigged-game-assets provenance names 'mengto skills'

## Linked from

- [Game asset manifest validator](../verifier/game-asset-manifest-validator.md) (`verifier:game-asset-manifest-validator`) verifies this
