# Lane: vfx: what Render Box does today, and what is not available yet

Covers simulation (liquid, smoke, fire, destruction, particles), work on filmed footage (tracking, mattes, removal, compositing, lens match) and splat scenes. Cloth has its own sheet.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `particles.batch` | Many rows of one fluid block on a GPU (Newton MPM or Warp SPH); positions, measures, a state hash. Up to 256 rows, 4,000,000 particles a call. | One block only: no emitters, no colliders other than a ground plane or box, no surface tension, no foam. It writes particles, not a surface a renderer can shade. |
| `physics.run`, `physics.batch`, `physics.control`, `physics.fit`, `physics.measure` | MuJoCo rigid and articulated bodies, on CPU or many rows on GPU; fitting and measuring. | No fracture, no cloth to speak of, no fluids. A scene must be written as MJCF. |
| `hair.batch` | Strands under XPBD on a GPU. | Strands only; not cloth. |
| `crowd.run` | Simple agents walking to goals. | No characters, only paths. |
| `blender.render`, `blender.preview`, `blender.check` | Cycles frames from a scene or script. an earlier reading, from its row: `liquid: true` bakes and checks Mantaflow liquid (a still block or dam break; no inflow); `passes: true` writes depth and object-index passes; `splats` draws up to 16 splat files; `format` may be OPEN_EXR. | No pour or emitter (inflow is refused), no smoke or fire bake, no Cryptomatte or shadow passes as parameters, and no taught recipe for fracture, rigid bodies, cloth or compositor trees. Extensions for fracture are not confirmed in the image. |
| `video.camera_solve` | AliceVision camera solve with its own quality blockers; writes a Blender camera and points. | One pinhole lens with one distortion term. Refuses pans without travel and blurred plates. No object tracking, no 2D or planar track. |
| `video.segment`, `image.segment`, `image.remove_background`, `image.cutout` | SAM 2.1 masks through a clip; BiRefNet cut-outs. | Hard-edged masks: no hair, motion-blur or semi-transparent edges. |
| `video.depth`, `image.geometry` | Relative depth per frame; metric depth and normals for a still. | No metric depth for video. |
| `video.relight` | One added directional light from estimated depth. | Cannot remove existing light; mixes surface colour and shading. |
| `video.grade_match` | A learned colour match returned as a LUT. | Matches a whole frame, not an element inside a composite. |
| `image.inpaint` | LaMa fill on a still. | One still only. For a shot use `video.inpaint`: the same model through the clip, steadied over time, flicker measured. |
| `video.interpolate` | FILM in-between frames. | Smears splashes and fast small detail. |
| `splat.train`, `image.lift_to_splat` | Brush splat training with a held-out check; a still lifted to splats. | No splat editing, cropping or effects; no relighting. |
| `real2sim.fit_light`, `real2sim.fit_pose`, `real2sim.reconstruct`, `measure.xray` | Fit lights and object poses to a filmed room. | Not a compositing path. |
| `glsl.render`, `web.capture` | Shaders and pages on software WebGL. | No GPU: heavy 3D effects and WebGPU do not run. |
| `ffmpeg.run`, `sandbox.run` | Allowlisted FFmpeg; scripts with NumPy, Pillow and OpenCV-class tools. | No taught compositing chain; no EXR or colour-management tools confirmed. |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **splashsurf (pysplashsurf)** (MIT; none): Smooth liquid surface meshes from `particles.batch` particles. Proposed as: New operation `fluid.surface`. Size: small wheel. Spec `splashsurf`.
- **Blender Mantaflow through bpy** (GPL-2.0-or-later inside Blender; none): Smoke, fire and in-Blender liquid, cached to VDB. Proposed as: Skill recipe. Size: none. Spec `blender-mantaflow-through-bpy`.
- **OpenCV planar track and corner pin** (Apache-2.0; none): Planar tracks and warped inserts with a drift check. Proposed as: New operation `video.planar_track`. Size: in image. Spec `opencv-planar-track`.
- **Cell Fracture + Blender rigid body world** (GPL-3.0-or-later and GPL-2.0-or-later, inside Blender; none): Destruction: fracture, constraints, bake. Proposed as: Blender extension + skill recipe. Size: small. Spec `destruction-cell-fracture-rigid-body`.
- **Blender compositor through bpy** (GPL-2.0-or-later inside Blender; none): The plate-integration pass order and lens layer as one scripted node tree. Proposed as: New skill `render-box-comp`. Size: none. Spec `comp-blender-compositor-through-bpy`.
- **OpenColorIO, OpenImageIO, OpenVDB** (BSD-3-Clause, Apache-2.0, Apache-2.0; none): Linear colour conversion, multi-layer EXR, volume files. Proposed as: Package in the image. Size: tens of MB. Spec `packages-openvdb-openimageio-opencolorio`.
- **ViTMatte** (MIT; weights Apache-2.0 on the model hub (read)): Soft alpha with hair from segment masks. Proposed as: New operation `video.matte`. Size: well under 2 GB. Spec `video-matte-vitmatte`.
- **SPlisHSPlasH** (MIT; none): One high-detail liquid run with emitters, colliders, viscosity, surface tension. Proposed as: New operation `fluid.sph`. Size: build from source. Spec `fluid-sph-splishsplash`.
- **Lensfun and lensfunpy** (database is CC BY-SA 3.0 (read) and is left out; the operation ships with manual lens terms through OpenCV only): Real lens distortion, vignette and fringing, both directions. Proposed as: New operation `video.lens`. Size: none. Spec `video-lens-lensfun`.
- **Cryptomatte** (BSD-3-Clause; none): Per-object mattes from every render. Proposed as: Skill recipe. Size: none. Spec `cryptomatte-recipe`.
- **Geometry Script (spec owned: the research notes)** (GPL-3.0 inside Blender; none): Geometry Nodes trees written as Python functions. Proposed as: Blender extension. Size: small. Spec `geometry-script`.
- **vid.stab** (LGPL-2.1-or-later library, GPL build of FFmpeg; none): Stabilise, work, and put the motion back. Proposed as: A separate GPL-built FFmpeg program for this step (the filters need a GPL build, which `ffmpeg.run` excludes); `deshake` is the built-in fallback. Size: one binary. Spec `stabilize-vidstab`.
- **pmndrs postprocessing** (Zlib; none): Bloom, bokeh, aberration and glitch passes for Three.js pages. Proposed as: Skill recipe. Size: small. Spec `postprocessing-pmndrs`.
- **FLIP Fluids add-on** (GPL-3.0 inside Blender; none): Foam, spray and bubbles; stable large water. Proposed as: Blender extension built from source. Size: build. Spec `flip-fluids-addon`.
- **SEA-RAFT** (BSD-3-Clause; model BSD-3-Clause on its card (read)): Optical flow as EXR for post motion blur, warps and checks. Proposed as: New operation `video.flow`. Size: one file, size not read. Spec `video-flow-sea-raft`.
- **LightGlue, PoseLib, Kornia, OpenEXR module** (Apache-2.0, BSD-3-Clause, Apache-2.0, BSD-3-Clause; LightGlue's extractor must be ALIKED or DISK, not SuperPoint): Robust matching, object pose from tracks, GPU image ops, EXR arrays. Proposed as: Package in the image. Size: small to medium. Spec `lightglue`.
- **PixiJS particle emitter, tsParticles** (MIT; none): Repeatable 2D particle effects and flipbooks in pages. Proposed as: Skill recipe. Size: small. Spec `pixijs`.

Found and licence-clear, with no spec written yet:

- **TAPNext / TAPIR (tapnet)** (Apache-2.0; checkpoints Apache-2.0 (README, read); sizes not read): Point tracks on bending surfaces. No spec yet.
- **GeoCalib** (Apache-2.0; weights CC BY 4.0 (read; attribution); not read): Focal length, distortion and up direction from one frame, as the solve's first guess. No spec yet.
- **PhiFlow** (MIT; none; pip): 2D and small 3D grid fluids; smoke steered to a shape. No spec yet.
- **Blender Sequence Loader** (MIT; none; small): Attach external mesh and particle caches as one animated object. No spec yet.
- **Gaussian-Splat-Lite** (Apache-2.0; none; small): Splats in Three.js pages. No spec yet.
- **H-Style RBD Nodes** (GPL-3.0 inside Blender; none; small): Node-based fracture and glue with engine export. No spec yet.
- **A CC0 element pack for the library** (must be CC0 or equivalent; hundreds of MB): Fire, smoke, dust, spark and flash clips on black. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### https://www.youtube.com/watch?v=RxD6H3ri8RI (YouTube standard licence: cite, copy nothing)

Footage placed in 3D space, not layered in 2D. Ian Hubert, 2.3M views.
- Put the footage on rough geometry as an emissive image texture. With Window coordinates it fills the camera view; set enough frames and auto refresh on the image.
- To make it stick, add a UV Project modifier with the camera as projector and read the UV map in the material; subdivide the mesh and set the modifier's aspect to the footage. A second camera can then move a little, staying near the original position.
- The emissive footage lights digital objects from the right direction. Digital lights do not change it.
- A person shot on green: a plane whose origin is at the camera; slide it along its own axis and scale it, and size and distance cancel in the camera's view, so its depth can be set to fit the scene.
- Parent a new camera to the tracked one to add movement on top. Mask out rubbish with an animated mask before keying.
Operations: `video.camera_solve`, `video.segment` (the matte), `blender.render`.
Agent loop: **write source**, **render**, **judge** (from the original camera the projected frame equals the source frame).
Does not transfer: the add-on it mentions for importing planes.

### https://www.youtube.com/watch?v=iKAVRgIrUOU (YouTube standard licence: cite, copy nothing)

A grid fluid solver small enough to write in one file. Ten Minute Physics, 401k views.
- Incompressible fluid on a staggered grid: horizontal velocity stored on vertical cell faces, vertical velocity on horizontal faces.
- Each step: (1) add gravity to the vertical velocities; (2) projection: for each cell, the divergence is the net outflow over its four faces; push it back equally through the faces that are not solid; repeat over the grid many times (Gauss-Seidel); (3) advection: for each face, trace back by the velocity times the time step and take the velocity found there by bilinear interpolation.
- Over-relaxation: multiply the divergence by a factor between 1 and 2 (1.9 there). Without it the pressure does not converge in the same number of passes.
- Pressure, if wanted, accumulates from the corrections scaled by density, grid spacing and time step. Smoke is one more number a cell, moved by the same advection.
- Solid cells block their faces; edges copy their neighbours.
- Ours: a check with a known answer: a still tank 1 m deep gives pressure rising in a straight line to about 9,810 Pa at the bottom.
Operations: `sandbox.run` (numpy solver and the check), `glsl.render` or `ffmpeg.run` for the pictures.
Agent loop: **write source**, **judge** (largest divergence after projection; the tank test), **add complexity** (obstacle, inflow, then 3D).
Does not transfer: the author's code; its licence was not read.

### https://www.youtube.com/watch?v=dUme0MUoqbk (YouTube standard licence: cite, copy nothing)

The whole chain of a first custom OpenFOAM case, which most tutorials skip. Interfluo, 283k views.
1. Geometry: the fluid volume around the body.
2. Mesh, with every boundary surface named (inlet, outlet, walls, body). The solver maps these names to boundary conditions. Check mesh quality first; it decides the quality of the answer.
3. Convert the mesh into the case folder's mesh format with the converter for the mesh's source format.
4. Set each named patch's type in the boundary file and its values in the starting velocity and pressure files.
5. Set the time step in the control file. If the run diverges, make it smaller; watch the Courant number.
6. Open the case in ParaView before running and confirm every patch is where it should be.
7. Run the solver by name, then post-process (a velocity contour).
Operations: none yet; the second grid's route sheet names where OpenFOAM would run.
Agent loop: **write source** (the case files), **judge** (patches checked before the run; residuals fall), **add complexity** (finer mesh, then turbulence).
Does not transfer: the commercial meshing program it starts from; use an open mesher.

Not verified: the mesh conversion command was garbled in the transcript. Treat them as leads to look up, not as names to type.
