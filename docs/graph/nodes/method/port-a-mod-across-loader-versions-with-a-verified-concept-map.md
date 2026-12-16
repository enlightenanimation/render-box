# Port a mod across loader versions with a verified concept map

Method · `method:port-a-mod-across-loader-versions-with-a-verified-concept-map`

Move an old mod to a newer game version or loader while keeping behaviour and values, using a table that maps each old concept to its new form, with each row checked by an in-game test or screenshot.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.claude/skills/port-a-mod/references/minecraft-1-7-10-forge-to-1-20-fabric.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: forge to fabric, minecraft port, mod migration, port a mod

## When to use

A mod exists for an old version or loader and must run on a newer one unchanged in behaviour.

## Decide

Translate concept by concept and record values; never redesign during a port.

## Inputs

Old mod source or decompile, target version and loader.

## Method

Inventory features and values; map each old API concept to the new one using a reproduced table; port in small slices; verify each slice by an automated game test or a client screenshot; keep quirks the users rely on.

## Expected artifact

Ported mod plus a concept map with a check per row.

## Check

Every row has a passing test or screenshot; numeric values match the original.

## Failure clue

Silent value changes; registries in a different order breaking ids.

## Provenance

rehan-remade/universal-modder .agents/skills/port-a-mod/SKILL.md, references/minecraft-1-7-10-forge-to-1-20-fabric.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:port-a-mod-across-loader-versions-with-a-verified-concept-map provenance names 'rehan remade universal modder'
