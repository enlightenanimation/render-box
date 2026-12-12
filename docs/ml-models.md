# What's inside

Every operation Render Box can run, what it is for, and the tools and models behind it.

This page is about the open engine you run yourself. Its pictures were made on the hosted Superdirector Cloud Render
Box, a separate service with its own tools, limits and price, which also carries the ML set below.

<table>
<tr>
<td width="50%" valign="top"><img src="media/rain-cut.webp" width="100%" alt="A frame of Rain, the duck cut out, and its depth"><br>Type “rubber duck”: <code>video.segment</code> mattes it on every frame and <code>video.depth</code> gives the depth. CPU.</td>
<td width="50%" valign="top"><img src="media/rain-fill.webp" width="100%" alt="A frame of Rain with the duck removed"><br><code>image.inpaint</code> takes the duck out with that matte (its reflection added to the mask by hand). CPU.</td>
</tr>
<tr>
<td width="50%" valign="top"><img src="media/rain-grade.webp" width="100%" alt="A frame of Rain, half graded to the last shot's look"><br><code>video.grade_match</code> gives the right half the look of the film's last shot. Hosted ML set.</td>
<td width="50%" valign="top"><img src="media/rain-light.webp" width="100%" alt="A frame of Rain lit by a new warm lamp"><br><code>video.relight</code> adds one warm lamp, its light as a clip of its own to mix. Hosted ML set.</td>
</tr>
</table>

