# Keep a loader animating while the main thread is blocked

Method · `method:fire-paper-loader`

Draw a GLSL burning-paper ring loader in a Worker on an OffscreenCanvas started from the head, with guarded fallback to the main thread, parallel shader compile, a damped progress spring and a clean hand-off fade.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/fire-paper-loader/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: offscreencanvas loader, worker webgl

## When to use

A heavy page build would freeze a normal loader animation.

## Decide

Render the loader off the main thread; guard every capability and fall back with the same code.

## Inputs

Shader programs, Worker, OffscreenCanvas, real progress signal.

## Method

Start worker from head; transfer canvas; link both programs before querying status; drive displayed progress by a critically damped spring toward max(real progress, creep); run evenly into the hand-off; fade to the page.

## Expected artifact

A worker-driven loader.

## Check

Loader keeps animating while the main thread is blocked; fallback path works when OffscreenCanvas is missing.

## Failure clue

Frozen frames during build; progress running backwards.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/fire-paper-loader/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:fire-paper-loader provenance names 'mengto skills'
