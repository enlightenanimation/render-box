# What's inside

Every operation Render Box can run, what it is for, and the tools and models behind it.

This page is about the open engine you run yourself. Its pictures were made on the hosted Superdirector Cloud Render
Box, a separate service with its own tools, limits and price.

**No GPU today.** Neither the open engine nor the hosted service has a GPU machine now. An operation this page marks
“Needs a GPU” is refused before it starts. The hosted service had GPUs until 19 December 2026; the pictures and the
L4 and G4 timings below are from then.

<table>
<tr>
<td width="50%" valign="top"><img src="media/rain-cut.webp" width="100%" alt="A frame of Rain, the duck cut out, and its depth"><br>Type “rubber duck”: <code>video.segment</code> mattes it on every frame and <code>video.depth</code> gives the depth. CPU.</td>
<td width="50%" valign="top"><img src="media/rain-fill.webp" width="100%" alt="A frame of Rain with the duck removed"><br><code>image.inpaint</code> takes the duck out with that matte (its reflection added to the mask by hand). CPU.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="media/rain-grade.webp" width="100%" alt="A frame of Rain, half graded to the last shot's look"><br><code>video.grade_match</code> gives the right half the look of the film's last shot. Needs a GPU.</td>
<td width="50%" valign="top"><img src="media/rain-light.webp" width="100%" alt="A frame of Rain lit by a new warm lamp"><br><code>video.relight</code> adds one warm lamp, its light as a clip of its own to mix. Needs a GPU.</td>
</tr>
</table>

