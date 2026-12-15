# Rebuild a web effect from captured WebGL runtime evidence

Method · `method:rebuild-a-web-effect-from-captured-webgl-runtime-evidence`

Recreate a reference site's visual effect by capturing runtime evidence (shader sources, uniforms, framebuffer and draw order, canvas loop, motion timing) before simplifying, then rebuild it in the simplest stack and compare at matched viewports and two timestamps.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/plugins/_official/scenarios/od-web-effect-extractor/SKILL.md
- Licence: Apache-2.0
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: shader extractor, web effect clone, webgl interception
- 'shader extractor' also names, in rank order: `project:web-shader-extractor`

## When to use

A user points at a site's hero, shader, particle or scroll effect and wants an editable recreation.

## Decide

Pick the lightest stack that preserves the effect: CSS, WAAPI, GSAP, Canvas 2D, raw WebGL2 or three.js; keep the source time base and multipass order.

## Inputs

URL, target effect, desktop and mobile viewports, a browser that can inject before page load.

## Method

1) Record URL, time and viewports. 2) Inspect DOM, styles, framework globals, assets. 3) Hook shaderSource, uniform*, bindFramebuffer and draw calls. 4) Write a visual model: layers, assets, materials, motion and interaction maps, marked inferences. 5) Rebuild self-contained with reduced-motion fallback and replaced brand content. 6) Compare.

## Expected artifact

One editable artifact plus an extraction report with provenance and remaining differences.

## Check

Same viewport screenshots of reference and rebuild at two timestamps; canvas not blank and advancing; pointer and scroll responses match.

## Failure clue

Random constants tuned to hide a mismatch; colour space or time unit differs; passes drawn in the wrong order.

## Provenance

nexu-io/open-design plugins/_official/scenarios/od-web-effect-extractor/SKILL.md @cfd8c4f (adapted from lixiaolin94/skills web-shader-extractor, MIT)

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:rebuild-a-web-effect-from-captured-webgl-runtime-evidence provenance names 'nexu io open design'
- requires [Apache-2.0](../licence/apache-2.0.md) (`licence:apache-2.0`): licence field: Apache-2.0
- uses [Chrome DevTools MCP](../tool/chrome-devtools-mcp.md) (`tool:chrome-devtools-mcp`): read in nexu-io/open-design at cfd8c4fa3a1e: plugins/_official/scenarios/od-web-effect-extractor/SKILL.md names 'chrome devtools mcp'
- uses [three](../tool/three.md) (`tool:three`): method:rebuild-a-web-effect-from-captured-webgl-runtime-evidence decision names 'three'
