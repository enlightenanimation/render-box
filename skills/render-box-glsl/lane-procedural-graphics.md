# Procedural graphics: toolkit sheet: what Render Box does today, and what is not available yet

The lane: pictures drawn by code outside Blender. Shaders, creative coding, 2D animation engines, vector and SVG, pixel art, cut-out puppets, charts and maps in motion.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `web.capture`, `web.snapshot` | A HyperFrames page (HTML, SVG, canvas, WebGL) seeked frame by frame in Chrome on CPU, to MP4 or a still. Carries three.js 0.147, Babylon.js, p5.js, D3 and lottie-web; GSAP on the hosted image only. | No GPU: WebGL runs on SwiftShader, so heavy shaders are slow. No documented alpha video output. Anime.js, Theatre.js and React Three Fiber exist only on the open image and must be copied in by an earlier `sandbox.run`. No shape-morph, glyph-path, sprite or chart-morph library. |
| `glsl.render` | One GLSL ES 3.0 fragment shader, Shadertoy style or plain, to video or a still on CPU. Params: shader, fps, width, height, seconds, still. | No textures, no channels, no buffer passes, no feedback, no audio input. It cannot process a rendered clip, run a multi-buffer Shadertoy, or draw a font atlas. |
| `svg.render`, `svg.trace` | SVG to PNG (resvg) or PDF; raster to SVG (vtracer). | One still per call item; no SVG clean-up (flattening, booleans), no path measuring. |
| `lottie.render` | A Lottie JSON to MP4 or a still with lottie-web. | Plays files; does not author them. No dotLottie state machines. |
| `manim.render` | One Manim Community scene class to video. | No narration-timed blocks (needs manim-voiceover). |
| `puppet.render` | A 2D cut-out puppet from a rig file (parts with pivots), with pose tracks, BVH motion, curves, and a mouth driven by one jaw-open value from `face.from_audio`. | The rig is hand-written. No auto-rigging from a layered file, no mesh deformation, no named mouth shapes, no export to a game skeleton format. |
| `image.pixel_clean` | Recovers or converts pictures to clean pixel art on one grid and palette (frames, mode, cells, colors, palette). | Does not generate sprites, dither by a named pattern, or pack atlases. |
| `image.sheet` | A contact sheet for looking. | Not a packed atlas: no trimming, extrusion or engine data. |
| `interactive.play` | Plays a web, Godot or ink build headless; checks determinism, softlocks, errors, goals and visual checkpoints. | Needs the page to expose `window.__game`; no library for sprites or skeletal characters in the page. |
| `sandbox.run` | Your own Python (numpy, Pillow, OpenCV), Node 22 or bash script, with ffmpeg, resvg, vips and rhubarb on PATH. | No pip or npm at run time; nothing from this lane's adoption list is installed. |
| `mermaid.render`, `graphviz.render`, `typst.compile` | Diagrams and documents to SVG, PNG or PDF. | Static. |
| Library | Fonts (three pixel fonts), icons, emoji, overlays, sound effects. | No transition assets (a search returns none), no paper textures, no isometric kit. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **wgpu-shadertoy** (BSD-2-Clause; none): Buffers A to D, texture channels and feedback for shaders; lets a shader read a rendered clip. Proposed as: Wider operation (`glsl.render`). Size: small Python package plus wgpu. Spec `wgpu-shadertoy`.
- **free-tex-packer-core** (MIT; none): Packed sprite atlases with trim, extrude and 18 engine formats. Proposed as: New operation `sprite.pack`. Size: small npm package. Spec `free-tex-packer-core`.
- **LiliPixel V1** (OpenMDW-1.1 (read: permissive); text encoder Apache-2.0): Native 16, 32 and 64 px sprites from a prompt. Proposed as: New operation `image.pixel_generate`. Size: about 1 GB with the encoder. Spec `lilipixel-v1`.
- **Rhubarb Lip Sync** (MIT; bundled acoustic model under its own terms (not read)): Six to nine named mouth shapes on a time line. Proposed as: Wider operation (`puppet.render` mouth track). Size: binary already on PATH (amd64). Spec `05-face-visemes-rhubarb`.
- **GL Transitions** (MIT (two under BSD)): 100+ named transitions between two clips. Proposed as: Wider operation (after 1) and library kind `transition`. Size: tiny. Spec `gl-transitions`.
- **Rigby2D** (Apache-2.0; none): A rig from a layered PSD; mesh deformation; sprite-sheet and skeleton export. Proposed as: New operation `puppet.rig`. Size: Node package plus an app or Chromium. Spec `rigby2d`.
- **Revideo** (MIT; none): Scenes as TypeScript with generator timing and a headless render function. Proposed as: Skill and package. Size: npm packages. Spec `revideo`.
- **Shader Skills, GLSL Studies** (MIT): A named function library and 1,000 worked shader studies. Proposed as: Skill (`render-box-glsl`). Size: text. Spec `shader-skills-and-glsl-studies`.
- **opentype.js** (MIT): Glyphs as paths for draw-on, morph and text on a path. Proposed as: Package (vendor) and skill. Size: small. Spec `opentype-js`.
- **pixelfx** (MIT): 244 pixel effects as code, rendered to sheets. Proposed as: Skill and package. Size: small. Spec `pixelfx`.
- **Vizzu** (Apache-2.0): Charts that morph between states. Proposed as: Package (vendor) and skill. Size: small. Spec `vizzu`.
- **Coldtype** (Apache-2.0): Python typography with variable-font axes per glyph. Proposed as: Skill and package. Size: Skia wheels. Spec `coldtype`.
- **anidoodle** (Apache-2.0): Hand-drawn marks as functions, 32 styles. Proposed as: Skill. Size: text and Node. Spec `anidoodle`.
- **didder** (GPL-3.0, run as a separate program): Named dither algorithms and palettes. Proposed as: Package (separate program). Size: one binary. Spec `didder`.
- **Bang Motion** (MIT): Opener structures and pacing checks. Proposed as: Skill. Size: text. Spec `bang-motion`.
- `pmtiles` (reading and writing offline tile archives) is in the graphics venv; the renderer is still proposed: **MapLibre Native with PMTiles** (BSD-2-Clause; BSD-3-Clause; map data ODbL): Offline styled map frames with camera control. Proposed as: New operation `map.render`. Size: build is large; tiles 100 MB to many GB by area. Spec `maplibre-native-pmtiles`.
- In the image (graphics venv, for `sandbox.run`): `skia-pathops` (path booleans: `pathops.op(a, b, PathOp.UNION)`) and `svgpathtools` with `svgwrite` (path lengths, points along a path). Still proposed: **flubber, picosvg, skia-pathops, svgpathtools** (MIT, Apache-2.0, BSD-3-Clause, MIT): Shape morphs; SVG flattening and booleans; path lengths. Proposed as: Package. Size: small. Spec `picosvg`.
- **hitherdither, Super Pyxelate** (MIT): Palette dithering in Python; a second pixel converter. Proposed as: Package; wider operation (`image.pixel_clean`). Size: small. Spec `hitherdither`.
- **PixiJS, DragonBones runtime** (MIT): Sprite renderer and skeletal characters in pages. Proposed as: Package (vendor). Size: small. Spec `dragonbones-runtime`.
- **ModernGL, msdfgen, drawbot-skia, Movis, sdf** (MIT, MIT, Apache-2.0, MIT, MIT): Headless GL from Python; glyph distance fields; scripted type; Python compositing; meshes from distance functions. Proposed as: Package. Size: small. Spec `drawbot-skia`.
- **manim-voiceover, mo.js, Splitting.js, perfect-freehand, svg2roughjs, Vivus, roughViz, RacingBars, bar_chart_race, canvas-sketch, thi.ng/umbrella, Paper.js, Shader Park, webgl-noise** (MIT or Apache-2.0): Small helpers named in the style sheets and skills. Proposed as: Package or skill. Size: small. Spec `vivus`.
- **Sprite Sheet Maker, COA Tools 2, Lottie Export for Grease Pencil** (GPL-3.0-or-later, inside Blender): Turnaround to sheet; cut-out rigs in Blender; Lottie from Grease Pencil. Proposed as: Blender extension. Size: small. Spec `lottie-export-for-grease-pencil`.
- **Animated Drawings** (MIT): A drawing to a jointed, deformable figure. Proposed as: Wider operation (front end to `puppet.render`). Size: small. Spec `12-puppet-from-drawing`.