Four frames of [Rain](films.md#rain), each through one model on the hosted Render Box, 1 December 2026.

The catalogue includes hosted operations. On your own engine, `render ops list` reports availability and
`render setup --json` shows the tools found on a native install. Check the requirements for your chosen
method too. In SuperDirector, read the relevant skill with `render_docs`, then check `render_ops` for
the allowed workers and current availability. A listed operation does not guarantee a free worker.
For tool licences and sources, see the
[third-party notices](../THIRD_PARTY_NOTICES.md).

## Operations by area

314 operations in ninety-one areas, from FFmpeg and page capture to vision, 3D and scripts.

<details>
<summary>Every operation by area, and what runs it in the open image and on a native install</summary>

| Area | Operations | In the open Docker image | On a native install |
| --- | --- | --- | --- |
| Media and audio | `ffmpeg.run`, `media.transcode`, `media.probe`, `media.verify`, `media.fetch`, `media.join`, `media.concat`, `video.transition`, `video.frames`, `audio.process`, `audio.fx`, `audio.stretch`, `audio.separate`, `audio.loudness`, `video.grade`, `video.alpha`, `video.gif`, `video.stabilize`, `audio.measure` | An LGPL FFmpeg; VP9 in WebM by default; NumPy for `audio.measure`; yt-dlp in the tool venv for `media.fetch` (tenant-keyed `public-video` egress) | Your FFmpeg; its build decides the encoders |
| Media evidence | `media.evidence` | The bundled LGPL FFmpeg lacks the required `blackframe` filter. | With an FFmpeg that has it |
| Transcription | `audio.transcribe`, `audio.align` | whisper.cpp with `ggml-small` `audio.align` places words you supply with wav2vec2-base-960h (Apache-2.0, 0.38 GB, English) and our own alignment; untimed until an image build. | Install whisper.cpp; setup fetches the model |
| Pages and coded video | `web.capture`, `web.capture.gpu` (needs a GPU), `web.snapshot`, `web.pdf`, `glsl.render`, `lottie.render` | Chromium headless shell, HyperFrames, Three.js, lottie-web and more | Setup finds or fetches them |
| Diagrams and documents | `mermaid.render`, `graphviz.render`, `typst.compile` | Mermaid, Graphviz, Typst and fonts | Setup fetches all but Graphviz |
| Math animation | `manim.render` | Manim Community with TeX Live | Setup installs Manim |
| Image and vector | `image.convert`, `image.sheet`, `image.edit`, `image.cutout`, `svg.trace`, `svg.render` | libvips, Pillow, VTracer, resvg, librsvg | Some from your package manager |
| Dither, palette LUT and sprite atlas | `image.dither`, `image.palette_lut`, `sprite.pack` | NumPy and Pillow, our own code, no learned weights | NumPy and Pillow |
| Bitmap font, tile map and sprite-stack slices | `font.bitmap`, `sprite.tilemap`, `sprite.slices` | FreeType through Pillow and our own NumPy code, no learned weights | NumPy and Pillow |
| High-to-low bake and retopology | `model.bake` | Blender's Cycles bake and QuadriFlow remesher, no learned weights | Blender |
| Generated rooms, terrain and blocks | `procgen.room`, `procgen.terrain`, `procgen.blocks` | our own NumPy geometry, erosion and glTF writer, no learned weights | NumPy and Pillow |
| Grain and weave measure, streamline hatching, torn paper | `measure.grain`, `image.streamlines`, `image.torn_edge` | our own NumPy code (phase correlation, structure tensor), no learned weights | NumPy, Pillow and FFmpeg |
| Puppet export and liquid surfacing | `puppet.export`, `liquid.surface` | our own writers for DragonBones and Lottie; scikit-image marching cubes; no learned weights | NumPy, Pillow and scikit-image |
| SVG flattening and shape morphs | `svg.morph` | our own SVG reader (paths, arcs, transforms) and ring matcher; no learned weights | NumPy and Pillow |
| Line art to SVG | `blender.lineart_svg` | Blender's Line Art and SVG exporter, no learned weights | Blender |
| Colour management LUT | `color.ocio_lut` | OpenColorIO 2.6.0 (BSD-3-Clause) with its built-in ACES configs, no learned weights | OpenColorIO in the graphics Python |
| Pixel art | `image.pixel_clean` | @xprite/pixelate (MIT) in Node, with Pillow for input and output | `render setup` fetches the package; Node and Pillow |
| Vision | `image.remove_background`, `image.detect`, `image.segment`, `video.segment` | rembg, U²-Net, BiRefNet, Grounding DINO, SAM 2.1, on CPU | Docker is the packaged route |
| Faces and voices | `video.character_reference`, `video.face_replace`, `face.readback`, `audio.voice_convert`, `audio.clean` | Yes, see [below](#faces-and-voices) | Setup fetches most parts |
| Fixes through a whole clip | `video.face_swap`, `video.hand_repair`, `video.face_restore`, `video.matte_refine` | FLUX.2 klein 4B (Apache-2.0) with the BFS head-swap adapter (MIT); Stable Diffusion 1.5 inpainting (CreativeML OpenRAIL-M) under HandRefiner's hand-depth control (Apache-2.0); RestoreFormer++ (Apache-2.0, not pinned yet); ViTMatte small (Apache-2.0). On demand: see [below](#fixes-through-a-whole-clip) | Needs a GPU. On a GPU machine it is refused `WEIGHTS_NOT_MIRRORED` until the service has mirrored the weights |
| People, weights on demand | `audio.voice_clone`, `video.portrait_speak` | Chatterbox Nano (MIT code and weights, 1.94 GB) speaks new English text in a consenting person's own voice and marks every take with the Perth watermark. Ampixa talkinghead's full tier (Apache-2.0, 0.25 GB; a student of Ditto on LivePortrait's networks, faces found by MediaPipe) makes a still or painted face speak a recorded line. Both read a `render.consent.v1` record first, hold no weights in the image and answer `WEIGHTS_NOT_MIRRORED:<set>` until the set is mirrored. Neither has run on a real machine: untimed. | Each package in the ML Python; weights pulled on the first call |
| Background removal through a whole clip | `video.remove_background` | rembg (BiRefNet general by default), the models `image.remove_background` runs on a still, on CPU: a matte on every frame, steadied by a per-pixel median over neighbouring frames; writes a grey matte clip and a cutout over green; the report carries `flicker` | Refused `NOT_IN_IMAGE` without the rembg models |
| Invisible watermark | `image.watermark`, `image.watermark_read` | TrustMark variant Q (Adobe, MIT, 0.065 GB of ONNX weights), pulled on demand and never in the image; marks a still with 61 bits and reads them back after JPEG and resizing | Refused `WEIGHTS_NOT_MIRRORED:trustmark-q` until the set is mirrored |
| Removal through a whole clip | `video.inpaint` | LaMa, the model `image.inpaint` runs on a still, on CPU: the hole is followed through the clip, filled on every frame, steadied over time and put back inside the hole only; the report carries `flicker` | Refused `NOT_IN_IMAGE` without the model |
| Matching and depth | `video.face_match`, `audio.speaker_match`, `video.depth`, `image.inpaint`, `image.depth_layers`, `image.camera_move` | YuNet, SFace, ECAPA-TDNN, Video Depth Anything Small, BiRefNet lite, LaMa | Refused `NOT_IN_IMAGE` without the models |
| Directed dialogue | `audio.line_check`, `audio.dialogue_time`, `audio.voice_consistency`, `audio.adr` | whisper.cpp, Silero VAD, ECAPA-TDNN and MediaPipe. Each operation writes scores to `out/metrics.json`. | Refused `NOT_IN_IMAGE` without them |
| Timeline export | `edit.export` | No model weights. Plain Python writes the OpenTimelineIO or CMX 3600 file and reads it back; OpenTimelineIO (Apache-2.0) reads it too where installed; not yet opened in an editor | Python and your FFmpeg (ffprobe) |
| Remake ranking | `measure.remake` | NumPy and Pillow with modified code from rea-video (Apache-2.0), and YuNet (MIT) from the image for faces; a ranking, never a pass mark | NumPy, Pillow and your FFmpeg |
| Measures | `measure.replay`, `measure.motion`, `measure.cuts`, `measure.layout`, `measure.visual`, `measure.trace` | Python's standard library, FFmpeg to decode and Pillow for text widths (NVIDIA FLIP, BSD-3, read only where the image carries it); each writes a scored `out/metrics.json` | Python and your FFmpeg |
| Text and sound likeness | `measure.text_match`, `measure.audio_match` | Needs a GPU. PE-Core S16-384 (Apache-2.0, 0.35 GB) scores pictures against text through open_clip (MIT). LAION CLAP larger_clap_general (Apache-2.0, fp16, 0.39 GB) scores sound against text or reference clips through transformers. Both write `out/metrics.json`. | The native setup does not install these model weights. |
| Sound and music | `sound.cues`, `score.from_cuts`, `music.midi`, `music.render`, `music.beats`, `music.sections`, `sound.patch`, `sound.resample`, `sound.measure`, `sound.design`, `foley.events`, `mix.build`, `sound.spatial` | NumPy and SciPy for analysis and processing. The image includes FluidSynth, sfizz, the VCSL selection, Surge XT, Pure Data and SADIE II. | Install the renderer for each instrument type. FluidSynth needs a soundfont. SFZ uses sfizz and Surge uses surgepy. `sound.patch` requires Pure Data. The `sadie_kemar` option needs its HRIR file. |
| The ML set | `audio.speak`, `audio.direct`, `video.lip_sync`, `video.portrait_animate`, `video.grade_match`, `video.relight`, `video.interpolate`, `video.upscale`, `face.from_audio`, `image.geometry`, `image.lift_to_splat`, `video.mocap` | Not carried | Not available; see [the ML set](#the-ml-set) |
| Sharp lip sync, weights on demand | `video.lip_sync.sharp` | LatentSync 1.6 (code Apache-2.0, weights OpenRAIL++), 4.7 GiB pulled on the first call, never in an image; see [Sharp lip sync](sharp-lip-sync.md) | Needs a GPU |
| 3D | `blender.preview`, `blender.render`, `blender.check` and Blender sessions (each session call reports its scene's facts) | Blender installs on first use. The amd64 image uses the pinned upstream build. The arm64 image uses Ubuntu’s build. | Setup offers the upstream build |
| Materials | `material.synth` | NumPy and Pillow with the Physically Based table (CC0). Outputs include a Blender helper and scores for seams and physical range in `out/metrics.json`. | Python with NumPy and Pillow |
| CAD parts | `cad.build`, `model.preview` | build123d on OCCT and F3D on amd64 only. `cad.build` writes scores to `out/metrics.json`. | Refused `NOT_IN_IMAGE` without them; `render setup --only python.cad` fetches them on macOS, Windows and Linux x86_64 with OpenSSL 3.2 or later (not Ubuntu 24.04, whose OpenSSL is 3.0) |
| Chemistry on the CPU | `chem.run`, `chem.measure` | RDKit (MMFF94, UFF), ASE, PySCF, Cantera and pymatgen. GFN2-xTB via tblite requires amd64. `chem.measure` uses PoseBusters, spyrmsd and pymatgen to write scores to `out/metrics.json`. | Refused `NOT_IN_IMAGE` without them; `render setup --only python.chem` fetches them on a native host |
| Rigs, face shapes and cloth | `rig.auto`, `face.shapes_from_template`, `cloth.drape`, `face.visemes` | No model weights. Rigify and the cloth solver are parts of Blender (GPL, inside Blender); the shape-key transfer is a nearest-point search in Blender's Python; `face.visemes` is spelling rules in plain Python. None has run on a hosted machine yet | Blender installs separately on first use; `face.visemes` needs nothing |
| Robot models | `robot.fetch`, `robot.check`, `robot.convert`, `export.ros2`, `measure.mechanism` | MuJoCo on CPU and numpy in the graphics Python. `robot.fetch` copies from the image's pinned open-licence set and downloads nothing. Conversion and the ROS 2 package are proved by reading the URDF back in MuJoCo; no ROS 2 runs. | Refused `NOT_IN_IMAGE` without MuJoCo; `robot.fetch` refuses a model outside the pinned set |
| Checks for the newer project types, and painting | `measure.printability`, `cad.drawing`, `sprite.flipbook`, `measure.chart_truth`, `measure.playtest`, `measure.tokens`, `measure.slides`, `image.palette_lock`, `splat.camera_path`, `splat.animate`, `splat.proxy`, `image.paint`, `interactive.bots`, `slides.write`, `image.film_look`, `image.hatch`, `image.boil`, `image.datamosh`, `measure.grade` | No model weights. Each is our own plain Python, with numpy and Pillow where pictures are read; `image.paint` follows Hertzmann's published stroke method in our own code. None has run on a hosted machine yet (not yet verified). | Nothing beyond the graphics Python the image already carries |
| Print export, watercolour, cel tones and ink, perspective, spring motion and layered-drawing rigs | `image.print_export`, `image.watercolour`, `image.cel_ink`, `image.perspective`, `motion.spring`, `puppet.from_layers` | No model weights. Each is our own plain Python with numpy and Pillow: a 16-bit TIFF and PNG writer (with ICC conversion, profile embedding and a gamut share through LittleCMS 2, MIT, the one Pillow carries as ImageCms; the caller passes the profile), a pigment-density wash, vanishing points from marked lines, a chain of links on springs, and an OpenRaster reader. None has run on a hosted machine yet (not yet verified). | Nothing beyond the graphics Python the image already carries |
| Print sheets with crop marks, die-cut stickers and comic balloons | `image.print_sheet`, `image.die_cut`, `comic.balloons` | No model weights. Our own Python with numpy and Pillow: card faces imposed on press sheets with their bleed, crop marks outside the grid and mirrored back sheets, written as one PDF and a PNG a page; a sticker's rim grown by a disc from its alpha, its cut line traced, and the file fitted under a platform's size and byte limits; speech balloons placed by a search that keeps the reading order, with tails to the speakers and the order read back. Not yet run on a hosted machine (not yet verified). | Nothing beyond the graphics Python the image already carries |
| Drawn and painted looks | `image.shadow_threshold`, `motion.step`, `video.point_track`, `svg.strokes`, `video.steady_style`, `image.ink_flow`, `image.anime_fx` | No model weights. Our own code: numpy and Pillow, SciPy's exact distance transform for the face shadow map, plain Python for stepped curves and stroke order. None has run on a hosted machine yet (not yet verified). | Nothing beyond the graphics Python the image already carries |
| Robotics delivery: reports, lab grading and task scenes | `report.build`, `notebook.grade`, `physics.compose` | No model weights. Our own plain Python: `report.build` writes Typst and compiles it with the image's Typst; `notebook.grade` runs each submission in the graphics Python and its lab page loads Pyodide (MPL-2.0) from its CDN in the reader's browser; `physics.compose` writes MuJoCo MJCF from its own fixture library. None has run on a hosted machine yet (not yet verified). | Nothing beyond the graphics Python and Typst the image already carries |
| A real arm in a scene | `robot.place`, `robot.move` | No model weights. Our own code over MuJoCo (Apache-2.0) and NumPy: inverse kinematics, RRT-Connect round the scene's shapes, and the robot's own motors. The arms come from MuJoCo Menagerie, each under its own open licence. Both ran in a hosted trial on 21 December 2026 from this version's source and wait for an image that carries them | The graphics Python with MuJoCo; you may send any MJCF arm in place of a pinned one |
| A humanoid that walks, stops or holds a person's pose | `robot.walk`, `robot.pose` | For `robot.walk`, one small network, 0.9 MB, in the image: the G1 joystick policy of MuJoCo Playground (Google DeepMind, Apache-2.0), read by our own code in NumPy with no learning framework. The robot is MuJoCo Menagerie's Unitree G1 (BSD-3-Clause). `robot.pose` uses no network: our own fit and balance check over MuJoCo (Apache-2.0). Both ran in hosted trials on 22 December 2026 from this version's source | The graphics Python with MuJoCo; without the policy file `robot.walk` is refused `NOT_IN_IMAGE` |
| Kitchen tasks: success predicates and grasp friction | `task.check`, `contact.drake` | No model weights. `task.check` is our own code over MuJoCo (Apache-2.0) and SciPy; `contact.drake` steps Drake 1.60.0 (BSD-3-Clause) with hydroelastic contact. Both ran their checks on a hosted machine in a trial on 21 December 2026 and wait for an image that carries them | `task.check` needs nothing beyond the graphics Python; `contact.drake` answers `NOT_IN_IMAGE` until you install Drake for that Python |
| Robotics delivery: reports, lab grading, task scenes, assemblies and odometry | `report.build`, `notebook.grade`, `physics.compose`, `physics.assemble`, `measure.odometry`, `fmu.run`, `physics.keys` | No model weights. Our own plain Python: `report.build` writes Typst and compiles it with the image's Typst; `notebook.grade` runs each submission in the graphics Python and its lab page loads Pyodide (MPL-2.0) from its CDN in the reader's browser; `physics.compose` writes MuJoCo MJCF from its own fixture library. None has run on a hosted machine yet (not yet verified). | Nothing beyond the graphics Python and Typst the image already carries |
| Fixed-scale sprites, building kits, scripted rigs and node trees | `model.sprite_sheet`, `kit.isometric`, `rig.build`, `rig.spring`, `nodes.build` | No model weights. Blender scripts in the image's Blender (GPL, inside Blender): an orthographic Cycles CPU camera at a fixed number of pixels a metre, the sheet packed and measured with Blender's own NumPy; a kit of seven grid pieces built in Python; bones, constraints and weights written from a JSON spec; spring bones stepped frame by frame and keyed into the action; node trees turned into plain Python, built and read back. None has run on a hosted machine yet | Blender installs separately on first use |
| 3D people | `human.build` | MPFB2 and the MakeHuman CC0 assets. Blender installs separately on first use. | Refused `NOT_IN_IMAGE` without them |
| Previs and boards | `previs.render`, `matte.render`, `board.from_previs` | Blender for the first two (clay and lit Cycles; EEVEE where the machine can start it), Pillow for the board; each writes a scored `out/metrics.json` | Blender from setup; Pillow |
| Story and interactive | `story.compile`, `interactive.play` | inkjs in Node for ink; the image's Chrome through puppeteer-core for web builds and pages (DOM steps, DOM assertions, reference screenshots); Godot 4.7 where the image carries the second tool wave; each writes a scored `out/metrics.json` | `story.compile` needs only Python (Node and inkjs add the ink check); `interactive.play` needs Node with inkjs, Godot or Chrome |
| 3D motion | `motion.retarget`, `motion.match` | Blender, NumPy and the motion library (CC0 and CMU mocap) | `motion.retarget` from a file you give it needs only Blender; `motion.match` is refused `NOT_IN_IMAGE` without the library |
| Gestures and expressions for people | `motion.layer`, `motion.gesture`, `face.expression`, `measure.gesture` | No model weights. Our own plain Python with NumPy: one motion laid over another, gestures timed to a transcript, a face as curves, and a reading of the gesture back from the motion | NumPy |
| A preset voice on CPU | `audio.speak.cpu` | Kokoro-82M (Apache-2.0) in its own environment: English only, preset voices, no copy of a person | Refused `NOT_IN_IMAGE` without the model |
| Motion capture and 2D puppets | `video.pose_track`, `face.head_fit`, `puppet.render`, `video.reframe`, `video.hand_check`, `video.people_track` | MediaPipe's Pose and Face Landmarkers (Apache-2.0, CPU) and NumPy (`face.head_fit`: the Face Landmarker's face mesh and head pose); Pillow and FFmpeg draw the puppet `video.reframe` follows a face with YuNet (MIT, already in the image) and `video.hand_check` reads hands with the Hand Landmarker (Apache-2.0, 0.01 GB, already in the image); both untimed until an image build. `video.people_track` uses rtmlib with YOLOX-m and RTMW-x (Apache-2.0, 0.31 GB together): not in an image until its two files are pinned at a build. | `video.pose_track` needs the image's pose models; `puppet.render` needs Pillow, NumPy and FFmpeg |
| Planar track and corner pin | `video.planar_track`, `video.corner_pin` | OpenCV (Apache-2.0, no learned weights) on CPU: Lucas-Kanade points and a RANSAC fit a frame | OpenCV in the vision interpreter |
| Camera solve | `video.camera_solve` | AliceVision 3.3 (MPL-2.0, no learned weights) runs on CPU in the amd64 image. FFmpeg reads the plate, Blender writes the camera and the operation records quality in `out/metrics.json`. | Refused `NOT_IN_IMAGE` without AliceVision; `render setup` names where to unpack its Linux release |
| Real2Sim | `real2sim.reconstruct`, `measure.xray`, `real2sim.fit_pose`, `real2sim.fit_light` | Open3D, scikit-image and OpenEXR in the tool environment. Supply camera data, masks and metric depth for reconstruction. The `image.geometry` depth route needs a GPU. | The tool venv with Open3D, scikit-image and OpenEXR; Docker is the packaged route |
| Physics | `physics.run`, `physics.measure`, `physics.batch`, `physics.control`, `env.rollout`, `demo.generate`, `crowd.run`, `render.sim_env.v1`, `rl.train`, `dataset.render`, `policy.chunks`, `labels.points`, `sensor.simulate`, `dataset.labels`, `policy.train`, `mesh.collision`, `mesh.collision_set`, `measure.mesh_match` | MuJoCo on CPU, including stepwise `physics.control`. `policy.train` fits a small tanh network or a linear policy in NumPy, by behaviour cloning of recorded episodes or by augmented random search on the package; it carries no trained weights and no learning framework. `physics.batch` (MuJoCo Warp) needs a GPU. `mesh.collision` uses CoACD, manifold3d and trimesh on amd64 and arm64. `measure.mesh_match` compares six silhouettes and Chamfer distance. | Refused `NOT_IN_IMAGE` without MuJoCo or the mesh libraries; a mesh that cannot be made watertight is refused `MESH_NOT_WATERTIGHT` |
| Robot logs and datasets | `log.read`, `log.write`, `dataset.read`, `filter.state`, `export.fmu` | No model. Standard-library readers of MCAP (json, ROS 1 and ROS 2 CDR messages), ROS 1 bags and PX4 ULog; an MCAP writer; HDF5 (h5py) and Parquet (pyarrow) readers of LeRobot, robomimic, Minari and D4RL datasets, in the tool venv. |  |
| Scientific datasets | `data.read` | No model. NetCDF classic through SciPy, NetCDF-4 and HDF5 through h5py, DICOM (implicit, explicit, deflated, big endian, RLE Lossless) and GeoTIFF read here with the standard library and NumPy; CF packing undone, DICOM slices stacked by position with their spacing | Needs NumPy; SciPy for NetCDF classic and h5py for NetCDF-4 and HDF5 (`render setup --only python.vision`) |
| Molecules and fluids | `chem.batch`, `particles.batch` | Needs a GPU. `chem.batch` runs OpenMM or MACE-MPA-0 on a G4. `particles.batch` runs Newton MPM or Warp SPH on a G4 or L4. | Refused `NOT_IN_IMAGE` |
| A scene as Gaussian splats | `splat.train` | Needs a GPU (an L4). Brush 0.3.0 (Apache-2.0, no learned weights) trains with Vulkan using the cameras and pictures from `video.camera_solve`. One benchmark took 77 s for 7,000 steps on 120 pictures. Held-out scores are in `out/metrics.json`. | Refused `NOT_IN_IMAGE` |
| Cloth, hair, crowds and fitting | `hair.batch`, `crowd.run`, `physics.fit`, `measure.trajectory`, `physics.optimize`, `measure.convergence` | `hair.batch` needs a GPU. Crowds use NumPy, while fitting, design sampling and search, and trajectory checks use MuJoCo on CPU. `measure.convergence` reads numbers only. Cloth uses a flex model with `physics.run`, or with `physics.batch` on a GPU. | Check the required Python packages for the selected CPU operation. The GPU operations are unavailable. |
| Meshing and field solvers | `mesh.volume`, `fem.solve`, `flow.lbm`, `mesh.flex`, `mesh.from_depth` | NumPy and SciPy on CPU, no other package. `mesh.volume` fills shapes or a closed surface with triangles or tetrahedra. `fem.solve` solves heat, Poisson, elasticity, modes and Helmholtz problems with linear elements. `flow.lbm` runs wind and channel flow past fixed bodies in 2D and 3D by the lattice Boltzmann method. | Refused `NOT_IN_IMAGE` without the graphics Python |
| Structures and stress | `structure.frame`, `mesh.from_cad`, `fea.solve`, `fea.view` | No model weights. PyNite (MIT) solves frames and trusses. Gmsh 4.15.2 and CalculiX 2.21 (both GPL-2.0-or-later) run as their own programs, to mesh a STEP part and to solve its stress, plastic, contact and vibration problems. NumPy draws the result. | Your own Gmsh and CalculiX, and PyNite in the graphics Python |
| Cloth and rope, liquids, granular material, waves and touch on CPU | `cloth.sim`, `particles.cpu`, `waves.solve`, `tactile.patch`, `points.grid` | No model weights. NumPy solvers written here: XPBD cloth and rope, 2D position-based fluids and granular contact with Coulomb friction, a 2D finite-difference wave solver and a Gaussian layer model of a tactile pad. | Needs NumPy in the graphics Python. |
| Liquid in 3D with moving containers | `fluid.sph` | No model weights. SPlisHSPlasH 3.0.0 (MIT), divergence-free SPH on up to 16 threads; a container follows a schedule or a recorded MuJoCo motion, one way. | Refused `NOT_IN_IMAGE` where PyPI has no wheel (Linux arm64). |
| Soft food, dough and grains in 3D | `softbody.mpm` | No model weights. Our own kernels on numba (BSD-2-Clause), up to 16 threads: material points for food, spheres for grains; presses, cuts, squeezes and pours, tools one way. | Material presets are typical values, not measured on anyone's food. |
| Vehicles and motion planning | `vehicle.run`, `plan.motion` | Both use NumPy on CPU: a car with tyre forces, traffic and signals, a wheeled robot, a boat in current and waves, and a quadrotor in wind, each under its own controller; grid, sampling, inverse-kinematics, minimum-snap and retiming planners with their checks. | Check the required Python packages for the selected CPU operation. |
| Vehicles, motion planning and mapping | `vehicle.run`, `plan.motion`, `nav.map`, `crowd.flow` | All use NumPy on CPU: a car with tyre forces, traffic and signals, a wheeled robot, a boat in current and waves, and a quadrotor in wind, each under its own controller; grid, sampling, constrained, inverse-kinematics, gait, minimum-snap and retiming planners with their checks; occupancy mapping with scan matching and particle-filter localisation. | Check the required Python packages for the selected CPU operation. |
| Orbits and fracture | `orbit.run`, `mesh.fracture` | Both use NumPy on CPU: `orbit.run` steps a many-body gravity system with scheduled burns, and `mesh.fracture` cuts a solid into convex Voronoi pieces and writes a MuJoCo model of them for `physics.run`. | Check the required Python packages for the selected CPU operation. |
| Orbits, fracture, heat and lines | `orbit.run`, `mesh.fracture`, `heat.grid`, `line.flow` | All four run on CPU: `heat.grid` conducts heat on a grid of cells with sources and convection (NumPy), `line.flow` runs a production line over a shift by discrete events, `orbit.run` steps a many-body gravity system with scheduled burns, and `mesh.fracture` cuts a solid into convex Voronoi pieces and writes a MuJoCo model of them for `physics.run`. | Check the required Python packages for the selected CPU operation. |
| Motion measures and tracks | `measure.dynamics`, `track.ground`, `video.tag_poses` | All three run on CPU: `measure.dynamics` reads the joint torques, contact forces and base push a recorded `physics.run` motion needed (MuJoCo inverse dynamics), `track.ground` puts `video.people_track`'s people on the floor in metres through a four-mark homography, and `video.tag_poses` tracks printed AprilTags in 6-DoF (OpenCV) for a twin or a fit. | Check the required Python packages for the selected CPU operation. |
| Orbit planning and factory cells | `orbit.transfer`, `orbit.tle`, `mjcf.conveyor`, `measure.clearance` | All four run on CPU: `orbit.transfer` solves Lambert's problem for a two-burn transfer and writes the burns into an `orbit.run` file, `orbit.tle` reads two-line element sets with SGP4 to seed one, `mjcf.conveyor` writes a powered roller conveyor as MuJoCo XML, and `measure.clearance` checks minimum distances and keep-out zones over a recorded motion. | Check the required Python packages for the selected CPU operation. |
| Cloth and rope, liquids, granular material, waves and touch on CPU | `cloth.sim`, `particles.cpu`, `waves.solve`, `tactile.patch`, `points.grid` | No model weights. NumPy solvers written here: XPBD cloth and rope, 2D position-based fluids and granular contact with Coulomb friction, a 2D finite-difference wave solver a Gaussian layer model of a tactile pad, and point clouds binned into MuJoCo heightfields or occupancy boxes. | Needs NumPy in the graphics Python. |
| Mechanisms, soft ground and actuators on CPU | `assembly.mjcf`, `terrain.track`, `fit.actuator`, `ik.coupled` | No model weights. NumPy written here: a CAD assembly written as MJCF with its closed loops as equality constraints and swept by Gauss-Newton, Bekker pressure-sinkage and Janosi-Hanamoto shear for tracks and wheels with ruts as a heightfield, an actuator delay, gain and friction fitted across logs by Nelder-Mead, and damped least-squares inverse kinematics with coupled joints. | Needs NumPy in the graphics Python. |
| Cloth, hair, crowds and fitting | `hair.batch`, `crowd.run`, `physics.fit`, `measure.trajectory` | `hair.batch` needs a GPU. Crowds use NumPy, while fitting and trajectory checks use MuJoCo on CPU. Cloth uses a flex model with `physics.run`, or with `physics.batch` on a GPU. | Check the required Python packages for the selected CPU operation. The GPU operations are unavailable. |
| Collapse and volumes | `structure.collapse`, `volume.vdb` | No model weights. `structure.collapse` breaks elastic joints at a material's stress limits (NumPy) and carries the debris in MuJoCo (Apache-2.0); `volume.vdb` writes numpy grids as OpenVDB with Blender's own module | The graphics interpreter with MuJoCo; Blender |
| Cracks, exploded views and thermal checks | `fracture.crack`, `mesh.explode`, `thermal.register` | All three run on CPU with NumPy: `fracture.crack` grows cracks in a plate by bond-based peridynamics from its toughness, `mesh.explode` makes an assembly's exploded view and a capped section cut, and `thermal.register` lays a thermal camera's clip on a `heat.grid` solve and measures the difference frame by frame. | Check the required Python packages for the selected CPU operation. |
| Policy export and scanned scenes | `policy.export`, `real2sim.mjcf` | `policy.export` writes a trained policy as ONNX by hand and checks it in ONNX Runtime (the ML Python) against the policy itself, with bounds and timing; `real2sim.mjcf` assembles reconstructed parts into an MJCF scene and fits each moving part's hinge or slide from its captured states (NumPy, Open3D for a point cloud's Poisson surface). | Check the required Python packages for the selected CPU operation. |
| Content Credentials | `media.credentials` | c2pa-python 0.39.1 (MIT OR Apache-2.0) in the graphics Python signs a C2PA manifest into a delivered still, clip, sound or PDF with the caller's certificate chain, and reads one back, no learned weights | `pip install c2pa-python` in the graphics Python |
| Camera from one picture, weights on demand | `image.calibrate` | GeoCalib (Apache-2.0 code, CC-BY-4.0 weights, 0.12 GB pulled on the first call, never in an image) on CPU with kornia: focal length, roll and pitch of a still, with their uncertainty | GeoCalib and kornia in the ML Python, the weights fetched by hash |
| Scripts | `sandbox.run` with Python, Node.js or Bash | Plus the [supporting tools](#supporting-tools-for-your-scripts) | Python 3.12+; Git Bash on Windows |
| Diagrams, slides, design tokens and terminal recordings | `d2.render`, `slides.marp`, `tokens.build`, `terminal.record` | No model weights. D2 (MPL-2.0), Marp CLI (MIT), Style Dictionary (Apache-2.0), and VHS (MIT) recording through ttyd (MIT) | Install the same tools |
| Film stocks and tone mapping | `color.film_lut`, `image.tonemap` | No learned weights. spectral_film_lut (MIT) models a stock from its published datasheets; Tony McMapface (MIT OR Apache-2.0) is a display-transform LUT | Python with the same package and LUT |
| Vector, font, PNG, QR code and brush painting | `svg.simplify`, `font.msdf`, `image.png_shrink`, `image.qrcode`, `image.mypaint` | No model weights. picosvg (Apache-2.0), msdfgen (MIT), pyoxipng (MIT), python-qrcode (BSD-3-Clause), libmypaint (ISC) with the MyPaint brushes (CC0-1.0) | Install the same tools |
| Camera pose, picture matching and optical flow | `image.camera_pose`, `image.match`, `video.flow_raft` | PoseLib (BSD-3-Clause), no weights; LightGlue with DISK through kornia (Apache-2.0, 0.05 GB pulled on demand); SEA-RAFT's medium Spring model (BSD-3-Clause, 79 MB), on CPU | Refused `NOT_IN_IMAGE` without them |
| Skin weights for worn pieces and rigid drops | `mesh.skin_transfer`, `blender.rigid_drop` | No learned weights. Robust weight transfer by weight inpainting, its MIT sample code ported to NumPy and SciPy; Blender's rigid body world (Bullet) | NumPy and SciPy; Blender |
| Speech isolation, restoration, watermark and mastering | `audio.isolate_voice`, `audio.restore`, `audio.watermark`, `audio.master_match` | On CPU: Inworld's voice isolator (Apache-2.0, 0.26 GB pulled on demand), LavaSR v2 (Apache-2.0, 57 MB), AudioSeal (MIT, 0.09 GB pulled on demand), and Matchering 2.0.6 (GPL-3.0, run as its own program) | Refused `NOT_IN_IMAGE` without them |

</details>

Browser operations need `--shm-size=2g` in Docker. H.264 is an opt-in OpenH264 download, and there is no HEVC. A
self-hosted engine offers no GPU operation, even when Blender, Chromium or a model package is present.

## Find it, follow it, cut it out

Name a thing in words. `image.detect` boxes it on a frame; `video.segment` follows it through a clip and gives its
matte. Both run on CPU, in the open image too.

<img src="media/ml-detect.webp" width="880" alt="A frame of Rain, and the same frame with a box round the duck and one round the boots">

Two phrases in, two boxes out, each with its score.

<img src="media/ml-track.webp" width="880" alt="Three frames of the duck drifting across the water, and below each the duck alone, cut out by its matte">

“a rubber duck”, found on the first frame of a 2 s clip and followed through all 48. Below, each frame through its
matte. 104 s on 16 vCPU.

<details>
<summary>Getting a clean matte</summary>

A label alone can bring back only the head of someone half hidden. A box round the whole person, or a point on each
visible part, brought back head and coat.

</details>

## Two classes of weights

| Class | Where the weights are | Rule |
| --- | --- | --- |
| In the image | Baked into the worker image, checked by size and hash at the bake | A set of about 1 GB or less |
| On demand | The engine's weights store; pulled onto a machine the first time a call needs them, then kept on its disk | Larger sets, each admitted by name, one manifest each in `images/weights/` |

A row below says "on demand" when its weights are in no image. The first call of such an operation on a fresh machine
also pulls its weights, and its listing row says how many bytes. See [Weights pulled on demand](weights-on-demand.md).

## The ML set

All but `audio.separate` need a GPU, so the hosted service refuses them today. Earlier CPU benchmark timings below
describe historical experiments. They do not establish a CPU fallback. In SuperDirector, check `eligibleMachines` and
`requiresGpu` in `render_ops` when available. The `compute` field selects a request row. Even a
`cpu` row may need a GPU. The engine’s `ops_list` uses `machines`. The open image lacks this ML set.

| You want | Operation | Model | Historical measurements from December 2026 |
| --- | --- | --- | --- |
| A written line performed to a direction | `audio.speak` | Qwen3-TTS 1.7B | 9.5 s of speech in 92 s on an L4, 152 s on 16 vCPU, mostly first load |
| A filmed mouth that says a new line | `video.lip_sync` | MuseTalk 1.5 | 81 frames of 720p in 66 s on an L4; about 32 s per second of shot on CPU |
| The same, with the mouth drawn at 512 pixels for a close-up | `video.lip_sync.sharp` | LatentSync 1.6 | Not measured on any machine yet |
| A shot graded to a reference, as a LUT | `video.grade_match` | ModFlows | 4 s of 720p in 20 s on CPU |
| One light added to a shot | `video.relight` | Depth Anything V2 Small | 48 frames of 720p in 43 s on CPU |
| A higher frame rate | `video.interpolate` | FILM | 47 new 720p frames in 38 s on an L4 |
| More pixels | `video.upscale` | SeedVR2 3B | 30 frames of 360p to 1080p in 208 s on an L4 |
| A still face that performs a filmed performance | `video.portrait_animate` | LivePortrait (MIT, 0.64 GB, its human weights, faces found by YuNet) | A 5 s 512x512 driver on a 512x512 still in 23 s a call on an L4, 35 s the first on a cold machine (10 Dec); identity 0.91, expression off by 0.17 of each move's range |
| A still's metric depth, normals and field of view | `image.geometry` | Depth Anything 3 Base (Apache-2.0, 0.54 GB) with Metric Video Depth Anything Small (Apache-2.0, 0.12 GB) for the metres | Unmeasured on its own class since the change of model (14 Dec 2026) |
| How well sounds match a text, or sound like a reference set | `measure.audio_match` | LAION CLAP larger_clap_general (Apache-2.0), stripped to fp16 (0.39 GB) | A cold call in 7.4 to 16.8 s on an L4, FAD over 20 against 20 clips in 13 s (10 Dec); the same instrument at 0.97 cosine, another at 0.40 |
| A song or a mix split into vocals, drums, bass and the rest | `audio.separate` | Demucs htdemucs (MIT, 0.08 GB), on CPU | Untimed until an image is baked with it |
| A still as Gaussian splats for `blender.render` | `image.lift_to_splat` | None of its own: `image.geometry`'s depth, or Depth Anything V2 Small scaled by you | 786,432 splats in 1.1 s from `image.geometry`'s file, 11 s with Depth Anything (L4, 10 Dec); rendered back, match 0.977 |
| A filmed person's body motion as BVH on a 53-joint human skeleton, checked against the picture, optionally put on a figure | `video.mocap` | MoCapAnything V2 (MIT, 0.46 GB) with DINOv2-L (Apache-2.0, 0.61 GB in half precision) and the image's BiRefNet lite matte (MIT) | 5 s of 1080p in 25 s a call with the weights in page cache, 39 s on an empty page cache, 33 s with a figure, on an L4 (10 Dec); body joints 10 cm from the truth on a rendered walk (fingers 25 cm) |
| A 3D face that speaks a line, as ARKit curves | `face.from_audio` | NVIDIA Audio2Face-3D v3.0 | The same steps on a G4, 8 December 2026: a 10 s line's network in 0.19 s on the GPU, 2.4 to 4 s on 48 CPU threads, and its solve in 1 s |

<img src="media/ml-interpolate.webp" width="880" alt="The duck's head in two frames of Rain and in the frame made between them, its eye circled in each">

Two frames 1/24 s apart, and the one `video.interpolate` made between them: the eye lands halfway. 21 new frames for
a 22-frame clip, 277 s on 16 vCPU.

<img src="media/ml-upscale.webp" width="880" alt="The duck from a small copy of Rain, enlarged plainly and enlarged by the model">

The same duck from a 640 x 360 copy of Rain: plain scaling, then `video.upscale` (24 frames in 170 s on the L4
machine). It invents detail. Never use it as evidence of what a camera saw.

<img src="media/ml-speech.webp" width="880" alt="The waveform of a spoken line, and under it each word of the transcript at its time">

A line spoken by `audio.speak` in a preset voice (65 s on the L4 machine), read back by `audio.transcribe` word for
word, each word at its time (6 s on 16 vCPU).

`face.from_audio` turns a line into the 52 ARKit blendshape curves (`jawOpen`, `mouthClose`, `eyeBlinkLeft` and the
rest), 16 tongue curves, the lower jaw's transform and each eye's rotation, at 60 or 30 frames a second, in
`out/face.json`. Pick one of the model's three speaking styles (`Claire`, `James`, `Mark`) and, if you want a mood, send
an emotion curve over its ten emotions as `.json` keys. The same line, style, curve and `seed` give the same curves.
The weights are under the NVIDIA Open Model License; the emotion model that would guess the mood from the voice is not
carried, so you write the mood. Key the curves onto shape keys of the same names (`render-studio-animation`).

`human.build` makes an open human figure in Blender with MPFB2 (GPL-3.0-or-later) from the MakeHuman CC0 assets: a
small cast `.json` names the body's proportions, skin, hair, clothes and skeleton, and the figure always carries the 52
ARKit shape keys under `face.from_audio`'s names. It writes a `.blend`, a GLB and a report of its height, joints and
face keys. `face.readback` reads a rendered face back with MediaPipe's Face Landmarker and reports how many frames the
mouth lags the sound. Both have CPU image checks. Those checks do not establish likeness or lip-sync quality.

`motion.retarget` puts motion on a figure: a `.bvh`, `.fbx` or `.glb` (mocap or any animated skeleton), or the strips
`motion.match` chose. Bones are matched by name, and each figure bone turns as its source bone turns from rest, so the
two rest poses need not agree. The cleanup passes (a low-pass for jitter, root drift, grounding, foot locking by
two-bone leg IK, joint clamps) are each scored with `measure.motion`'s jerk, skate and penetration before and after.
`motion.match` walks a path of points and intents through the image's motion library: 236 clips from Quaternius's
Universal Animation Libraries (CC0-1.0) and 149 CMU motion-capture takes, retargeted once onto one skeleton (about 14
MB). Sets under non-commercial terms, such as AMASS, and Mixamo's animations are not in it. The CPU image checks include both operations.

`video.pose_track` is markerless capture from a filmed person: MediaPipe's Pose and Face Landmarkers (Apache-2.0, on
CPU) read each frame, and the body becomes a BVH clip with CMU bone names that `motion.retarget` puts on any figure,
twist included; the face becomes the 52 ARKit curves in `face.from_audio`'s `face.json` schema. Models that need
SMPL, SMPL-X or InsightFace are non-commercial and are not used. Fingers are not tracked. `puppet.render` draws a 2D
cut-out puppet (picture layers with pivots) from the same files: keyed curves, a motion file or BVH seen from the front
or side, and a face file that swaps the mouth, so a drawn film reuses the voice, face and motion steps. Both write a
`render.motion.v1` file for `measure.motion`. The CPU image checks cover both operations.

`video.camera_solve` finds the camera that filmed a plate, so CG can be laid on it: AliceVision's SIFT features,
matched along the plate, and its global structure-from-motion solve, with one lens (focal, principal point and a
radial k1) for the whole plate. It writes every frame's camera, a Blender camera keyed on every frame, the points and a
reprojection report, and refuses `CAMERA_SOLVE_UNRELIABLE` when too few frames solve, the points land off where they
were seen, or too few points were tracked. In the 9 Dec 2026 bake-off it beat Depth Anything 3's camera head on every
plate with a known camera (render-engine.md, Camera solve). A camera that only turns provides no translation for triangulation.

`image.pixel_clean` turns what an image model drew as pixel art into real pixel art: @xprite/pixelate (MIT, about
1 MB, no model) finds the grid the model drew on, uneven cells included, takes one colour a cell and merges stray
colours, so the result is the art at 1x. It won a bake-off on 10 Dec 2026 against pixel-art-fixer, Pixel Snapper and
fast-pixelizer on pixel-bench's suites and on 57 pictures of our own. Several frames share one grid and one palette, so an animation does not shimmer; frames that disagree on the grid are
refused `PIXEL_GRID_UNRELIABLE`. `convert` pixelates any picture at a chosen width instead. The CPU image checks include pixel cleanup.

`audio.speak` makes synthetic voices only, from nine presets or a voice you describe. It copies no one. Send
`takes: 3` to hear each line three ways, pick by ear, and read the pick back with `audio.transcribe`.

<details>
<summary>A line to send, how clips are read, and how to check each result</summary>

```json
{"lines": [
  {"text": "I waited on that platform until the last train left, and you never came.",
   "direction": "Furious, barely holding it together.", "voice": "ryan"},
  {"text": "You look cold. Come in, the kettle is on.",
   "design": "An old sea captain, low gravelly voice, slow, tired but kind."}
]}
```

Clips are read upright, at one steady frame rate, and sound is cut or padded to the picture. `video.upscale` takes at
most 600 frames at 1080 and 150 at 2160. On a GPU, `video.segment` tracks there too: 96 frames of 720p with two
objects took 83 s on an L4.

- `video.lip_sync`: `out/report.json` says how the mouth's opening follows the line's loudness, and at what lag. A
  spoken line gave 0.62 (from -0.03); whispered lines scored about 0.3, where the number means little, so watch those
  with sound.
- `video.lip_sync.sharp`: the same measure, `join_flicker` (the mouth's change at the joins between windows against
  the frames between them; about 1 is steady) and, with a transcript, whether the lips closed at each p, b and m.
- `video.grade_match`: the result's mean Lab should lie between the shot's and the reference's. Images built after 1
  December 2026 hold each channel to what `strength` asks; on an older one, send 0.3, 0.5 and 1 as items and keep the
  one in between. Check skin either way.
- `video.relight` makes no cast shadows. `out/light.mp4` and `out/depth.mp4` let you composite it yourself.

The hosted service's GPU image, not in use today, uses `render/images/render_ml.sh` and a CUDA build of PyTorch. CUDA and cuDNN have
their own NVIDIA licences. The open Docker image has no GPU tier.

</details>

## Fixes through a whole clip

`video.face_swap` and `video.hand_repair` change a region on every frame that needs it, not on one still. Each
follows its region through the clip (the largest face with YuNet; each hand with MediaPipe's Hand Landmarker), cuts it
with a margin, runs the model on the cut with the same seed on every frame, averages the model's change with its
neighbouring frames' change, feathers the result back and keeps the source's sound. Both reports carry `flicker`: the
change between neighbouring frames inside the region against outside it, for the source and for the output, and
`steady` true or false. The limits behind `steady` are design values, not measured on filmed clips.

Their weights are in no image. Each set has a manifest in `images/weights/` with the publisher's file list, sizes and
SHA-256 hashes; a machine pulls a set the first time a call needs it, and a service that has not mirrored it answers
`WEIGHTS_NOT_MIRRORED:<set>`.

| Operation | Weight sets | Size | Licence | Measures in `out/report.json` |
| --- | --- | --- | --- | --- |
| `video.face_swap` | `flux2-klein-4b`, `bfs-head-swap-klein-4b` | 15.98 GB and 0.37 GB | Apache-2.0; MIT | `identity` (the cosine of `video.face_match` against the person's own picture, before and after), `flicker` |
| `video.hand_repair` | `sd15-inpaint`, `handrefiner-depth-control` | 2.13 GB and 0.72 GB | CreativeML OpenRAIL-M (commercial use allowed, with a list of banned uses); Apache-2.0 | `hand_check_before`, `hand_check_after` (failing frames and pass rate), `flicker` |
| `video.face_restore` | `restoreformer-pp` | 0.29 GB | Apache-2.0 | `sharpness` (the variance of the Laplacian inside the face, before and after), `flicker`, the consent record's hash |
| `video.matte_refine` | `vitmatte-small-composition-1k` | 0.10 GB | Apache-2.0 | `soft_fraction`, `unknown_fraction`, `flicker` (the matte's change between frames inside the edge band, hard and soft) |

Not yet verified: neither model has run. Both operations are tested with a stand-in model on made frames, so the
following, the cut, the feather, the averaging and the measures are proven, and the picture quality, the speed on a
G4 and the memory are not. `video.face_swap` is for a person's own face, with the documented consent of that person
and of the person in the clip. `video.hand_repair` draws its depth guide from the landmarker's 21 points instead of
HandRefiner's fitted MANO mesh, whose licence is non-commercial; how well the control model follows that guide is
unmeasured. The two sets' small configuration files were hashed from the publisher's text and checked against the
publisher's own Git blob ids; the large files carry the publisher's listed SHA-256.

`video.face_restore` and `video.matte_refine` (`worker/video_restore.py`) are built the same way. `video.matte_refine`
is still unproven: a stand-in model in the tests, no real run, no speed. `video.face_restore` changes a person's face
and is refused without the `render.consent.v1` record. Its checkpoint's publisher lists a size and no hash; a cloud
machine fetched the release file, checked its size and wrote its sha256 into the manifest (14 Dec 2026), and the mirror
took it. One whole-clip run on an L4 (the worker's own weights pull, a generated face clip of 185 frames at 768x768, a
synthetic consent record): 68 s cold and warm, the same output both times, flicker steady, every frame's face found. It
was trained on FFHQ, whose pictures carry a non-commercial licence of their own; the weights are released under the
repository's Apache-2.0 licence, and that is the licence read here.

## Faces and voices

Read the [identity skill](../skills/render-box-identity/SKILL.md) first. Obtain documented consent from
everyone whose face or voice is used or replaced. Standalone calls provide a `render.consent.v1` record.
Only the presenter preparation, take checks and Chatterbox speech conversion can instead receive a Product-signed
`render.tracked_self.v1` binding for the verified account owner. The worker validates the operation, expiry and
file hashes before loading models. Missing or mismatched records return `CONSENT_REQUIRED` or `CONSENT_MISMATCH`.
`video.hand_repair` and `face.from_audio` change no identity and take none. `video.face_replace` replaces a face in an existing shot.
`video.character_reference` uses MediaPipe and SFace to select views from a 10–30 second head turn and check new takes against the real key frame.
Direct uploads require at least 1080 pixels on the short side, including uploads by a tracked account owner.
Only an original post from that owner's tracked account can use a minimum of 720 pixels on the short side.
Product must sign `sourceKind` as `tracked_post` together with the exact video digest for `prepare`.
A handle or a caller-supplied label cannot change the minimum. Generated takes still require 1080p.
Compare the contact sheet and approve each turn before reusing it. For the speaking take use the person's own recording or a stock voice (`audio.speak.cpu`): copied voices are not offered now. Verify the words and lip timing before approving it.

`audio.voice_convert` transfers a recorded performance to a reference voice; it is not offered now. `audio.clean` reduces noise
while keeping the take’s length. These three operations use CPU workers.
To match mouth movements to a new line, `video.lip_sync` needs a GPU (a G4 or L4), which no machine has today.

<img src="media/ml-clean.webp" width="880" alt="Two spectrograms of the same spoken line: with rain under it, and after cleaning">

That spoken line with Rain's rain mixed under it, before and after `audio.clean`: the rain is gone and the length is
the same to the sample. 3 s of work on 16 vCPU.

<details>
<summary>What each one keeps, what it costs, and what it cannot do yet</summary>

| Operation | What it keeps | Measured once, 16 vCPU |
| --- | --- | --- |
| `video.face_replace` (MediaPipe Face Landmarker) | Every pixel outside the matte is the source's: a difference of 0 in every run. Both faces of a two-shot kept one track id over 192 frames. | 4.92 s per input second on a 1920x1080 two-shot, at most 4,363 MiB |
| `audio.voice_convert` (OpenVoice V2) | Exactly the source's sample count; all 15 stretches of speech stayed within a frame. | 0.19 s per input second with model load, 0.13 s warm; 1.5 GiB |
| `audio.clean` (DeepFilterNet, or FFmpeg `afftdn`) | Sample rate, channels and length. On a noisy 40 s take `deepfilternet3` raised the SNR from 11.9 to 17.5 dB; `ffmpeg_afftdn` lowered it to 7.7 dB. | 0.185 s per input second, or 0.027 s for `ffmpeg_afftdn` |

- A still donor plate cannot move its mouth or eyes, so a close-up reads as a mask. Past a head turn of about 45
  degrees only a cheek patch is replaced. Track ids do not survive a cut, so run one shot per call.
- The voice model works at 22,050 Hz, so a converted take carries nothing above about 11 kHz. No watermark is added,
  and no one has listened to the measured take.
- One `audio.clean` call takes up to ten minutes of stereo at 48 kHz. Outside Linux x64 there is no `deep-filter`
  unless you install it; `ffmpeg_afftdn` still runs.

The `identity` CI job ([`render/ci/identity_check.py`](../render/ci/identity_check.py)) checks that the face and voice
operations refuse a call without consent, then runs them on drawn patterns and computed tones, which show and voice
nobody, and checks these guarantees there. It does not check that a face is found and tracked. `audio.clean` runs on a
public-domain reading. The job keeps only pass or fail and the numbers.

</details>

## Supporting tools for your scripts

The open image also carries tools with no operation of their own, for scripts you run in `sandbox.run`: the light set
and wave two. Each has a build check that runs one small real task. The hosted image carries the light set and wave
two's Python group. On a native host, install them yourself.

<details>
<summary>Notes for using them in a script</summary>

The amd64 and arm64 builds check small fixtures. Check your own input separately for quality.
Tools available through native setup depend on the host. Use `render setup --json` to inspect them.

- Browser libraries load offline from `/opt/tools/vendor/<lib>/`. Map `three` to
  `/opt/tools/vendor/three-0.187.0/three.module.js`; the other Three.js, 0.147.0, is HyperFrames'.
- Weights load offline from `/opt/tools/models/<name>/`. Nothing downloads at run time.
- FluidSynth (its library links GPL readline), `scsynth` and `melt` run as programs of their own, never inside yours:
  `fluidsynth -ni -q -r 44100 -T wav -F out.wav /usr/share/sounds/sf3/MuseScore_General_Full.sf3 song.mid`.
- Call beat_this with `dbn=False`; `checkpoint_path="final0"` works offline.
- Godot's Movie Maker needs a display: `xvfb-run -a -s "-screen 0 1280x720x24" godot --path <project>
  --rendering-driver opengl3 --write-movie out.png --fixed-fps 30 --quit-after <frames>`.
- ImageMagick refuses PostScript, PDF, URLs and every delegate, and caps memory and time.
- supervision has no PyAV, so its video readers do not work. Rhubarb is amd64 only.

</details>

Every tool, where it lives and what it was measured doing is in the [reference](#reference) at the end.

## Held, left out, and not built yet

<details>
<summary>What is held back, left out or not built yet, and why</summary>

| Candidate | Where it stands |
| --- | --- |
| FFmpeg 9.1, whisper.cpp 1.9.6, HyperFrames 0.9.102 | Held: each measured fine, but replaces a version the tutorials depend on. |
| sand3d | Held because it needs Blender at build time. The image already includes MPFB2 for `human.build`. |
| auto-editor, KTX-Software, faustwasm, dragonbones-pixijs | Left out over licences: built-in x264 and x265, an OpenGL-only file, AGPL functions, no licence text. |
| Real-ESRGAN, SwinIR, Crucible | Left out: too slow on CPU. |
| GFPGAN, CodeFormer, GPEN, SAM 3D Body | Left out over licences, read as text 13 Dec 2026: parts under CC BY-NC-SA and NVIDIA's licence; S-Lab License 1.0 (non-commercial); no licence file; Meta's own SAM License. |
| Practical-RIFE, Kokoro, pyannote.audio, skia-canvas | Licence check first. |
| More MediaPipe models, basic-pitch, TripoSR, COLMAP, GPAC, Rive and others | Measure again: the install or its task failed. |
| `media.evidence` in the open image | Requires FFmpeg’s GPL `blackframe` filter, missing from the bundled LGPL build. |
| The timeline, audio, glTF, colour, game-engine and CPU vision tools in the image | Measured on synthetic fixtures or with nobody in frame; each needs a labelled real fixture. |
| faster-whisper, WhisperX, Canary, RNNoise, Piper; Motion Canvas, Revideo, MoviePy, OpenToonz | Proposed. |
| GPU render and media adapters; COLMAP, Nerfstudio, gsplat; TRELLIS, Wan, FLUX, ComfyUI | Deferred for the self-hosted image, which has no GPU tier. |

Nothing is planned for GSAP, Remotion, Unity, Unreal Engine, Havok, commercial renderers, or plug-ins without a clear
distribution path.

</details>

To move a row, open an issue with the `software-support` label and bring a small redistributable input, the exact
command, the expected output, and the hosts you ran it on.

## Reference

### Reference: the light set

<details>
<summary>Every tool in the light set, with sizes and timings</summary>

Installed into the candidate image and measured once on 27 November 2026, on GitHub's 2 vCPU runners. Paths are under
`/opt/tools/` unless they start with `/`. MB installed and timings are amd64 / arm64, on synthetic fixtures unless
named. The set adds about 835 MB on amd64 and 680 MB on arm64.
[Licences](../THIRD_PARTY_NOTICES.md#components-added-as-the-light-set).

| Tool | Where | MB | Measured |
| --- | --- | --- | --- |
| thorvg-python 1.1.3 (ThorVG 1.0.4) | `gfx` | 2.94 / 2.72 | Build check only |
| trimesh 5.2.2 | `gfx` | 2.08 / 2.08 | A 32,512-face sphere to GLB and back: 143 / 102 ms |
| OpenImageIO 3.2.2.0, OpenColorIO 2.6.0, colour-science 0.4.7 | `gfx` | 130.88 / 130.57 | OCIO ACEScg to display on a 1080p EXR: 6.93 / 0.89 s |
| PySceneDetect 0.7.3 | `venv` | 1.91 / 1.91 | A 20 s clip with 4 cuts: all 4 found, 0.030 / 0.023 s per input second |
| mido 1.3.3 with FluidSynth | `venv` | 0.15 / 0.15 | 30 s of MIDI: 0.18 / 0.12 s per output second |
| pysubs2 1.9.1 | `venv` | 0.15 / 0.15 | 500 cues loaded, shifted, saved: 13 / 15 ms |
| OpenTimelineIO 0.18.1 | `venv` | 2.30 / 2.22 | Two cuts read, written, reread equal: 6.6 / 6.4 ms |
| MediaPipe pose (lite, full) and hand | `models` | 23.0 / 23.0 | 10.3, 11.2, 8.9 / 16.5, 17.5, 19.9 ms per empty 640x480 frame |
| YuNet 2023mar, SFace 2021dec | `models/opencv-zoo` | 38.93 / 38.93 | YuNet 14.7 / 13.2 ms a frame |
| librosa 1.0.1 | `ml` | 42.41 / 51.18 | Beats, onsets and chroma: 0.0038 / 0.0036 s per input second after a first call |
| beat_this 1.1.0, torchaudio 2.11.1 | `ml` | 96.56 / 96.67 | 0.089 / 0.101 s per input second, no DBN |
| Depth Anything V2 Small | `models/depth-anything-v2-small` | 99.18 / 99.18 | 1.42 / 2.21 s a 518 px frame |
| Roboflow trackers 2.7.1, supervision 0.32.3 | `venv` | 65.47 / 68.37 | Build check only |
| glTF Transform 4.5.1 (meshoptimizer, Draco) | `gltf` | 55.50 / 55.24 | Five commands on a 790 KB sphere: 2.39 / 2.37 s |
| Rhubarb Lip Sync 1.14.0 | `rhubarb`, amd64 only | 166.61 / – | 15 s of a LibriVox reading: 1.13 s per input second |
| `vmaf` (libvmaf 3.2.1) | `bin/vmaf` | 1.97 / 1.67 | A 2 s 720p pair: 18.6 / 20.3 ms a frame |
| FluidSynth 2.3.4 (Ubuntu) | `/usr/bin/fluidsynth` | 18.96 / 19.93 | Version only |
| MuseScore General SoundFont 0.2.1 | `/usr/share/sounds/sf3/` | 85.98 / 85.98 | Size only |

</details>

### Reference: wave two

<details>
<summary>Every tool in wave two, with sizes and CPU cost</summary>

Each installed on its own into a copy of the open image and measured on 27 November 2026, on GitHub's 4 vCPU runners.
MB is what each tool added, so a shared dependency counts in every row that uses it; counted once, wave two adds about
2.7 GB on amd64 and 2.6 GB on arm64. CPU seconds per unit, amd64 / arm64. `RENDER_WAVE2=1` in `carries/open.env`
switches it on, one file per group in [`images/open/wave2/`](../render/images/open/wave2/).
[Licences](../THIRD_PARTY_NOTICES.md#components-added-in-wave-two); Parakeet's weights are CC-BY-4.0.

| Tool | Where | MB | CPU s |
| --- | --- | --- | --- |
| pyloudnorm 0.2.0 | `venv` | 0.03 / 0.03 | 0.000535 / 0.000495 per input s |
| uharfbuzz 0.57.0 | `gfx` | 5.14 / 5.01 | 5.6e-06 per string |
| pretty_midi 0.2.11.post0 | `ml` | 0.43 / 0.43 | 8.1e-05 / 6.1e-05 per note |
| Silero VAD 6.3 | `ml` | 8.24 / 8.24 | 0.0034 / 0.0070 per input s |
| OpenCV Zoo VitTrack 2023sep | `models/opencv-zoo` | 0.73 / 0.73 | 0.0082 / 0.0097 per frame |
| LaMa big-lama ONNX | `models/lama` | 208.04 / 208.04 | 4.21 / 12.7 per 512x512 inpaint |
| RapidOCR 3.10.0, PP-OCRv5 mobile | `ml`, `models/pp-ocrv5` | 233.61 / 164.9 | 1.49 / 1.48 per 1080p frame |
| docTR 1.2.0 | `ml`, `models/doctr` | 367.84 / 298.65 | 4.06 / 6.17 per 1080p page |
| RF-DETR 1.12.1 Small and Seg Small | `ml`, `models/rf-detr` | 686.78 / 617.63 | 0.885 / 1.45 per 640x480 frame |
| Video Depth Anything Small (v1.3.1) | `models/video-depth-anything-small` | 276.04 / 206.88 | 1.21 / 1.47 per frame |
| SpeechBrain 1.1.2 ECAPA | `ml`, `models/spkrec-ecapa-voxceleb` | 101.61 / 99.79 | 0.058 / 0.093 per input s |
| Parakeet TDT 0.6B v3 (int8), onnx-asr 0.12.0 | `ml`, `models/parakeet-tdt-0.6b-v3` | 677.63 / 677.63 | 0.132 / 0.104 per input s |
| Rapier 0.21.0 | `vendor/rapier` | 34.89 / 34.89 | 0.0035 / 0.0026 per step, 1000 balls |
| Jolt Physics 1.1.2 (WASM) | `vendor/jolt-physics` | 50.0 / 50.0 | 0.0078 / 0.0066 per step, 1000 spheres |
| Anime.js 4.5.0 | `vendor/anime` | 2.36 / 2.36 | 0.022 / 0.014 per frame |
| PixiJS 8.23.0 | `vendor/pixi` | 90.03 / 90.03 | 0.212 / 0.082 per frame |
| KAPLAY 3001.0.19 | `vendor/kaplay` | 4.38 / 4.38 | 0.031 / 0.019 per frame |
| Phaser 4.2.1 | `vendor/phaser` | 115.36 / 115.36 | 0.32 / 0.156 per frame |
| PlayCanvas 2.24.3 | `vendor/playcanvas` | 72.43 / 72.43 | 0.473 / 0.166 per frame |
| three-mesh-bvh 0.10.0, three 0.187.0 | `vendor/three-mesh-bvh`, `vendor/three-0.187.0` | 23.97 / 23.97 | 6.5e-06 / 5e-06 per raycast |
| React Three Fiber 9.8.2, React 19.3.1 | `vendor/r3f` | 34.44 / 34.44 | 0.278 / 0.121 per frame |
| react-postprocessing 3.2.2 | `vendor/postprocessing` | 50.57 / 50.57 | 1.96 / 0.769 per frame |
| Theatre.js core 0.7.2 | `vendor/theatre` | 1.89 / 1.89 | 0.015 / 0.012 per frame |
| Tone.js 15.1.22 | `vendor/tone` | 9.24 / 9.24 | 0.085 / 0.097 per s of audio |
| Bone-2D player 1.7.0 | `vendor/bone2d` | 0.2 / 0.2 | 0.107 / 0.069 per frame |
| SVGO 4.1.0 | `svgo` | 7.99 / 7.99 | 0.011 / 0.0076 per file |
| Vex 0.1.0 | `vex` | 4.87 / 4.35 | 0.116 / 0.091 per PNG |
| Chirp 0.1.0 | `chirp` | 4.63 / 4.11 | 0.123 / 0.093 per output s |
| Godot 4.7.2-stable | `godot` | 146.41 / 137.95 | 0.613 / 0.563 per headless run |
| Xvfb, for Godot Movie Maker | `/usr/bin/Xvfb` | 3.43 / 4.06 | 0.264 / 0.312 per 720p frame |
| Assimp 5.3.1 | `/usr/bin/assimp` | 10.91 / 10.46 | 0.103 / 0.101 per conversion |
| Shaka Packager 3.9.3 | `bin/packager` | 10.29 / 9.74 | 0.011 / 0.0073 per media s |
| MediaInfo 26.10 | `/usr/bin/mediainfo` | 9.89 / 9.33 | 0.012 / 0.012 per file |
| Csound 6.18.1 | `/usr/bin/csound` | 10.7 / 11.68 | 0.041 / 0.033 per output s |
| SuperCollider scsynth 3.13.0 | `/usr/bin/scsynth` | 9.45 / 11.8 | 0.0065 / 0.0060 per output s |
| MLT 7.42.0 (`melt`) | `mlt` | 2.33 / 2.53 | 0.016 / 0.012 per frame |
| ImageMagick 7.1.2-36 | `imagemagick` | 26.03 / 31.73 | 0.462 / 0.433 per megapixel |
| gltfpack 1.3.0 (WASM) | `gltfpack` | 0.35 / 0.35 | 0.068 / 0.075 per file |
| OpenUSD usd-core 26.11 | `gfx` | 216.74 / 219.98 | 0.789 / 1.22 per 1000 prims |
| MVE and texrecon | `mve/bin` | 91.27 / 89.23 | 8 / 6.97 per input view |
| Kiln, resvg-js 2.6.2 | `kiln` | 4.68 / 4.16 | 0.437 / 0.489 per model |
| Open3D 0.20.0, scikit-image 0.26.0, OpenEXR 3.5.5 (with Plotly and Dash, which Open3D imports), measured 10 Dec 2026 on GCE n2-standard-8 / t2a-standard-4 | `real2sim` | 421 / 220 | 1.3 / 2.1 per `real2sim.reconstruct` of three small frames |

</details>

<!-- newest-first: start (written by docs/index/first_published.py) -->

## Models by first publication, newest first

Always try the newer model. Every model, weights set, method, paper and toolkit carries the date it was first published, read from its primary source; tool calls show it beside each choice, and alternatives are listed newest first. Take the newest that meets the licence rule (open licences only) and the size rule (a file of 1 GB or less and a warm call under 30 s on the GPU, or weights pulled on demand for the larger lanes). Keep an older one only for an advantage its entry names in `older_wins_when`: a vertical task, a measured quality edge, size or speed. An unknown date stays unknown, with its reason.

Baked models ride in the images; weights sets are pulled on demand from the store ([weights on demand](weights-on-demand.md)). Groups of models that do the same job, with the newer candidates under trial, are in `docs/index/model-groups.json`; every newer model the index holds for a job, with its decision (trial, keep or reject) and reason, is in `docs/index/model-candidates.json`.

Each line says what the model is best for, what it is not for and what to use instead, with evidence in `docs/index/model-boundaries.json` (left out where none was found).

| Model | Where | Licence | First published | Source | Boundaries |
| --- | --- | --- | --- | --- | --- |
| motion-library | baked into the image | CC0-1.0 AND LicenseRef-CMU-Mocap | published 2026-12-08 | `git commit 49730f5608` | Best for ready animation clips for rigged characters. Not for motion from a specific video: use mocapanything-v2 from video. |
| talkinghead | weights on demand | Apache-2.0 | published 2026-11-26 | [source](https://huggingface.co/ampixa/talkinghead/commits/main) | Best for one photo plus speech to a talking head. Not for unchecked languages beyond Nepali and English. |
| inworld-voice-isolator | weights on demand | Apache-2.0 | published 2026-11-14 | [source](https://huggingface.co/inworld/voice-isolator/commits/main) | Best for speech pulled away from music, crowd and street noise. Not for light room noise on a clean take: use audio.clean. |
| trustmark-q | weights on demand | MIT | published 2026-09-28 | [source](https://cai-watermark.adobe.net/watermarking/trustmark-models/encoder_Q.onnx) | Best for an invisible mark that survives re-saving a still. Not for signed provenance a viewer can check: use media.credentials. |
| mocapanything-v2 | baked into the image | MIT | published 2026-07-14 | [source](https://huggingface.co/kehong/MoCapAnythingV2-weights/commits/main) | Best for video to BVH joint rotations, any skeleton. Not for multiple subjects in one shot: use pose_landmarker_full.task for quick human landmarks. |
| chatterbox-nano | weights on demand | MIT | published 2026-04-14 | [source](https://huggingface.co/ResembleAI/chatterbox-nano/commits/main) | Best for speech with a built-in watermark. Not for the most expressive voices: use qwen3-tts-customvoice. |
| lavasr-denoiser | baked into the image | Apache-2.0 | published 2026-02-11 | [source](https://huggingface.co/YatharthS/LavaSR/commits/main) | Best for thin or phone-quality speech rebuilt to full band. Not for separating speech from music: use audio.isolate_voice. |
| lavasr-v2-enhancer | baked into the image | Apache-2.0 | published 2026-02-11 | [source](https://huggingface.co/YatharthS/LavaSR/commits/main) | Best for thin or phone-quality speech rebuilt to full band. Not for separating speech from music: use audio.isolate_voice. |
| faceunits01 | baked into the image | CC0-1.0 | published 2026-02-07 | [source](https://files.makehumancommunity.org/functional/faceunits01.zip) | Best for face expression units for MakeHuman characters. Not for faces outside MakeHuman: use audio2face-3d-v3.0 for speech-driven faces. |
| motion-library-ual2 | baked into the image | CC0-1.0 | published 2026-01-23 | [source](https://opengameart.org/sites/default/files/universal_animation_library_2standard.zip) | Best for more CC0 humanoid clips (second volume). Not for motion from a specific video: use mocapanything-v2 from video. |
| qwen3-tts-customvoice | baked into the image | Apache-2.0 | published 2026-01-21 | [source](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice/commits/main) | Best for new lines in a consented voice prompt. Not for languages beyond its ten: use qwen3-tts-voicedesign for a new voice. |
| qwen3-tts-voicedesign | baked into the image | Apache-2.0 | published 2026-01-21 | [source](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign/commits/main) | Best for designing a new voice from a description. Not for languages beyond its ten: use qwen3-tts-customvoice to reuse a consented voice. |
| rf-detr-seg-small | baked into the image | Apache-2.0 | published 2026-01-21 | [source](https://repo.roboflow.com/rfdetr/rf-detr-seg-s-ft.pth) | Best for real-time instance masks of objects. Not for classes outside its training set: use grounding-dino then sam2.1 for named objects. |
| flux2-klein-4b | weights on demand | Apache-2.0 | published 2026-01-15 | [source](https://huggingface.co/black-forest-labs/FLUX.2-klein-4B/commits/main) | Best for the base of the BFS head swap (video.face_swap). Not for jobs a smaller model does: 16 GB for one operation. |
| da3-base | baked into the image | Apache-2.0 | published 2025-11-13 | [source](https://huggingface.co/depth-anything/DA3-BASE/commits/main) | Best for a still's depth shape and its camera. Not for depth in metres alone: use metric-vda-small for metres, video-depth-anything-small for clips. |
| bfs-head-swap-klein-4b | weights on demand | MIT | published 2025-11-07 | [source](https://huggingface.co/Alissonerdx/BFS-Best-Face-Swap/commits/main) | Best for head swap on FLUX.2 klein 4B. Not for any other base: each release fixes its base: use video.face_replace for whole-video swaps. |
| metric-vda-small | baked into the image | Apache-2.0 | published 2025-08-28 | [source](https://huggingface.co/depth-anything/Metric-Video-Depth-Anything-Small/commits/main) | Best for a picture's metric depth, as the scale of image.geometry. Not for a still's camera and fine shape. |
| parakeet-tdt-0.6b-v3-int8 | baked into the image | CC-BY-4.0 | published 2025-08-16 | [source](https://huggingface.co/istupakov/parakeet-tdt-0.6b-v3-onnx/commits/main) | Best for 25 European languages with punctuation. Not for forcing a language: it picks its own: use ggml-small.bin (whisper.cpp) for other languages. |
| pe-core-s16-384 | baked into the image | Apache-2.0 | published 2025-07-22 | [source](https://huggingface.co/timm/PE-Core-S-16-384/commits/main) | Best for zero-shot image and video classification. Not for dense pixel tasks such as masks: use sam2.1-hiera-small for masks. |
| rf-detr-small | baked into the image | Apache-2.0 | published 2025-07-22 | [source](https://repo.roboflow.com/rfdetr/small_coco/checkpoint_best_regular.pth) | Best for real-time boxes for COCO classes. Not for objects named in free text: use grounding-dino-tiny for open vocabulary. |
| audio2face-3d-v3.0 | baked into the image | LicenseRef-NVIDIA-Open-Model-License | published 2025-06-27 | [source](https://huggingface.co/nvidia/Audio2Face-3D-v3.0/commits/main) | Best for speech-driven 3D face animation for avatars. Not for a 2D photo or video face. |
| doctr-crnn_vgg16_bn | baked into the image | Apache-2.0 | published 2025-06-23 | [source](https://github.com/mindee/doctr/releases/tag/v0.12.0) | Best for accurate word recognition in documents. Not for Chinese text: use ch_PP-OCRv5_rec_mobile for Chinese. |
| seedvr2 | baked into the image | Apache-2.0 | published 2025-06-20 | [source](https://huggingface.co/numz/SeedVR2_comfyUI/commits/main) | Best for restoring and upscaling video. Not for heavy degradation or very large motion: use restoreformer-pp for faces. |
| latentsync-1.6 | weights on demand | OpenRAIL++ (the publisher's model card says license: openrail++; commercial use is allowed, with a list of banned uses). The code that loads it is Apache-2.0 (github.com/bytedance/LatentSync). | published 2025-06-11 | [source](https://huggingface.co/ByteDance/LatentSync-1.6/commits/main) | Best for sharp lip sync with clear teeth and lips. Not for animating a still photo: use musetalk-1.5 when speed matters more. |
| ch_PP-OCRv5_det_mobile | baked into the image | Apache-2.0 | published 2025-05-20 | [source](https://github.com/PaddlePaddle/PaddleOCR/releases/tag/v3.0.0) | Best for finding Chinese and English text lines. Not for languages beyond Chinese and English: use doctr-db_mobilenet_v3_large for Latin documents. |
| ch_PP-OCRv5_rec_mobile | baked into the image | Apache-2.0 | published 2025-05-20 | [source](https://github.com/PaddlePaddle/PaddleOCR/releases/tag/v3.0.0) | Best for reading Chinese text lines. Not for English-only text: use en_PP-OCRv5_rec_mobile. |
| en_PP-OCRv5_rec_mobile | baked into the image | Apache-2.0 | published 2025-05-20 | [source](https://github.com/PaddlePaddle/PaddleOCR/releases/tag/v3.0.0) | Best for reading English text lines. Not for Chinese text: use ch_PP-OCRv5_rec_mobile for Chinese. |
| chatterbox-vc | weights on demand | MIT | published 2025-04-24 | [source](https://huggingface.co/ResembleAI/chatterbox/commits/main) | Best for matching a recorded performance to a consenting speaker's voice. Not for speaking new text: use chatterbox-nano for English text with consent. |
| motion-library-ual1 | baked into the image | CC0-1.0 | published 2025-04-16 | [source](https://opengameart.org/sites/default/files/universal_animation_librarystandard.zip) | Best for CC0 humanoid animation clips. Not for motion from a specific video: use mocapanything-v2 from video. |
| modflows | baked into the image | MIT | published 2025-02-05 | [source](https://huggingface.co/MariaLarchenko/modflows_color_encoder/commits/main) | Best for colour transfer between pictures. Not for grading video with a LUT: use color.ocio_lut for repeatable grades. |
| video-depth-anything-small | baked into the image | Apache-2.0 | published 2025-01-21 | [source](https://huggingface.co/depth-anything/Video-Depth-Anything-Small/commits/main) | Best for steady relative depth over clips of any length. Not for depth in metres: use Metric-Video-Depth-Anything-Small when units matter. |
| kokoro-82m | baked into the image | Apache-2.0 | published 2024-12-26 | [source](https://huggingface.co/hexgrad/Kokoro-82M/commits/main) | Best for fast preset English voices on CPU. Not for designing a new voice: use qwen3-tts-voicedesign. |
| mace-mpa-0-medium | baked into the image | MIT | published 2024-12-17 | [source](https://github.com/ACEsuit/mace-foundations/releases/tag/mace_mpa_0) | Best for atomistic forces for materials of 89 elements. Not for fine-tuning (second-generation models advised): use a second-generation MACE foundation model. |
| sam2.1-hiera-small | baked into the image | Apache-2.0 | published 2024-09-24 | [source](https://huggingface.co/facebook/sam2.1-hiera-small/commits/main) | Best for promptable segmentation in images and video. Not for finding objects by name: use grounding-dino-tiny for the box first. |
| sea-raft-m-spring | baked into the image | BSD-3-Clause | published 2024-09-14 | [source](https://huggingface.co/MemorySlices/Tartan-C-T-TSKH-spring540x960-M/commits/main) | Best for sharp dense motion of every pixel between frames. Not for tracking a few named points: use video.point_track. |
| geocalib-pinhole | weights on demand | CC-BY-4.0 AND Apache-2.0 (the weights under LICENSE-WEIGHTS, CC-BY-4.0; the repository's code, which GitHub declares, Apache-2.0) | published 2024-09-08 | [source](https://github.com/cvg/GeoCalib/releases/tag/v1.0) | Best for focal length, roll and pitch from one photograph. Not for a camera solved through a moving shot: use video.camera_solve. |
| sd15-inpaint | weights on demand | CreativeML OpenRAIL-M | published 2024-09-06 | [source](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-inpainting/commits/main) | Best for the inpainting base for hand repair. Not for true likenesses of real people or events: use flux2-klein-4b for newer, sharper edits. |
| birefnet-general | baked into the image | MIT | published 2024-08-26 | [source](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) | Best for the best general matte of the baked removers. Not for fast passes over many frames: use birefnet-general-lite for speed. |
| birefnet-general-lite | baked into the image | MIT | published 2024-08-26 | [source](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) | Best for background removal when speed matters more than edge detail. Not for fine hair at high resolution. |
| birefnet-lite-code | baked into the image | MIT | published 2024-08-02 | [source](https://huggingface.co/ZhengPeng7/BiRefNet_lite/commits/main) | Best for cutting out an object or person quickly. Not for video edges steady across frames: use video.matte_refine with vitmatte for hair edges. |
| beat_this-small0 | baked into the image | MIT | published 2024-07-11 | [source](https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/small0.ckpt) | Best for fast beat tracking on CPU. Not for the most accurate downbeats: use beat_this-final0. |
| liveportrait | baked into the image | MIT | published 2024-07-08 | [source](https://huggingface.co/KlingTeam/LivePortrait/commits/main) | Best for animating a portrait from a driving video. Not for lip sync from audio alone: use latentsync-1.6 or talkinghead for audio. |
| beat_this-final0 | baked into the image | MIT | published 2024-07-01 | [source](https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp/final0.ckpt) | Best for beat and downbeat times in music. Not for speech or non-music audio: use beat_this-small0 when speed matters. |
| depth-anything-v2-small | baked into the image | Apache-2.0 | published 2024-06-18 | [source](https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf/commits/main) | Best for relative depth of a still or one frame. Not for long clips that need steady depth: use video-depth-anything-small for clips. |
| sadie-ii-d2-48k | baked into the image | Apache-2.0 | published 2024-06-18 | [source](https://zenodo.org/records/12092466) | Best for binaural rendering with measured HRIRs. Not for a listener-specific head: use another SADIE II subject record. |
| doctr-db_mobilenet_v3_large | baked into the image | Apache-2.0 | published 2024-06-05 | [source](https://github.com/mindee/doctr/releases/tag/v0.8.1) | Best for finding words on document pages. Not for curved or scene text: use doctr-fast_base. |
| lama-fp32 | baked into the image | Apache-2.0 | published 2024-05-10 | [source](https://huggingface.co/Carve/LaMa-ONNX/commits/main) | Best for removing objects by inpainting a mask. Not for filling large areas with new content from a prompt. |
| openvoice-v2-converter | baked into the image | MIT | published 2024-04-23 | [source](https://huggingface.co/myshell-ai/OpenVoiceV2/commits/main) | Best for moving a voice's tone colour across languages. Not for speaking new text by itself: use qwen3-tts-customvoice or chatterbox-nano for text. |
| makehuman-system-assets | baked into the image | CC0-1.0 | published 2024-04-14 | [source](https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) | Best for building a CC0 human body in Blender. Not for a likeness of a real person. |
| doctr-fast_base | baked into the image | Apache-2.0 | published 2024-04-09 | [source](https://github.com/mindee/doctr/releases/tag/v0.8.1) | Best for word detection on pages and photos. Not for Chinese layouts: use ch_PP-OCRv5_det_mobile for Chinese. |
| musetalk-1.5 | baked into the image | MIT | published 2024-04-02 | [source](https://huggingface.co/TMElyralab/MuseTalk/commits/main) | Best for fast lip sync of a face region. Not for mouths needing over 256 px: use latentsync-1.6 for sharp teeth and lips. |
| audioseal-16bits | weights on demand | MIT | published 2024-03-11 | [source](https://huggingface.co/facebook/audioseal/commits/main) | Best for an inaudible mark in speech that survives re-encoding. Not for signed provenance a viewer can check: use media.credentials. |
| handrefiner-depth-control | weights on demand | Apache-2.0 | published 2023-12-30 | [source](https://huggingface.co/hr16/ControlNet-HandRefiner-pruned/commits/main) | Best for fixing malformed hands by depth-guided inpainting. Not for cartoon or anime hands, or hands under 60 px: use regenerating the shot. |
| resemble-enhance | weights on demand | MIT | published 2023-12-12 | [source](https://huggingface.co/ResembleAI/resemble-enhance/commits/main) | Best for improving the clarity of converted speech. Not for changing the speaker's voice: use chatterbox-vc with a consenting speaker. |
| rtmw-rtmw-dw-x-l_256x192.onnx | baked into the image | Apache-2.0 | published 2023-11-22 | [source](https://download.openmmlab.com/mmpose/v1/projects/rtmw/onnx_sdk/rtmw-dw-x-l_simcc-cocktail14_270e-256x192_20231122.zip) | Best for 133 body, feet, face and hand points a person. Not for a BVH skeleton clip: use video.mocap. |
| film | baked into the image | Apache-2.0 | published 2023-11-21 | [source](https://github.com/dajes/frame-interpolation-pytorch/releases/tag/v1.0.2) | Best for in-between frames across large motion. Not for frames across a scene cut: use a cut or crossfade (media.concat). |
| clap-general-fp16 | baked into the image | Apache-2.0 | published 2023-10-30 | [source](https://huggingface.co/laion/larger_clap_general/commits/main) | Best for matching audio to text: music, speech, sounds. Not for transcribing words: use ggml-small.bin (Whisper) for speech to text. |
| rtmw-yolox_m_humanart.onnx | baked into the image | Apache-2.0 | published 2023-09-28 | [source](https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/yolox_m_8xb8-300e_humanart-c2c7a14a.zip) | Best for finding several people in a frame, filmed or drawn. Not for body or hand points: use rtmw-dw-x-l on its boxes. |
| grounding-dino-tiny | baked into the image | Apache-2.0 | published 2023-09-25 | [source](https://huggingface.co/IDEA-Research/grounding-dino-tiny/commits/main) | Best for finding objects named in text. Not for fixed common classes at speed: use rf-detr-small for common classes. |
| vittrack-2023sep | baked into the image | Apache-2.0 | published 2023-09-19 | [source](https://huggingface.co/opencv/object_tracking_vittrack/commits/main) | Best for single-object tracking on CPU. Not for several objects at once: use sam2.1-hiera-small for masks through a clip. |
| restoreformer-pp | weights on demand | Apache-2.0 | published 2023-09-15 | [source](https://github.com/wzhouxiff/RestoreFormerPlusPlus/releases/tag/v1.0.0) | Best for blind restoration of degraded faces. Not for whole scenes beyond faces: use seedvr2 for whole frames. |
| vitmatte-small-composition-1k | weights on demand | Apache-2.0 | published 2023-09-10 | [source](https://huggingface.co/hustvl/vitmatte-small-composition-1k/commits/main) | Best for refining a rough matte into a soft alpha. Not for making a matte from nothing: use image.remove_background or image.segment first. |
| dinov2-small | baked into the image | Apache-2.0 | published 2023-07-31 | [source](https://huggingface.co/facebook/dinov2-small/commits/main) | Best for image features for similarity scores. Not for text-to-image matching: use pe-core-s16-384 for text and image. |
| dinov2-large | baked into the image | Apache-2.0 | published 2023-07-17 | [source](https://huggingface.co/facebook/dinov2-large/commits/main) | Best for fine image features for similarity and retrieval. Not for text-to-image matching: use pe-core-s16-384 for text and image. |
| lightglue-disk | weights on demand | Apache-2.0 | published 2023-06-26 | [source](https://github.com/cvg/LightGlue/releases/tag/v0.1_arxiv) | Best for the points two pictures share. Not for tracking points through a video: use video.point_track. |
| face_landmarker.task | baked into the image | Apache-2.0 | published 2023-05-03 | [source](https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task) | Best for face landmarks and expressions per frame. Not for telling who a face is: use sface-2021dec for identity. |
| pose_landmarker_full.task | baked into the image | Apache-2.0 | published 2023-04-28 | [source](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task) | Best for body landmarks of one person per frame. Not for animal or non-human rigs: use mocapanything-v2 for any species to BVH. |
| pose_landmarker_lite.task | baked into the image | Apache-2.0 | published 2023-04-27 | [source](https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task) | Best for fast body landmarks on CPU. Not for precise joints in fast motion: use pose_landmarker_full.task. |
| hand_landmarker.task | baked into the image | Apache-2.0 | published 2023-04-26 | [source](https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task) | Best for hand key points in images and video. Not for repairing a malformed hand: use handrefiner-depth-control (video.hand_repair). |
| rembg-isnet-general-use | baked into the image | Apache-2.0 | published 2023-03-29 | [source](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) | Best for a small, fast fallback matte. Not for fine hair or glass edges: use birefnet-general for detail. |
| ggml-small.bin | baked into the image | MIT | published 2023-03-22 | [source](https://huggingface.co/ggerganov/whisper.cpp/commits/main) | Best for speech to text in many languages. Not for classifying speakers or traits: use spkrec-ecapa-voxceleb for speakers. |
| rembg-u2net | baked into the image | Apache-2.0 | published 2022-11-24 | [source](https://github.com/danielgatis/rembg/releases/tag/v0.0.0) | Best for the smallest, fastest fallback matte. Not for final-quality mattes: use birefnet-general. |
| sd-vae-ft-mse | baked into the image | MIT | published 2022-10-13 | [source](https://huggingface.co/stabilityai/sd-vae-ft-mse/commits/main) | Best for sharper decodes for Stable Diffusion 1.x. Not for SDXL or FLUX latents: use the base model's own VAE. |
| whisper-tiny | baked into the image | Apache-2.0 | published 2022-09-26 | [source](https://huggingface.co/openai/whisper-tiny/commits/main) | Best for quick English transcription. Not for accuracy-critical or non-English captions: use parakeet-tdt-0.6b-v3-int8 for European languages. |
| sface-2021dec | baked into the image | Apache-2.0 | published 2021-10-15 | [source](https://huggingface.co/opencv/face_recognition_sface/commits/main) | Best for face embeddings: is this the same person. Not for finding faces in a frame: use yunet-2023mar to find the face first. |
| doctr-crnn_mobilenet_v3_small_pt | baked into the image | Apache-2.0 | published 2021-09-30 | [source](https://github.com/mindee/doctr/releases/tag/v0.3.1) | Best for fast word recognition in documents. Not for Chinese text: use doctr-crnn_vgg16_bn for accuracy. |
| yunet-2023mar | baked into the image | MIT | published 2021-09-17 | [source](https://huggingface.co/opencv/face_detection_yunet/commits/main) | Best for fast face detection. Not for faces over about 300 px across: use a downscaled frame. |
| spkrec-ecapa-voxceleb | baked into the image | Apache-2.0 | published 2021-03-07 | [source](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb/commits/main) | Best for speaker embeddings: same speaker or not. Not for transcribing speech: use ggml-small.bin (Whisper) for words. |
| wav2vec2-base-960h | baked into the image | Apache-2.0 | published 2021-01-30 | [source](https://huggingface.co/facebook/wav2vec2-base-960h/commits/main) | Best for timing known English words (audio.align). Not for non-English speech: use ggml-small.bin (Whisper) for noisy or non-English speech. |
| vcsl-instruments | baked into the image | CC0-1.0 | published 2018-03-23 | [source](https://api.github.com/repos/sgossner/VCSL) | Best for CC0 orchestral and instrument samples. Not for synthesised or electronic timbres: use fluidsynth with a General MIDI soundfont. |
| lpips-alex-lin | baked into the image | BSD-2-Clause | published 2018-01-11 | [source](https://api.github.com/repos/richzhang/PerceptualSimilarity) | Best for perceptual distance between two images. Not for judging quality without a reference: use dinov2-small for semantic similarity. |
| torchvision-alexnet | baked into the image | BSD-3-Clause | published 2014-04-23 | [source](https://arxiv.org/abs/1404.5997v1) | Best for the LPIPS distance backbone. Not for modern image classification: use dinov2-small for features. |

<!-- newest-first: end -->
