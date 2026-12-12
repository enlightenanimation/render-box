# web.snapshot

Render Box operation · `op:web.snapshot`

One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image with the same page and vendor/ libraries as web.capture.

- Source: ops.py (OPS['web.snapshot'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: browser still, web.snapshot, webpage screenshot, 网页截图

## Guidance

One still PNG (out/frame.png) of a HyperFrames page at params.at seconds (default 0): code to image with the same page and vendor/ libraries as web.capture. Fast; use it to iterate before a capture. For several moments or looks, send one call with items, one {at} each, never a call per frame: six frames of a 60 s page as one 6-item call took 2 min 15 s end to end, against 9 min 33 s as six separate calls (measured 11-13). This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): ops.py row web.snapshot: its guidance names HyperFrames

## Linked from

- [Write a browserless social-card render with a fixed canvas and module-level fonts](../method/write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts.md) (`method:write-a-browserless-og-image-render-with-fixed-canvas-and-module-fonts`) alternative to this
- [takumi](../repo/kane50613--takumi.md) (`repo:kane50613/takumi`) alternative to this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-pages](../skill/render-box-pages.md) (`skill:render-box-pages`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-web-motion-libraries](../skill/render-box-web-motion-libraries.md) (`skill:render-box-web-motion-libraries`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [HyperFrames CLI snapshot command](https://github.com/heygen-com/hyperframes/blob/main/docs/packages/cli.mdx) · Reviewed 2026-12-12 · web.snapshot takes one PNG from the local index.html composition at the requested time in seconds. The worker checks the time reported by the CLI within 1 ms.
  **Limit** · The at parameter selects one instant. A matching reported timestamp cannot verify that every animation updated its pixels.
