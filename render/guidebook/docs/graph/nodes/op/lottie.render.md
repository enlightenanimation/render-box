# lottie.render

Render Box operation · `op:lottie.render`

A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead.

- Source: ops.py (OPS['lottie.render'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: Bodymovin animation, Lottie export, lottie.render, 矢量动画渲染

## Guidance

A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead. Images the animation embeds must be inlined as data URIs. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row lottie.render: its guidance names Chrome
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): ops.py row lottie.render: its guidance names lottie-web

## Linked from

- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Lottie layer specification](https://lottie.github.io/lottie-spec/latest/specs/layers/) · Reviewed 2026-12-12 · For lottie.render, use known parent chains and layer timings to derive expected visible shapes at fixed frames.
  **Limit** · Pin the specification revision and renderer subset. Unsupported masks and effects can disappear while most foreground pixels still overlap.
- [Lottie Web SVG renderer and frame seeking](https://github.com/airbnb/lottie-web) · Reviewed 2026-12-12 · lottie.render uses the SVG renderer with autoplay and looping off. It seeks with goToAndStop in frame units at the source rate. still_frame selects a zero-based frame within the animation.
  **Limit** · Output fps controls capture cadence. It cannot add missing source frames or guarantee support for every authoring effect.
