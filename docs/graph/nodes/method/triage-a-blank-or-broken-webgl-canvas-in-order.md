# Triage a blank or broken WebGL canvas in order

Method · `method:triage-a-blank-or-broken-webgl-canvas-in-order`

Fixed triage order for three.js failures: reproduce with the same command and URL, capture console and network, confirm the right build serves the port, then walk canvas, buffer size, context, single loop, camera, objects, material visibility, lights.

- Source: https://github.com/majidmanzarpour/threejs-game-skills/blob/04a71a7ceac0e144a7977f9e60df1cb7520bf5b4/skills/threejs-debug-profiler/references/debug-playbook.md
- First published 2026-06-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/majidmanzarpour/threejs-game-skills)
- Also called: blank canvas, three.js debugging, webgl black screen

## When to use

A three.js page shows a blank or wrong canvas, or assets, audio or input fail.

## Decide

Find the owning module before fixing; check cheap structural causes before shaders.

## Inputs

The failing URL and command, browser console and network logs.

## Method

Reproduce; capture errors; check canvas in DOM with non-zero CSS and buffer size at expected DPR; context created; exactly one render loop; camera aspect, near/far and aim; objects at expected transforms and scale; opacity, transparency, side, depth, colour space and fog; lights; then fix in the owner and retest the same path.

## Expected artifact

A fix in the owning module and a retest of the exact path.

## Check

The original reproduction now renders.

## Failure clue

Fixing symptoms in another module; testing against a stale server on the same port.

## Provenance

https://github.com/majidmanzarpour/threejs-game-skills (threejs-debug-profiler/references/debug-playbook.md)

## Links

- part of [threejs-game-skills](../repo/majidmanzarpour--threejs-game-skills.md) (`repo:majidmanzarpour/threejs-game-skills`): method:triage-a-blank-or-broken-webgl-canvas-in-order provenance names 'majidmanzarpour threejs game skills'
- uses [three](../tool/three.md) (`tool:three`): method:triage-a-blank-or-broken-webgl-canvas-in-order summary names 'three'
