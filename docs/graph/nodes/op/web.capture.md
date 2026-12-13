# web.capture

Render Box operation · `op:web.capture`

Renders a HyperFrames page (index.html with its compositions; Three.js, Babylon.js, p5.js, D3 or any canvas or WebGL drawn from the hf-seek time) to out/capture.mp4 in Chrome on CPU (SwiftShader), with half the machine's 16 vCPUs as...

- Source: ops.py (OPS['web.capture'])
- Status: offered
- State: world_derived
- Operation version 3
- Eligible workers in preference order · cpu
- Also called: record a website, screen recording, web.capture, 网页录屏
- 'screen recording' also names, in rank order: `method:browser-video-recording`

## Guidance

Renders a HyperFrames page (index.html with its compositions; Three.js, Babylon.js, p5.js, D3 or any canvas or WebGL drawn from the hf-seek time) to out/capture.mp4 in Chrome on CPU (SwiftShader), with half the machine's 16 vCPUs as capture workers. The page reads its libraries from vendor/ (gsap, three, babylon, p5, d3, lottie), never a CDN: the worker has no internet. The page's own data-duration sets the length. Leave params.seconds out and the whole page is captured on one machine: a 60 s 1080x1920 30 fps page of moving shapes took 31 s on its worker and 60 s end to end (measured 11-13). Name params.seconds only when one machine would take many minutes (a page of several minutes, or heavy WebGL): a page over 900 frames (30 s at 30 fps) at 24, 25, 30 or 60 fps is then split into parts of about 300 frames, each captured on its own machine by HyperFrames' distributed renderer, and joined into the one out/capture.mp4 (same fps and codec, a keyframe where each part begins); the call's items list the parts. Each part boots Chrome and files its own outputs, so the same 60 s page split into 6 parts took 3 min 30 s end to end and 3.4 times the USD (measured 11-13). The op takes no start time: to compare versions of a page, capture each whole as separate calls started together in one message, each on its own machine at once, never one after another. This image's default video is H.264 (x264) with AAC in MP4. This image carries GSAP (vendor/gsap.min.js), and the engine's own pages run on a paused GSAP timeline. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [babylonjs](../tool/babylonjs.md) (`tool:babylonjs`): ops.py row web.capture: its guidance names Babylon.js
- uses [chrome-headless-shell](../tool/chrome-headless-shell.md) (`tool:chrome-headless-shell`): ops.py row web.capture: its guidance names Chrome
- uses [d3](../tool/d3.md) (`tool:d3`): ops.py row web.capture: its guidance names d3
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): ops.py row web.capture: its guidance names HyperFrames
- uses [p5](../tool/p5.md) (`tool:p5`): ops.py row web.capture: its guidance names p5.js
- uses [three](../tool/three.md) (`tool:three`): ops.py row web.capture: its guidance names three.js

## Linked from

- [Build a code-only three.js world to match reference images with a still-approval gate](../method/build-a-code-only-threejs-world-to-match-reference-images-with-still-approval.md) (`method:build-a-code-only-threejs-world-to-match-reference-images-with-still-approval`) uses this
- [Make a one-minute HTML explainer video clocked by the voice](../method/html-explainer-video.md) (`method:html-explainer-video`) uses this
- [Build a pop-up papercraft world in the browser](../method/papercraft-pop-up-diorama-style.md) (`method:papercraft-pop-up-diorama-style`) uses this
- [Re-brand a finished motion template without retiming it](../method/rebrand-a-finished-motion-template.md) (`method:rebrand-a-finished-motion-template`) uses this
- [Record a web page on a virtual clock and stack two recordings](../method/record-a-web-page-on-a-virtual-clock-for-side-by-side-comparison.md) (`method:record-a-web-page-on-a-virtual-clock-for-side-by-side-comparison`) alternative to this
- [Render a film as a deterministic page function of time](../method/render-a-film-as-a-deterministic-page-function-of-time.md) (`method:render-a-film-as-a-deterministic-page-function-of-time`) uses this
- [Build a landing page whose 3D scene carries the whole page](../method/scroll-driven-3d-brand-world-page.md) (`method:scroll-driven-3d-brand-world-page`) uses this
- [Turn a website capture into a video in seven gated steps](../method/turn-a-website-capture-into-a-video-in-seven-gated-steps.md) (`method:turn-a-website-capture-into-a-video-in-seven-gated-steps`) uses this
- [Write a simulation video as a pure function of time and capture frames](../method/write-a-simulation-video-as-a-pure-function-of-time-and-capture-frames.md) (`method:write-a-simulation-video-as-a-pure-function-of-time-and-capture-frames`) uses this
- [Visualize](../repo/aaryan1524--visualize.md) (`repo:aaryan1524/visualize`) uses this
- [NeuralSpecOcean](../repo/bgbg108555--neuralspecocean.md) (`repo:bgbg108555/neuralspecocean`) uses this
- [Inkworks](../repo/moh4696--inkworks-skill.md) (`repo:moh4696/inkworks-skill`) uses this
- [papercraft](../repo/xikhar--papercraft.md) (`repo:xikhar/papercraft`) uses this
- [render-box-3d-assets](../skill/render-box-3d-assets.md) (`skill:render-box-3d-assets`) uses this
- [render-box-chemistry](../skill/render-box-chemistry.md) (`skill:render-box-chemistry`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-lottie-thorvg](../skill/render-box-lottie-thorvg.md) (`skill:render-box-lottie-thorvg`) uses this
- [render-box-pages](../skill/render-box-pages.md) (`skill:render-box-pages`) uses this
- [render-box-threejs](../skill/render-box-threejs.md) (`skill:render-box-threejs`) uses this
- [render-box-timefunc](../skill/render-box-timefunc.md) (`skill:render-box-timefunc`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-box-web-motion-libraries](../skill/render-box-web-motion-libraries.md) (`skill:render-box-web-motion-libraries`) uses this
- [render-studio](../skill/render-studio.md) (`skill:render-studio`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [render-studio-brief](../skill/render-studio-brief.md) (`skill:render-studio-brief`) uses this
- [render-studio-shots](../skill/render-studio-shots.md) (`skill:render-studio-shots`) uses this
- [Pa11y accessibility check](../verifier/pa11y.md) (`verifier:pa11y`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [W3C Web Animations timing model](https://www.w3.org/TR/web-animations-1/) · Reviewed 2026-12-12 · For web.capture, compare requested timeline times against a counter and the independent expected position of an animated marker.
  **Limit** · Advancing an animation clock alone does not demonstrate a painted frame. Check decoded output for repetition and stale content.
- [HyperFrames rendering guide](https://github.com/heygen-com/hyperframes/blob/main/docs/guides/rendering.mdx) · Reviewed 2026-12-12 · web.capture renders a supplied index.html composition through HyperFrames at the requested fps with browser GPU acceleration disabled. The page sets duration via data-duration.
  **Limit** · seconds informs distributed scheduling. It cannot trim the page or select a start time. Author scripts must support seeking.