Four frames of [Rain](films.md#rain), each through one model on the hosted Render Box, 1 December 2026.

Your own engine has the last word: `render ops list` shows every operation, including the ones this host cannot run
and why, and on a native install `render setup --json` reports the tools it found. Every licence and source is in the
[third-party notices](../THIRD_PARTY_NOTICES.md).

## Operations by area

111 operations in thirty-two areas, from FFmpeg and page capture to vision, 3D and scripts.

<details>
<summary>Every operation by area, and what runs it in the open image and on a native install</summary>

| Area | Operations | In the open Docker image | On a native install |
| --- | --- | --- | --- |
| Media and audio | `ffmpeg.run`, `media.transcode`, `media.probe`, `media.verify`, `media.join`, `media.concat`, `video.frames`, `audio.process`, `audio.measure` | An LGPL FFmpeg; VP9 in WebM by default; NumPy for `audio.measure` | Your FFmpeg; its build decides the encoders |
| Media evidence | `media.evidence` | Not yet: needs FFmpeg's `blackframe` | With an FFmpeg that has it |
| Transcription | `audio.transcribe` | whisper.cpp with `ggml-small` | Install whisper.cpp; setup fetches the model |
| Pages and coded video | `web.capture`, `web.snapshot`, `web.pdf`, `glsl.render`, `lottie.render` | Chromium headless shell, HyperFrames, Three.js, lottie-web and more | Setup finds or fetches them |
| Diagrams and documents | `mermaid.render`, `graphviz.render`, `typst.compile` | Mermaid, Graphviz, Typst and fonts | Setup fetches all but Graphviz |
| Math animation | `manim.render` | Manim Community with TeX Live | Setup installs Manim |
| Image and vector | `image.convert`, `image.sheet`, `image.edit`, `image.cutout`, `svg.trace`, `svg.render` | libvips, Pillow, VTracer, resvg, librsvg | Some from your package manager |
| Pixel art | `image.pixel_clean` | @xprite/pixelate (MIT) in Node, Pillow to read and write, from the next image bake | `render setup` fetches the package; Node and Pillow |
| Vision | `image.remove_background`, `image.detect`, `image.segment`, `video.segment` | rembg, U²-Net, BiRefNet, Grounding DINO, SAM 2.1, on CPU | Docker is the packaged route |
| Faces and voices | `video.face_replace`, `face.readback`, `audio.voice_convert`, `audio.clean` | Yes, see [below](#faces-and-voices) | Setup fetches most parts |
| Matching and depth | `video.face_match`, `audio.speaker_match`, `video.depth`, `image.inpaint` | YuNet, SFace, ECAPA-TDNN, Video Depth Anything Small, LaMa | Refused `NOT_IN_IMAGE` without the models |
| Directed dialogue | `audio.line_check`, `audio.dialogue_time`, `audio.voice_consistency`, `audio.adr` | whisper.cpp, Silero VAD, ECAPA-TDNN and MediaPipe, from the next image bake; each writes a scored `out/metrics.json` | Refused `NOT_IN_IMAGE` without them |
| Measures | `measure.replay`, `measure.motion`, `measure.cuts`, `measure.layout`, `measure.visual`, `measure.trace` | Python's standard library, FFmpeg to decode and Pillow for text widths (NVIDIA FLIP, BSD-3, read only where the image carries it); each writes a scored `out/metrics.json` | Python and your FFmpeg |
| Text and sound likeness | `measure.text_match`, `measure.audio_match` | Not carried: the hosted image's ML set runs PE-Core S16-384 (Apache-2.0, 0.35 GB) through open_clip (MIT), and LAION CLAP larger_clap_general (Apache-2.0, fp16, 0.39 GB) through transformers, on a GPU machine, from the next bake; a scored `out/metrics.json` (pictures against a text with a typographic probe; sounds against a text, a reference set with cosine and FAD, or both) | Refused `NOT_IN_IMAGE` without the models |
| Sound and music | `sound.cues`, `score.from_cuts`, `music.midi`, `music.render`, `sound.patch`, `sound.resample`, `sound.measure`, `sound.design`, `foley.events`, `mix.build`, `sound.spatial` | NumPy and SciPy for cues, MIDI, designed sounds, foley, the mix and the measures, which synthesise their own sounds and rooms; rendering waits for sfizz, Pure Data and the open instruments in a later image | `music.render` with FluidSynth and a soundfont you install; the rest need only Python with NumPy |
| The ML set | `audio.speak`, `audio.direct`, `video.lip_sync`, `video.portrait_animate`, `video.grade_match`, `video.relight`, `video.interpolate`, `video.upscale`, `face.from_audio`, `image.geometry`, `image.lift_to_splat`, `video.mocap` | Not carried | Not available; see [the ML set](#the-ml-set) |
| 3D | `blender.preview`, `blender.render`, `blender.check` and Blender sessions (each session call reports its scene's facts) | Installed on first use | Setup offers the upstream build |
| Materials | `material.synth` | NumPy and Pillow with Physically Based's measured table (CC0), from the next image bake; a scored `out/metrics.json` (seamless, physical range) and a Blender helper | Python with NumPy and Pillow |
| CAD parts | `cad.build`, `model.preview` | build123d on OCCT and F3D, from the next image bake (amd64 images only); `cad.build` writes a scored `out/metrics.json` | Refused `NOT_IN_IMAGE` without them; `render setup --only python.cad` fetches them on macOS, Windows and Linux x86_64 with OpenSSL 3.2 or later (not Ubuntu 24.04, whose OpenSSL is 3.0) |
| Chemistry on the CPU | `chem.run`, `chem.measure` | RDKit (MMFF94, UFF), tblite GFN2-xTB (amd64), ASE dynamics, PySCF, Cantera and pymatgen in a script, from the next image bake; `chem.measure` grades with PoseBusters, spyrmsd and pymatgen into a scored `out/metrics.json` | Refused `NOT_IN_IMAGE` without them; `render setup --only python.chem` fetches them on a native host |
| 3D people | `human.build` | MPFB2 and the MakeHuman CC0 assets, from the next image bake | Refused `NOT_IN_IMAGE` without them |
| Previs and boards | `previs.render`, `matte.render`, `board.from_previs` | Blender for the first two (clay and lit Cycles; EEVEE where the machine can start it), Pillow for the board; each writes a scored `out/metrics.json` | Blender from setup; Pillow |
| Story and interactive | `story.compile`, `interactive.play` | inkjs in Node for ink; the image's Chrome through puppeteer-core for web builds and pages (DOM steps, DOM assertions, reference screenshots); Godot 4.7 where the image carries the second tool wave; each writes a scored `out/metrics.json` | `story.compile` needs only Python (Node and inkjs add the ink check); `interactive.play` needs Node with inkjs, Godot or Chrome |
| 3D motion | `motion.retarget`, `motion.match` | Blender and NumPy; the open motion library (CC0 and CMU mocap) from the next image bake | `motion.retarget` from a file you give it needs only Blender; `motion.match` is refused `NOT_IN_IMAGE` without the library |
| Motion capture and 2D puppets | `video.pose_track`, `puppet.render` | MediaPipe's Pose and Face Landmarkers (Apache-2.0, CPU) and NumPy; Pillow and FFmpeg draw the puppet | `video.pose_track` needs the image's pose models; `puppet.render` needs Pillow, NumPy and FFmpeg |
| Camera solve | `video.camera_solve` | AliceVision 3.3 (MPL-2.0, no learned weights) on CPU, from the next image bake (amd64 images only); FFmpeg reads the plate and Blender writes the camera; a scored `out/metrics.json` | Refused `NOT_IN_IMAGE` without AliceVision; `render setup` names where to unpack its Linux release |
| Real2Sim | `real2sim.reconstruct`, `measure.xray`, `real2sim.fit_pose`, `real2sim.fit_light` | Open3D, scikit-image and OpenEXR in the tool venv (the light set's rows in `render_cpu.sh`), from the next image bake; each writes a scored `out/metrics.json`; the camera, depth and masks come from `video.camera_solve`, `image.geometry` and `image.segment` | The tool venv with Open3D, scikit-image and OpenEXR; Docker is the packaged route |
| Physics | `physics.run`, `physics.measure`, `physics.batch`, `physics.control`, `mesh.collision`, `measure.mesh_match` | MuJoCo C once the image carries it; `physics.batch` (MuJoCo Warp on a GPU) on the hosted service only; `physics.control` (a held state, step by step, alone or as a session) where the image carries the robotics tools; `mesh.collision` (CoACD, manifold3d and trimesh, amd64 and arm64) turns any mesh into convex hulls and a MuJoCo include with a scored `out/metrics.json`; `measure.mesh_match` scores a generated mesh against a reference by six silhouettes and Chamfer distance | Refused `NOT_IN_IMAGE` without MuJoCo or the mesh libraries; a mesh that cannot be made watertight is refused `MESH_NOT_WATERTIGHT` |
| Molecules and fluids | `chem.batch`, `particles.batch` | On the hosted service's GPU machines only: OpenMM or MACE-MPA-0, Newton's MPM or Warp's SPH | Refused `NOT_IN_IMAGE` |
| A scene as Gaussian splats | `splat.train` | On the hosted service's L4 machines only, from the next GPU image bake: Brush 0.3.0 (Apache-2.0, no learned weights) on Vulkan trains from `video.camera_solve`'s cameras and pictures; a declared long job (Bell, 10 Dec 2026), 7,000 steps on 120 pictures in 77 s; held-out views scored into `out/metrics.json` | Refused `NOT_IN_IMAGE` |
| Cloth, hair, crowds and fitting | `hair.batch`, `crowd.run`, `physics.fit`, `measure.trajectory` | `hair.batch` (Warp strands on a GPU) on the hosted service only; the crowd (NumPy) and the fit and its measure (MuJoCo C) on CPU once the image carries their runners. Cloth is `physics.run` or `physics.batch` on a flex model | Refused `NOT_IN_IMAGE` |
| Scripts | `sandbox.run` with Python, Node.js or Bash | Plus the [supporting tools](#supporting-tools-for-your-scripts) | Python 3.12+; Git Bash on Windows |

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

## The ML set

These operations use GPU workers on the hosted service. Earlier CPU benchmark timings below describe historical
experiments. They do not establish a CPU fallback. Check `machines` in `ops_list` for eligible workers and check
availability separately. The open image lacks this ML set.

| You want | Operation | Model | Measured, 1 December 2026 |
| --- | --- | --- | --- |
| A written line performed to a direction | `audio.speak` | Qwen3-TTS 1.7B | 9.5 s of speech in 92 s on an L4, 152 s on 16 vCPU, mostly first load |
| A filmed mouth that says a new line | `video.lip_sync` | MuseTalk 1.5 | 81 frames of 720p in 66 s on an L4; about 32 s per second of shot on CPU |
| A shot graded to a reference, as a LUT | `video.grade_match` | ModFlows | 4 s of 720p in 20 s on CPU |
| One light added to a shot | `video.relight` | Depth Anything V2 Small | 48 frames of 720p in 43 s on CPU |
| A higher frame rate | `video.interpolate` | FILM | 47 new 720p frames in 38 s on an L4 |
| More pixels | `video.upscale` | SeedVR2 3B | 30 frames of 360p to 1080p in 208 s on an L4 |
| A still face that performs a filmed performance | `video.portrait_animate` | LivePortrait (MIT, 0.64 GB, its human weights, faces found by YuNet) | A 5 s 512x512 driver on a 512x512 still in 23 s a call on an L4, 35 s the first on a cold machine (10 Dec); identity 0.91, expression off by 0.17 of each move's range |
| A still's metric depth, normals and field of view | `image.geometry` | MoGe-2 ViT-B (MIT, 0.42 GB), from the next bake | A 1024x768 still in 8 s a call on an L4 (10 Dec); field of view within 5 degrees from 85 degrees up, wider than truth below |
| How well sounds match a text, or sound like a reference set | `measure.audio_match` | LAION CLAP larger_clap_general (Apache-2.0), stripped to fp16 (0.39 GB), from the next bake | A cold call in 7.4 to 16.8 s on an L4, FAD over 20 against 20 clips in 13 s (10 Dec); the same instrument at 0.97 cosine, another at 0.40 |
| A still as Gaussian splats for `blender.render` | `image.lift_to_splat` | None of its own: `image.geometry`'s depth, or Depth Anything V2 Small scaled by you | 786,432 splats in 1.1 s from `image.geometry`'s file, 11 s with Depth Anything (L4, 10 Dec); rendered back, match 0.977 |
| A filmed person's body motion as BVH on a 53-joint human skeleton, checked against the picture, optionally put on a figure | `video.mocap` | MoCapAnything V2 (MIT, 0.46 GB) with DINOv2-L (Apache-2.0, 0.61 GB in half precision) and the image's BiRefNet lite matte (MIT): 1.07 GB by Bell's exception of 10 Dec, from the next bake | 5 s of 1080p in 25 s a call with the weights in page cache, 39 s on an empty page cache, 33 s with a figure, on an L4 (10 Dec); body joints 10 cm from the truth on a rendered walk (fingers 25 cm) |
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
mouth lags the sound. Both wait for the image that carries their parts, and neither is measured yet.

`motion.retarget` puts motion on a figure: a `.bvh`, `.fbx` or `.glb` (mocap or any animated skeleton), or the strips
`motion.match` chose. Bones are matched by name, and each figure bone turns as its source bone turns from rest, so the
two rest poses need not agree. The cleanup passes (a low-pass for jitter, root drift, grounding, foot locking by
two-bone leg IK, joint clamps) are each scored with `measure.motion`'s jerk, skate and penetration before and after.
`motion.match` walks a path of points and intents through the image's motion library: 236 clips from Quaternius's
Universal Animation Libraries (CC0-1.0) and 149 CMU motion-capture takes, retargeted once onto one skeleton (about 14
MB). Sets under non-commercial terms, such as AMASS, and Mixamo's animations are not in it. Neither op has been run on
a live engine yet.

`video.pose_track` is markerless capture from a filmed person: MediaPipe's Pose and Face Landmarkers (Apache-2.0, on
CPU) read each frame, and the body becomes a BVH clip with CMU bone names that `motion.retarget` puts on any figure,
twist included; the face becomes the 52 ARKit curves in `face.from_audio`'s `face.json` schema. Models that need
SMPL, SMPL-X or InsightFace are non-commercial and are not used. Fingers are not tracked. `puppet.render` draws a 2D
cut-out puppet (picture layers with pivots) from the same files: keyed curves, a motion file or BVH seen from the front
or side, and a face file that swaps the mouth, so a drawn film reuses the voice, face and motion steps. Both write a
`render.motion.v1` file for `measure.motion`; neither has been run on a live engine yet.

`video.camera_solve` finds the camera that filmed a plate, so CG can be laid on it: AliceVision's SIFT features,
matched along the plate, and its global structure-from-motion solve, with one lens (focal, principal point and a
radial k1) for the whole plate. It writes every frame's camera, a Blender camera keyed on every frame, the points and a
reprojection report, and refuses `CAMERA_SOLVE_UNRELIABLE` when too few frames solve, the points land off where they
were seen, or too few points were tracked. In the 9 Dec 2026 bake-off it beat Depth Anything 3's camera head on every
plate with a known camera (render-engine.md, Camera solve). A camera that only turns gives it nothing to solve. It has
not been run on a live engine yet.

`image.pixel_clean` turns what an image model drew as pixel art into real pixel art: @xprite/pixelate (MIT, about
1 MB, no model) finds the grid the model drew on, uneven cells included, takes one colour a cell and merges stray
colours, so the result is the art at 1x. It won a bake-off on 10 Dec 2026 against pixel-art-fixer, Pixel Snapper and
fast-pixelizer on pixel-bench's suites and on 57 pictures of our own. Several frames share one grid and one palette, so an animation does not shimmer; frames that disagree on the grid are
refused `PIXEL_GRID_UNRELIABLE`. `convert` pixelates any picture at a chosen width instead. It has not been run on a
live engine yet.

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
- `video.grade_match`: the result's mean Lab should lie between the shot's and the reference's. Images built after 1
  December 2026 hold each channel to what `strength` asks; on an older one, send 0.3, 0.5 and 1 as items and keep the
  one in between. Check skin either way.
- `video.relight` makes no cast shadows. `out/light.mp4` and `out/depth.mp4` let you composite it yourself.

The set installs with `render/images/render_ml.sh render/images/ml`: about 22 GB of weights at pinned hashes, and a GPU
build of PyTorch whose CUDA runtime and cuDNN come under NVIDIA's own licences. That is why the open image does not
carry it, and the script does not work on the open image yet.

</details>

## Faces and voices

`video.face_replace`, `audio.voice_convert` and `video.lip_sync` change who a person looks or sounds like. Use them only
with the documented consent of everyone whose face or voice is used or replaced, and read the
[identity skill](../skills/render-box-identity/SKILL.md) first. `audio.clean` cleans a dialogue take without changing
its length. All three run on CPU.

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

The `identity` CI job runs all three on pinned public-domain fixtures and checks these guarantees
([`render/ci/identity_check.py`](../render/ci/identity_check.py)). Public domain is not consent, so the job keeps only
pass or fail and the numbers, never a face or voice it made.

</details>

## Supporting tools for your scripts

The open image also carries tools with no operation of their own, for scripts you run in `sandbox.run`: the light set
and wave two. Each has a build check that runs one small real task. The hosted image carries the light set and wave
two's Python group. On a native host, install them yourself.

<details>
<summary>Notes for using them in a script</summary>

Both images (amd64 and arm64) were last built with every check passing on 28 November 2026. A build check tells you a
tool runs, not that its output suits your footage. `render setup` does not offer them.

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
| MPFB 2, sand3d | Held: they need Blender at build time, and MPFB 2 is GPL-3.0. |
| auto-editor, KTX-Software, faustwasm, dragonbones-pixijs | Left out over licences: built-in x264 and x265, an OpenGL-only file, AGPL functions, no licence text. |
| Real-ESRGAN, SwinIR, Crucible | Left out: too slow on CPU. |
| Practical-RIFE, Kokoro, pyannote.audio, skia-canvas | Licence check first. |
| More MediaPipe models, basic-pitch, TripoSR, COLMAP, GPAC, Rive and others | Measure again: the install or its task failed. |
| `media.evidence` in the open image; Blender on CPU and on arm64 | Being evaluated. |
| The timeline, audio, glTF, colour, game-engine and CPU vision tools in the image | Measured on synthetic fixtures or with nobody in frame; each needs a labelled real fixture. |
| faster-whisper, WhisperX, Canary, RNNoise, Piper; Motion Canvas, Revideo, MoviePy, OpenToonz | Proposed. |
| GPU render and media adapters; COLMAP, Nerfstudio, gsplat; TRELLIS, Wan, FLUX, ComfyUI | Deferred until there is a GPU runner and pinned images. |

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
