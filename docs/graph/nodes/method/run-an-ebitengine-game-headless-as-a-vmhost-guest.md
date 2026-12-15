# Run an Ebitengine game headless as a vmhost guest

Method · `method:run-an-ebitengine-game-headless-as-a-vmhost-guest`

Drive an unmodified Ebitengine app from a hidden host program: the guest forwards draw commands over a socket, the host steps ticks faster than real time, injects input, reads frames back as pixels and captures per-player PCM.

- Source: https://github.com/hajimehoshi/ebiten/blob/35c627a775c9e92c6ed78a579e494e83fb03a9e0/skills/run-ebitengine-app-headless/SKILL.md
- First published 2013-06-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/hajimehoshi/ebiten)
- Also called: ebiten headless, golden image test ebitengine, inject input game test, vmhost

## When to use

You need a screenshot, a golden-image check, an input-dependent repro or an audio assertion of a desktop Ebitengine game without a window.

## Decide

Use the vmhost host/guest split; plain Go tests are enough when no rendering is involved; not for web or mobile targets.

## Inputs

The game package, a host driver template, an input script, the tick count, the screen size.

## Method

Build the game with the vmguest build tag so it reads its endpoint from an environment variable. Start a host that is itself an invisible Ebitengine game, listening on a unix or tcp endpoint. Advance the guest a fixed number of ticks, inject keys, mouse, touch or gamepad events between steps, composite and read back the frame, and dump it as PNG or compare against a golden. Observe audio as raw PCM per player for sample rate and volume checks.

## Expected artifact

PNG frames at chosen ticks and pass/fail assertions on pixels or audio.

## Check

Same input script and tick count yield byte-identical frames across runs; expected sound appears in the PCM capture.

## Failure clue

Guest opens a real window (tag or endpoint missing) or frames drift between runs because time, not ticks, drives the game.

## Provenance

hajimehoshi/ebiten skills/run-ebitengine-app-headless/SKILL.md (verified against commit 7de1780bd)

## Links

- part of [Ebitengine](../repo/hajimehoshi--ebiten.md) (`repo:hajimehoshi/ebiten`): method:run-an-ebitengine-game-headless-as-a-vmhost-guest summary names 'ebitengine'
- requires [Ebitengine](../tool/ebitengine.md) (`tool:ebitengine`): method:run-an-ebitengine-game-headless-as-a-vmhost-guest method names 'ebitengine'
