# Recon an installed game before writing mod code

Method · `method:recon-an-installed-game-before-writing-mod-code`

Before modding, identify where the game is installed, its engine and version, managed or native code, anti-cheat, existing loaders, save and config folders and the community's route, then pick the engine-specific route from a reference table.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/game-recon/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: engine identification, game modding, mod loader, mod recon

## When to use

Someone wants a mod for a PC game they own and the route is unknown.

## Decide

Choose the route by engine fingerprint (Unity Mono vs IL2CPP, Unreal pak, .NET XNA, Godot pck, Source vpk, native) and refuse online/anti-cheat targets.

## Inputs

Install path, executable and data files.

## Method

Scan the install for fingerprints and version; check compatibility (OS, CPU, Proton/Wine); read the engine reference for that engine: identify, content-only routes, code routes, tools. Check safety rules (online games, saves backup). Search field notes for the same game and version before starting.

## Expected artifact

A recon note naming engine, version, route and risks.

## Check

The chosen loader loads a no-op mod in the real game.

## Failure clue

Guessing the engine from the store page; modding an online title with anti-cheat.

## Provenance

rehan-remade/universal-modder .agents/skills/game-recon/SKILL.md, mod-any-game/SKILL.md, .claude/skills/mod-any-game/references/engines/*.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:recon-an-installed-game-before-writing-mod-code provenance names 'rehan remade universal modder'
