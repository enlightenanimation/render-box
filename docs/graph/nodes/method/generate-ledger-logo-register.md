# Generate a fictional logo family on one sheet and extract it

Method · `method:generate-ledger-logo-register`

Design a family of original fictional wordmarks on one image-model contact sheet, check spellings letter by letter against a manifest, extract transparent marks, and present them as an indexed register sized by ink shape.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/generate-ledger-logo-register/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: fictional logos, logo sheet

## When to use

A page needs a believable set of fictional partner or studio logos.

## Decide

Use fictional names only; replace misspelled cells individually.

## Inputs

Name manifest, image model, extraction script.

## Method

Prompt one sheet with distinct type constructions; read every name against the manifest; regenerate bad cells; crop and key out backgrounds; size marks by ink area into one optical band; list with index, name and discipline.

## Expected artifact

Transparent logo files and a register layout.

## Check

Letter-by-letter spelling check against the manifest; grid boundary and counter check.

## Failure clue

Misspelled marks; logos sized by bounding box not ink.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/generate-ledger-logo-register/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:generate-ledger-logo-register provenance names 'mengto skills'
- uses [Seedream](../model/seedream.md) (`model:seedream`): read in mengto/skills at 6f5ed48224e2: agent-skills/web-design/generate-ledger-logo-register/demo/index.html names 'seedream'
