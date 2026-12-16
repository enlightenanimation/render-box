---
name: render-box-pages
description: Turn a web page into video, a still or a PDF on Render Box (web.capture, web.snapshot, web.pdf) from HTML, CSS, Web Animations, Three.js, Babylon.js, p5.js, D3 or Lottie. Use for motion graphics, code-to-image and printed reports.
---

# Pages on Render Box

Read `render-box` first for the flow. A page is the call's inputs: an `index.html` with its files beside it.

## Ops

- `web.capture`: a page to `out/capture.webm` (VP9) on the open image, or `out/capture.mp4` (H.264) on the hosted Render
  Box, in headless Chrome on CPU. The page's own `data-duration` sets the length. Leave `params.seconds` out and the
  whole page is captured on one machine. `params.fps` is 1 to 60.
- `web.snapshot`: one PNG (`out/frame.png`) at `params.at` seconds. Fast: use it to iterate before a capture. For
  several moments send one call with `items`, one `{at}` each, not a call per frame.
- `web.pdf`: print a page to `out/page.pdf` (inputs: `params.page` and the files it loads).

## The page

A page is a HyperFrames page: an `index.html` whose root element has `data-composition-id`, `data-width`, `data-height`
and `data-duration` (seconds), with the scenes as child compositions (`data-composition-src`). The capture seeks the
page to a time, pauses, reads one frame, and moves on, so each frame must be a pure function of the time: no
`requestAnimationFrame`, no wall-clock timers. A page registers a seekable timeline for each composition under
`window.__timelines["<composition id>"]` and draws when it is seeked. Without GSAP, a small timeline of your own is
enough:

```html
<script>
  window.__timelines = window.__timelines || {};
  const draw = (t) => { /* put the frame for time t on the canvas, the DOM or the WebGL scene */ };
  let now = 0;
  const tl = { seek(v) { now = Math.max(0, Math.min(Number(v) || 0, 10)); draw(now); return tl; },
               time(v) { return v === undefined ? now : tl.seek(v); }, duration() { return 10; },
               pause() { return tl; }, play() { return tl; }, paused() { return true; } };
  window.__timelines["main"] = tl;   // "main" is the root's data-composition-id
  draw(0);
</script>
```

Three.js, Babylon.js, p5.js and D3 draw from `t` the same way (call your render function from `draw`). For pencil,
charcoal, marker, spray or watercolour marks, load `vendor/p5.brush.js` after `vendor/p5.min.js`, make a `WEBGL`
canvas, call `brush.instance(p)` in instance mode, and call `randomSeed` and `noiseSeed` inside your draw with a fixed
seed: they seed the brushes as well, so every seek of the same `t` gives the same marks. CSS animations and
Web Animations can be driven by setting each animation's `currentTime` to `t * 1000` inside `draw`.

## Libraries

Do not depend on the network. A hosted engine has none, and a self-hosted engine does not block it (a page there can
reach the network and the engine host's loopback services; see the security page), so a page that fetches anything
renders differently, or not at all, from one machine to the next. A page loads libraries from `vendor/`: `three.min.js`, `babylon.js`, `p5.min.js`,
`p5.brush.js`, `d3.min.js`, `lottie.min.js`, `tactile.js` (exact tilings), `svg2roughjs.umd.min.js` (SVG redrawn hand-drawn), `turf.min.js` (route lengths and paths), `model-viewer.min.js` (one-GLB turntable), `kaplay.js`, `vizzu/vizzu.min.js` (an ES module with its `cvizzu.wasm`) and `maplibre/` (`maplibre-gl.mjs`, its worker, `maplibre-gl.css` and `pmtiles.js`) are provided by the engine; anything else must be a call input with the same relative Rough.js is the npm package roughjs 4.6.6, vendored as `vendor/rough.js`; `vendor/tactile.js` is tactile-js 1.0.0 (Craig S. Kaplan, BSD-3-Clause), the 81 isohedral tiling types for a tiled pattern page.
path. **GSAP is not carried by the open engine**: its licence excludes no-code animation tools, and a page that calls `gsap.*`
is refused `NOT_IN_IMAGE` there unless the call sends its own `vendor/gsap.min.js` (the hosted image carries it). Animate with CSS animations and transitions, the Web Animations API, or your own code over the
`hf-seek` time. Do not load fonts or images from a CDN: send them as inputs and refer to them by relative path. The image also installs Qiji, a Chinese woodblock-print face (qiji-font 0.0.4, OFL-1.1), at /usr/local/share/fonts/film/qiji.ttf.

For Voronoi cells (stained glass, mosaic tiles, op-art cells), `d3.min.js` already holds d3-delaunay:
`d3.Delaunay.from(points).voronoi([0, 0, width, height])` gives one closed polygon per point, clipped to the frame;
draw `cellPolygon(i)` for each and seed the points so every seek draws the same cells.

## Long pages

A page over 900 frames (30 s at 30 fps) at 24, 25, 30 or 60 fps can be split into parts of about 300 frames, each on its
own machine, and joined: set `params.seconds` only when one machine would take many minutes. Each part boots Chrome, so
splitting costs more machine time; it only saves waiting. The open image refuses such a split `NOT_IN_IMAGE` (the
parts join as H.264): leave `params.seconds` out there. To compare versions of a page, capture each whole as separate
calls started together.

## Look first

Before a long capture, `web.snapshot` at two or three moments (start, middle, end). Fix layout there; a capture is
slower. Chrome needs a 2 GiB `/dev/shm`: if the ops are unavailable, the reason says so.

## A page inside a film

A page can draw a shot of a film (a Three.js scene, a painted 2D layer, a light rig), but the frame must read as a
photographed or painted scene with depth, never as a web page, a slide or an app. In a film shot:

- no plain DOM text, headings, buttons, lists or tables, and no `border`, `border-radius` or `box-shadow` boxes;
  canvas `fillText` only for text that is a lit prop of the scene (a sign, a label on a jar) and listed as one;
- no captions or title cards burned in, except the film's one title and one credit;
- depth in every frame: a foreground, a middle ground and a background, lit by the shot's light kit.

Mark an element that is part of the scene, such as a sign's lettering, with `data-diegetic`. The studio kit's
not-slide check reads the page and the captured frames and fails a shot that breaks these rules; see
`render-box-studio`.
