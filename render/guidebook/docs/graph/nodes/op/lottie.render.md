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

A Lottie JSON (After Effects Bodymovin export) played by lottie-web in Chrome to out/lottie.mp4 at the file's own size, frame rate and length unless set; still_frame writes out/frame.png instead. Images the animation embeds must be inlined as data URIs. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for Lottie JSON to video. Not for code-written maths animation: use manim.render.

## Choice

- Best for: Lottie JSON to video
- Not for: code-written maths animation
- Instead: `manim.render`
- Costs: cpu on cpu, start 45.0 s, 1.2 s per output_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['lottie.render'] guidance
- Evidence (costs, estimate): design estimate: web.capture's measured 3XL rate
- Evidence (limits, row): ops.py OPS['lottie.render'] params and guidance
- Evidence (instead, row): ops.py OPS['manim.render'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row lottie.render: its guidance names Chrome
- uses [lottie-web](../tool/lottie-web.md) (`tool:lottie-web`): ops.py row lottie.render: its guidance names lottie-web

## Linked from

- [render-box-2d-sprite-tileset-and-ui-kit](../skill/render-box-2d-sprite-tileset-and-ui-kit.md) (`skill:render-box-2d-sprite-tileset-and-ui-kit`) uses this
- [render-box-channel-and-broadcast-package](../skill/render-box-channel-and-broadcast-package.md) (`skill:render-box-channel-and-broadcast-package`) uses this
- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-glsl](../skill/render-box-glsl.md) (`skill:render-box-glsl`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-pipeline-data-infographic](../skill/render-pipeline-data-infographic.md) (`skill:render-pipeline-data-infographic`) uses this
- [render-pipeline-documentary-explainer](../skill/render-pipeline-documentary-explainer.md) (`skill:render-pipeline-documentary-explainer`) uses this
- [render-pipeline-motion-graphics](../skill/render-pipeline-motion-graphics.md) (`skill:render-pipeline-motion-graphics`) uses this
- [render-studio-grade-deliver](../skill/render-studio-grade-deliver.md) (`skill:render-studio-grade-deliver`) uses this
- [2D cut-out and rigged puppet](../style/2d-cut-out-and-rigged-puppet.md) (`style:2d-cut-out-and-rigged-puppet`) uses this
- [Bone-rigged vector mascot](../style/2d-cut-out-and-rigged-puppet--bone-rigged-vector-mascot.md) (`style:2d-cut-out-and-rigged-puppet/bone-rigged-vector-mascot`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Primitive-built mascot](../style/bauhaus-geometric--primitive-mascot.md) (`style:bauhaus-geometric/primitive-mascot`) uses this
- [Flat vector](../style/flat-vector.md) (`style:flat-vector`) uses this
- [Icon and UI motion](../style/flat-vector--icon-and-ui-motion.md) (`style:flat-vector/icon-and-ui-motion`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Motion graphics](../style/motion-graphics.md) (`style:motion-graphics`) uses this
- [Toon and cel](../style/toon-and-cel.md) (`style:toon-and-cel`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Lottie layer specification](https://lottie.github.io/lottie-spec/latest/specs/layers/) · Reviewed 2026-12-12 · For lottie.render, use known parent chains and layer timings to derive expected visible shapes at fixed frames.
  **Limit** · Pin the specification revision and renderer subset. Unsupported masks and effects can disappear while most foreground pixels still overlap.
- [Lottie Web SVG renderer and frame seeking](https://github.com/airbnb/lottie-web) · Reviewed 2026-12-12 · lottie.render uses the SVG renderer with autoplay and looping off. It seeks with goToAndStop in frame units at the source rate. still_frame selects a zero-based frame within the animation.
  **Limit** · Output fps controls capture cadence. It cannot add missing source frames or guarantee support for every authoring effect.
