# Optimise web animations: pause offscreen work and release resources

Method · `method:optimize-web-animations`

Measure the page first, then gate every animation loop on visibility (IntersectionObserver, page visibility), resume correctly, and clean up timers, listeners, observers and GPU resources on unmount to stop long-session slowdowns.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/optimize-web-animations/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: animation performance, memory leak, pause offscreen, requestAnimationFrame
- 'animation performance' also names, in rank order: `method:animate-only-composite-properties-within-frame-budget`

## When to use

Janky scrolling, CPU or GPU drain, or pages that slow the machine over time.

## Decide

Keep the motion; stop invisible work and leaks.

## Inputs

Page source with CSS keyframes, rAF loops, GSAP, three.js or physics effects.

## Method

Profile the real page; inventory loops, timers, listeners and observers; gate rAF loops directly on in-view state; pause CSS animations offscreen; dispose renderers and geometries on unmount; re-profile.

## Expected artifact

Patched components and before/after profile numbers.

## Check

Profiles show idle CPU near zero when effects are offscreen; heap stable over a long session; no console errors on a fresh tab.

## Failure clue

Animations not resuming when scrolled back, heap growing across route changes.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/codex/optimize-web-animations/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:optimize-web-animations provenance names 'mengto skills'
