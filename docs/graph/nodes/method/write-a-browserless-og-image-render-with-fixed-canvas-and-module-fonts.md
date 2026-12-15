# Write a browserless social-card render with a fixed canvas and module-level fonts

Method · `method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts`

Render social cards, GIFs or SVG from JSX/HTML without a browser by passing width and height on every call, making the root fill them, using block layout unless flex is needed, fitting headlines, and loading fonts once.

- Source: https://github.com/kane50613/takumi/blob/ff33d6d5ca6320e387c0236da664d65713cc9a2a/docs/content/docs/performance.mdx
- First published 2025-06-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/kane50613/takumi)
- Also called: html to image, og image, satori alternative, social card, takumi
- 'satori alternative' also names, in rank order: `repo:kane50613/takumi`
- 'takumi' also names, in rank order: `repo:kane50613/takumi`

## When to use

A route or script must produce an Open Graph image, a social card or a short animation quickly and without Chromium.

## Decide

Use a layout engine with browser-like CSS rather than a headless browser when the content is a static card; fall back to the browser only for features the engine lacks.

## Inputs

Template; canvas size; fonts; output format (PNG, WebP, SVG, animated WebP/APNG/GIF).

## Method

Pick the entry (response helper for routes, render for scripts, SVG render, animation render). Pass width and height on every call and give the root 100% width and height. Write layout as normal CSS, adding flex only where children need it; fit headlines with text-fit. Define the font list at module level. Create the renderer once at module level. For deployment confirm the native or WebAssembly backend ships for the target runtime.

## Expected artifact

A PNG/WebP/SVG or animated file at the exact canvas size.

## Check

Output dimensions equal the requested size; headline fits its box; cold and warm render times measured.

## Failure clue

Omitted height letting the canvas follow content; native binding missing in production; fonts reloaded each request.

## Provenance

kane50613/takumi .agents/skills/takumi-og-image/SKILL.md, takumi-deploy/SKILL.md @ff33d6d5

## Links

- alternative to [web.snapshot](../op/web.snapshot.md) (`op:web.snapshot`): web.snapshot renders a page in a browser; this lays out JSX/CSS in a native engine without Chromium for static cards.
- part of [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`): method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts provenance names 'kane50613 takumi'
- uses [PNG](../format/png.md) (`format:png`): method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts inputs names 'png'
- uses [SVG](../format/svg.md) (`format:svg`): method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts summary names 'svg'
