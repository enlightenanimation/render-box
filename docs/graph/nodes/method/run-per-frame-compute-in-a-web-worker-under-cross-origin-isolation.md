# Run per-frame compute in a Web Worker under cross-origin isolation

Method · `method:run-per-frame-compute-in-a-web-worker-under-cross-origin-isolation`

For simulations, particles or fractals in one HTML file, move per-frame compute into a Web Worker, share state through SharedArrayBuffer when the page is cross-origin isolated, and keep the main thread for canvas or WebGL2 drawing at 60 fps.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/design-templates/worker-visualizer/SKILL.md
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: sharedarraybuffer, web worker simulation, webgl2 experience

## When to use

A generated real-time visual stutters because physics or data work runs on the main thread.

## Decide

Use a worker and shared memory only when the host serves the page cross-origin isolated; fall back to message passing otherwise.

## Inputs

Simulation step function, renderer.

## Method

1) Put the step function in an inline worker. 2) Allocate a SharedArrayBuffer for state when crossOriginIsolated is true. 3) Worker steps; main thread reads and draws each animation frame. 4) Prefer WebGL2 and fall back to WebGL.

## Expected artifact

A self-contained index.html with a worker-driven visual.

## Check

Main-thread frame time stays under 16 ms while the simulation runs; crossOriginIsolated is true in the preview.

## Failure clue

SharedArrayBuffer undefined because headers are missing; visual freezes when the worker lags.

## Provenance

nexu-io/open-design design-templates/worker-visualizer/SKILL.md and design-templates/webgl-experience/SKILL.md @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:run-per-frame-compute-in-a-web-worker-under-cross-origin-isolation provenance names 'nexu io open design'
- uses [HTML](../format/html.md) (`format:html`): method:run-per-frame-compute-in-a-web-worker-under-cross-origin-isolation summary names 'html'
