---
name: render-box-web-motion-libraries
description: Drive Anime.js, Theatre.js, React Three Fiber, postprocessing effects and three-mesh-bvh from a frame number so a HyperFrames page seeks to any frame on Render Box. Load it when a person asks for animated web graphics with timelines, keyframe sheets, React scenes or bloom and vignette effects, after render-box-timefunc and render-box-threejs and before you write the page.
---

# Web motion libraries on Render Box

Read `render-box` first, then `render-box-pages` and `render-box-timefunc`: the frame at time `t` is a pure function of
`t`, and the capture seeks, it never plays. `render-box-threejs` covers the plain three.js the engine copies for you.
Frames are film, not slides: these libraries draw a place, a body and light, never a card, panel or caption.

No op of its own; the page goes to `web.capture` (or one still to `web.snapshot`), and the libraries are on the **open
image only**, in `/opt/tools/vendor/<name>/`. They belong to the image's second tool group, and none was
run through `web.capture`: the image's own check
loads each one in a browser page, not in a capture. Try one `web.snapshot` before anything else. A module script such as `scene.mjs` runs after the page mounts: if the snapshot says `renderAt` is not a function, define `window.renderAt` in a classic script that waits for the module.

## Where the tools are

| Tool | File under `/opt/tools/vendor` | What you call |
| --- | --- | --- |
| animejs 4.5.0 | `anime/anime.esm.min.js` (and `anime.umd.min.js`) | `createTimeline({autoplay: false}).add(el, {x: 100, duration: 1000, ease: "linear"}).seek(500)` (milliseconds) |
| theatre-core 0.7.2 | `theatre/theatre-core.bundle.mjs` (default export is the core) | `core.getProject(name, {state})`, `await project.ready`, `project.sheet(id).object(key, {x: 0})`, set `sheet.sequence.position`, read `obj.value.x` |
| react-three-fiber 9.8.2 | `r3f/r3f.bundle.mjs` (React and the renderer in one module) | `createRoot`, `extend`, `advance`, `useFrame`, `React` |
| react-postprocessing 3.2.2 | `postprocessing/r3f-postprocessing.bundle.mjs` | the same, plus `EffectComposer`, `Bloom`, `Vignette` |
| postprocessing 6.39.6 | `postprocessing/postprocessing.js` | `EffectComposer`, `BloomEffect` for a plain three.js page |
| three 0.187.0 | `three-0.187.0/three.module.js` and `three.core.js` | the one three these bundles import; the image's other three is 0.147.0 |
| three-mesh-bvh 0.10.0 | `three-mesh-bvh/index.module.js` | `computeBoundsTree`, `acceleratedRaycast`, `raycaster.firstHitOnly = true` |

The ES-module bundles import the bare name `three`: the page needs an import map from `three` to the stored
`three.module.js`. Never load both three 0.147.0 (`vendor/three.min.js`) and 0.187.0 in one page.

## Getting the files into a page

`web.capture` copies only three 0.147.0, babylon, p5, p5.brush, d3, lottie, KAPLAY, Vizzu and MapLibre (with pmtiles) beside a page (the hosted image also carries GSAP; on the open engine it is `NOT_IN_IMAGE`). Everything above must reach
the page as an input under `vendor/`: copy it out of `/opt/tools/vendor` in an earlier `sandbox.run` (for example
`mkdir -p out/vendor && cp -r /opt/tools/vendor/anime out/vendor/`), then name the stored files as inputs of the capture. Theatre.js's
editor is not installed (its licence is AGPL); keyframes are hand-written state JSON, as in the image's check.

## Fast paths

1. **A timeline seeked by time** ([`scene.mjs`](scene.mjs)): create the Anime.js timeline once, paused, and in
   `window.renderAt(canvas, t)` call `timeline.seek(t * 1000)`. Anime.js writes the result to the element's style, so
   the frame is DOM, not canvas; the contract is the same.
2. **A keyframe sheet**: copy [`theatre-state.json`](theatre-state.json) (one sheet, one object, two keyframes) and edit it, then `import ns from "vendor/theatre/theatre-core.bundle.mjs"; const core = ns.getProject ? ns : ns.default;` `const project = core.getProject("p", {state}); await project.ready; const o = project.sheet("s").object("o0", {x: 0});` and set
   `sheet.sequence.position = t` inside `renderAt`, then copy `obj.value` into your drawing. The image's check read a
   value at a keyframe equal to the keyed value, and one between keyframes strictly between the keys.
3. **A React scene**: `root.configure({frameloop: "never", dpr: 1, size: {width, height, top: 0, left: 0}, gl:
   {antialias: false, preserveDrawingBuffer: true}, camera})`, render the component once, keep the frame number in a
   variable that `useFrame` reads, and in `renderAt` set that variable then call `advance(performance.now()); // lint: allow wall_clock`. Call `extend(THREE)` once (`import * as THREE from "three"` through the import map); the page has no JSX compiler, so build elements with `React.createElement`. Lint with the `timefunc` pack only, never `three147` (it rejects `from "three"`). With
   effects, call `advance` twice after the effect tree first mounts: the check did so before comparing.
4. **Many ray tests** (picking, hugging a surface): build the bounds tree once at load, then raycast per frame.

## Mistakes people make

- **A library that plays itself.** Leave `autoplay` off, `frameloop` on `"never"`, and never read the clock: a
  frame drawn from `performance.now()` differs from worker to worker (timefunc rule 1). `performance.now()` above is
  only the argument `advance` asks for; the frame number is what moves the scene.
- **Seconds against milliseconds.** Anime.js seeks in milliseconds, Theatre.js positions are in the sheet's own units
  (the check's sheet had 30 subunits to the unit and a length of 2).
- **Two threes in one page**, or `three/addons`: the vendored three 0.187.0 is only `three.module.js` and
  `three.core.js`, so there is no addons folder. Run `ls /opt/tools/vendor` instead of importing from a CDN: the
  worker has no internet.
- **Trusting one still.** Take two snapshots of different `at` values and compare the pixels: if they are equal the
  scene is not following `t`.

## Prove it

- Determinism: two `web.snapshot` calls with the same `at` give identical pixels (`render-box-timefunc`, step 4).
- Motion: snapshots at two times differ.
- Frame count after the full `web.capture`: `ffprobe` against `duration * fps`.
- Cost the repository states (amd64, all Chrome processes): Anime.js 0.0218 CPU seconds a frame, Theatre.js 0.0146,
  React Three Fiber 0.278, react-postprocessing 1.96, three-mesh-bvh 6.5e-06 a raycast on a 100,352-triangle plane.

## Cannot do

No Theatre.js editor, no GSAP-style plugins, no text on a frame, no GPU shaders beyond what SwiftShader runs on CPU
(`web.capture` renders on CPU). Effects such as bloom cost far more than the scene: quote before a full capture.

## Do not

- Do not draw from the previous frame, or from timers, or from `Math.random`.
- Do not iterate with `web.capture`: stills first.
- Do not put text on a frame to explain the beat: re-stage it with light, a prop, a move or a cut.

More in this folder: [`field-notes.md`](field-notes.md) (notes from published guides).
