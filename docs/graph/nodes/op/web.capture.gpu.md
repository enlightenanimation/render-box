# web.capture.gpu

Render Box operation · `op:web.capture.gpu`

Renders a HyperFrames page (index.html with its compositions) to out/capture.mp4 in Chrome on an NVIDIA L4: the browser draws WebGL, Three.js and Babylon.js with the L4 (HyperFrames' hardware mode, ANGLE over the driver's EGL).

- Source: ops.py (OPS['web.capture.gpu'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · l4
- Also called: GPU WebGL capture, record heavy WebGL, web.capture.gpu, 显卡网页录屏

## Guidance

Renders a HyperFrames page (index.html with its compositions) to out/capture.mp4 in Chrome on an NVIDIA L4: the browser draws WebGL, Three.js and Babylon.js with the L4 (HyperFrames' hardware mode, ANGLE over the driver's EGL). Before the first frame the worker asks Chrome which WebGL renderer it got and fails the call by name if it is software, so a capture never runs at CPU speed unnoticed; the report names the renderer (webgl_renderer). The page is captured whole on one machine; it reads its libraries from vendor/ like web.capture, never a CDN. The GPU draws other bytes than SwiftShader, so compare takes made the same way. Best for heavy WebGL: a raymarched shader, a scene of many lit meshes, post-processing passes, an interactive piece played back. Not for a page of DOM, CSS and light 2D drawing: use web.capture, which costs less on a CPU machine. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for heavy WebGL, Three.js or Babylon.js pages drawn on an L4. Not for a plain page that draws fine in software: use web.capture.

## Choice

- Best for: heavy WebGL, Three.js or Babylon.js pages drawn on an L4
- Not for: a plain page that draws fine in software
- Instead: `web.capture`
- Costs: cpu on cpu, start 45.0 s, 1.2 s per output_second (estimate)
- Limits: wall 1800 s
- Evidence (best_for, row): ops.py OPS['web.capture.gpu'] guidance
- Evidence (costs, estimate): design estimate, not yet measured
- Evidence (limits, row): ops.py OPS['web.capture.gpu'] params and guidance
- Evidence (instead, row): ops.py OPS['web.capture'] guidance
- Empty for want of evidence: model, practitioner_link, costs_measured

## Links

- uses [babylonjs](../tool/babylonjs.md) (`tool:babylonjs`): ops.py row web.capture.gpu: its guidance names Babylon.js
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row web.capture.gpu: its guidance names Chrome
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): ops.py row web.capture.gpu: its guidance names HyperFrames
- uses [three](../tool/three.md) (`tool:three`): ops.py row web.capture.gpu: its guidance names three.js

## Linked from

- [render-box-interactive-piece](../skill/render-box-interactive-piece.md) (`skill:render-box-interactive-piece`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [HyperFrames rendering guide](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/rendering.mdx) · Reviewed 2026-12-14 · web.capture.gpu renders the supplied index.html composition through HyperFrames with browser GPU acceleration on (its hardware mode), after the worker confirms Chrome reports a hardware WebGL renderer.
  **Limit** · Hardware mode changes floating-point results against SwiftShader; a GPU capture is compared only with another GPU capture.
- [ANGLE](https://chromium.googlesource.com/angle/angle) · Reviewed 2026-12-14 · Chrome draws WebGL through ANGLE; on the L4 the gl-egl backend reaches the NVIDIA driver.
  **Limit** · ANGLE's choice of backend depends on the driver present; without the driver's EGL Chrome falls back to SwiftShader, which the worker refuses.
