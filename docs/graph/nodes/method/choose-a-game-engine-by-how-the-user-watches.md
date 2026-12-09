# Choose a game engine by how the user watches

Method · `method:choose-a-game-engine-by-how-the-user-watches`

Pick between Godot C#, GDScript, Bevy, Babylon.js, three.js and HTML by what the user holds at the end and how they watch progress, then follow that engine's guide for headless capture and silent-failure traps.

- Source: https://github.com/htdt/godogen
- Also called: engine choice, godot vs threejs, headless capture

## When to use

Starting a game or engine-rendered video with an agent.

## Decide

Remote or phone-steered work favours browser engines (refreshable URL); long unattended runs favour Godot C#; text-heavy 2D favours HTML; installed toolchains tip close calls.

## Inputs

The brief, the user's setup, installed toolchains.

## Method

Ask or infer how the user will watch; choose; read the engine guide; set up current versions; build; capture headless screenshots and video for review.

## Expected artifact

A project skeleton on the chosen engine with a capture recipe.

## Check

Headless capture produces non-blank frames.

## Failure clue

Switching engine late (a rewrite); desktop engines on a headless box with no video capture.

## Provenance

https://github.com/htdt/godogen (skills/engine-guide/SKILL.md)

## Links

- part of [godogen](../repo/htdt--godogen.md) (`repo:htdt/godogen`)
- requires [godot](../tool/godot.md) (`tool:godot`)
- requires [three](../tool/three.md) (`tool:three`)
