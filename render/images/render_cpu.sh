#!/usr/bin/env bash
# Install the CPU tools and run their fixtures in an Ubuntu build environment.
# carries.env supplies the image's tool sources and feature settings.
# The standalone image builds FFmpeg from source, builds PyAV against it and uses Chromium headless shell.
# A builder may supply extra operation packs in the source archive. Each pack can provide an image.sh
# for its own dependencies. The standalone image loads only the operation packs present in its build context.
# The fixture checks run as an unprivileged user. The WebGPU probe records capability without gating the build.
set -Eeuo pipefail
trap 'echo "SETUP FAILED at line $LINENO" >&2' ERR
. /root/common.sh
[ -f /root/carries.env ] || { echo "/root/carries.env missing: bake.py or the Dockerfile puts the flavour there" >&2; exit 1; }
. /root/carries.env

UV_VERSION=0.9.5
NODE_VERSION=22.23.2
HF_VERSION=0.8.206
GSAP_VERSION=3.14.2
THREE_VERSION=0.147.0
MODEL_REVISION=5359861c739e955e79d9a303bcbc70fb988958b1  # HyperFrames' own pin of the model file
MODEL_BYTES=487601967
MODEL_SHA256=1be3a9b2063867b937e64e2ec7483364a79917e157fa98c5d94b5c1fffea987b
MEDIAPIPE_VERSION=1.2.0
NUMPY_VERSION=2.5.4
PILLOW_VERSION=13.0.0
LANDMARKER_URL=https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
LANDMARKER_BYTES=3758596
LANDMARKER_SHA256=64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff
# human.build's figures (/opt/tools/mpfb): MPFB2, the MakeHuman add-on for Blender (GPL-3.0-or-later, runs only inside
# Blender), the MakeHuman system assets and the faceunits01 targets (the 52 ARKit face units), both CC0-1.0. The
# community site's forum closed on 21 Oct 2026; its two zips are pinned here by size and sha256.
MPFB_VERSION=2.0.18
MPFB_URL=https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip
MPFB_BYTES=45956992
MPFB_SHA256=c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad
MH_ASSETS_URL=https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
MH_ASSETS_BYTES=280737770
MH_ASSETS_SHA256=b542127a8e25547c7c29c19f2d1d2adb9a664c80396ecd694095dbc8028a0107
FACEUNITS_URL=https://files.makehumancommunity.org/functional/faceunits01.zip
FACEUNITS_BYTES=257821
FACEUNITS_SHA256=d113107bd7eb59f3af4df6fc0ec29bfcc593f496d0b336aec14f086a80ce7146
# blender.render's molecules (/opt/tools/molnodes): Molecular Nodes, the Blender extension that reads PDB and mmCIF
# structures through biotite (GPL-3.0-or-later, runs only inside Blender), its Linux x64 release with the wheels it
# ships, installed by Blender itself into a resources folder of its own (needs Blender, so only a gpu-tools bake).
MOLNODES_VERSION=520.3.0
MOLNODES_URL=https://github.com/BradyAJohnston/MolecularNodes/releases/download/v520.3.0/molecularnodes-520.3.0-linux_x64.zip
MOLNODES_BYTES=145638910
MOLNODES_SHA256=36101b5d544e1c465fa00097253e6551504aeb6067aa8823e8c962f140586f1e
# MediaPipe's own dependency, named so the vision venv video.face_replace runs in is the measured one (11-26).
OPENCV_CONTRIB_VERSION=5.0.0.93
# audio.clean's default method: DeepFilterNet's release executable, the DeepFilterNet 3 model inside it. The release
# lists no checksum; this is the sha256 of the x86_64 musl build, measured once (11-26). Its aarch64 build is not pinned,
# so an arm64 image carries none: audio.clean stays listed there, and only its default method is refused
# (NOT_IN_IMAGE, naming the FFmpeg methods).
DEEPFILTER_VERSION=0.5.6
DEEPFILTER_URL=https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl
DEEPFILTER_BYTES=36417296
DEEPFILTER_SHA256=70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da
# audio.voice_convert's weights: OpenVoice V2's tone colour converter (MIT) at a fixed revision, file:bytes:sha256, the
# same pins worker/voice_convert.py checks before torch reads either file.
OPENVOICE_REPO=myshell-ai/OpenVoiceV2
OPENVOICE_REVISION=fd981100305a0e4291f93a9ad169c6d9f7bed54a
OPENVOICE_FILES="checkpoint.pth:131320490:9652c27e92b6b2a91632590ac9962ef7ae2b712e5c5b7f4c34ec55ee2b37ab9e config.json:838:9dfff60350b8c63f2c664efd92a61b2516efb22671466960f0e5dfebd881fa47"
# The light set (RENDER_LIGHT_SET=1, the open flavour): supporting tools for sandbox.run and later operations, with no
# engine operation of their own. Every pin is what a real install of the set into this image resolved and measured on
# GitHub's amd64 and arm64 runners (2026-11-27): versions, and the bytes and sha256 of every downloaded file. Several
# were published after RENDER_PIN_TIME, so the set resolves at its own instant, LIGHT_PIN_TIME (the measurement's). Each
# venv's new dists are all named below at their versions and installed with --no-deps, so nothing a venv already holds
# (numpy, torch, OpenCV) can move; uv pip check must then report only the requirements left out on purpose.
LIGHT_PIN_TIME=2026-11-27T08:56:00Z
# yt-dlp (Unlicense) in the tool venv for media.fetch, the one op on the public-video egress class (YouTube and its
# video hosts only). YouTube moves often, so it resolves at its own, later instant: the 2026.12.12 wheel (14 Dec 2026).
YTDLP_PIN_TIME=2026-12-13T01:00:00Z
YTDLP_VERSION=2026.12.12
# yt-dlp-ejs: the challenge solver scripts yt-dlp runs in the image's Node for YouTube (no download at run time).
YTDLP_EJS_VERSION=0.9.0
THORVG_PYTHON_VERSION=1.1.3
TRIMESH_VERSION=5.2.2
OPENIMAGEIO_VERSION=3.2.2.0
OPENCOLORIO_VERSION=2.6.0
COLOUR_SCIENCE_VERSION=0.4.7
SCENEDETECT_VERSION=0.7.3
MIDO_VERSION=1.3.3
PYSUBS2_VERSION=1.9.1
OPENTIMELINEIO_VERSION=0.18.1
LIBROSA_VERSION=1.0.1
BEAT_THIS_VERSION=1.1.0
TRACKERS_VERSION=2.7.1
SUPERVISION_VERSION=0.32.3
# torchaudio for beat_this, the CPU wheel by its download.pytorch.org sha256 (arm64: open.env's TORCHAUDIO_*_ARM64).
TORCHAUDIO_VERSION=2.11.1
TORCHAUDIO_WHEEL=torchaudio-2.11.1+cpu-py3-none-manylinux_2_28_x86_64.whl
TORCHAUDIO_BYTES=348141
TORCHAUDIO_SHA256=fc050a1aeb556f8a7f5ee01531e6ae9f130aed81452da6d9052d3429e3a68d9e
GLTF_TRANSFORM_VERSION=4.5.1
# Rhubarb Lip Sync: the release has no Linux arm64 asset, so an arm64 image carries none (as deep-filter).
RHUBARB_VERSION=1.14.0
RHUBARB_URL=https://github.com/DanielSWolf/rhubarb-lip-sync/releases/download/v1.14.0/Rhubarb-Lip-Sync-1.14.0-Linux.zip
RHUBARB_BYTES=87225003
RHUBARB_SHA256=a9a9074862cff47b2d59b8bf399a678a3b0b74f9452ad6ad94cb292913dd8667
# ntsc-rs: the release's command line program (it loads GStreamer at run time); Linux x86-64 only, as rhubarb.
NTSC_RS_VERSION=0.9.7
NTSC_RS_URL=https://github.com/valadaptive/ntsc-rs/releases/download/v0.9.7/ntsc-rs-linux-standalone.zip
NTSC_RS_BYTES=14568231
NTSC_RS_SHA256=968fdb21d1d34d53004e7f822d941ba6a93b1cce067e492d2095f071d43567d1
# libvmaf's static vmaf executable (arm64: open.env's VMAF_*_ARM64).
VMAF_VERSION=3.2.1
VMAF_URL=https://github.com/Netflix/vmaf/releases/download/v3.2.1/vmaf-linux-x86_64-clang.zip
VMAF_BYTES=550079
VMAF_SHA256=7469083046f30fc97ebca01b06f4e4df572142e62f56fd65833c010653c5240f
# sfizz's SFZ renderer (sound and music ops), built from its release tarball, which carries its submodules (BSD-2-Clause).
SFIZZ_VERSION=1.2.3
SFIZZ_URL=https://github.com/sfztools/sfizz/releases/download/1.2.3/sfizz-1.2.3.tar.gz
SFIZZ_BYTES=19102967
SFIZZ_SHA256=a9339eac7620d7f0f6b44bdfe860680fab73e66efad4b5f15b21198dd9436822
# VCSL (CC0-1.0) at the v1.2.2-RC commit: twelve instruments, each file by size and sha256 in images/licenses/vcsl/FILES.tsv.
VCSL_COMMIT=b6e6ac82d22248edee98a0bde185eb9ef6d439ad
# SADIE II's KEMAR (D2) HRIRs at 48 kHz for sound.spatial's hrtf sadie_kemar (Apache-2.0, University of York,
# Zenodo record 12092466): pinned release mirror of D2_HRIR_SOFA.zip by size and sha256, then its 48 kHz member by sha256.
SADIE_URL='https://github.com/enlightenanimation/render-box/releases/download/assets-v0.2.3/D2_HRIR_SOFA.zip'
SADIE_BYTES=10868404
SADIE_SHA256=1a6a93bab729bf74228ad161a962fc845bf050b2ca481812d7639cd261045159
SADIE_MEMBER=D2_HRIR_SOFA/D2_48K_24bit_256tap_FIR_SOFA.sofa
SADIE_MEMBER_SHA256=bb4f3d4126e686f438c4dcd8c11541e62393c0d90db1da6f17d1dd13d01c8ef7
# h5py reads a SOFA file (HDF5) in the tool venv, where sound.spatial runs; its wheel bundles libhdf5 (BSD-3-Clause).
H5PY_VERSION=3.16.0
# pyarrow writes Parquet tables (LeRobot's episode tables, any table export) in the tool venv; its wheel bundles Arrow
# C++ (Apache-2.0) and needs nothing else installed.
PYARROW_VERSION=26.0.1
# MediaPipe task bundles, path:bytes:sha256 under https://storage.googleapis.com/mediapipe-models/.
MEDIAPIPE_TASKS="pose_landmarker/pose_landmarker_lite/float16/1/pose_landmarker_lite.task:5777746:59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a pose_landmarker/pose_landmarker_full/float16/1/pose_landmarker_full.task:9398198:5134a3aad27a58b93da0088d431f366da362b44e3ccfbe3462b3827a839011b1 hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task:7819105:fbc2a30080c3c557093b5ddfc334698132eb341044ccee322ccf8bcf3607cde1"
# Depth Anything V2 Small only (Apache-2.0; Base, Large and Giant are CC-BY-NC-4.0), file:bytes:sha256 at the revision.
DEPTH_REPO=depth-anything/Depth-Anything-V2-Small-hf
DEPTH_REVISION=5426e4f0f36572d16453bbda7a8389317b1bef99
DEPTH_FILES="config.json:950:c56698d3643dde1f83ea2212759e6b31a22b8f827246a36dd007ee8a22b3ff75 preprocessor_config.json:775:d41175c0d889477ca8fc67191e540faef14baf6275157b3fdecf78469e6bbf84 model.safetensors:99173660:3152477ce0d8d6978d76b995120de97cb5b928701fd0f817769f59e249a16b70"
# OpenCV Zoo's YuNet (MIT) and SFace (Apache-2.0), each with its folder's LICENSE at the same revision.
YUNET_REPO=opencv/face_detection_yunet
YUNET_REVISION=3cc26e7f1014a5ee5d74a42acee58bafc9d0a310
YUNET_FILES="face_detection_yunet_2023mar.onnx:232589:8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4 LICENSE:1085:c83b8120c50ccbd4c4f96edf53141bdd566ebb8f8e9227e415326aa1b1aba958"
SFACE_REPO=opencv/face_recognition_sface
SFACE_REVISION=3d7082438a6e4551e840c9b2bb60b71e8da4b524
SFACE_FILES="face_recognition_sface_2021dec.onnx:38696353:0ba9fbfa01b5270c96627c4ef784da859931e02f04419c829e83484087c34e79 LICENSE:11358:cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30"
# beat_this's checkpoints, from the address beat_this 1.1.0 itself names (inference.CHECKPOINT_URL), file:bytes:sha256.
BEAT_THIS_WEIGHTS_URL=https://cloud.cp.jku.at/public.php/dav/files/7ik4RrBKTS273gp
BEAT_THIS_WEIGHTS="final0.ckpt:81058141:8c328b45f59d8dd3dff219253ff6a8d6482be57d0133a29140e2febbf8eb8331 small0.ckpt:8451101:6074be2c4d490c5f6101fcc374a1ec72ae93456e23bb6019783b849f5dc7d47b"
# FluidSynth renders with MuseScore General (MIT), never TimGM6mb (GPL-2.0).
LIGHT_SOUNDFONT=/usr/share/sounds/sf3/MuseScore_General_Full.sf3
TOOLS=/opt/render
BLENDER_VERSION=5.3.0
# The catalogue's tools (licences in MANIFEST.json, at the surface).
MATPLOTLIB_VERSION=3.11.2
# CMasher 1.9.4 (2026-10-09) and colorspacious 1.1.2, its one dependency the venv lacks, before RENDER_PIN_TIME
CMASHER_VERSION=1.9.4
COLORSPACIOUS_VERSION=1.1.2
# Qiji (齊伋體, Lingdong Huang, OFL-1.1): release 0.0.4's qiji.ttf, the woodblock face alone (the combo and fallback
# files add another font's glyphs and are left out)
QIJI_VERSION=0.0.4
QIJI_SHA256=2ee30738d37b102bfa90e56cd04fde2620ccef012b44390b77b0703cf995cf5b
# vpype 1.15.0 (2025-08-04), the plotter path tool; boxes.py has no PyPI release, so its last commit before
# RENDER_PIN_TIME (22 Oct 2026, version 1.2) is installed from git
VPYPE_VERSION=1.15.0
BOXES_VERSION=1.2
BOXES_COMMIT=84e392b39191d81db6d381bf1c20a7fc6ae0c8ce
BOXES_SHA256=41503d8a21d94ac6b1dfece2700505ec06899e2c12950affc2751f8c647478b4
# physics.run and physics.measure: MuJoCo C's Python bindings (Apache-2.0) in the gfx venv, the version the G4 measured.
MUJOCO_VERSION=4.1.0
MUJOCO_PIN_TIME=2026-12-02T00:00:00Z
VTRACER_VERSION=0.6.15
PYTHON_PPTX_VERSION=1.0.2   # slides.write (MIT); pure Python over lxml
SGP4_VERSION=2.27           # orbit.tle (MIT); Vallado's SGP4 with its C++ core, no dependencies
# media.credentials (MIT OR Apache-2.0): the CAI's c2pa-rs binding, 0.39.1 published 3 Dec 2026, so it resolves under
# its own cutoff, after RENDER_PIN_TIME
C2PA_PYTHON_VERSION=0.39.1
# audio.stretch (MIT): python-stretch 0.3.1 (14 Feb 2025), the binding of Signalsmith Stretch, a cp312 abi3 wheel
PYTHON_STRETCH_VERSION=0.3.1
PYTHON_STRETCH_PIN_TIME=2025-02-15T00:00:00Z
C2PA_PIN_TIME=2026-12-04T00:00:00Z
# image.calibrate (code Apache-2.0; its weights are pulled on demand, never baked): GeoCalib at its main commit of
# 14 Oct 2026 and kornia 0.9.2 (Apache-2.0, published 16 Nov 2026), under their own cutoff
GEOCALIB_COMMIT=1dedb29f94fc11b896c5f572005978aeebccd67f
# The commit's archive from GitHub (pyproject: geocalib 1.0), measured 14 Dec 2026; not on PyPI.
GEOCALIB_ARCHIVE_BYTES=24574434
GEOCALIB_ARCHIVE_SHA256=3b5248537a13d25a3de450fbb362b3ceed7fef0b2f17143a4fa6f4750921f6a3
KORNIA_VERSION=0.9.2
GEOCALIB_PIN_TIME=2026-11-17T00:00:00Z
# color.film_lut (Jan Lohse spectral_film_lut, MIT; 8 Nov 2026), its own venv with no GUI, on numba's JIT
# (BSD-2-Clause) and llvmlite (BSD-2-Clause, its LLVM Apache-2.0 WITH LLVM-exception).
FILMLUT_VERSION=0.18.14
NUMBA_VERSION=0.68.1
LLVMLITE_VERSION=0.50.0
QRCODE_VERSION=8.2          # image.qrcode (lincolnloop python-qrcode, BSD-3-Clause; 1 May 2025); pure Python over Pillow
# fluid.sph's solver (SPlisHSPlasH, MIT; wheel sha256 9b4e5cab617a01971245f73a2cf3c3009b253dc7631d25975bf36c9ed62ca874, 1 Dec
# 2026): NumPy alone beside it. amd64 only (no Linux arm64 wheel). Its own libGLdispatch clashes with Mesa's when the module
# is imported plainly (a segmentation fault, 21 Dec 2026): worker/sph_fluid.py points the loader at one copy.
PYSPLISHSPLASH_VERSION=3.0.0
PYSPLISHSPLASH_SHA256=9b4e5cab617a01971245f73a2cf3c3009b253dc7631d25975bf36c9ed62ca874
SPH_PIN_TIME=2026-12-02T00:00:00Z
MANIM_VERSION=0.22.1
MANIMPANGO_VERSION=0.7.1
PYCAIRO_VERSION=1.29.2
# cad.build and model.preview (/opt/tools/cad): build123d (Apache-2.0) on OCCT through OCP's no-VTK wheel (Apache-2.0
# bindings, OCCT LGPL-2.1 with its exception), and F3D's wheel (BSD-3-Clause; it bundles VTK and an LGPL FFmpeg with
# OpenH264 only). F3D has no Linux arm64 wheel, so an arm64 image carries no CAD interpreter (as deep-filter).
BUILD123D_VERSION=0.14.0
CAD_PIN_TIME=2026-12-27T00:00:00Z
OCP_NOVTK_VERSION=8.0.1.2.0
F3D_VERSION=4.0.1
# structure.frame, mesh.from_cad and fea.solve. PyNite (MIT) goes in the graphics venv with prettytable (BSD-3-Clause)
# and wcwidth (MIT). Gmsh (GPL-2.0-or-later) and CalculiX (GPL-2.0-or-later) run as their own programs: Gmsh from its
# wheel in a venv of its own (amd64 only), CalculiX from Ubuntu 24.04's archive. Gmsh 5.0.0 (18 Dec 2026) is declared
# AGPL-3.0-or-later: never move this pin past 4.x. Wheels, sha256:
#   pynitefea-3.3.0-py3-none-any.whl be79ffd13a2001b6b85e663c471e9982eab34572e6613daf2b7fa0b5ee1698a5
#   prettytable-3.19.0-py3-none-any.whl 66d0eaf75f21198e92ce09e59a12c140be76c78b8a89252e7e87ac8994f96383
#   wcwidth-0.9.6-py3-none-any.whl a1e564ff7fc57c735e8d798048c2be7ccad6f6e8caa5e2e44979ec56b98aa85c
#   gmsh-4.15.2-py2.py3-none-manylinux_2_24_x86_64.whl 4076a948ce22625330d1413d4982e22b5c69fc2f0f7951f5df64c778cf54108c
#   calculix-ccx_2.21-1_amd64.deb 796f7e0c518817651c4b82d3fb14e38ceebc2b8d2cd503db9e5c2fec21ae2fd3
STRUCTURE_PIN_TIME=2026-12-13T00:00:00Z
PYNITE_VERSION=3.3.0
PRETTYTABLE_VERSION=3.19.0
WCWIDTH_VERSION=0.9.6
GMSH_VERSION=4.15.2
CALCULIX_VERSION=2.21
# mesh.collision (in /opt/tools/gfx beside trimesh and MuJoCo, with the light set): CoACD (MIT), manifold3d (Apache-2.0),
# rtree (MIT; its wheel bundles libspatialindex), SciPy and NetworkX (BSD-3-Clause; trimesh's connected bodies and hole
# filling need them), and the schema tools the robotics exporter and its checks use: jsonschema with its four
# dependencies (MIT; typing-extensions PSF-2.0), tomlkit and PyYAML (MIT). Measured 2026-12-10 on an amd64 and an arm64
# bench machine with the gfx venv's pins: every wheel exists for both, nothing the venv held moved, uv pip check clean.
MESH_PIN_TIME=2026-12-05T00:00:00Z
# fmu.run's runner in the graphics venv: FMPy (BSD-2-Clause, its LICENSE.txt), Lark (MIT), msgpack (Apache-2.0),
# Jinja2 and MarkupSafe (BSD-3-Clause); lxml and attrs are already pinned above. FMPy's cmake and nbformat serve only
# compiling source FMUs and writing notebooks and are left out (--no-deps). Read from PyPI's JSON 14 Dec 2026, not yet
# installed in an image: the first bake is its first trial. fmpy-0.3.32-py3-none-any.whl sha256
# b379deb9417b842028003a288d00c1c5f138d1580e1ff12cc6c42a98719cecf0.
FMU_PIN_TIME=2026-12-05T00:00:00Z
FMPY_VERSION=0.3.32
COACD_VERSION=1.0.14
MANIFOLD3D_VERSION=3.5.5
RTREE_VERSION=1.4.1
SCIPY_VERSION=1.18.1
NETWORKX_VERSION=3.7
JSONSCHEMA_VERSION=4.26.0
TOMLKIT_VERSION=0.15.3
PYYAML_VERSION=6.0.3
# The toolkits (in /opt/tools/gfx, with the light set), for scripts run by sandbox.run: py360convert (MIT; panoramas
# to cube faces and back), skia-pathops (BSD-3-Clause; path booleans), svgpathtools with svgwrite (MIT; path lengths
# and points along a path), pyroomacoustics (MIT; a room's impulse response from its size and materials), noisereduce
# (MIT; spectral-gate noise reduction) with tqdm (MPL-2.0 AND MIT), joblib and cloudpickle (BSD-3-Clause), pillow-lut
# (MIT; .cube and Hald LUTs on stills) and pmtiles (BSD-3-Clause; offline map tile archives). Read from PyPI's JSON
# pages on 2026-12-14: each version's release time is in pin_dates.json; every one has a py3-none-any wheel or wheels
# for amd64 and arm64 manylinux, no model weights, and depends only on what the gfx venv holds or this set names.
TOOLKIT_PIN_TIME=2026-12-12T00:00:00Z
PY360CONVERT_VERSION=1.0.4
SKIA_PATHOPS_VERSION=0.9.2
SVGPATHTOOLS_VERSION=1.8.0
SVGWRITE_VERSION=1.4.3
PYROOMACOUSTICS_VERSION=0.11.0
NOISEREDUCE_VERSION=3.0.3
TQDM_VERSION=4.70.1
JOBLIB_VERSION=1.6.0
CLOUDPICKLE_VERSION=3.1.3
PILLOW_LUT_VERSION=1.1.0
PMTILES_VERSION=3.8.2
PICOSVG_VERSION=0.23.0   # svg.simplify (Apache-2.0), over skia-pathops and lxml
ABSL_PY_VERSION=2.5.1    # picosvg's absl-py (Apache-2.0)
POSELIB_VERSION=2.0.5   # image.camera_pose (BSD-3-Clause): minimal and robust camera pose solvers; amd64 only (no Linux arm64 wheel)
PYOXIPNG_VERSION=9.1.1   # image.png_shrink (MIT): oxipng's lossless PNG optimiser
# The sci venv (/opt/tools/sci), adopted toolkits for scripts run by sandbox.run: OSMnx (MIT; street networks from a
# saved OpenStreetMap file), PyVista (MIT) on VTK (BSD-3-Clause; offscreen scientific stills, VTK files read), py-dem-bones
# (BSD-3-Clause; Electronic Arts' Dem Bones, a mesh animation to bones and skin weights), Basic Pitch (Apache-2.0; audio
# to MIDI on the ONNX model inside its wheel, 0.4.0 being the newest release, whose TensorFlow pin has no CPython 3.12
# wheel, so it goes in with --no-deps beside ONNX Runtime and its own reading and writing packages) and imagecorruptions
# (Apache-2.0; camera damage at severities 1 to 5) from its repository at c959e659c9 (6 May 2025), because its
# last PyPI release (1.1.2, 2020) calls scikit-image's removed multichannel argument. Versions read from PyPI's JSON on
# 2026-12-14, the newest before SCI_PIN_TIME; no model weights beyond Basic Pitch's 0.0002 GB ONNX file in its wheel.
# The nodekit (/opt/tools/nodekit): Leonardo's contrast-colors package (Apache-2.0), for a node entry of sandbox.run.
SCI_PIN_TIME=2026-12-12T00:00:00Z
OSMNX_VERSION=2.2.0
PYVISTA_VERSION=0.49.3
VTK_VERSION=9.7.2
PY_DEM_BONES_VERSION=0.13.1
BASIC_PITCH_VERSION=0.4.0
SCI_ONNXRUNTIME_VERSION=1.32.0
PRETTY_MIDI_VERSION=0.2.11.post0
MIR_EVAL_VERSION=0.8.2
RESAMPY_VERSION=0.4.2
SCI_SKLEARN_VERSION=1.10.0
SCI_SKIMAGE_VERSION=0.26.0
SCI_OPENCV_VERSION=4.14.0.94
SCI_NUMBA_VERSION=0.68.1
SCI_SETUPTOOLS_VERSION=80.9.0
IMAGECORRUPTIONS_COMMIT=c959e659c9713837d2acd7ce785a81202d4be799
LEONARDO_VERSION=1.1.0
# VTK (BSD-3-Clause; Kitware's wheel, about 140 MB) reads VTK, VTI, NetCDF, DICOM and Exodus volumes and extracts
# isosurfaces and streamlines from them for scripts run by sandbox.run; the mesh it writes is drawn by blender.render.
# Only its data and filter modules are used, so it needs no display, and its matplotlib extra stays out (--no-deps).
# The robotics tools (in /opt/tools/gfx beside MuJoCo, with the light set), for scripts run by sandbox.run and for the
# physics ops' verification frames and physics.control: Pinocchio (BSD-3-Clause; rigid-body kinematics and dynamics,
# with the C++ libraries its cmeel wheels carry), mink (Apache-2.0; differential IK on MuJoCo) with qpsolvers
# (LGPL-3.0-or-later) and DAQP (MIT), Gymnasium (MIT), yourdfpy (MIT; URDF) and robosuite (MIT), carried for its MJCF
# robot and object assets and never imported. Mesa's CPU Vulkan driver (lavapipe, apt) runs MuJoCo's Filament renderer.
# Measured on a render-cpu-film bench machine (render-gce-20261210-085736, 10 Dec 2026): every distribution installed
# with --no-deps into the gfx venv in 3.2 s and ran its check as uid 1000; the gfx venv grows by about 1 GB (robosuite's
# assets 540 MB, the cmeel prefix 388 MB). Every package has wheels for linux/amd64 and linux/arm64. SciPy,
# typing-extensions and PyYAML come from mesh.collision's set above, which installs first.
ROBOTICS_PIN_TIME=2026-12-09T00:00:00Z
PINOCCHIO_VERSION=4.1.0
COAL_VERSION=3.0.3
EIGENPY_VERSION=3.13.0
MINK_VERSION=1.4.0
QPSOLVERS_VERSION=4.13.0
DAQP_VERSION=0.12.0
GYMNASIUM_VERSION=1.4.0
YOURDFPY_VERSION=0.0.60
ROBOSUITE_VERSION=1.5.2
# chem.run and chem.measure (/opt/tools/chem): RDKit (BSD-3-Clause), SELFIES (Apache-2.0), ASE (LGPL-2.1-or-later),
# PySCF (Apache-2.0), Cantera (BSD-3-Clause), pymatgen (MIT), PoseBusters (BSD-3-Clause), spyrmsd (MIT) and MDAnalysis
# (LGPL-3.0-or-later), each imported as a library, and tblite (LGPL-3.0-or-later, GFN2-xTB), which has no Linux arm64
# wheel, so an arm64 image's chem.run has no engine xtb. RDKit 2026.9.3 (30 Nov) and ASE 3.30.0 (27 Nov) were
# published after RENDER_PIN_TIME, so the venv resolves under its own cutoff.
RDKIT_VERSION=2026.9.3
SELFIES_VERSION=2.2.0
ASE_VERSION=3.30.0
TBLITE_VERSION=0.8.0
PYSCF_VERSION=2.15.1
CANTERA_VERSION=3.2.0
PYMATGEN_VERSION=2026.10.24
POSEBUSTERS_VERSION=0.6.5
SPYRMSD_VERSION=0.9.0
MDANALYSIS_VERSION=2.11.0
CHEM_PIN_TIME=2026-12-01T00:00:00Z
# contact.drake: Drake (BSD-3-Clause), its wheel alone in a folder of its own (/opt/tools/drake), read by the graphics
# Python. drake-1.60.0-cp312-abi3-manylinux_2_34_x86_64.whl sha256
# 5d6bd127154a01f7bae2201788064062d1e09bacc75979103daae052b3c20e24, published 15 Dec 2026; it imported and ran in the
# hosted image with NumPy 2.5.4 on 21 Dec. --no-deps leaves out Mosek (company-licensed), pydot and the rest, none of which
# the op needs. The wheel links SNOPT, which its authors let Drake's own binaries carry: so it goes into the hosted image
# only, never into the open image, whose contact.drake answers NOT_IN_IMAGE.
DRAKE_PIN_TIME=2026-12-16T00:00:00Z
DRAKE_VERSION=1.60.0
TRANSFORMERS_VERSION=5.22.2
REMBG_VERSION=2.0.87
# audio.separate: Demucs (MIT) and its htdemucs weights (MIT, 84,141,911 bytes by the host's own header, 13 Dec 2026).
# Not yet baked: these lines are unproven until an image is built with them.
DEMUCS_VERSION=4.0.1
# audio.isolate_voice: inworld-voice-isolation 1.0.0 (Apache-2.0) was published on 18 Nov 2026, after RENDER_PIN_TIME,
# so it resolves under its own cutoff; --no-deps keeps this venv's PyTorch, torchaudio, safetensors and soundfile.
# Its weights are pulled on demand (images/weights/inworld-voice-isolator.json), never baked.
INWORLD_VOICE_VERSION=1.0.0
INWORLD_VOICE_PIN_TIME=2026-11-19T00:00:00Z
# audio.watermark: AudioSeal 0.2.1 (MIT, 3 Nov 2026), --no-deps beside the venv's PyTorch, omegaconf and einops;
# its 16-bit generator and detector are pulled on demand (images/weights/audioseal-16bits.json), never baked.
AUDIOSEAL_VERSION=0.2.1
DEMUCS_HTDEMUCS=https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/955717e8-8726e21a.th
# audio.restore: LavaSR v2 (Yatharth Sharma, Apache-2.0 code at its commit of 14 Dec 2026, read that day) and the Vocos
# fork it imports (langtech-bsc's matcha branch, MIT); its weights (Apache-2.0, 57 MB: enhancer_v2 and the denoiser) at
# the Hub revision below, each file by size and sha256. Vocos imports EnCodec at the top of feature_extractors.py, but
# EnCodec 0.1.1 declares CC-BY-NC-4.0 on PyPI, so it is not installed: that one import line is removed from the fork's
# source before install, and its EncodecFeatures (which LavaSR never uses: its config names MelSpectrogramFeatures)
# fails by name if anything builds one.
# Not yet baked: these lines are unproven until an image is built with them.
LAVASR_COMMIT=33ac040892519c1bb4aed7eb32e79af51cc29e2a
LAVASR_VERSION=0.0.2
VOCOS_MATCHA_COMMIT=451e522f7a11c3652c9522f63ea6780736d93de0
VOCOS_MATCHA_VERSION=0.1.0
LAVASR_REPO=YatharthS/LavaSR
LAVASR_REVISION=b98dc8be472da45ab7b6346ad7997e1dfeb5911d
LAVASR_FILES="enhancer_v2/config.yaml:526:0d970f5cdc1913730c417b49e476bb09bb8b874583d113f71a7f10c8bb3a4b7d enhancer_v2/pytorch_model.bin:56316591:d100db961b2c125d77a52a12215c689e44cd9926a72f117513395b7e25e6de12 denoiser/denoiser.bin:803042:20556014835fe3ac4a2976a844ed12fc2a3aca79f92b89a4ad9991b8de15aed9"
ONNXRUNTIME_VERSION=1.31.1
TORCH_VERSION=2.14.1
TORCH_WHEEL=torch-2.14.1+cpu-cp312-cp312-manylinux_2_28_x86_64.whl
TORCH_SHA256=5a6363570c753812540a05eb82380e329469cbe668643e88111414c12627711f
TORCHVISION_VERSION=0.29.1
TORCHVISION_WHEEL=torchvision-0.29.1+cpu-cp312-cp312-manylinux_2_28_x86_64.whl
TORCHVISION_SHA256=ef220d4b21878c58947851beb7337382897159105f012f0c9c07bf7e84174d7e
MERMAID_CLI_VERSION=12.2.0
MARP_CLI_VERSION=4.5.1
VHS_VERSION=2.0.0
VHS_SHA256=d6c9a967824f4e324194c042f40bc692dc8441c0d60028d38ec8cb6f4924293b
TONY_COMMIT=0f249d366c9e960aa9828818786a6d5900fd85d9
TONY_BYTES=442516
TONY_SHA256=a492a9f4dd981e05ff5f1edbf6775ac26b8c8bbeaaecc8b48207873bf46dbdf0
MATCHERING_VERSION=2.0.6
INKJS_VERSION=2.4.0
STYLE_DICTIONARY_VERSION=5.8.0
XPRITE_VERSION=0.2.3
# @xprite/pixelate was published after LIGHT_PIN_TIME: its row resolves at its own instant.
PIXEL_PIN_TIME=2026-12-01T11:46:00Z
LOTTIE_VERSION=5.13.0
P5_VERSION=2.3.4
P5_BRUSH_VERSION=3.0.0
MESHLINE_VERSION=2.0.0
TACTILE_VERSION=1.0.0
SATORI_VERSION=0.63.2
SVG2ROUGHJS_VERSION=3.2.3
TURF_VERSION=7.4.0
MODEL_VIEWER_VERSION=4.4.0
KAPLAY_VERSION=3001.0.19
D3_VERSION=7.9.2
# opentype.js (MIT): reads, lays out and writes OpenType outlines in a page; vendor/opentype.min.js.
OPENTYPE_VERSION=2.0.0
# Rough.js (MIT): hand-drawn lines, shapes and fills in a page; vendor/rough.js.
ROUGH_VERSION=4.6.6
# JsBarcode (MIT): EAN, UPC, Code 128 and other barcodes drawn as SVG in a page; vendor/JsBarcode.all.min.js.
JSBARCODE_VERSION=3.12.3
# AntV Infographic 0.2.20 (2026-08-19) is the newest release before WEBLIBS_PIN_TIME
ANTV_INFOGRAPHIC_VERSION=0.2.20
BABYLON_VERSION=9.35.0
PIXI_VERSION=8.23.0
DRAGONBONES_PIXI_VERSION=8.0.3
SPARK_VERSION=2.4.0
PATHTRACER_VERSION=0.0.24     # three-gpu-pathtracer (MIT); the newest that takes three 0.181 (0.0.25 asks 0.185)
MESH_BVH_VERSION=0.9.8        # three-mesh-bvh (MIT), its BVH; the release current when 0.0.24 came out
THREE_QUARKS_VERSION=0.16.0   # three.quarks and quarks.core (MIT); the newest that takes three 0.181 (0.17 asks 0.182)
VIZZU_VERSION=0.18.0
MAPLIBRE_VERSION=6.18.0
PMTILES_JS_VERSION=4.5.0
THREE_MODULE_VERSION=0.181.2
# The page libraries resolve as npm saw them before this moment: after the newest pin (pixi.js, 11 Nov 2026).
WEBLIBS_PIN_TIME=2026-11-12T00:00:00Z
RESVG_VERSION=0.49.0
RESVG_SHA256=216637e75e909e53e3098b0875cd5f7da2fdc8b4359771b4a29b539afff9d3f5
TYPST_VERSION=0.15.1
TYPST_SHA256=a6d077d0a95eed5a2eba715b2dae06be954f624ccbf85758a03f389ded33118c
D2_VERSION=0.11.0
D2_SHA256_AMD64=ea30b3d25ff70632f54f57d53970c8e782d50ae5448f3328897feea1fc280460
D2_SHA256_ARM64=8720aed8dde8b69508fb6d4dd860db1788bf22732cd2e08c127c1e7cdff59d8e
# font.msdf (MIT): msdfgen built from its tagged source (v1.13.1, 11 Nov 2026), FreeType and libpng only: no vcpkg,
# Skia, SVG or OpenMP
MSDFGEN_VERSION=1.13.1
MSDFGEN_URL=https://github.com/Chlumsky/msdfgen/archive/refs/tags/v1.13.1.tar.gz
MSDFGEN_BYTES=96024
MSDFGEN_SHA256=ad381b09ef61af235690ea96eefafd01fd35f5163bcb6ad73db7904997675b71
REMBG_RELEASE=https://github.com/danielgatis/rembg/releases/download/v0.0.0
# name bytes (rembg's own md5 check runs on first load; render_record_weight records each sha256).
REMBG_WEIGHTS="u2net.onnx:175997641 isnet-general-use.onnx:178648008 BiRefNet-general-epoch_244.onnx:972666916 BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx:224005088"
SAM_REPO=facebook/sam2.1-hiera-small
SAM_REVISION=ee5bba1d82bb8749febdf90f45e84b687142ba03
# file:bytes:sha256, the transformers files of each model at its revision.
SAM_FILES="config.json:5698:97ff9f65b76d107acda4247885f0a5555d0048850ae3c5f97183df289aaecde9 preprocessor_config.json:683:6ebf229ee259368ce4a8d4f2fe893a72b053023710853e257253939e601f583d processor_config.json:95:f8a68e865cfad115c1c2763f3d93eca7b1c622da06da2a9273eb437fb2389b6d video_preprocessor_config.json:705:9fccfe5f464ec38c2f236d0e6a68e95511c80c22132fc2fa4b9f7b65f24fad95 model.safetensors:184305280:0a4067b11ce1e23d5229203f11c718a823060d15a4b23fa2372a7d4b77cbbc60"
# measure.visual's learned lanes (tool_run.PerceptualModels): DINOv2 ViT-S/14 (Apache-2.0, 88 MB) for dino, and for
# lpips LPIPS v0.1's AlexNet heads (richzhang/PerceptualSimilarity, BSD-2-Clause) on torchvision's AlexNet (BSD-3-Clause,
# whose file name carries the first eight hex of the sha256 pinned here).
# video.people_track's models, as rtmlib 0.0.16's "balanced" mode names them: YOLOX-m for people (94223081 bytes zipped)
# and RTMW-x whole-body at 256x192 (212739469 bytes zipped), both Apache-2.0 from the OpenMMLab zoo. The sizes are the
# server's own on 13 Dec 2026. The publisher states one hash for each archive, the MD5 its download server sends with
# the file (Content-MD5, the same value as its ETag; read 14 Dec 2026 without fetching the archives); it publishes no
# sha256. The recipe holds each archive to that MD5 and its byte count, and prints the sha256 it computes so the
# next recipe can pin that instead. The archives have never been fetched here, so the operation is untimed.
RTMLIB_VERSION=0.0.16
RTMW_DET_URL=https://download.openmmlab.com/mmpose/v1/projects/rtmposev1/onnx_sdk/yolox_m_8xb8-300e_humanart-c2c7a14a.zip
RTMW_DET_BYTES=94223081
RTMW_DET_MD5=9edca0c0d64ac11e5bd6a1827f944b0a
RTMW_POSE_URL=https://download.openmmlab.com/mmpose/v1/projects/rtmw/onnx_sdk/rtmw-dw-x-l_simcc-cocktail14_270e-256x192_20231122.zip
RTMW_POSE_BYTES=212739469
RTMW_POSE_MD5=1aca6ce3a4d0ff35bca31a4c95929ddf
# audio.align's letter recogniser: wav2vec2-base-960h (Apache-2.0 by its model card, 0.38 GB). Pinned from the model
# page's own file list on 13 Dec 2026; never fetched or run before this recipe's first build, so it is untimed.
W2V_REPO=facebook/wav2vec2-base-960h
W2V_REVISION=22aad52d435eb6dbaf354bdad9b0da84ce7d6156
W2V_FILES="config.json:1596:d3ec255c063d9f95057b553b19c20135b259875834a4fe9deb218a6be25b4cf3 vocab.json:291:19727f8944fe6459fc3f240ae2c198395b740f6a029bd23e06656266b83bcf64 model.safetensors:377607901:8aa76ab2243c81747a1f832954586bc566090c83a0ac167df6f31f0fa917d74a"
DINOV2_REPO=facebook/dinov2-small
DINOV2_REVISION=ed25f3a31f01632728cabb09d1542f84ab7b0056
DINOV2_FILES="config.json:547:1809f83e3bdb1609a501a610ad4a742f4fd8ae44d72ca4aa0df52d1f2ac8628d model.safetensors:88249960:ae1e99fcefd534ed978cdeb8326f08030c96e28b7a81ffcbc98a857c84d14be1"
# video.flow_raft: SEA-RAFT (princeton-vl/SEA-RAFT, BSD-3-Clause) model code at a commit, its Spring-trained medium
# checkpoint (BSD-3-Clause per the model card), both held to size and sha256.
SEARAFT_COMMIT=9137517ba24e628442aec097d3afe71d03503b75
SEARAFT_CODE="8074815:0b7dcbe96dabe42b6e82dc0c688a8620b7f1775766c3de3e38fe8f0e61b29d6c"
SEARAFT_REPO=MemorySlices/Tartan-C-T-TSKH-spring540x960-M
SEARAFT_REVISION=eb97ef34ba5d856c3fa2cdcd073150c057ac8b69
SEARAFT_FILES="model.safetensors:78778760:cb8cfbf14c5e0f6734b64add383708b7ff68cc6089a0007c67165d4761346102"
LPIPS_REVISION=c33f89e9f46522a584cf41d8880eb0afa982708b
LPIPS_LIN_URL=https://raw.githubusercontent.com/richzhang/PerceptualSimilarity/$LPIPS_REVISION/lpips/weights/v0.1/alex.pth
LPIPS_LIN="6009:df73285e35b22355a2df87cdb6b70b343713b667eddbda73e1977e0c860835c0"
ALEXNET_URL=https://download.pytorch.org/models/alexnet-owt-7be5be79.pth
ALEXNET="244408911:7be5be791159472b1fbf3c69796f7cb30dca7ad8466c2df70058c37116cdee02"
DINO_REPO=IDEA-Research/grounding-dino-tiny
DINO_REVISION=a2bb814dd30d776dcf7e30523b00659f4f141c71
DINO_FILES="config.json:1644:eec82c5ab66e16df12a9a212e68ac011779927c2536cf9078658e35d85f0c67a preprocessor_config.json:457:8454179ba95e2ad22947835aad7b45862a601fc0055ab88bf1ee70892d3aea60 special_tokens_map.json:125:b6d346be366a7d1d48332dbc9fdf3bf8960b5d879522b7799ddba59e76237ee3 tokenizer.json:711396:d241a60d5e8f04cc1b2b3e9ef7a4921b27bf526d9f6050ab90f9267a1f9e5c66 tokenizer_config.json:1237:d40ab645b68211910b9170d22433d43186a6ec8ee6fd10ba170524b25bf4fb56 vocab.txt:231508:07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3 added_tokens.json:82:909e96cb32d92ce728a01bc99850cbba26196d74115c17ebeb019275412588f2 model.safetensors:689359096:1a2412ef99bd74bcd3c2a246fa1e48581f8889a1300c9051974741314fc042f3"
# --enable-unsafe-webgpu on SwiftShader, the probe's whole configuration.
WEBGPU_FLAGS='["--no-sandbox","--enable-unsafe-webgpu","--enable-unsafe-swiftshader","--use-webgpu-adapter=swiftshader","--use-angle=swiftshader","--enable-features=Vulkan"]'

# Real2Sim (worker/real2sim.py: real2sim.reconstruct, measure.xray, real2sim.fit_pose, real2sim.fit_light), in the tool
# venv beside its NumPy, SciPy and OpenCV, with the light set: Open3D (point clouds, ICP; MIT), scikit-image (edges;
# BSD-3-Clause) and the OpenEXR binding (BSD-3-Clause; OpenCV's wheel carries no EXR codec and Blender writes its passes
# as EXR). Open3D's package import loads its Plotly viewer, so Plotly and Dash with Dash's closure come too (all
# permissive; images/licenses/real2sim/NOTICE.txt). AprilTags are OpenCV's own (cv2.aruco, DICT_APRILTAG_36h11), so no
# second detector is installed. Measured 2026-12-10 on a GCE n2-standard-8 (amd64) and a t2a-standard-4 (arm64), as uid
# 1000: open3d-cpu on amd64 (the open3d wheel there bundles CUDA, 401 MB) and open3d on arm64 (CPU-only there).
REALSIM_PIN_TIME=2026-12-10T12:00:00Z
OPEN3D_VERSION=0.20.0
SKIMAGE_VERSION=0.26.0
OPENEXR_VERSION=3.5.5

render_begin "$0"
for f in MANIFEST.json worker_launch.sh render_worker.py session_server.py $RENDER_UPLOADS; do
  [ -e "/root/$f" ] || { echo "/root/$f missing: bake.py uploads it (the Dockerfile copies it for the open image)" >&2; exit 1; }
done

# The pins above are linux/amd64's. On arm64 the flavour's own file carries the arm64 set (open.env, KEY_ARM64) and replaces them.
if [ "$RENDER_ARCH" = arm64 ]; then
  for key in TORCH_WHEEL TORCH_SHA256 TORCHVISION_WHEEL TORCHVISION_SHA256 RESVG_SHA256 TYPST_SHA256; do
    arm="${key}_ARM64"
    [ -n "${!arm:-}" ] || render_fail "carries.env has no ${arm}: this flavour has no arm64 pin for ${key}"
    printf -v "$key" '%s' "${!arm}"
  done
fi

# apt_store: the archives of one dated instant, kept from earlier bakes in a store of our own, each under its SHA-256. The
# bake hands over two links in /root/apt-store.env (bake.py, apt_store): one that reads, one that adds and can neither
# replace nor delete. They are this shell's own variables, their file is removed as it is read, and no log names them. The store is a convenience and never a source of trust: a file from it counts only at the size and SHA of apt's
# signed index, and a store that is silent leaves everything to the archive.
APT_STORE_READ='' APT_STORE_ADD=''
if [ -f /root/apt-store.env ]; then . /root/apt-store.env; rm -f /root/apt-store.env; fi
# apt_store_take CACHE LIST: what the store holds of apt_fetch's list, into apt's cache.
apt_store_take() {
  local cache="$1" list="$2" held
  if [ -z "$APT_STORE_READ" ]; then echo "apt_store: none for this bake"; return 0; fi
  awk '$4 ~ /^SHA256:/ {print $2, $3, substr($4, 8)}' "$list" \
    | APT_STORE_READ="$APT_STORE_READ" timeout -k 10 300 xargs -r -n 3 -P 16 bash -c '
      cache="$1" name="$2" size="$3" sum="$4" got="$1/partial/$2.stored"
      [ ! -s "$cache/$name" ] || exit 0
      if curl -fsL --connect-timeout 10 --speed-limit 100000 --speed-time 15 -H "x-ms-version: 2022-11-02" \
          -o "$got" "${APT_STORE_READ%%\?*}/$sum?${APT_STORE_READ#*\?}" 2> /dev/null && [ "$(wc -c < "$got")" -eq "$size" ] \
          && echo "$sum  $got" | sha256sum -c --status 2> /dev/null; then mv "$got" "$cache/$name"; echo "$sum" >> "$cache/partial/apt_store.held"
      else rm -f "$got"; fi
      exit 0' take "$cache" || true
  rm -f "$cache/partial/"*.stored
  touch "$cache/partial/apt_store.held"
  held="$(wc -l < "$cache/partial/apt_store.held")"
  echo "apt_store: $held archives of this bake came from our store so far (none: the archive gives them all)"
}
# apt_store_keep: what this bake fetched itself goes into the store, unless apt left the instant. Nothing here fails a bake.
apt_store_keep() {
  local cache="${RENDER_APT_CACHE:-/var/cache/apt/archives}"
  if [ -z "$APT_STORE_ADD" ] || [ -e "$RENDER_APT_LEFT" ]; then echo "apt_store: nothing kept"; return 0; fi
  mkdir -p "$cache/partial"; : > "$cache/partial/apt_store.added"; touch "$cache/partial/apt_store.held"
  find "$cache" -maxdepth 1 -name '*.deb' -print0 | xargs -0 -r -n 16 -P 8 sha256sum \
    | sed 's/^\\//' | awk 'NR == FNR {held[$1] = 1; next} !($1 in held)' <(cat "$cache/partial/apt_store.held"; echo none) - \
    | APT_STORE_ADD="$APT_STORE_ADD" timeout -k 10 600 xargs -r -d '\n' -n 1 -P 16 bash -c '
      sum="${1%% *}" file="${1#*  }"
      if curl -fs --connect-timeout 10 --speed-limit 100000 --speed-time 30 -X PUT -H "x-ms-version: 2022-11-02" \
          -H "x-ms-blob-type: BlockBlob" -H "If-None-Match: *" --upload-file "$file" -o /dev/null \
          "${APT_STORE_ADD%%\?*}/$sum?${APT_STORE_ADD#*\?}" 2> /dev/null; then echo "$sum" >> "$0"; fi
      exit 0' "$cache/partial/apt_store.added" || true   # one refused archive keeps no other from the store
  echo "apt_store: $(wc -l < "$cache/partial/apt_store.added") archives added to our store"
}

# apt_fetch APT-GET-ARGUMENTS...: the archives that apt-get call would download, over sixteen connections, into apt's cache.
# snapshot.ubuntu.com is slow for each connection (about 200 KB/s on 22 Dec 2026, eight at once 1.2 MB/s together) and
# apt opens one for a host: a pass of seven minutes ran out three times. A file above 16 MiB is asked for in ranges of that
# size, so one big package does not hold up a pass; a range fetched whole is kept for the next pass. A file goes into the
# cache only when its size and its SHA are those of apt's signed index (Ubuntu 24.04's apt lists MD5 unless ForceHash names
# another); anything else is left to apt, which checks what it finds and fetches the rest. So nothing here can fail a bake.
# It reads the one archive apt reads, after our own store of that archive's files (apt_store below) when the bake names one.
apt_fetch() {
  local cache="${RENDER_APT_CACHE:-/var/cache/apt/archives}" list url name size sum check
  command -v curl > /dev/null || return 0
  mkdir -p "$cache/partial"
  list="$cache/partial/apt_fetch.list"
  apt-get -o Acquire::ForceHash=SHA256 "$@" -y --print-uris 2> /dev/null | tr -d "'" \
    | awk -v from="$RENDER_APT_MIRROR" 'NF == 4 && index($1, from) == 1 && $2 !~ /\// && $4 ~ /^SHA(256|512):/' | sort -k3,3nr > "$list" || true
  apt_store_take "$cache" "$list"
  awk -v step=16777216 '{ for (at = 0; at < $3; at += step) { to = at + step < $3 ? at + step : $3
      printf "%s %s %04d %.0f %.0f %s\n", $1, $2, at / step, at, to - 1, ($3 > step ? "range" : "whole") } }' "$list" \
    | timeout -k 10 1500 xargs -r -n 6 -P 16 bash -c '
      cache="$1" url="$2" name="$3" nth="$4" from="$5" to="$6" how="$7" ask=()
      piece="$cache/partial/$name.fetch.$nth" size=$(( to - from + 1 ))
      [ ! -s "$cache/$name" ] && [ ! -e "$piece" ] || exit 0
      [ "$how" = whole ] || ask=(-r "$from-$to")
      if curl -fsSL --retry 3 --speed-limit 1 --speed-time 60 ${ask[@]+"${ask[@]}"} -o "$piece.part" "$url" \
          && [ "$(wc -c < "$piece.part")" -eq "$size" ]; then mv "$piece.part" "$piece"; else rm -f "$piece.part"; fi
      exit 0' fetch "$cache" || true
  while read -r url name size sum; do
    [ ! -s "$cache/$name" ] || continue
    case "$sum" in SHA512:*) check=sha512sum ;; *) check=sha256sum ;; esac
    cat "$cache/partial/$name".fetch.[0-9][0-9][0-9][0-9] > "$cache/partial/$name.joined" 2> /dev/null || true
    if [ "$(wc -c < "$cache/partial/$name.joined")" -eq "$size" ]; then
      if echo "${sum#*:}  $cache/partial/$name.joined" | "$check" -c --status; then mv "$cache/partial/$name.joined" "$cache/$name"; fi
      rm -f "$cache/partial/$name".fetch.*
    fi
    rm -f "$cache/partial/$name.joined"
  done < "$list"
  rm -f "$list" "$cache/partial/"*.fetch.*.part
  echo "apt_fetch: $(find "$cache" -maxdepth 1 -name '*.deb' | wc -l) archives held"
}

echo "== apt"
# A builder stopped in the middle of this row (the canary or a bake stop ends it at once) leaves dpkg half-configured, and
# every apt-get after that refuses ("dpkg was interrupted"): pair 6's resume on 11 Dec failed here four times. Finishing
# the interrupted configuration first makes the row safe to run again; on a fresh builder it does nothing.
dpkg --configure -a
apt-get update -y
# The base image's own packages move to the archive's instant (common.sh, RENDER_APT_INSTANT): the VM's Ubuntu and
# ubuntu:24.04 are both older than it, so after this both hold the instant's version of every package they share.
# A plain `upgrade` keeps back a package whose new version needs a new package, which a base that lacks the package
# installs fresh at the new version, so the two would differ: `--with-new-pkgs` takes those too. The kernel is held, so
# the VM boots the kernel it was proved on (no base holds the other's kernel, so it is in no closure). What `upgrade` still
# keeps back (a new version that needs a package removed) stops the bake by name, never quietly.
# Only installed ones: dpkg also knows names it has merely seen (a virtual linux-headers-3.0, the azure kernel's doc and
# source packages), which `apt-mark hold` refuses (20 Dec 2026, the VM bake of 61cfa19b46). A container holds none.
kernel="$(dpkg-query -W -f='${db:Status-Abbrev} ${Package}\n' 'linux-image-*' 'linux-modules-*' 'linux-headers-*' \
            'linux-tools-*' 'linux-cloud-tools-*' 'linux-azure*' 'linux-generic*' 'linux-virtual*' 2>/dev/null \
          | awk '$1 ~ /^[ih]i$/ {print $2}' || true)"
[ -z "$kernel" ] || apt-mark hold $kernel > /dev/null
# The container's base has no curl, which apt_fetch needs; both are in CORE below.
apt-get install -y --no-install-recommends ca-certificates curl || echo "no curl yet: apt fetches alone" >&2
apt_fetch --with-new-pkgs upgrade
timeout -k 10 1200 apt-get -y --with-new-pkgs upgrade || { render_apt_swap_mirror && apt-get -y --with-new-pkgs upgrade; } \
  || render_fail "apt could not move the base image's packages to the archive's instant"
kept="$(apt list --upgradable 2>/dev/null | sed -n 's#/.*##p' | grep -vxF -f <(printf '%s\n' $kernel) || true)"
[ -z "$kept" ] || render_fail "apt kept back packages the archive's instant holds newer: $(echo $kept)"
[ -z "$kernel" ] || apt-mark unhold $kernel > /dev/null
# apt_install PKG...: apt's own per-file retries (common.sh) are not enough when snapshot.ubuntu.com answers 503 and 502
# for minutes (the 22:4xZ bake on 11-11 lost 13 archives after 8 retries each; the same URLs answered 206 ten minutes
# later). A failed install is run again; apt keeps every archive it fetched, so a pass fetches only the ones still missing.
# Passes 1 to 3 ask the dated archive: an image that leaves it pairs with no other (22 Dec: it was only slow, one pass ran
# out of time at archive 394, and both images of a pair were lost). Pass 4 asks the other mirror when there is one
# (render_apt_swap_mirror: archive.ubuntu.com stalled on the same archives for 53 minutes on 11-29). Then the bake fails.
# A mirror can also hang without failing (two bakes on 11-20 sat in the download for 25 and 75 minutes), so each pass
# downloads first under a 7 minute limit, then installs offline.
apt_install() {
  local pass
  printf '%s\n' "$@" >> "$RENDER_APT_ASKED"   # the roots of IMAGE.json's apt closure (common.sh)
  for pass in 1 2 3 4; do
    apt_fetch install --no-install-recommends "$@"
    timeout -k 10 420 apt-get install -y --no-install-recommends --download-only "$@" \
      && apt-get install -y --no-install-recommends "$@" && return 0
    [ "$pass" = 4 ] && break
    echo "apt install pass $pass failed" >&2
    if [ "$pass" -lt 3 ]; then echo "again in $(( pass * 20 )) s, on the same mirror" >&2; sleep $(( pass * 20 ))
    else render_apt_swap_mirror || { echo "again in 360 s" >&2; sleep 360; }; fi
  done
  render_fail "apt could not fetch every archive in 4 passes"
}
CORE="ca-certificates openssl curl xz-utils git procps psmisc jq time util-linux fontconfig fonts-liberation fonts-dejavu-core fonts-noto-core fonts-noto-cjk fonts-league-spartan fonts-junicode tesseract-ocr tesseract-ocr-eng tesseract-ocr-chi-sim tesseract-ocr-chi-tra tesseract-ocr-jpn tesseract-ocr-spa tesseract-ocr-fra tesseract-ocr-deu tesseract-ocr-por tesseract-ocr-kor tesseract-ocr-ita tesseract-ocr-rus tesseract-ocr-ara tesseract-ocr-hin tesseract-ocr-ind tesseract-ocr-vie tesseract-ocr-tha tesseract-ocr-tur tesseract-ocr-nld tesseract-ocr-pol"
# The catalogue's distribution tools: Graphviz, librsvg, libvips, glslang, and TeX Live for Manim's Tex and MathTex.
TOOLS_APT="gifsicle libmypaint-dev mypaint-brushes graphviz librsvg2-bin libvips-tools glslang-tools texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-science dvisvgm"
# pycairo and ManimPango ship no cp312 wheel at the pin, so uv builds them against cairo and pango.
BUILD="cmake g++ make pkg-config libcairo2-dev libpango1.0-dev"
# The kernel's and the media ops' FFmpeg: the distribution's (hosted), or what the LGPL source build links (open).
case "$RENDER_FFMPEG" in
  apt) FFMPEG_APT="ffmpeg" ;;
  source) FFMPEG_APT="$RENDER_STAGE_APT_ffmpeg" ;;  # common.sh: what the LGPL source build links
  *) render_fail "RENDER_FFMPEG is '$RENDER_FFMPEG', not apt or source" ;;
esac
apt_install $CORE $FFMPEG_APT $TOOLS_APT $BUILD
# Chrome's and Blender's runtime libraries (Blender's are gpu_start.sh's list plus libvulkan1). Ubuntu 24.04+ renamed some
# with t64, so pick what the repo holds; the Blender gate below names any library still missing.
OPTIONAL=()
MISSING=()
for p in libnss3 libnspr4 libatk1.0-0t64 libatk1.0-0 libatk-bridge2.0-0t64 libatk-bridge2.0-0 libcups2t64 libcups2 \
         libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2 \
         libasound2t64 libasound2 libegl1 libgl1 libgles2 libgl1-mesa-dri fonts-noto-color-emoji fonts-inter \
         libx11-6 libxi6 libxxf86vm1 libxrender1 libsm6 libvulkan1 libheif-plugin-aomenc libheif-plugin-dav1d; do
  # A virtual package answers apt-cache show but has no candidate, so ask policy.
  cand="$(apt-cache policy "$p" 2>/dev/null | awk '/Candidate:/{print $2}')"
  if [ -n "$cand" ] && [ "$cand" != "(none)" ]; then OPTIONAL+=("$p"); else MISSING+=("$p"); fi
done
apt_install "${OPTIONAL[@]}"
echo "apt names not in this repo (expected for the older spelling of each t64 pair): ${MISSING[*]:-none}"

if [ "$RENDER_FFMPEG" = source ]; then
  echo "== ffmpeg from ffmpeg.org source: LGPL, shared, no H.264 or HEVC encoder (open)"
  # Ported from the open package's ffmpeg.sh: no --enable-gpl, no --enable-nonfree, no libx264, libx265, OpenH264 or
  # hardware encoder wrapper (--disable-autodetect). Decoders stay, so H.264/HEVC inputs still read. Also the native
  # encoders of other patent-pool formats: E-AC-3, MPEG-4 Part 2, MS-MPEG4 and H.263. Installed shared into
  # /opt/ffmpeg (bin, lib, include, lib/pkgconfig, which Manim's PyAV builds against), and the one FFmpeg at every
  # path the worker names: /usr/bin for the kernel, the media ops and HyperFrames, /opt/render/bin for the tool ops.
  render_stage_take ffmpeg || render_stage_ffmpeg  # common.sh: built here, or taken prebuilt at its key
  [ -f /opt/ffmpeg/lib/pkgconfig/libavcodec.pc ] || render_fail "make install left no pkg-config file in /opt/ffmpeg"
  readelf -d /opt/ffmpeg/bin/ffmpeg-openh264 | grep 'libopenh264.so.8' >/dev/null || render_fail "ffmpeg-openh264 does not name libopenh264.so.8"
  ldd /opt/ffmpeg/bin/ffmpeg-openh264 | grep 'libopenh264.so.8 => not found' >/dev/null || render_fail "an OpenH264 library is already in the image"
  # ffmpeg-select, the switch; codecs.sh, the person's command (docker exec <container> enable-openh264).
  install -m 755 /root/ffmpeg-select /opt/ffmpeg/bin/ffmpeg-select
  mkdir -p /opt/render/bin
  install -m 755 /root/codecs.sh /opt/render/codecs.sh
  printf '#!/bin/sh\nexec /opt/render/codecs.sh enable-openh264 "$@"\n' > /usr/local/bin/enable-openh264
  printf '#!/bin/sh\nexec /opt/render/codecs.sh disable-openh264 "$@"\n' > /usr/local/bin/disable-openh264
  chmod 755 /usr/local/bin/enable-openh264 /usr/local/bin/disable-openh264
  ln -sf /opt/ffmpeg/bin/ffmpeg-select /usr/bin/ffmpeg
  ln -sf /opt/ffmpeg/bin/ffprobe /usr/bin/ffprobe
  ln -sfn /opt/ffmpeg/bin/ffmpeg-select /opt/render/bin/ffmpeg
  ln -sfn /opt/ffmpeg/bin/ffprobe /opt/render/bin/ffprobe
fi

echo "== user and layout"
render_agent_user
render_slot_users
# /work/scratch is where a one-use op runs.
mkdir -p /opt/render /opt/tools/vendor /opt/tools/bin /opt/tools/ffcheck /opt/tools/models /opt/tools/fonts \
         /work/project /work/scratch /work/run /work/tmp /work/home/.cache/hyperframes/whisper/models

echo "== uv, python and the plain venv"
# render_uv (common.sh, shared with the agent image's recipe) installs CPython under /opt/harness/python and makes its plain
# venv /opt/harness/venv, with no SDK; the worker runs on the same CPython 3.12 as `python3`.
render_uv "$UV_VERSION"
ln -sf "$(uv python find 3.12)" /usr/local/bin/python3
[ "$(python3 -c 'import sys; print(sys.version_info[:2] == (3, 12))')" = True ] || render_fail "python3 is not 3.12"

echo "== the tool venv: numpy, Pillow, MediaPipe (also video.face_replace's interpreter, python.vision)"
uv venv --python "$RENDER_PYTHON" /opt/tools/venv
uv pip install --python /opt/tools/venv/bin/python "numpy==${NUMPY_VERSION}" "pillow==${PILLOW_VERSION}" "mediapipe==${MEDIAPIPE_VERSION}" "opencv-contrib-python==${OPENCV_CONTRIB_VERSION}"
render_record_pip /opt/tools/venv/bin/python numpy BSD-3-Clause
render_record_pip /opt/tools/venv/bin/python pillow HPND
render_record_pip /opt/tools/venv/bin/python mediapipe Apache-2.0
render_record_pip /opt/tools/venv/bin/python opencv-contrib-python Apache-2.0
curl -fsSL -o /opt/tools/models/face_landmarker.task "$LANDMARKER_URL"
GOT="$(stat -c %s /opt/tools/models/face_landmarker.task)"
[ "$GOT" = "$LANDMARKER_BYTES" ] || { echo "face_landmarker.task is $GOT bytes, wanted $LANDMARKER_BYTES" >&2; exit 1; }
echo "$LANDMARKER_SHA256  /opt/tools/models/face_landmarker.task" | sha256sum -c -
render_record_weight face_landmarker.task float16/1 Apache-2.0 "$LANDMARKER_URL" /opt/tools/models/face_landmarker.task

echo "== human.build: MPFB2 ${MPFB_VERSION} and the MakeHuman CC0 assets with the faceunits01 targets (/opt/tools/mpfb)"
# mpfb_fetch URL FILE BYTES SHA256: one pinned download; a wrong size or sha256 stops the bake and names the URL.
mpfb_fetch() {
  curl -fsSL --retry 5 --retry-all-errors -o "$2" "$1" || render_fail "could not fetch $1 (curl exit $?)"
  [ "$(stat -c %s "$2")" = "$3" ] || render_fail "$1 is $(stat -c %s "$2") bytes, pinned $3"
  echo "$4  $2" | sha256sum -c --strict --quiet - || render_fail "$1 is not the pinned file (sha256 $4)"
}
mpfb_fetch "$MPFB_URL" /tmp/mpfb.zip "$MPFB_BYTES" "$MPFB_SHA256"
mpfb_fetch "$MH_ASSETS_URL" /tmp/mh_assets.zip "$MH_ASSETS_BYTES" "$MH_ASSETS_SHA256"
mpfb_fetch "$FACEUNITS_URL" /tmp/faceunits.zip "$FACEUNITS_BYTES" "$FACEUNITS_SHA256"
rm -rf /opt/tools/mpfb && mkdir -p /opt/tools/mpfb/mpfb /opt/tools/mpfb/assets
python3 -I -m zipfile -e /tmp/mpfb.zip /opt/tools/mpfb/mpfb
python3 -I -m zipfile -e /tmp/mh_assets.zip /opt/tools/mpfb/assets
python3 -I -m zipfile -e /tmp/faceunits.zip /opt/tools/mpfb/assets
[ -f /opt/tools/mpfb/mpfb/blender_manifest.toml ] && [ -d /opt/tools/mpfb/assets/skins ] \
  && [ "$(find /opt/tools/mpfb/assets/targets/faceunits -name '*.target' | wc -l)" = 52 ] \
  || render_fail "the MPFB2 or MakeHuman zips did not unpack to mpfb/blender_manifest.toml, assets/skins and 52 faceunits targets"
chmod -R a+rX /opt/tools/mpfb
render_record_binary mpfb "$MPFB_VERSION" GPL-3.0-or-later "$MPFB_URL" /opt/tools/mpfb/mpfb/blender_manifest.toml
render_record_weight makehuman-system-assets cc0 CC0-1.0 "$MH_ASSETS_URL" /tmp/mh_assets.zip
render_record_weight faceunits01 1 CC0-1.0 "$FACEUNITS_URL" /tmp/faceunits.zip
rm -f /tmp/mpfb.zip /tmp/mh_assets.zip /tmp/faceunits.zip

echo "== node"
render_node "$NODE_VERSION"

echo "== hyperframes and its pinned Chrome"
HOME_BEFORE="${HOME:-/root}"
export HOME=/opt/tools/hfhome HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1
mkdir -p "$HOME"
if [ "$RENDER_GSAP" = 1 ]; then
  npm install --prefix /opt/tools/hf "hyperframes@${HF_VERSION}" "gsap@${GSAP_VERSION}" "three@${THREE_VERSION}" --omit=dev --no-audit --no-fund
else   # open: no GSAP, whose licence excludes no-code animation tools
  npm install --prefix /opt/tools/hf "hyperframes@${HF_VERSION}" "three@${THREE_VERSION}" --omit=dev --no-audit --no-fund
fi
HF=/opt/tools/hf/node_modules/.bin/hyperframes
[ -x "$HF" ] || { echo "hyperframes bin missing" >&2; exit 1; }
case "$RENDER_CHROME" in
  hyperframes)
    "$HF" browser ensure
    CHROME="$("$HF" browser path | tail -n 1)" ;;
  staged)   # open: Chrome for Testing has OpenH264's encoder compiled in; the Dockerfile's chromium stage put Debian's here
    CHROME=/opt/tools/chromium/chrome-headless-shell ;;
  *) render_fail "RENDER_CHROME is '$RENDER_CHROME', not hyperframes or staged" ;;
esac
[ -x "$CHROME" ] || { echo "Chrome path not executable: $CHROME" >&2; exit 1; }
cp /opt/tools/hf/node_modules/three/build/three.min.js /opt/tools/vendor/three.min.js
export HOME="$HOME_BEFORE"
render_record_binary hyperframes "$HF_VERSION" Apache-2.0 "npm:hyperframes@${HF_VERSION}" /opt/tools/hf/node_modules/hyperframes/package.json
if [ "$RENDER_CHROME" = hyperframes ]; then
  render_record_binary chrome-headless-shell "$("$CHROME" --version 2>/dev/null | tail -n 1)" LicenseRef-Chrome-for-Testing "hyperframes browser ensure" "$CHROME"
else
  render_record_binary chrome-headless-shell "$("$CHROME" --version 2>/dev/null | tail -n 1)" BSD-3-Clause \
    "debian:trixie chromium-headless-shell" /opt/tools/chromium/app/chromium-headless-shell
fi
if [ "$RENDER_GSAP" = 1 ]; then
  cp /opt/tools/hf/node_modules/gsap/dist/gsap.min.js /opt/tools/vendor/gsap.min.js
  render_record_binary gsap "$GSAP_VERSION" LicenseRef-GSAP-Standard "npm:gsap@${GSAP_VERSION}" /opt/tools/vendor/gsap.min.js
else
  [ ! -e /opt/tools/hf/node_modules/gsap ] || render_fail "an npm package pulled GSAP into an image that carries none"
fi
render_record_binary three "$THREE_VERSION" MIT "npm:three@${THREE_VERSION}" /opt/tools/vendor/three.min.js

echo "== the page libraries in vendor/ and mermaid-cli"
# A page reads them from vendor/ (tool_run.py copies them beside it); no worker reaches a CDN.
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/weblibs "lottie-web@${LOTTIE_VERSION}" "p5@${P5_VERSION}" "d3@${D3_VERSION}" "babylonjs@${BABYLON_VERSION}" "pixi.js@${PIXI_VERSION}" "pixi-dragonbones-runtime@${DRAGONBONES_PIXI_VERSION}" "@sparkjsdev/spark@${SPARK_VERSION}" "opentype.js@${OPENTYPE_VERSION}" "roughjs@${ROUGH_VERSION}" "jsbarcode@${JSBARCODE_VERSION}" "p5.brush@${P5_BRUSH_VERSION}" "three.meshline@${MESHLINE_VERSION}" "tactile-js@${TACTILE_VERSION}" "satori@${SATORI_VERSION}" "svg2roughjs@${SVG2ROUGHJS_VERSION}" "@turf/turf@${TURF_VERSION}" "@google/model-viewer@${MODEL_VIEWER_VERSION}" "kaplay@${KAPLAY_VERSION}" "vizzu@${VIZZU_VERSION}" "maplibre-gl@${MAPLIBRE_VERSION}" "pmtiles@${PMTILES_JS_VERSION}" --omit=dev --no-audit --no-fund
WEB=/opt/tools/weblibs/node_modules
for pair in lottie-web/build/player/lottie.min.js:lottie.min.js p5/lib/p5.min.js:p5.min.js p5.brush/dist/p5.brush.js:p5.brush.js d3/dist/d3.min.js:d3.min.js tactile-js/tactile.js:tactile.js svg2roughjs/dist/svg2roughjs.umd.min.js:svg2roughjs.umd.min.js @turf/turf/turf.min.js:turf.min.js @google/model-viewer/dist/model-viewer.min.js:model-viewer.min.js kaplay/dist/kaplay.js:kaplay.js babylonjs/babylon.js:babylon.js pixi.js/dist/pixi.min.js:pixi.min.js pixi.js/dist/pixi.min.mjs:pixi.min.mjs opentype.js/dist/opentype.min.js:opentype.min.js roughjs/bundled/rough.js:rough.js jsbarcode/dist/JsBarcode.all.min.js:JsBarcode.all.min.js; do
  [ -s "$WEB/${pair%%:*}" ] || render_fail "the npm package lacks ${pair%%:*}"
  cp "$WEB/${pair%%:*}" "/opt/tools/vendor/${pair##*:}"
done
render_record_binary lottie-web "$LOTTIE_VERSION" MIT "npm:lottie-web@${LOTTIE_VERSION}" /opt/tools/vendor/lottie.min.js
render_record_binary p5 "$P5_VERSION" LGPL-2.1-only "npm:p5@${P5_VERSION}" /opt/tools/vendor/p5.min.js
render_record_binary p5.brush "$P5_BRUSH_VERSION" MIT "npm:p5.brush@${P5_BRUSH_VERSION}" /opt/tools/vendor/p5.brush.js
render_record_binary d3 "$D3_VERSION" ISC "npm:d3@${D3_VERSION}" /opt/tools/vendor/d3.min.js
render_record_binary opentype.js "$OPENTYPE_VERSION" MIT "npm:opentype.js@${OPENTYPE_VERSION}" /opt/tools/vendor/opentype.min.js
# The page proofs run before the worker row unpacks the package, so they are read from it here: render.tgz in our
# bakes, the published engine folder the Dockerfile copied to /root/render in the open image.
mkdir -p /tmp/pageproofs/render/worker
if [ -f /root/render.tgz ]; then
  tar -xzf /root/render.tgz -C /tmp/pageproofs render/worker/opentype_proof.js render/worker/rough_proof.js render/worker/barcode_proof.js
else
  cp /root/render/worker/opentype_proof.js /root/render/worker/rough_proof.js /root/render/worker/barcode_proof.js /tmp/pageproofs/render/worker/
fi
# Measured, not only copied: a two-glyph font made, written, read back and laid out must keep its own metrics.
node /tmp/pageproofs/render/worker/opentype_proof.js /opt/tools/vendor/opentype.min.js \
  || render_fail "vendor/opentype.min.js did not keep a font's outlines and metrics through a write and a read"
render_record_binary roughjs "$ROUGH_VERSION" MIT "npm:roughjs@${ROUGH_VERSION}" /opt/tools/vendor/rough.js
# Measured: a rectangle's hand-drawn outline strays within the library's own bound and grows with roughness.
node /tmp/pageproofs/render/worker/rough_proof.js /opt/tools/vendor/rough.js \
  || render_fail "vendor/rough.js strayed beyond its roughness bound or did not repeat under a seed"
render_record_binary jsbarcode "$JSBARCODE_VERSION" MIT "npm:jsbarcode@${JSBARCODE_VERSION}" /opt/tools/vendor/JsBarcode.all.min.js
# Measured: a drawn EAN-13 decodes back to its digits and GS1 check digit with an independent decoder.
node /tmp/pageproofs/render/worker/barcode_proof.js /opt/tools/vendor/JsBarcode.all.min.js \
  || render_fail "vendor/JsBarcode.all.min.js drew bars that do not decode to their digits"
render_record_binary tactile-js "$TACTILE_VERSION" BSD-3-Clause "npm:tactile-js@${TACTILE_VERSION}" /opt/tools/vendor/tactile.js
render_record_binary svg2roughjs "$SVG2ROUGHJS_VERSION" MIT "npm:svg2roughjs@${SVG2ROUGHJS_VERSION}" /opt/tools/vendor/svg2roughjs.umd.min.js
render_record_binary turf "$TURF_VERSION" MIT "npm:@turf/turf@${TURF_VERSION}" /opt/tools/vendor/turf.min.js
render_record_binary model-viewer "$MODEL_VIEWER_VERSION" Apache-2.0 "npm:@google/model-viewer@${MODEL_VIEWER_VERSION}" /opt/tools/vendor/model-viewer.min.js
render_record_binary kaplay "$KAPLAY_VERSION" MIT "npm:kaplay@${KAPLAY_VERSION}" /opt/tools/vendor/kaplay.js
# satori stays in node_modules: a node sandbox.run script imports it from there (no page loads it).
[ -s "$WEB/satori/dist/index.js" ] || render_fail "the npm package lacks satori/dist/index.js"
render_record_binary satori "$SATORI_VERSION" MPL-2.0 "npm:satori@${SATORI_VERSION}" "$WEB/satori/dist/index.js"
render_record_binary babylonjs "$BABYLON_VERSION" Apache-2.0 "npm:babylonjs@${BABYLON_VERSION}" /opt/tools/vendor/babylon.js
# Vizzu (Apache-2.0) is an ES module that fetches cvizzu.wasm beside itself: vendor/vizzu/ holds both. MapLibre GL JS
# 6 (BSD-3-Clause) is ES modules that start their worker module beside them: vendor/maplibre/ holds the module, the
# worker, the stylesheet and the pmtiles reader (BSD-3-Clause, a classic script defining window.pmtiles).
mkdir -p /opt/tools/vendor/vizzu /opt/tools/vendor/maplibre
for pair in vizzu/dist/vizzu.min.js:vizzu/vizzu.min.js vizzu/dist/cvizzu.wasm:vizzu/cvizzu.wasm maplibre-gl/dist/maplibre-gl.mjs:maplibre/maplibre-gl.mjs maplibre-gl/dist/maplibre-gl-worker.mjs:maplibre/maplibre-gl-worker.mjs maplibre-gl/dist/maplibre-gl.css:maplibre/maplibre-gl.css pmtiles/dist/pmtiles.js:maplibre/pmtiles.js; do
  [ -s "$WEB/${pair%%:*}" ] || render_fail "the npm package lacks ${pair%%:*}"
  cp "$WEB/${pair%%:*}" "/opt/tools/vendor/${pair##*:}"
done
render_record_binary vizzu "$VIZZU_VERSION" Apache-2.0 "npm:vizzu@${VIZZU_VERSION}" /opt/tools/vendor/vizzu/vizzu.min.js
render_record_binary maplibre-gl "$MAPLIBRE_VERSION" BSD-3-Clause "npm:maplibre-gl@${MAPLIBRE_VERSION}" /opt/tools/vendor/maplibre/maplibre-gl.mjs
render_record_binary pmtiles-js "$PMTILES_JS_VERSION" BSD-3-Clause "npm:pmtiles@${PMTILES_JS_VERSION}" /opt/tools/vendor/maplibre/pmtiles.js
# The DragonBones player for Pixi ships as ES modules that import "pixi.js": a page maps that name to
# vendor/pixi.min.mjs with an import map and loads vendor/dragonbones/index.mjs (skills: interactive piece).
[ -s "$WEB/pixi-dragonbones-runtime/lib/index.mjs" ] || render_fail "the npm package lacks the DragonBones modules"
cp -R "$WEB/pixi-dragonbones-runtime/lib" /opt/tools/vendor/dragonbones
find /opt/tools/vendor/dragonbones -name '*.cjs*' -delete
render_record_binary pixi.js "$PIXI_VERSION" MIT "npm:pixi.js@${PIXI_VERSION}" /opt/tools/vendor/pixi.min.mjs
render_record_binary pixi-dragonbones-runtime "$DRAGONBONES_PIXI_VERSION" MIT "npm:pixi-dragonbones-runtime@${DRAGONBONES_PIXI_VERSION}" /opt/tools/vendor/dragonbones/index.mjs
# Spark, the Gaussian splat viewer for three.js, needs three 0.180 or later as ES modules, newer than the HyperFrames
# pin above: vendor/spark/ carries both, and a page maps "three" to vendor/spark/three.module.min.js.
mkdir -p /opt/tools/vendor/spark
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/threemodule "three@${THREE_MODULE_VERSION}" --omit=dev --no-audit --no-fund
for pair in "$WEB/@sparkjsdev/spark/dist/spark.module.min.js:spark.module.min.js" /opt/tools/threemodule/node_modules/three/build/three.module.min.js:three.module.min.js /opt/tools/threemodule/node_modules/three/build/three.core.min.js:three.core.min.js; do
  [ -s "${pair%%:*}" ] || render_fail "the npm package lacks ${pair%%:*}"
  cp "${pair%%:*}" "/opt/tools/vendor/spark/${pair##*:}"
done
rm -rf /opt/tools/threemodule
render_record_binary spark "$SPARK_VERSION" MIT "npm:@sparkjsdev/spark@${SPARK_VERSION}" /opt/tools/vendor/spark/spark.module.min.js
render_record_binary three-module "$THREE_MODULE_VERSION" MIT "npm:three@${THREE_MODULE_VERSION}" /opt/tools/vendor/spark/three.module.min.js
# three.meshline draws wide, dashed lines and light trails in a three scene; it is an ES module importing "three",
# which a page maps to vendor/spark/three.module.min.js (three 0.181; three.meshline 2 needs 0.155 or later).
[ -s "$WEB/three.meshline/src/THREE.MeshLine.js" ] || render_fail "the npm package lacks THREE.MeshLine.js"
mkdir -p /opt/tools/vendor/meshline
cp "$WEB/three.meshline/src/THREE.MeshLine.js" /opt/tools/vendor/meshline/THREE.MeshLine.js
render_record_binary three.meshline "$MESHLINE_VERSION" MIT "npm:three.meshline@${MESHLINE_VERSION}" /opt/tools/vendor/meshline/THREE.MeshLine.js
# AntV Infographic (MIT): about 200 infographic layouts drawn as SVG from a short text, one browser build with its
# dependencies inside, as vendor/infographic.min.js (global AntVInfographic). Its own prefix keeps the pin apart.
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/infographic "@antv/infographic@${ANTV_INFOGRAPHIC_VERSION}" --omit=dev --no-audit --no-fund
[ -s /opt/tools/infographic/node_modules/@antv/infographic/dist/infographic.min.js ] || render_fail "the npm package lacks dist/infographic.min.js"
cp /opt/tools/infographic/node_modules/@antv/infographic/dist/infographic.min.js /opt/tools/vendor/infographic.min.js
rm -rf /opt/tools/infographic
render_record_binary antv-infographic "$ANTV_INFOGRAPHIC_VERSION" MIT "npm:@antv/infographic@${ANTV_INFOGRAPHIC_VERSION}" /opt/tools/vendor/infographic.min.js
# three.quarks (Alchemist0823, MIT): particle systems for three.js pages (bursts, trails, mesh particles, soft and
# additive sprites) for game VFX. vendor/quarks/ carries its ES module and quarks.core's; a page maps "three" to
# vendor/spark/three.module.min.js and "quarks.core" to vendor/quarks/quarks.core.esm.js. --legacy-peer-deps: three is
# the image's own module above, not a second copy npm would fetch.
mkdir -p /opt/tools/vendor/quarks
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/quarksmodule "three.quarks@${THREE_QUARKS_VERSION}" "quarks.core@${THREE_QUARKS_VERSION}" --omit=dev --legacy-peer-deps --no-audit --no-fund
for pair in three.quarks/dist/three.quarks.esm.js:three.quarks.esm.js quarks.core/dist/quarks.core.esm.js:quarks.core.esm.js three.quarks/LICENSE:LICENSE; do
  [ -s "/opt/tools/quarksmodule/node_modules/${pair%%:*}" ] || render_fail "the npm package lacks ${pair%%:*}"
  cp "/opt/tools/quarksmodule/node_modules/${pair%%:*}" "/opt/tools/vendor/quarks/${pair##*:}"
done
rm -rf /opt/tools/quarksmodule
render_record_binary three.quarks "$THREE_QUARKS_VERSION" MIT "npm:three.quarks@${THREE_QUARKS_VERSION}" /opt/tools/vendor/quarks/three.quarks.esm.js
render_record_binary quarks.core "$THREE_QUARKS_VERSION" MIT "npm:quarks.core@${THREE_QUARKS_VERSION}" /opt/tools/vendor/quarks/quarks.core.esm.js
# three-gpu-pathtracer (Garrett Johnson, MIT): a progressive path tracer for three.js scenes (soft studio light, contact
# shadows, glass) in a page. vendor/pathtracer/ carries it, three-mesh-bvh and the three 0.181 Pass.js it imports; a
# page maps "three" to vendor/spark/three.module.min.js and the other three names to vendor/pathtracer/.
mkdir -p /opt/tools/vendor/pathtracer
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/ptmodule "three-gpu-pathtracer@${PATHTRACER_VERSION}" "three-mesh-bvh@${MESH_BVH_VERSION}" "three@${THREE_MODULE_VERSION}" --omit=dev --legacy-peer-deps --no-audit --no-fund
for pair in three-gpu-pathtracer/build/index.module.js:three-gpu-pathtracer.module.js three-mesh-bvh/build/index.module.js:three-mesh-bvh.module.js three/examples/jsm/postprocessing/Pass.js:Pass.js three-gpu-pathtracer/LICENSE:LICENSE three-mesh-bvh/LICENSE:LICENSE-three-mesh-bvh; do
  [ -s "/opt/tools/ptmodule/node_modules/${pair%%:*}" ] || render_fail "the npm package lacks ${pair%%:*}"
  cp "/opt/tools/ptmodule/node_modules/${pair%%:*}" "/opt/tools/vendor/pathtracer/${pair##*:}"
done
rm -rf /opt/tools/ptmodule
render_record_binary three-gpu-pathtracer "$PATHTRACER_VERSION" MIT "npm:three-gpu-pathtracer@${PATHTRACER_VERSION}" /opt/tools/vendor/pathtracer/three-gpu-pathtracer.module.js
render_record_binary three-mesh-bvh "$MESH_BVH_VERSION" MIT "npm:three-mesh-bvh@${MESH_BVH_VERSION}" /opt/tools/vendor/pathtracer/three-mesh-bvh.module.js
rm -rf /opt/tools/weblibs
# mermaid-cli drives the image's own Chrome through puppeteer; it never downloads a browser.
PUPPETEER_SKIP_DOWNLOAD=1 npm install --prefix /opt/tools/mermaid "@mermaid-js/mermaid-cli@${MERMAID_CLI_VERSION}" --omit=dev --no-audit --no-fund
[ -x /opt/tools/mermaid/node_modules/.bin/mmdc ] || render_fail "mermaid-cli installed no mmdc"
jq -n --arg chrome "$CHROME" '{executablePath: $chrome, headless: "shell", args: ["--no-sandbox", "--disable-gpu"]}' > /opt/tools/mermaid/puppeteer.json
render_record_binary mermaid-cli "$MERMAID_CLI_VERSION" MIT "npm:@mermaid-js/mermaid-cli@${MERMAID_CLI_VERSION}" /opt/tools/mermaid/node_modules/@mermaid-js/mermaid-cli/package.json
# slides.marp: Marp CLI prints with the image's Chrome (marp_deck.py passes --browser-path); it downloads no browser.
npm_config_before="$WEBLIBS_PIN_TIME" PUPPETEER_SKIP_DOWNLOAD=1 npm install --prefix /opt/tools/marp "@marp-team/marp-cli@${MARP_CLI_VERSION}" --omit=dev --no-audit --no-fund
[ -x /opt/tools/marp/node_modules/.bin/marp ] || render_fail "marp-cli installed no marp"
render_record_binary marp-cli "$MARP_CLI_VERSION" MIT "npm:@marp-team/marp-cli@${MARP_CLI_VERSION}" /opt/tools/marp/node_modules/@marp-team/marp-cli/package.json

# terminal.record: VHS (MIT, a Go binary) types a tape into bash behind ttyd (MIT, from apt) and shows it in the image's
# Chrome (vhs_tape.py puts it on PATH as chromium). The pin is linux/amd64's release tarball; an arm64 image has no VHS
# pin, so the op answers NOT_IN_IMAGE there.
if [ "$RENDER_ARCH" = amd64 ]; then
  apt_install ttyd
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/vhs.tgz "https://github.com/charmbracelet/vhs/releases/download/v${VHS_VERSION}/vhs_${VHS_VERSION}_Linux_x86_64.tar.gz"
  echo "$VHS_SHA256  /tmp/vhs.tgz" | sha256sum -c --strict --quiet - || render_fail "vhs ${VHS_VERSION} is not the pinned tarball"
  tar -xzf /tmp/vhs.tgz -C /tmp --no-same-owner
  install -m 755 "/tmp/vhs_${VHS_VERSION}_Linux_x86_64/vhs" /opt/tools/bin/vhs
  rm -rf /tmp/vhs.tgz "/tmp/vhs_${VHS_VERSION}_Linux_x86_64"
  /opt/tools/bin/vhs --version | grep "v${VHS_VERSION}" >/dev/null || render_fail "vhs reports $(/opt/tools/bin/vhs --version)"
  [ -x /usr/bin/ttyd ] || render_fail "apt installed no ttyd"
  render_record_binary vhs "$VHS_VERSION" MIT "https://github.com/charmbracelet/vhs/releases/download/v${VHS_VERSION}/vhs_${VHS_VERSION}_Linux_x86_64.tar.gz" /opt/tools/bin/vhs
  render_record_binary ttyd "$(dpkg-query -W -f='${Version}' ttyd)" MIT "apt:ttyd" /usr/bin/ttyd
fi
# image.tonemap: Tony McMapface's LUT (MIT OR Apache-2.0), the publisher's DDS at a pinned commit, read by tonemap.py.
mkdir -p /opt/tools/luts
TONY_URL="https://raw.githubusercontent.com/h3r2tic/tony-mc-mapface/${TONY_COMMIT}/shader/tony_mc_mapface.dds"
curl -fsSL --retry 5 --retry-all-errors -o /opt/tools/luts/tony_mc_mapface.dds "$TONY_URL" || render_fail "could not fetch $TONY_URL"
[ "$(stat -c %s /opt/tools/luts/tony_mc_mapface.dds)" = "$TONY_BYTES" ] || render_fail "the Tony McMapface LUT is not $TONY_BYTES bytes"
echo "$TONY_SHA256  /opt/tools/luts/tony_mc_mapface.dds" | sha256sum -c --strict --quiet - || render_fail "the Tony McMapface LUT is not the pinned file"
render_record_binary tony-mc-mapface "${TONY_COMMIT:0:8}" "MIT OR Apache-2.0" "$TONY_URL" /opt/tools/luts/tony_mc_mapface.dds
# audio.master_match: Matchering 2 (GPL-3.0) in a Python of its own, started as its own program by master_match.py.
uv venv --python "$RENDER_PYTHON" /opt/tools/matchering
UV_EXCLUDE_NEWER="$TOOLKIT_PIN_TIME" uv pip install --python /opt/tools/matchering/bin/python "matchering==${MATCHERING_VERSION}"
/opt/tools/matchering/bin/python -I -c 'import matchering; print("matchering", matchering.__version__)' || render_fail "matchering does not import"
render_record_pip /opt/tools/matchering/bin/python matchering GPL-3.0-only
# inkjs (MIT, no dependencies) compiles and plays ink for story.compile and interactive.play (worker/ink_play.mjs).
npm install --prefix /opt/tools/inkjs "inkjs@${INKJS_VERSION}" --omit=dev --no-audit --no-fund
[ -s /opt/tools/inkjs/node_modules/inkjs/dist/ink-full.js ] || render_fail "inkjs installed no dist/ink-full.js"
[ "$(jq -r .version /opt/tools/inkjs/node_modules/inkjs/package.json)" = "$INKJS_VERSION" ] || render_fail "inkjs is not $INKJS_VERSION"
chmod -R a+rX /opt/tools/inkjs
render_record_binary inkjs "$INKJS_VERSION" MIT "npm:inkjs@${INKJS_VERSION}" /opt/tools/inkjs/node_modules/inkjs/package.json
# Style Dictionary (Apache-2.0; Node 22 or later) turns one token file into CSS, SCSS, JS, Swift, Android and Compose for
# tokens.build (worker/tokens_check.py judges what it wrote), at the page libraries' pin time.
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/style-dictionary "style-dictionary@${STYLE_DICTIONARY_VERSION}" --omit=dev --no-audit --no-fund
[ -s /opt/tools/style-dictionary/node_modules/style-dictionary/bin/style-dictionary.js ] || render_fail "style-dictionary installed no bin/style-dictionary.js"
[ "$(jq -r .version /opt/tools/style-dictionary/node_modules/style-dictionary/package.json)" = "$STYLE_DICTIONARY_VERSION" ] || render_fail "style-dictionary is not $STYLE_DICTIONARY_VERSION"
chmod -R a+rX /opt/tools/style-dictionary
render_record_binary style-dictionary "$STYLE_DICTIONARY_VERSION" Apache-2.0 "npm:style-dictionary@${STYLE_DICTIONARY_VERSION}" /opt/tools/style-dictionary/node_modules/style-dictionary/package.json
# @xprite/pixelate (MIT, no dependencies, its WASM inside) recovers pixel art's grid and palette for image.pixel_clean
# (worker/pixel_clean.mjs), at PIXEL_PIN_TIME.
npm_config_before="$PIXEL_PIN_TIME" npm install --prefix /opt/tools/xprite "@xprite/pixelate@${XPRITE_VERSION}" --omit=dev --no-audit --no-fund
[ -s /opt/tools/xprite/node_modules/@xprite/pixelate/dist/index.js ] || render_fail "@xprite/pixelate installed no dist/index.js"
[ "$(jq -r .version /opt/tools/xprite/node_modules/@xprite/pixelate/package.json)" = "$XPRITE_VERSION" ] || render_fail "@xprite/pixelate is not $XPRITE_VERSION"
chmod -R a+rX /opt/tools/xprite
render_record_binary xprite-pixelate "$XPRITE_VERSION" MIT "npm:@xprite/pixelate@${XPRITE_VERSION}" /opt/tools/xprite/node_modules/@xprite/pixelate/package.json

echo "== whisper.cpp"
# Built from source and pinned (common.sh's render_stage_whisper: whisper-cli and whisper-server from one tree, and the
# tag's speech sample at /tmp/whisper-speech.wav), or taken prebuilt at its key; the served check below runs on either.
render_stage_take whisper || render_stage_whisper
[ -s /tmp/whisper-speech.wav ] || render_fail "the whisper.cpp row left no /tmp/whisper-speech.wav for the served check"
curl -fsSL -o /opt/tools/models/ggml-small.bin \
  "https://huggingface.co/ggerganov/whisper.cpp/resolve/${MODEL_REVISION}/ggml-small.bin"
GOT="$(stat -c %s /opt/tools/models/ggml-small.bin)"
[ "$GOT" = "$MODEL_BYTES" ] || { echo "ggml-small.bin is $GOT bytes, wanted $MODEL_BYTES" >&2; exit 1; }
echo "$MODEL_SHA256  /opt/tools/models/ggml-small.bin" | sha256sum -c -
render_record_binary whisper.cpp "$WHISPER_TAG" MIT "git+https://github.com/ggml-org/whisper.cpp@${WHISPER_TAG}" /opt/tools/bin/whisper-cli
render_record_binary whisper.cpp-server "$WHISPER_TAG" MIT "git+https://github.com/ggml-org/whisper.cpp@${WHISPER_TAG}" /opt/tools/bin/whisper-server
render_record_weight ggml-small.bin "$MODEL_REVISION" MIT "https://huggingface.co/ggerganov/whisper.cpp/resolve/${MODEL_REVISION}/ggml-small.bin" /opt/tools/models/ggml-small.bin
# HyperFrames looks under $HOME, and the worker's HOME is /work/home.
ln -sf /opt/tools/models/ggml-small.bin /work/home/.cache/hyperframes/whisper/models/ggml-small.bin
WHISPER="$(/opt/tools/bin/whisper-cli --help 2>&1 | sed -n 1p | cut -c1-60 || true)"

cat > /opt/tools/env.sh <<EOF
# Sourced by anything that renders. Absolute paths only, so nothing reaches npm or a HOME cache.
export PATH=/opt/tools/bin:/opt/tools/node/bin:/opt/tools/hf/node_modules/.bin:\$PATH
export HF=$HF
export CHROME=$CHROME
export HYPERFRAMES_BROWSER_PATH=$CHROME
export PRODUCER_HEADLESS_SHELL_PATH=$CHROME
export PUPPETEER_EXECUTABLE_PATH=$CHROME
export PUPPETEER_SKIP_DOWNLOAD=1
export HYPERFRAMES_NO_TELEMETRY=1
export HYPERFRAMES_NO_UPDATE_CHECK=1
export HYPERFRAMES_FFMPEG_PATH=$(command -v ffmpeg)
export HYPERFRAMES_FFPROBE_PATH=$(command -v ffprobe)
export HYPERFRAMES_WHISPER_PATH=/opt/tools/bin/whisper-cli
export VK_WHISPER_MODEL=/opt/tools/models/ggml-small.bin
export TZ=UTC
EOF

# The skills say `npx hyperframes`. Under closed egress that must never reach the registry.
cat > /opt/tools/bin/npx <<'EOF'
#!/bin/bash
case "$1" in -y|--yes) shift ;; esac
case "$1" in
  hyperframes|hyperframes@*) shift; exec /opt/tools/hf/node_modules/.bin/hyperframes "$@" ;;
esac
exec /opt/tools/node/bin/npx --offline "$@"
EOF
chmod 755 /opt/tools/bin/npx

echo "== ffmpeg, the distribution's GPL build (hosted) or the LGPL source build (open)"
FFMPEG="$(command -v ffmpeg)"
if [ "$RENDER_FFMPEG" = source ]; then FFMPEG_DEFAULT=/opt/ffmpeg/bin/ffmpeg; else FFMPEG_DEFAULT="$FFMPEG"; fi
ffmpeg -hide_banner -filters > /tmp/filters.txt 2>/dev/null
grep -Eq ' drawtext ' /tmp/filters.txt || { echo "ffmpeg lacks drawtext" >&2; exit 1; }
grep -Eq ' (ass|subtitles) ' /tmp/filters.txt || { echo "ffmpeg lacks libass filters" >&2; exit 1; }
grep -Eq ' minterpolate ' /tmp/filters.txt || { echo "ffmpeg lacks minterpolate, the judder fix" >&2; exit 1; }
grep -Eq ' loudnorm ' /tmp/filters.txt || { echo "ffmpeg lacks loudnorm" >&2; exit 1; }
# audio.clean's FFmpeg methods: native LGPL filters, built by default (no --disable-everything above).
for filter in highpass afftdn ebur128; do
  grep -Eq " $filter " /tmp/filters.txt || { echo "ffmpeg lacks $filter (audio.clean)" >&2; exit 1; }
done
# Into files, then grep: under pipefail, `ffmpeg ... | grep -q` fails when grep stops reading early and ffmpeg takes SIGPIPE.
ffmpeg -hide_banner -version > /tmp/ffversion.txt 2>&1
# The default build by its own path: ffmpeg-select would run the OpenH264 build if a person's library were present.
"$FFMPEG_DEFAULT" -hide_banner -encoders > /tmp/encoders.txt 2>/dev/null
grep -q -- '--enable-libass' /tmp/ffversion.txt || { echo "ffmpeg not built with libass" >&2; exit 1; }
if [ "$RENDER_FFMPEG" = apt ]; then
  grep -Eq ' libx264 ' /tmp/encoders.txt || { echo "this image requires FFmpeg with libx264" >&2; exit 1; }
  render_record_binary ffmpeg-apt "$(dpkg-query -W -f='${Version}' ffmpeg)" "$(render_ffmpeg_spdx "$FFMPEG")" "apt:ffmpeg" "$FFMPEG"
  MEDIA_ENCODERS="libx265 libvpx-vp9 libsvtav1 libmp3lame libvorbis libopus prores_ks gif hap"
  # DXV is encoded by the tool ops' LGPL FFmpeg (gated below): the distribution's 6.1 predates FFmpeg's DXV encoder (7.0).
else
  ! grep -Ei ' (h264|hevc|libx26|libopenh264|libkvazaar)' /tmp/encoders.txt || render_fail "an H.264/HEVC encoder is in the open ffmpeg"
  ! grep -Ei ' (eac3|mpeg4|msmpeg4v2|msmpeg4|h263|h263p) ' /tmp/encoders.txt || render_fail "a pooled native encoder is in the open ffmpeg"
  FF_SPDX="$(render_ffmpeg_spdx "$FFMPEG")"
  case "$FF_SPDX" in LGPL-*) ;; *) render_fail "the open ffmpeg is $FF_SPDX, not the LGPL" ;; esac
  render_record_binary ffmpeg "$FFMPEG_VERSION" "$FF_SPDX" "https://ffmpeg.org/releases/ffmpeg-${FFMPEG_VERSION}.tar.xz" /opt/ffmpeg/bin/ffmpeg
  MEDIA_ENCODERS="libvpx-vp9 libsvtav1 libmp3lame libvorbis libopus libwebp aac prores_ks png gif mjpeg hap dxv"
  # No Ubuntu package that is or carries an H.264/HEVC encoder.
  BAD_PKGS="$(dpkg-query -W -f='${Package}\n' | grep -Ei '^(libx264|libx265|x264|x265|libopenh264|openh264|libavcodec|ffmpeg|libheif-plugin-x265|libkvazaar|gstreamer1.0-plugins-ugly)' || true)"
  [ -z "$BAD_PKGS" ] || render_fail "packages that carry an H.264/HEVC encoder: $BAD_PKGS"
fi
render_record_binary tesseract-ocr "$(dpkg-query -W -f='${Version}' tesseract-ocr)" Apache-2.0 "apt:tesseract-ocr" "$(command -v tesseract)"
# The image's FFmpeg encoders, by name: the open image's report lists them (protocol.image_carries reads it).
FF_ENCODERS="$(awk '$1 ~ /^[VAS]/ && $2 != "=" {print $2}' /tmp/encoders.txt | jq -Rsc 'split("\n") | map(select(length > 0))')"

# The structured media ops' encoders (ops_media.py), in the same build.
for encoder in $MEDIA_ENCODERS; do
  grep -Eq " $encoder " /tmp/encoders.txt || render_fail "the image's ffmpeg lacks the $encoder encoder media.transcode names"
done
# The identity ops' own: audio.clean's float WAV and video.face_replace's FFV1 proof copy (native encoders).
for encoder in pcm_f32le ffv1; do
  grep -Eq " $encoder " /tmp/encoders.txt || render_fail "the image's ffmpeg lacks the $encoder encoder (identity ops)"
done
grep -q -- '--enable-libsoxr' /tmp/ffversion.txt || render_fail "the distribution ffmpeg has no SoX resampler (audio.process)"
/usr/bin/openssl list -signature-algorithms | grep -i ED25519 >/dev/null || render_fail "OpenSSL lacks Ed25519 signature checks"
[ -f /usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc ] || render_fail "fonts-noto-cjk lacks the font for video.character_reference labels"
[ -f /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf ] || render_fail "fonts-dejavu-core lacks DejaVuSans-Bold.ttf, the face media.concat draws captions in"

# The display faces the style pages name: League Spartan (geometric, for deco, Bauhaus, constructivist and Swiss
# headlines) and Junicode 2 (manuscript pages, with medieval letters and abbreviations), both OFL-1.1 from Ubuntu.
for face in "League Spartan" "Junicode"; do
  fc-list : family | grep -F "$face" >/dev/null || render_fail "fontconfig does not know $face (fonts-league-spartan, fonts-junicode)"
done

echo "== the catalogue's distribution tools"
# gifsicle (GPL-2.0) runs as its own program under video.gif's max_kb; nothing links it.
render_record_binary gifsicle "$(dpkg-query -W -f='${Version}' gifsicle)" GPL-2.0-only "apt:gifsicle" /usr/bin/gifsicle
render_record_binary graphviz "$(dpkg-query -W -f='${Version}' graphviz)" EPL-1.0 "apt:graphviz" /usr/bin/dot
render_record_binary librsvg "$(dpkg-query -W -f='${Version}' librsvg2-bin)" LGPL-2.1-or-later "apt:librsvg2-bin" /usr/bin/rsvg-convert
render_record_binary libvips "$(dpkg-query -W -f='${Version}' libvips-tools)" LGPL-2.1-or-later "apt:libvips-tools" /usr/bin/vips
render_record_binary glslang "$(dpkg-query -W -f='${Version}' glslang-tools)" BSD-3-Clause "apt:glslang-tools" /usr/bin/glslangValidator
render_record_binary texlive "$(dpkg-query -W -f='${Version}' texlive-latex-base)" LPPL-1.3c "apt:texlive-latex-base" "$(command -v latex)"

echo "== resvg and typst, pinned release binaries"
curl -fsSL --retry 5 --retry-all-errors -o /tmp/resvg.tgz "https://github.com/linebender/resvg/releases/download/v${RESVG_VERSION}/resvg-linux-${RENDER_UNAME}.tar.gz"
echo "$RESVG_SHA256  /tmp/resvg.tgz" | sha256sum -c --strict --quiet - || render_fail "resvg ${RESVG_VERSION} is not the pinned tarball"
tar -xzf /tmp/resvg.tgz -C /opt/tools/bin --no-same-owner resvg
curl -fsSL --retry 5 --retry-all-errors -o /tmp/typst.txz "https://github.com/typst/typst/releases/download/v${TYPST_VERSION}/typst-${RENDER_UNAME}-unknown-linux-musl.tar.xz"
echo "$TYPST_SHA256  /tmp/typst.txz" | sha256sum -c --strict --quiet - || render_fail "typst ${TYPST_VERSION} is not the pinned tarball"
tar -xJf /tmp/typst.txz -C /tmp --no-same-owner
install -m 755 /tmp/typst-${RENDER_UNAME}-unknown-linux-musl/typst /opt/tools/bin/typst
rm -rf /tmp/resvg.tgz /tmp/typst.txz /tmp/typst-${RENDER_UNAME}-unknown-linux-musl
/opt/tools/bin/resvg --version | grep "$RESVG_VERSION" >/dev/null || render_fail "resvg reports $(/opt/tools/bin/resvg --version)"
/opt/tools/bin/typst --version | grep "$TYPST_VERSION" >/dev/null || render_fail "typst reports $(/opt/tools/bin/typst --version)"
render_record_binary resvg "$RESVG_VERSION" "Apache-2.0 OR MIT" "https://github.com/linebender/resvg/releases/download/v${RESVG_VERSION}/resvg-linux-${RENDER_UNAME}.tar.gz" /opt/tools/bin/resvg
render_record_binary typst "$TYPST_VERSION" Apache-2.0 "https://github.com/typst/typst/releases/download/v${TYPST_VERSION}/typst-${RENDER_UNAME}-unknown-linux-musl.tar.xz" /opt/tools/bin/typst

echo "== D2, the pinned release binary (MPL-2.0, run as its own program by d2.render)"
D2_URL="https://github.com/terrastruct/d2/releases/download/v${D2_VERSION}/d2-v${D2_VERSION}-linux-${RENDER_ARCH}.tar.gz"
case "$RENDER_ARCH" in amd64) D2_SHA256="$D2_SHA256_AMD64" ;; arm64) D2_SHA256="$D2_SHA256_ARM64" ;; esac
curl -fsSL --retry 5 --retry-all-errors -o /tmp/d2.tgz "$D2_URL"
echo "$D2_SHA256  /tmp/d2.tgz" | sha256sum -c --strict --quiet - || render_fail "d2 ${D2_VERSION} is not the pinned tarball"
tar -xzf /tmp/d2.tgz -C /tmp --no-same-owner "d2-v${D2_VERSION}/bin/d2"
install -m 755 "/tmp/d2-v${D2_VERSION}/bin/d2" /opt/tools/bin/d2
rm -rf /tmp/d2.tgz "/tmp/d2-v${D2_VERSION}"
/opt/tools/bin/d2 --version | grep "$D2_VERSION" >/dev/null || render_fail "d2 reports $(/opt/tools/bin/d2 --version)"
render_record_binary d2 "$D2_VERSION" MPL-2.0 "$D2_URL" /opt/tools/bin/d2

echo "== msdfgen ${MSDFGEN_VERSION} from source (font.msdf)"
apt_install libfreetype-dev libpng-dev
curl -fsSL --retry 5 --retry-all-errors -o /tmp/msdfgen.tgz "$MSDFGEN_URL" || render_fail "could not fetch $MSDFGEN_URL"
[ "$(stat -c %s /tmp/msdfgen.tgz)" = "$MSDFGEN_BYTES" ] || render_fail "$MSDFGEN_URL is $(stat -c %s /tmp/msdfgen.tgz) bytes, pinned $MSDFGEN_BYTES"
echo "$MSDFGEN_SHA256  /tmp/msdfgen.tgz" | sha256sum -c --strict --quiet - || render_fail "msdfgen ${MSDFGEN_VERSION} is not the pinned tarball"
tar -xzf /tmp/msdfgen.tgz -C /tmp --no-same-owner
cmake -S "/tmp/msdfgen-${MSDFGEN_VERSION}" -B /tmp/msdfgen-build -DCMAKE_BUILD_TYPE=Release -DMSDFGEN_USE_VCPKG=OFF \
      -DMSDFGEN_USE_SKIA=OFF -DMSDFGEN_DISABLE_SVG=ON -DMSDFGEN_USE_OPENMP=OFF -DMSDFGEN_BUILD_STANDALONE=ON \
  > /tmp/msdfgen-cmake.log 2>&1 || render_fail "msdfgen's cmake failed: $(tail -c 600 /tmp/msdfgen-cmake.log)"
cmake --build /tmp/msdfgen-build -j"$(nproc)" --target msdfgen > /tmp/msdfgen-build.log 2>&1 \
  || render_fail "msdfgen did not build: $(tail -c 600 /tmp/msdfgen-build.log)"
MSDFGEN_BIN="$(find /tmp/msdfgen-build -type f -name msdfgen -perm -u+x | sed -n 1p)"
[ -n "$MSDFGEN_BIN" ] || render_fail "the msdfgen build made no msdfgen"
install -m 755 "$MSDFGEN_BIN" /opt/tools/bin/msdfgen
mkdir -p /opt/tools/share/licenses/msdfgen
install -m 644 "/tmp/msdfgen-${MSDFGEN_VERSION}/LICENSE.txt" /opt/tools/share/licenses/msdfgen/LICENSE.txt
rm -rf /tmp/msdfgen.tgz "/tmp/msdfgen-${MSDFGEN_VERSION}" /tmp/msdfgen-build /tmp/msdfgen-cmake.log /tmp/msdfgen-build.log
msdfgen_says="$(/opt/tools/bin/msdfgen -version 2>&1 || true)"
printf '%s\n' "$msdfgen_says" | grep -F "v${MSDFGEN_VERSION}" >/dev/null || render_fail "msdfgen reports ${msdfgen_says:0:200}"
render_record_binary msdfgen "$MSDFGEN_VERSION" MIT "$MSDFGEN_URL" /opt/tools/bin/msdfgen

echo "== the gfx venv: matplotlib, vtracer and MuJoCo"
uv venv --python "$RENDER_PYTHON" /opt/tools/gfx
uv pip install --python /opt/tools/gfx/bin/python "numpy==${NUMPY_VERSION}" "pillow==${PILLOW_VERSION}" "matplotlib==${MATPLOTLIB_VERSION}" "vtracer==${VTRACER_VERSION}" "python-pptx==${PYTHON_PPTX_VERSION}" "sgp4==${SGP4_VERSION}" "qrcode==${QRCODE_VERSION}" "typing-extensions==4.16.0"
# typing-extensions is pinned as the light set's mesh line pins it; python-pptx would resolve its own
# MuJoCo 4.1.0 was published on 1 Dec 2026, after RENDER_PIN_TIME (10 Nov), so under that cutoff uv finds no version of it
# (the 8 Dec bake failed here). It resolves under its own cutoff: mujoco-core, mujoco-studio, glfw and pyopengl at
# their versions of that day, the venv's numpy already installed.
UV_EXCLUDE_NEWER="$MUJOCO_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python "mujoco==${MUJOCO_VERSION}"
render_record_pip /opt/tools/gfx/bin/python matplotlib LicenseRef-Matplotlib
render_record_pip /opt/tools/gfx/bin/python vtracer MIT
render_record_pip /opt/tools/gfx/bin/python sgp4 MIT
render_record_pip /opt/tools/gfx/bin/python qrcode BSD-3-Clause
render_record_pip /opt/tools/gfx/bin/python mujoco Apache-2.0
# c2pa-python signs and reads Content Credentials (media.credentials); with cryptography, certifi, requests and toml
# at their versions of its own cutoff day. No key or certificate is baked: a call brings its own.
UV_EXCLUDE_NEWER="$C2PA_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python "c2pa-python==${C2PA_PYTHON_VERSION}"
render_record_pip /opt/tools/gfx/bin/python c2pa-python "MIT OR Apache-2.0"
# python-stretch for audio.stretch, no dependencies beyond the numpy already here
UV_EXCLUDE_NEWER="$PYTHON_STRETCH_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "python-stretch==${PYTHON_STRETCH_VERSION}"
/opt/tools/gfx/bin/python -c 'import python_stretch' || render_fail "python-stretch does not import in the gfx venv"
render_record_pip /opt/tools/gfx/bin/python python-stretch MIT
# CMasher: perceptually uniform scientific colour maps registered in matplotlib as cmr.<name>, for sandbox.run's ramps
uv pip install --python /opt/tools/gfx/bin/python "cmasher==${CMASHER_VERSION}" "colorspacious==${COLORSPACIOUS_VERSION}"
/opt/tools/gfx/bin/python -c 'import cmasher, matplotlib; assert "cmr.ember" in matplotlib.colormaps' || render_fail "cmasher registers no cmr.ember"
render_record_pip /opt/tools/gfx/bin/python cmasher BSD-3-Clause
render_record_pip /opt/tools/gfx/bin/python colorspacious MIT

echo "== vpype and boxes.py, plotter and laser-cut programs on PATH for sandbox.run"
uv venv --python "$RENDER_PYTHON" /opt/tools/vpype
uv pip install --python /opt/tools/vpype/bin/python "vpype==${VPYPE_VERSION}"
ln -sf /opt/tools/vpype/bin/vpype /opt/tools/bin/vpype
/opt/tools/bin/vpype --version | grep "$VPYPE_VERSION" >/dev/null || render_fail "vpype reports $(/opt/tools/bin/vpype --version)"
/opt/tools/bin/vpype rect 0 0 10mm 10mm linemerge linesort write /tmp/vpype-check.svg && [ -s /tmp/vpype-check.svg ] || render_fail "vpype wrote no SVG"
rm -f /tmp/vpype-check.svg
render_record_pip /opt/tools/vpype/bin/python vpype MIT
# boxes.py is GPL-3.0-or-later: its own venv, run only as the separate program boxes, never imported by the engine
uv venv --python "$RENDER_PYTHON" /opt/tools/boxes
# the commit's source archive, hash-checked, offered as the one boxes-1.2 sdist (PyPI's "boxes" is another, empty project)
mkdir -p /tmp/boxes-src
curl -fsSL -o "/tmp/boxes-src/boxes-${BOXES_VERSION}.tar.gz" "https://github.com/florianfesti/boxes/archive/${BOXES_COMMIT}.tar.gz"
echo "${BOXES_SHA256}  /tmp/boxes-src/boxes-${BOXES_VERSION}.tar.gz" | sha256sum -c --strict --quiet || render_fail "the boxes.py archive changed"
uv pip install --python /opt/tools/boxes/bin/python --find-links /tmp/boxes-src "boxes==${BOXES_VERSION}"
rm -rf /tmp/boxes-src
ln -sf /opt/tools/boxes/bin/boxes /opt/tools/bin/boxes
/opt/tools/bin/boxes ClosedBox --x 100 --y 80 --h 50 --thickness 3 --output /tmp/boxes-check.svg && [ -s /tmp/boxes-check.svg ] || render_fail "boxes wrote no SVG"
rm -f /tmp/boxes-check.svg
render_record_binary boxes "$BOXES_VERSION" GPL-3.0-or-later "git:https://github.com/florianfesti/boxes@${BOXES_COMMIT}" /opt/tools/boxes/bin/boxes

echo "== the film LUT venv: spectral_film_lut on numba (color.film_lut)"
# Its own venv: the gfx venv must hold no numba. spectral_film_lut goes in --no-deps: its PyQt6 and opencv-python
# requirements serve only its app, and the LUT code (utils, film_spectral, the stock data) imports neither.
uv venv --python "$RENDER_PYTHON" /opt/tools/filmlut
uv pip install --python /opt/tools/filmlut/bin/python "numpy==${NUMPY_VERSION}" "scipy==${SCIPY_VERSION}" "matplotlib==${MATPLOTLIB_VERSION}" "colour-science==${COLOUR_SCIENCE_VERSION}" "numba==${NUMBA_VERSION}" "llvmlite==${LLVMLITE_VERSION}"
uv pip install --python /opt/tools/filmlut/bin/python --no-deps "spectral_film_lut==${FILMLUT_VERSION}"
MPLBACKEND=Agg NUMBA_CACHE_DIR=/tmp/numba-bake /opt/tools/filmlut/bin/python -I -c "import spectral_film_lut, spectral_film_lut.utils; assert len(spectral_film_lut.NEGATIVE_FILM) > 10" \
  || render_fail "spectral_film_lut does not import without its GUI in /opt/tools/filmlut"
rm -rf /tmp/numba-bake
render_record_pip /opt/tools/filmlut/bin/python spectral_film_lut MIT
render_record_pip /opt/tools/filmlut/bin/python numba BSD-2-Clause
render_record_pip /opt/tools/filmlut/bin/python llvmlite "BSD-2-Clause AND Apache-2.0 WITH LLVM-exception"

echo "== the manim venv"
uv venv --python "$RENDER_PYTHON" /opt/tools/manim
if [ "$RENDER_FFMPEG" = apt ]; then
  uv pip install --python /opt/tools/manim/bin/python "manim==${MANIM_VERSION}" "manimpango==${MANIMPANGO_VERSION}" "pycairo==${PYCAIRO_VERSION}"
else
  # open (ported from the open package's python-tools.sh): PyAV from its sdist against /opt/ffmpeg, loading it by
  # DT_RPATH, since PyPI's av wheel bundles its own FFmpeg with x264 and x265.
  PKG_CONFIG_PATH=/opt/ffmpeg/lib/pkgconfig LDFLAGS="-Wl,--disable-new-dtags -Wl,-rpath,/opt/ffmpeg/lib" \
    uv pip install --python /opt/tools/manim/bin/python --no-binary=av "av==${AV_VERSION}" "manim==${MANIM_VERSION}" "manimpango==${MANIMPANGO_VERSION}" "pycairo==${PYCAIRO_VERSION}"
  /opt/tools/manim/bin/python -I - <<'PY' || render_fail "Manim's PyAV is not the one built against /opt/ffmpeg"
import os, sys, sysconfig
import av
site = sysconfig.get_paths()["purelib"]
bad = sorted({"libx264", "libx265", "h264_nvenc", "hevc_nvenc"} & set(av.codecs_available))
bundled = [d for d in os.listdir(site) if d == "av.libs" or (d.startswith("av") and d.endswith(".libs"))]
if bad: sys.exit(f"av offers {bad}")
if bundled: sys.exit(f"bundled library folder {bundled} in {site}")
for need in ("libsvtav1", "libvpx-vp9", "qtrle"):
    if need not in av.codecs_available: sys.exit(f"av lacks {need}, which Manim needs")
print("av", av.__version__, "on", {k: ".".join(map(str, v)) for k, v in av.library_versions.items()})
PY
  AV_EXT="$(find /opt/tools/manim/lib/python3.12/site-packages/av -name '*.so' -exec grep -l avcodec_find_encoder {} + | sort | sed -n 1p)"
  [ -n "$AV_EXT" ] || render_fail "no av extension module links libavcodec"
  case "$(ldd "$AV_EXT" | awk '/libavcodec/ {print $3}')" in /opt/ffmpeg/lib/libavcodec.so.*) ;;
    *) render_fail "av's libavcodec is not /opt/ffmpeg/lib's" ;; esac
  render_record_pip /opt/tools/manim/bin/python av BSD-3-Clause
fi
render_record_pip /opt/tools/manim/bin/python manim MIT
render_record_pip /opt/tools/manim/bin/python manimpango MIT
render_record_pip /opt/tools/manim/bin/python pycairo "LGPL-2.1-only OR MPL-1.1"

echo "== the cad venv: build123d on OCCT, and F3D (cad.build, model.preview; amd64 only)"
if [ "$RENDER_ARCH" = amd64 ]; then
  uv venv --python "$RENDER_PYTHON" /opt/tools/cad
  # build123d 0.14.0 was published on 4 Dec 2026, after RENDER_PIN_TIME, so the venv resolves under its own cutoff.
  UV_EXCLUDE_NEWER="$CAD_PIN_TIME" uv pip install --python /opt/tools/cad/bin/python "build123d==${BUILD123D_VERSION}" "cadquery-ocp-novtk==${OCP_NOVTK_VERSION}" "f3d==${F3D_VERSION}"
  /opt/tools/cad/bin/python -I -c 'import build123d, f3d, OCP; print("cad", build123d.__version__, f3d.__version__)' \
    || render_fail "the cad venv does not import build123d, OCP and f3d"
  render_record_pip /opt/tools/cad/bin/python build123d Apache-2.0
  render_record_pip /opt/tools/cad/bin/python cadquery-ocp-novtk "Apache-2.0 AND LGPL-2.1-only WITH OCCT-exception-1.0"
  render_record_pip /opt/tools/cad/bin/python f3d BSD-3-Clause
fi

echo "== CalculiX and Gmsh, each its own program (fea.solve, mesh.from_cad)"
apt_install calculix-ccx
CCX_SAYS="$(ccx -v 2>&1 || true)"
case "$CCX_SAYS" in *"$CALCULIX_VERSION"*) ;; *) render_fail "ccx is not CalculiX $CALCULIX_VERSION: $CCX_SAYS" ;; esac
render_record_binary calculix-ccx "$(dpkg-query -W -f '${Version}' calculix-ccx)" GPL-2.0-or-later "apt:calculix-ccx" /usr/bin/ccx
if [ "$RENDER_ARCH" = amd64 ]; then
  apt_install libglu1-mesa libxinerama1 libxcursor1 libxft2 libxfixes3
  uv venv --python "$RENDER_PYTHON" /opt/tools/gmsh
  UV_EXCLUDE_NEWER="$STRUCTURE_PIN_TIME" uv pip install --python /opt/tools/gmsh/bin/python --no-deps "gmsh==${GMSH_VERSION}"
  # The wheel's launcher starts `python` from PATH, which this image has not: name the venv's own.
  sed -i '1s|^#!.*python.*$|#!/opt/tools/gmsh/bin/python|' /opt/tools/gmsh/bin/gmsh
  GMSH_SAYS="$(/opt/tools/gmsh/bin/gmsh --version 2>&1)" || render_fail "gmsh does not start: $GMSH_SAYS"
  case "$GMSH_SAYS" in *"$GMSH_VERSION"*) ;; *) render_fail "gmsh is not $GMSH_VERSION: $GMSH_SAYS" ;; esac
  render_record_pip /opt/tools/gmsh/bin/python gmsh GPL-2.0-or-later
fi

echo "== the sci venv: OSMnx, PyVista on VTK, Dem Bones, Basic Pitch and imagecorruptions (sandbox.run scripts)"
uv venv --python "$RENDER_PYTHON" /opt/tools/sci
UV_EXCLUDE_NEWER="$SCI_PIN_TIME" uv pip install --python /opt/tools/sci/bin/python "osmnx==${OSMNX_VERSION}" "pyvista==${PYVISTA_VERSION}" "vtk==${VTK_VERSION}" "py-dem-bones==${PY_DEM_BONES_VERSION}" "onnxruntime==${SCI_ONNXRUNTIME_VERSION}" "librosa==${LIBROSA_VERSION}" "pretty-midi==${PRETTY_MIDI_VERSION}" "mir-eval==${MIR_EVAL_VERSION}" "resampy==${RESAMPY_VERSION}" "scikit-learn==${SCI_SKLEARN_VERSION}" "scikit-image==${SCI_SKIMAGE_VERSION}" "opencv-python-headless==${SCI_OPENCV_VERSION}" "numba==${SCI_NUMBA_VERSION}" "setuptools==${SCI_SETUPTOOLS_VERSION}"
# pretty_midi's wheel bundles TimGM6mb.sf2 (GPL-2.0); nothing here synthesises with it: delete it, as wave two does in the ml venv.
find /opt/tools/sci -path '*pretty_midi*' -name TimGM6mb.sf2 -delete
UV_EXCLUDE_NEWER="$SCI_PIN_TIME" uv pip install --python /opt/tools/sci/bin/python --no-deps "basic-pitch==${BASIC_PITCH_VERSION}" "https://github.com/bethgelab/imagecorruptions/archive/${IMAGECORRUPTIONS_COMMIT}.tar.gz"
/opt/tools/sci/bin/python -I -c 'import osmnx, pyvista, vtk, py_dem_bones, imagecorruptions; from basic_pitch import ICASSP_2022_MODEL_PATH as m; assert str(m).endswith(".onnx"), m; print("sci", osmnx.__version__, pyvista.__version__, vtk.__version__)' \
  || render_fail "the sci venv does not import OSMnx, PyVista, VTK, py-dem-bones, imagecorruptions and Basic Pitch on ONNX"
render_record_pip /opt/tools/sci/bin/python osmnx MIT
render_record_pip /opt/tools/sci/bin/python pyvista MIT
render_record_pip /opt/tools/sci/bin/python vtk BSD-3-Clause
render_record_pip /opt/tools/sci/bin/python py-dem-bones BSD-3-Clause
render_record_pip /opt/tools/sci/bin/python basic-pitch Apache-2.0
render_record_pip /opt/tools/sci/bin/python imagecorruptions Apache-2.0
echo "== the nodekit: Leonardo's contrast colours for node scripts (sandbox.run)"
npm_config_before="$WEBLIBS_PIN_TIME" npm install --prefix /opt/tools/nodekit "@adobe/leonardo-contrast-colors@${LEONARDO_VERSION}" --omit=dev --no-audit --no-fund
render_record_binary leonardo-contrast-colors "$LEONARDO_VERSION" Apache-2.0 "npm:@adobe/leonardo-contrast-colors@${LEONARDO_VERSION}" /opt/tools/nodekit/node_modules/@adobe/leonardo-contrast-colors/index.js

echo "== the chem venv: RDKit, ASE, tblite, PySCF, Cantera, pymatgen and the graders (chem.run, chem.measure)"
uv venv --python "$RENDER_PYTHON" /opt/tools/chem
UV_EXCLUDE_NEWER="$CHEM_PIN_TIME" uv pip install --python /opt/tools/chem/bin/python "numpy==${NUMPY_VERSION}" "rdkit==${RDKIT_VERSION}" "selfies==${SELFIES_VERSION}" "ase==${ASE_VERSION}" "pyscf==${PYSCF_VERSION}" "cantera==${CANTERA_VERSION}" "pymatgen==${PYMATGEN_VERSION}" "posebusters==${POSEBUSTERS_VERSION}" "spyrmsd==${SPYRMSD_VERSION}" "mdanalysis==${MDANALYSIS_VERSION}"
if [ "$RENDER_ARCH" = amd64 ]; then
  UV_EXCLUDE_NEWER="$CHEM_PIN_TIME" uv pip install --python /opt/tools/chem/bin/python "tblite==${TBLITE_VERSION}"
  render_record_pip /opt/tools/chem/bin/python tblite LGPL-3.0-or-later
fi
/opt/tools/chem/bin/python -I -c 'import rdkit, selfies, ase, pyscf, cantera, pymatgen.core, posebusters, spyrmsd, MDAnalysis; print("chem", rdkit.__version__, ase.__version__, pyscf.__version__, cantera.__version__)' \
  || render_fail "the chem venv does not import RDKit, SELFIES, ASE, PySCF, Cantera, pymatgen, PoseBusters, spyrmsd and MDAnalysis"
render_record_pip /opt/tools/chem/bin/python rdkit BSD-3-Clause
render_record_pip /opt/tools/chem/bin/python selfies Apache-2.0
render_record_pip /opt/tools/chem/bin/python ase LGPL-2.1-or-later
render_record_pip /opt/tools/chem/bin/python pyscf Apache-2.0
render_record_pip /opt/tools/chem/bin/python cantera BSD-3-Clause
render_record_pip /opt/tools/chem/bin/python pymatgen MIT
render_record_pip /opt/tools/chem/bin/python posebusters BSD-3-Clause
render_record_pip /opt/tools/chem/bin/python spyrmsd MIT
render_record_pip /opt/tools/chem/bin/python mdanalysis LGPL-3.0-or-later

if [ "$RENDER_IMAGE" != render-box ]; then
  echo "== Drake for contact.drake, in a folder of its own"
  UV_EXCLUDE_NEWER="$DRAKE_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps --target /opt/tools/drake "drake==${DRAKE_VERSION}"
  /opt/tools/gfx/bin/python -I -c 'import sys; sys.path.append("/opt/tools/drake"); from pydrake.multibody.plant import MultibodyPlant' \
    || render_fail "the graphics Python does not import Drake"
  [ ! -e /opt/tools/drake/mosek ] || render_fail "Mosek came with Drake: it is company-licensed and stays out"
  render_record_binary drake "$DRAKE_VERSION" "BSD-3-Clause" "pypi:drake==${DRAKE_VERSION}" "/opt/tools/drake/drake-${DRAKE_VERSION}.dist-info/METADATA"
fi

echo "== the ml venv: PyTorch on CPU, transformers, rembg, ONNX Runtime"
uv venv --python "$RENDER_PYTHON" /opt/tools/ml
mkdir -p /tmp/wheels
curl -fsSL --retry 5 --retry-all-errors -o "/tmp/wheels/$TORCH_WHEEL" "https://download.pytorch.org/whl/cpu/${TORCH_WHEEL/+/%2B}"
curl -fsSL --retry 5 --retry-all-errors -o "/tmp/wheels/$TORCHVISION_WHEEL" "https://download.pytorch.org/whl/cpu/${TORCHVISION_WHEEL/+/%2B}"
printf '%s  %s\n%s  %s\n' "$TORCH_SHA256" "/tmp/wheels/$TORCH_WHEEL" "$TORCHVISION_SHA256" "/tmp/wheels/$TORCHVISION_WHEEL" | sha256sum -c --strict --quiet - \
  || render_fail "a PyTorch CPU wheel is not the pinned file"
# The two local wheels (checked above) and the PyPI packages, resolved together at the pin time.
uv pip install --python /opt/tools/ml/bin/python "/tmp/wheels/$TORCH_WHEEL" "/tmp/wheels/$TORCHVISION_WHEEL" "transformers==${TRANSFORMERS_VERSION}" "rembg==${REMBG_VERSION}" "onnxruntime==${ONNXRUNTIME_VERSION}"
rm -rf /tmp/wheels
[ "$(/opt/tools/ml/bin/python -c 'import torch; print(torch.__version__)')" = "${TORCH_VERSION}+cpu" ] || render_fail "the ml venv's torch is not ${TORCH_VERSION}+cpu"
render_record_pip /opt/tools/ml/bin/python torch BSD-3-Clause
render_record_pip /opt/tools/ml/bin/python torchvision BSD-3-Clause
render_record_pip /opt/tools/ml/bin/python transformers Apache-2.0
render_record_pip /opt/tools/ml/bin/python rembg MIT
# Demucs without its own torchaudio cap (the venv's PyTorch is newer), then what its htdemucs model imports.
uv pip install --python /opt/tools/ml/bin/python --no-deps "demucs==${DEMUCS_VERSION}"
# Its openunmix imports torchaudio, and dora-search brings cloudpickle: the same CPU torchaudio wheel, cloudpickle and
# einops the light set pins, at its cutoff, so the light set later moves nothing here (14 Dec 2026: PyPI's torchaudio,
# cloudpickle 3.1.2 and einops 0.8.1 from this line made the light set's guard stop the bake at row 28).
# The wheel sits at the light set's own path (/tmp/wheels): pip freeze names a local wheel by its path, and the guard
# compares those lines (14 Dec 2026: /tmp/demucs-wheels/ against /tmp/wheels/ stopped the bake again).
DEMUCS_TA_WHEEL="$TORCHAUDIO_WHEEL" DEMUCS_TA_BYTES="$TORCHAUDIO_BYTES" DEMUCS_TA_SHA="$TORCHAUDIO_SHA256"
if [ "$RENDER_ARCH" = arm64 ]; then
  DEMUCS_TA_WHEEL="${TORCHAUDIO_WHEEL_ARM64:?}" DEMUCS_TA_BYTES="${TORCHAUDIO_BYTES_ARM64:?}" DEMUCS_TA_SHA="${TORCHAUDIO_SHA256_ARM64:?}"
fi
mkdir -p /tmp/wheels
curl -fsSL --retry 5 --retry-all-errors -o "/tmp/wheels/$DEMUCS_TA_WHEEL" "https://download.pytorch.org/whl/cpu/${DEMUCS_TA_WHEEL/+/%2B}" \
  || render_fail "could not fetch torchaudio's CPU wheel $DEMUCS_TA_WHEEL"
[ "$(stat -c %s "/tmp/wheels/$DEMUCS_TA_WHEEL")" = "$DEMUCS_TA_BYTES" ] || render_fail "$DEMUCS_TA_WHEEL is not $DEMUCS_TA_BYTES bytes"
echo "$DEMUCS_TA_SHA  /tmp/wheels/$DEMUCS_TA_WHEEL" | sha256sum -c --strict --quiet - || render_fail "$DEMUCS_TA_WHEEL is not the pinned file"
# omegaconf 2.4.0: wave two's python_media pins 2.4.0 in this venv
UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/ml/bin/python "/tmp/wheels/$DEMUCS_TA_WHEEL" "cloudpickle==3.1.3" "einops==0.8.2" "julius==0.2.7" "openunmix==1.3.0" "dora-search==0.1.12" "omegaconf==2.4.0"
rm -f "/tmp/wheels/$DEMUCS_TA_WHEEL"
mkdir -p /opt/tools/models/demucs
curl -fsSL "$DEMUCS_HTDEMUCS" -o /opt/tools/models/demucs/955717e8-8726e21a.th
[ "$(sha256sum /opt/tools/models/demucs/955717e8-8726e21a.th | cut -c1-8)" = 8726e21a ]   # the name carries the hash
printf "models: ['955717e8']\n" > /opt/tools/models/demucs/htdemucs.yaml
render_record_pip /opt/tools/ml/bin/python onnxruntime MIT
UV_EXCLUDE_NEWER="$INWORLD_VOICE_PIN_TIME" uv pip install --python /opt/tools/ml/bin/python --no-deps "inworld-voice-isolation==${INWORLD_VOICE_VERSION}"
render_record_pip /opt/tools/ml/bin/python inworld-voice-isolation Apache-2.0
uv pip install --python /opt/tools/ml/bin/python --no-deps "audioseal==${AUDIOSEAL_VERSION}"
render_record_pip /opt/tools/ml/bin/python audioseal MIT

echo "== the ML weights, pinned"
mkdir -p /opt/tools/models/rembg /opt/tools/models/sam2.1-hiera-small /opt/tools/models/grounding-dino-tiny
for pair in $REMBG_WEIGHTS; do
  name="${pair%%:*}" bytes="${pair##*:}"
  curl -fsSL --retry 5 --retry-all-errors -o "/opt/tools/models/rembg/$name" "$REMBG_RELEASE/$name"
  [ "$(stat -c %s "/opt/tools/models/rembg/$name")" = "$bytes" ] || render_fail "$name is not $bytes bytes"
done
render_record_weight rembg-u2net v0.0.0 Apache-2.0 "$REMBG_RELEASE/u2net.onnx" /opt/tools/models/rembg/u2net.onnx
render_record_weight rembg-isnet-general-use v0.0.0 Apache-2.0 "$REMBG_RELEASE/isnet-general-use.onnx" /opt/tools/models/rembg/isnet-general-use.onnx
render_record_weight birefnet-general epoch_244 MIT "$REMBG_RELEASE/BiRefNet-general-epoch_244.onnx" /opt/tools/models/rembg/BiRefNet-general-epoch_244.onnx
render_record_weight birefnet-general-lite epoch_232 MIT "$REMBG_RELEASE/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx" /opt/tools/models/rembg/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx
# rembg finds a model by its session name (birefnet-general.onnx) in U2NET_HOME's flat layout, never by the upstream
# file name; without these links it tries a download as uid 1000 and the op fails (bake 11-12, rembg 2.0.87).
ln -f /opt/tools/models/rembg/BiRefNet-general-epoch_244.onnx /opt/tools/models/rembg/birefnet-general.onnx
ln -f /opt/tools/models/rembg/BiRefNet-general-bb_swin_v1_tiny-epoch_232.onnx /opt/tools/models/rembg/birefnet-general-lite.onnx
# hf_model REPO REVISION DIR FILES: every file at the revision, size and sha256 checked.
hf_model() {
  local repo="$1" revision="$2" dir="$3" entry file bytes sha
  for entry in $4; do
    file="${entry%%:*}"; sha="${entry##*:}"; bytes="${entry#*:}"; bytes="${bytes%%:*}"
    curl -fsSL --retry 5 --retry-all-errors -o "$dir/$file" "https://huggingface.co/$repo/resolve/$revision/$file"
    [ "$(stat -c %s "$dir/$file")" = "$bytes" ] || render_fail "$repo $file is not $bytes bytes"
    echo "$sha  $dir/$file" | sha256sum -c --strict --quiet - || render_fail "$repo $file is not the pinned sha256"
  done
}
hf_model "$SAM_REPO" "$SAM_REVISION" /opt/tools/models/sam2.1-hiera-small "$SAM_FILES"
echo "== audio.restore: LavaSR v2 and its Vocos fork, from their pinned commits, with --no-deps and without EnCodec"
# What they import beyond these (torch, torchaudio, einops, pyyaml, huggingface_hub) the ml venv holds already; librosa
# comes with the light set, where the load is proved.
mkdir -p /tmp/lavasr/lavasr /tmp/lavasr/vocos /opt/tools/models/lavasr/enhancer_v2 /opt/tools/models/lavasr/denoiser
curl -fsSL --retry 3 "https://codeload.github.com/ysharma3501/LavaSR/tar.gz/$LAVASR_COMMIT" | tar -xz -C /tmp/lavasr/lavasr --strip-components=1 \
  || render_fail "could not fetch LavaSR at $LAVASR_COMMIT"
curl -fsSL --retry 3 "https://codeload.github.com/langtech-bsc/vocos/tar.gz/$VOCOS_MATCHA_COMMIT" | tar -xz -C /tmp/lavasr/vocos --strip-components=1 \
  || render_fail "could not fetch the Vocos fork at $VOCOS_MATCHA_COMMIT"
grep -qx 'from encodec import EncodecModel' /tmp/lavasr/vocos/vocos/feature_extractors.py || render_fail "the Vocos fork no longer imports EncodecModel where expected"
sed -i '/^from encodec import EncodecModel$/d' /tmp/lavasr/vocos/vocos/feature_extractors.py
# Each pinned source is built to a wheel and installed by name and version from that folder alone (--no-index), so the
# install line names what it installs and PyPI's own vocos 0.1.0, which imports EnCodec, can never be taken instead.
uv build --wheel --out-dir /tmp/lavasr/dist /tmp/lavasr/lavasr && uv build --wheel --out-dir /tmp/lavasr/dist /tmp/lavasr/vocos \
  || render_fail "could not build the LavaSR and Vocos wheels"
uv pip install --python /opt/tools/ml/bin/python --no-deps --no-index --find-links /tmp/lavasr/dist "lavasr==${LAVASR_VERSION}" "vocos==${VOCOS_MATCHA_VERSION}"
! /opt/tools/ml/bin/python -c 'import encodec' 2>/dev/null || render_fail "EnCodec (CC-BY-NC-4.0) is in the ml venv"
rm -rf /tmp/lavasr
hf_model "$LAVASR_REPO" "$LAVASR_REVISION" /opt/tools/models/lavasr "$LAVASR_FILES"
# LavaSR's load is proved in the light set below, once librosa is in the ml venv.
render_record_pip /opt/tools/ml/bin/python LavaSR Apache-2.0
render_record_pip /opt/tools/ml/bin/python vocos MIT
render_record_weight lavasr-v2-enhancer "$LAVASR_REVISION" Apache-2.0 "https://huggingface.co/$LAVASR_REPO" /opt/tools/models/lavasr/enhancer_v2/pytorch_model.bin
render_record_weight lavasr-denoiser "$LAVASR_REVISION" Apache-2.0 "https://huggingface.co/$LAVASR_REPO" /opt/tools/models/lavasr/denoiser/denoiser.bin
hf_model "$DINO_REPO" "$DINO_REVISION" /opt/tools/models/grounding-dino-tiny "$DINO_FILES"
render_record_weight sam2.1-hiera-small "$SAM_REVISION" Apache-2.0 "https://huggingface.co/$SAM_REPO" /opt/tools/models/sam2.1-hiera-small/model.safetensors
render_record_weight grounding-dino-tiny "$DINO_REVISION" Apache-2.0 "https://huggingface.co/$DINO_REPO" /opt/tools/models/grounding-dino-tiny/model.safetensors
echo "== video.people_track: rtmlib and its two ONNX models, held to the publisher's MD5 and byte count"
# rtmlib asks for opencv-python and opencv-contrib-python; the ml venv's one OpenCV is the headless build at the tool
# venv's version (wave two's python_media shares it with RapidOCR, docTR and RF-DETR and refuses a second), so both
# requirements are overridden away and the headless build is installed beside rtmlib.
printf '%s\n' 'opencv-python; sys_platform == "never"' 'opencv-contrib-python; sys_platform == "never"' > /tmp/rtmlib.over
uv pip install --python /opt/tools/ml/bin/python --override /tmp/rtmlib.over "rtmlib==${RTMLIB_VERSION}" "opencv-python-headless==${OPENCV_CONTRIB_VERSION}"
rm -f /tmp/rtmlib.over
bad="$(uv pip freeze --python /opt/tools/ml/bin/python | grep -Ei '^(opencv-python|opencv-contrib-python)==' || true)"
[ -z "$bad" ] || render_fail "rtmlib brought a second OpenCV into the ml venv: $bad"
render_record_pip /opt/tools/ml/bin/python rtmlib Apache-2.0
# GeoCalib for image.calibrate: kornia from PyPI, GeoCalib from its commit's archive with no dependencies (its own list
# names opencv-python, which this venv refuses beside the headless build; torch, torchvision and that build are here).
UV_EXCLUDE_NEWER="$GEOCALIB_PIN_TIME" uv pip install --python /opt/tools/ml/bin/python "kornia==${KORNIA_VERSION}"
mkdir -p /tmp/geocalib
mpfb_fetch "https://github.com/cvg/GeoCalib/archive/${GEOCALIB_COMMIT}.tar.gz" /tmp/geocalib/geocalib-1.0.tar.gz \
  "$GEOCALIB_ARCHIVE_BYTES" "$GEOCALIB_ARCHIVE_SHA256"
UV_EXCLUDE_NEWER="$GEOCALIB_PIN_TIME" uv build --wheel --out-dir /tmp/geocalib/dist /tmp/geocalib/geocalib-1.0.tar.gz \
  || render_fail "could not build the GeoCalib wheel"
uv pip install --python /opt/tools/ml/bin/python --no-deps --no-index --find-links /tmp/geocalib/dist "geocalib==1.0"
rm -rf /tmp/geocalib
/opt/tools/ml/bin/python -c 'from geocalib import GeoCalib' || render_fail "GeoCalib does not import in the ml venv"
render_record_pip /opt/tools/ml/bin/python kornia Apache-2.0
GEOCALIB_META="$(/opt/tools/ml/bin/python -c 'import importlib.metadata as m; print([f for f in m.distribution("geocalib").files if f.name == "METADATA"][0].locate())')" \
  || render_fail "geocalib has no METADATA file"
render_record_binary geocalib "1.0+${GEOCALIB_COMMIT:0:10}" Apache-2.0 "https://github.com/cvg/GeoCalib/archive/${GEOCALIB_COMMIT}.tar.gz" "$GEOCALIB_META"
mkdir -p /opt/tools/models/rtmw /tmp/rtmw
for entry in "$RTMW_DET_URL $RTMW_DET_BYTES $RTMW_DET_MD5 yolox_m_humanart.onnx" "$RTMW_POSE_URL $RTMW_POSE_BYTES $RTMW_POSE_MD5 rtmw-dw-x-l_256x192.onnx"; do
  read -r url bytes md5 file <<<"$entry"
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/rtmw/model.zip "$url"
  [ "$(stat -c %s /tmp/rtmw/model.zip)" = "$bytes" ] || render_fail "$file's archive is not $bytes bytes"
  echo "$md5  /tmp/rtmw/model.zip" | md5sum -c --strict --quiet - || render_fail "$file's archive is not the publisher's MD5"
  echo "   $file: archive sha256 $(sha256sum /tmp/rtmw/model.zip | cut -d' ' -f1)"
  rm -rf /tmp/rtmw/open && mkdir /tmp/rtmw/open && /opt/tools/ml/bin/python -m zipfile -e /tmp/rtmw/model.zip /tmp/rtmw/open   # the builder has no unzip
  onnx="$(find /tmp/rtmw/open -name '*.onnx' | sed -n 1p)"
  [ -n "$onnx" ] || render_fail "$file's archive holds no .onnx file"
  mv "$onnx" "/opt/tools/models/rtmw/$file"
  render_record_weight "rtmw-$file" "$RTMLIB_VERSION" Apache-2.0 "$url" "/opt/tools/models/rtmw/$file"
done
rm -rf /tmp/rtmw
echo "== audio.align's letter recogniser: wav2vec2-base-960h, pinned"
mkdir -p /opt/tools/models/wav2vec2-base-960h
hf_model "$W2V_REPO" "$W2V_REVISION" /opt/tools/models/wav2vec2-base-960h "$W2V_FILES"
render_record_weight wav2vec2-base-960h "$W2V_REVISION" Apache-2.0 "https://huggingface.co/$W2V_REPO" /opt/tools/models/wav2vec2-base-960h/model.safetensors
echo "== measure.visual's learned lanes: DINOv2 ViT-S/14 and LPIPS v0.1 on AlexNet, pinned"
mkdir -p /opt/tools/models/dinov2-small /opt/tools/models/lpips-alex
hf_model "$DINOV2_REPO" "$DINOV2_REVISION" /opt/tools/models/dinov2-small "$DINOV2_FILES"
for entry in "$LPIPS_LIN_URL alex.pth $LPIPS_LIN" "$ALEXNET_URL alexnet-owt-7be5be79.pth $ALEXNET"; do
  read -r url file pin <<<"$entry"
  curl -fsSL --retry 5 --retry-all-errors -o "/opt/tools/models/lpips-alex/$file" "$url"
  [ "$(stat -c %s "/opt/tools/models/lpips-alex/$file")" = "${pin%%:*}" ] || render_fail "$file is not ${pin%%:*} bytes"
  echo "${pin##*:}  /opt/tools/models/lpips-alex/$file" | sha256sum -c --strict --quiet - || render_fail "$file is not the pinned sha256"
done
render_record_weight dinov2-small "$DINOV2_REVISION" Apache-2.0 "https://huggingface.co/$DINOV2_REPO" /opt/tools/models/dinov2-small/model.safetensors
render_record_weight lpips-alex-lin v0.1 BSD-2-Clause "$LPIPS_LIN_URL" /opt/tools/models/lpips-alex/alex.pth
render_record_weight torchvision-alexnet owt-7be5be79 BSD-3-Clause "$ALEXNET_URL" /opt/tools/models/lpips-alex/alexnet-owt-7be5be79.pth
echo "== video.flow_raft: SEA-RAFT code and its medium Spring checkpoint, pinned"
mkdir -p /opt/tools/models/sea-raft-m/code
hf_model "$SEARAFT_REPO" "$SEARAFT_REVISION" /opt/tools/models/sea-raft-m "$SEARAFT_FILES"
SEARAFT_URL="https://codeload.github.com/princeton-vl/SEA-RAFT/tar.gz/$SEARAFT_COMMIT"
curl -fsSL --retry 5 --retry-all-errors -o /tmp/sea-raft.tgz "$SEARAFT_URL"
[ "$(stat -c %s /tmp/sea-raft.tgz)" = "${SEARAFT_CODE%%:*}" ] || render_fail "the SEA-RAFT code is not ${SEARAFT_CODE%%:*} bytes"
echo "${SEARAFT_CODE##*:}  /tmp/sea-raft.tgz" | sha256sum -c --strict --quiet - || render_fail "the SEA-RAFT code is not the pinned archive"
tar -xzf /tmp/sea-raft.tgz -C /opt/tools/models/sea-raft-m/code --strip-components=1 \
  "SEA-RAFT-$SEARAFT_COMMIT/core" "SEA-RAFT-$SEARAFT_COMMIT/LICENSE" "SEA-RAFT-$SEARAFT_COMMIT/config/eval/spring-M.json"
mv /opt/tools/models/sea-raft-m/code/config/eval/spring-M.json /opt/tools/models/sea-raft-m/spring-M.json
rm -rf /tmp/sea-raft.tgz /opt/tools/models/sea-raft-m/code/config
render_record_weight sea-raft-m-spring "$SEARAFT_REVISION" BSD-3-Clause "https://huggingface.co/$SEARAFT_REPO" /opt/tools/models/sea-raft-m/model.safetensors
render_record_binary sea-raft-code "${SEARAFT_COMMIT:0:8}" BSD-3-Clause "$SEARAFT_URL" /opt/tools/models/sea-raft-m/code/core/raft.py

echo "== OpenVoice V2's converter weights, pinned (audio.voice_convert)"
mkdir -p /opt/tools/models/openvoice-v2-converter
for entry in $OPENVOICE_FILES; do
  file="${entry%%:*}"; sha="${entry##*:}"; bytes="${entry#*:}"; bytes="${bytes%%:*}"
  curl -fsSL --retry 5 --retry-all-errors -o "/opt/tools/models/openvoice-v2-converter/$file" \
    "https://huggingface.co/$OPENVOICE_REPO/resolve/$OPENVOICE_REVISION/converter/$file"
  [ "$(stat -c %s "/opt/tools/models/openvoice-v2-converter/$file")" = "$bytes" ] || render_fail "OpenVoice $file is not $bytes bytes"
  echo "$sha  /opt/tools/models/openvoice-v2-converter/$file" | sha256sum -c --strict --quiet - || render_fail "OpenVoice $file is not the pinned sha256"
done
render_record_weight openvoice-v2-converter "$OPENVOICE_REVISION" MIT \
  "https://huggingface.co/$OPENVOICE_REPO/resolve/$OPENVOICE_REVISION/converter/checkpoint.pth" /opt/tools/models/openvoice-v2-converter/checkpoint.pth

echo "== DeepFilterNet's deep-filter, the pinned release executable (audio.clean)"
if [ "$RENDER_ARCH" = amd64 ]; then
  curl -fsSL --retry 5 --retry-all-errors -o /tmp/deep-filter "$DEEPFILTER_URL"
  [ "$(stat -c %s /tmp/deep-filter)" = "$DEEPFILTER_BYTES" ] || render_fail "deep-filter ${DEEPFILTER_VERSION} is not $DEEPFILTER_BYTES bytes"
  echo "$DEEPFILTER_SHA256  /tmp/deep-filter" | sha256sum -c --strict --quiet - || render_fail "deep-filter ${DEEPFILTER_VERSION} is not the pinned executable"
  install -m 755 /tmp/deep-filter /opt/tools/bin/deep-filter
  rm -f /tmp/deep-filter
  /opt/tools/bin/deep-filter --version 2>&1 | grep "$DEEPFILTER_VERSION" >/dev/null || render_fail "deep-filter reports $(/opt/tools/bin/deep-filter --version 2>&1 | sed -n 1p)"
  render_record_binary deep-filter "$DEEPFILTER_VERSION" "MIT OR Apache-2.0" "$DEEPFILTER_URL" /opt/tools/bin/deep-filter
else
  echo "no deep-filter on $RENDER_ARCH: the release's aarch64 build is not pinned, so audio.clean runs only its FFmpeg methods here"
fi

echo "== AliceVision ${ALICEVISION_VERSION}, the pinned release trimmed to video.camera_solve's five programs (amd64 only)"
# common.sh's render_stage_alicevision, or its stage taken prebuilt at its key; the release is x86_64 Linux only.
if [ "$RENDER_ARCH" = amd64 ]; then
  apt_install $RENDER_STAGE_APT_alicevision
  render_stage_take alicevision || render_stage_alicevision
  # --help exits non-zero, so its words are kept first and read after (a pipe into grep fails under pipefail)
  av_help="$(ALICEVISION_ROOT=/opt/tools/alicevision LD_LIBRARY_PATH=/opt/tools/alicevision/lib \
    /opt/tools/alicevision/bin/aliceVision_globalSfM --help 2>&1 || true)"
  grep -q -- '--extraInfoFolder' <<<"$av_help" \
    || render_fail "AliceVision's globalSfM does not start: $(tail -n 2 <<<"$av_help")"
  render_record_binary alicevision "$ALICEVISION_VERSION" MPL-2.0 "$ALICEVISION_URL" /opt/tools/alicevision/bin/aliceVision_globalSfM
else
  echo "no AliceVision on $RENDER_ARCH: its release is x86_64 Linux only, so video.camera_solve refuses NOT_IN_IMAGE here"
fi

case "$RENDER_TOOLS" in gpu-tools|first-use) ;; *) render_fail "RENDER_TOOLS is '$RENDER_TOOLS', not gpu-tools or first-use" ;; esac
if [ "$RENDER_TOOLS" = gpu-tools ]; then
echo "== the tool ops' FFmpeg and Blender, from the pinned GPU tools tarball"
TOOLS_SHA256="$(jq -er '.images[] | select(.name == "render-gpu") | .sha256' /root/MANIFEST.json)" \
  || render_fail "MANIFEST.json pins no render-gpu tarball: bake gpu-tools first"
curl -fsSL --retry 5 --retry-all-errors -o /tmp/render-gpu-tools.tgz "$(cat /root/render-gpu-tools.url)"
rm -f /root/render-gpu-tools.url
echo "$TOOLS_SHA256  /tmp/render-gpu-tools.tgz" | sha256sum -c --strict --quiet - \
  || render_fail "the GPU tools tarball is $(sha256sum /tmp/render-gpu-tools.tgz | cut -c1-12), MANIFEST.json pins ${TOOLS_SHA256:0:12}"
tar -xzf /tmp/render-gpu-tools.tgz -C "$TOOLS" --no-same-owner ./bin/ffmpeg ./bin/ffprobe ./blender
rm -f /tmp/render-gpu-tools.tgz
TOOL_FFMPEG="$TOOLS/bin/ffmpeg"
BLENDER="$TOOLS/blender/blender"
[ -x "$TOOL_FFMPEG" ] && [ -x "$TOOLS/bin/ffprobe" ] && [ -x "$BLENDER" ] || render_fail "the tarball lacks bin/ffmpeg, bin/ffprobe or blender/blender"
TOOL_FF_SPDX="$(render_ffmpeg_spdx "$TOOL_FFMPEG")"
case "$TOOL_FF_SPDX" in LGPL-*) ;; *) render_fail "the tool ops' ffmpeg is $TOOL_FF_SPDX, not the LGPL" ;; esac
"$TOOL_FFMPEG" -hide_banner -version > /tmp/tool_ffversion.txt 2>&1
"$TOOL_FFMPEG" -hide_banner -encoders > /tmp/tool_encoders.txt 2>/dev/null
grep -Eq ' dxv ' /tmp/tool_encoders.txt || render_fail "the tool ops' ffmpeg lacks the dxv encoder media.transcode runs on it"
for flag in --enable-gpl --enable-nonfree --enable-libx264 --enable-libx265; do
  grep -Eq -- "(^| )$flag( |\$)" /tmp/tool_ffversion.txt && render_fail "the tool ops' ffmpeg was configured with $flag"
done
grep -Eq ' libx26[45] ' /tmp/tool_encoders.txt && render_fail "the tool ops' ffmpeg has a GPL encoder"
for encoder in libopenh264 libsvtav1 libopus libwebp; do
  grep -Eq " $encoder " /tmp/tool_encoders.txt || render_fail "the tool ops' ffmpeg lacks the $encoder encoder"
done
"$TOOL_FFMPEG" -hide_banner -loglevel error -f lavfi -i testsrc=duration=1:size=320x240:rate=24 -f lavfi -i sine=duration=1 \
  -c:v libopenh264 -c:a libopus -shortest -y /tmp/tool_h264.mp4
"$TOOLS/bin/ffprobe" -v error -show_entries stream=codec_name -of csv=p=0 /tmp/tool_h264.mp4 > /tmp/tool_h264.txt
grep -q h264 /tmp/tool_h264.txt || render_fail "the tool ops' ffmpeg did not encode H.264 with libopenh264 on this CPU"
render_record_binary ffmpeg "$(sed -n 's/^ffmpeg version \([^ ]*\).*/\1/p' /tmp/tool_ffversion.txt)" "$TOOL_FF_SPDX" \
  "gpu-tools:render-gpu-tools.tgz@${TOOLS_SHA256}" "$TOOL_FFMPEG"
MISSING_LIBS="$(ldd "$BLENDER" | awk '/not found/ {print $1}' | tr '\n' ' ')"
[ -z "$MISSING_LIBS" ] || render_fail "blender needs libraries this image lacks: $MISSING_LIBS"
"$BLENDER" -b --factory-startup -noaudio --version > /tmp/blender_version.txt 2>&1 || true
grep -q "^Blender $BLENDER_VERSION" /tmp/blender_version.txt || render_fail "blender reports $(head -n 1 /tmp/blender_version.txt), not $BLENDER_VERSION"
render_record_binary blender "$BLENDER_VERSION" GPL-3.0-or-later "gpu-tools:render-gpu-tools.tgz@${TOOLS_SHA256}" "$BLENDER"
echo "== blender.render's molecules: Molecular Nodes ${MOLNODES_VERSION} (/opt/tools/molnodes)"
# Blender's own extension install (12 s on 16 vCPU): the extension under extensions/user_default/molecularnodes and its
# wheels (biotite, MDAnalysis, SciPy, pandas ...) under extensions/.local, 604 MB. worker/blender_molecules.py puts
# both on sys.path, so a call installs nothing. Precompiled with Blender's Python: the folder is read-only at run time.
mpfb_fetch "$MOLNODES_URL" /tmp/molnodes.zip "$MOLNODES_BYTES" "$MOLNODES_SHA256"
rm -rf /opt/tools/molnodes && mkdir -p /opt/tools/molnodes
BLENDER_USER_RESOURCES=/opt/tools/molnodes "$BLENDER" -b --factory-startup -noaudio --command extension install-file \
  -r user_default -e /tmp/molnodes.zip > /tmp/molnodes_install.txt 2>&1 \
  || render_fail "Blender did not install Molecular Nodes: $(tail -n 5 /tmp/molnodes_install.txt | tr -s ' \t\n' ' ')"
MN_SITE="$(find /opt/tools/molnodes/extensions/.local/lib -maxdepth 2 -name site-packages -type d | sed -n 1p)"
[ -f /opt/tools/molnodes/extensions/user_default/molecularnodes/blender_manifest.toml ] && [ -n "$MN_SITE" ] \
  && [ -d "$MN_SITE/biotite" ] || render_fail "Molecular Nodes did not install its extension and its biotite wheel"
BLENDER_PY="$(find "$TOOLS/blender" -maxdepth 4 -path '*/python/bin/python3.[0-9]*' ! -name '*-config' -type f | sed -n 1p)"
[ -n "$BLENDER_PY" ] || render_fail "Blender ships no Python under $TOOLS/blender"
"$BLENDER_PY" -I -m compileall -q -j 0 /opt/tools/molnodes/extensions > /dev/null \
  || echo "WARNING: some Molecular Nodes files did not precompile; Python compiles them in memory on each call" >&2
chmod -R a+rX /opt/tools/molnodes
render_record_binary molnodes "$MOLNODES_VERSION" GPL-3.0-or-later "$MOLNODES_URL" \
  /opt/tools/molnodes/extensions/user_default/molecularnodes/blender_manifest.toml
rm -f /tmp/molnodes.zip
else
echo "== the tool ops' FFmpeg is the image's own; Blender on first use (open)"
# /opt/render/bin/ffmpeg is the LGPL source build (linked above). Blender is downloaded, unmodified and sha256 checked,
# into the data volume by /opt/render/blender.sh; /opt/render/blender points there, so the worker's
# /opt/render/blender/blender is that tree once the person has run `blender.sh enable-blender`.
TOOLS_SHA256=""
TOOL_FF_SPDX="$FF_SPDX"
"$TOOLS/bin/ffmpeg" -hide_banner -version > /tmp/tool_ffversion.txt 2>&1
install -m 755 /root/blender.sh /opt/render/blender.sh
ln -sfn /data/.engine/blender "$TOOLS/blender"
echo "not in the image: /opt/render/blender.sh enable-blender installs Blender $BLENDER_VERSION into /data/.engine/blender" > /tmp/blender_version.txt
fi

echo "== fonts"
mkdir -p /usr/local/share/fonts/film /work/home/.cache/hyperframes
if [ "$RENDER_FILM_EXTRAS" = 1 ]; then
  tar xzf /root/fontcache.tgz -C /opt/tools/fonts --no-same-owner
  # The woff2 faces, for fontconfig, and HyperFrames' own cache, so a render never reaches Google Fonts.
  find /opt/tools/fonts -name '*.woff2' -exec cp {} /usr/local/share/fonts/film/ \;
  cp -r /opt/tools/fonts/cache /work/home/.cache/hyperframes/fonts
fi
# Qiji, a face cut from Ming dynasty woodblock books, for woodblock captions in pages (font-family QIJI)
curl -fsSL -o /usr/local/share/fonts/film/qiji.ttf "https://github.com/LingDong-/qiji-font/releases/download/${QIJI_VERSION}/qiji.ttf"
echo "${QIJI_SHA256}  /usr/local/share/fonts/film/qiji.ttf" | sha256sum -c --strict --quiet || render_fail "qiji.ttf changed"
render_record_binary qiji-font "$QIJI_VERSION" OFL-1.1 "https://github.com/LingDong-/qiji-font/releases/download/${QIJI_VERSION}/qiji.ttf" /usr/local/share/fonts/film/qiji.ttf
fc-cache -f
[ "$(fc-match -f '%{family}' 'QIJI')" = QIJI ] || render_fail "fontconfig has no QIJI"
FONT_COUNT="$(fc-list | wc -l)"
# web.pdf prints Simplified Chinese client reports with the system's Noto CJK, never a downloaded face.
[[ "$(fc-match -f '%{family}' 'Noto Sans CJK SC')" == *"Noto Sans CJK"* ]] || render_fail "fontconfig has no Noto Sans CJK SC for web.pdf"

echo "== the scorecard's two outside tools"
# check.py alone, not the ffmpeg skill: qc needs the platform check, and nothing here gets a filter-graph skill.
if [ "$RENDER_FILM_EXTRAS" = 1 ]; then
  tar xzf /root/ffcheck.tgz -C /opt/tools/ffcheck --no-same-owner
  /opt/tools/venv/bin/python /opt/tools/ffcheck/check.py --help > /dev/null || { echo "ffmpeg check.py does not start" >&2; exit 1; }
fi
tesseract --version > /dev/null 2>&1 || { echo "tesseract does not run" >&2; exit 1; }
ocr_languages="$(tesseract --list-langs 2>/dev/null)"
for language in eng chi_sim chi_tra jpn spa fra deu por kor ita rus ara hin ind vie tha tur nld pol; do
  grep -qx "$language" <<<"$ocr_languages" || { echo "caption OCR language $language missing" >&2; exit 1; }
done

echo "== the worker"
# worker_launch.sh runs as root, remounts /dev/shm, has render_worker.py install what a call's row installs (as the row's
# pack says) and starts render_worker.py as root, which starts each op as uid 1000 in its own PID namespace. Root owns
# all three and the packs: the op cannot rewrite its own driver.
if ! command -v setpriv > /dev/null; then apt_install util-linux; fi
[ "$(setpriv --reuid 1000 --regid 1000 --init-groups id -u)" = 1000 ] || { echo "setpriv cannot drop to uid 1000" >&2; exit 1; }
# The op runs as uid 1000 with no capability, as pid 1 of its own PID namespace (render_worker.ISOLATE): prove both here.
# The open image is built where no namespace can be made (docker build), and runs ops in the container alone.
if [ "$RENDER_ISOLATION" = pidns ]; then
[ "$(unshare --pid --fork --kill-child --mount-proc setpriv --reuid=1000 --regid=1000 --clear-groups --no-new-privs --inh-caps=-all --bounding-set=-all -- id -u)" = 1000 ] \
  || render_fail "the op cannot start as uid 1000 in its own PID namespace"
fi
install -m 755 /root/worker_launch.sh /root/render_worker.py /root/session_server.py /opt/render/
# The render package render_worker.py imports, /opt/render/render/{protocol,ops}.py and worker/, and the image's packs at
# /opt/render/packs/ (<name>.py, and <name>/ with the pack's own image files). The open image gets the whole published
# engine as a folder (the Dockerfile copied it to /root/render), with no pack.
if [ -f /root/render.tgz ]; then
  tar -xzf /root/render.tgz -C /opt/render --no-same-owner
else
  # Our scripts that run inside Blender are GPL-3.0-or-later and live in render-box-blender: the published engine
  # names them by commit and SHA-256 (blender_files.json) and they are fetched here, into the folder the engine reads.
  python3 /root/render/blender_files.py engine || render_fail "Render Box's Blender scripts were not fetched"
  rm -rf /opt/render/render && cp -a /root/render /opt/render/render
fi
(cd /opt/render && python3 -c 'from render import ops, protocol') || { echo "the render package does not import" >&2; exit 1; }
# The licence texts of the three components added for the identity ops, beside what they cover, from the engine's own
# images/licenses/ (published with it, so the open image has them): deep-filter's MIT and Apache-2.0 texts under
# /opt/tools/share/licenses/deep-filter/ (amd64 only, like the executable), the OpenVoice V2 converter's MIT text and the
# statement of what its publisher declares in the weights' own folder, and the vendored OpenVoice and VITS code's two
# texts, which the engine copy above already put beside that code. A missing text stops the open bake; the hosted bake
# (bake.render_package) does not carry images/licenses yet, so it says so and goes on.
LICENCE_SRC=/opt/render/render/images/licenses
if [ -d "$LICENCE_SRC" ]; then
  if [ "$RENDER_ARCH" = amd64 ]; then
    mkdir -p /opt/tools/share/licenses/deep-filter
    for f in LICENSE-MIT LICENSE-APACHE NOTICE.txt; do
      [ -s "$LICENCE_SRC/deep-filter/$f" ] || render_fail "images/licenses/deep-filter/$f is missing"
      install -m 644 "$LICENCE_SRC/deep-filter/$f" "/opt/tools/share/licenses/deep-filter/$f"
    done
  fi
  [ -s "$LICENCE_SRC/mpfb/NOTICE.txt" ] || render_fail "images/licenses/mpfb/NOTICE.txt is missing"
  install -m 644 "$LICENCE_SRC/mpfb/NOTICE.txt" /opt/tools/mpfb/NOTICE.txt
  if [ -d /opt/tools/molnodes ]; then
    [ -s "$LICENCE_SRC/molnodes/NOTICE.txt" ] || render_fail "images/licenses/molnodes/NOTICE.txt is missing"
    install -m 644 "$LICENCE_SRC/molnodes/NOTICE.txt" /opt/tools/molnodes/NOTICE.txt
  fi
  for f in LICENSE LICENSE-STATEMENT.txt; do
    [ -s "$LICENCE_SRC/openvoice-v2/$f" ] || render_fail "images/licenses/openvoice-v2/$f is missing"
    install -m 644 "$LICENCE_SRC/openvoice-v2/$f" "/opt/tools/models/openvoice-v2-converter/$f"
  done
elif [ "$RENDER_IMAGE" = render-box ]; then
  render_fail "the engine folder has no images/licenses/: the open image does not ship without the licence texts"
else
  echo "WARNING: this bake's render package has no images/licenses/: deep-filter and OpenVoice V2 ship without their licence texts" >&2
fi
for f in LICENSE LICENSE-VITS; do
  [ -s "/opt/render/render/worker/openvoice_lite/$f" ] || render_fail "worker/openvoice_lite/$f is missing: the vendored OpenVoice and VITS code needs its notice"
done
bash -n /opt/render/worker_launch.sh || { echo "a worker script does not parse" >&2; exit 1; }
# image.mypaint's painter: worker/mypaint_strokes.c against the distribution's libmypaint (ISC) and its brush set
# (mypaint-brushes, CC0-1.0, /usr/share/mypaint-data/2.0/brushes).
MYPAINT_PC="$(pkg-config --list-all | awk '/^libmypaint/ && !found {print $1; found = 1}')"
[ -n "$MYPAINT_PC" ] || render_fail "libmypaint-dev installed no pkg-config file"
gcc -O2 -o /opt/tools/bin/mypaint-strokes /opt/render/render/worker/mypaint_strokes.c $(pkg-config --cflags --libs "$MYPAINT_PC") -lm \
  || render_fail "mypaint_strokes.c does not compile against $MYPAINT_PC"
printf 'size 64 64\nbrush default\nstroke 8 8\np 56 56 0.9 0.05\n' | /opt/tools/bin/mypaint-strokes /tmp/mypaint.rgba | grep -q '"inked_pixels": [1-9]' \
  || render_fail "mypaint-strokes painted nothing"
[ -s /usr/share/mypaint-data/2.0/brushes/classic/pencil.myb ] || render_fail "mypaint-brushes has no classic/pencil.myb"
render_record_binary libmypaint "$(dpkg-query -W -f='${Version}' libmypaint-dev)" ISC "apt:libmypaint-dev" /opt/tools/bin/mypaint-strokes
render_record_binary mypaint-brushes "$(dpkg-query -W -f='${Version}' mypaint-brushes)" CC0-1.0 "apt:mypaint-brushes" /usr/share/mypaint-data/2.0/brushes/classic/pencil.myb
if [ "$RENDER_TOOLS" = gpu-tools ]; then
echo "== blender.preview's and blender.render's extensions (/opt/tools/blext)"
# The set worker/blender_extension_set.py pins: each archive from extensions.blender.org by size and sha256, unpacked
# into /opt/tools/blext/<id> (GPL add-ons that run only inside Blender). A call names the ones it wants
# (params.extensions) and worker/blender_extensions.py enables them; the folder is read-only at run time, so it is
# precompiled here. Then every one is enabled in background Blender as uid 1000, and each operator the set names
# must exist: an extension that does not register, or lost an operator, stops the bake.
rm -rf /opt/tools/blext && mkdir -p /opt/tools/blext
python3 -I /opt/render/render/worker/blender_extension_set.py --pins > /tmp/blext.tsv \
  || render_fail "worker/blender_extension_set.py printed no pins"
while IFS="$(printf '\t')" read -r BX_ID BX_VERSION BX_BYTES BX_SHA BX_SPDX BX_URL; do
  mpfb_fetch "$BX_URL" /tmp/blext.zip "$BX_BYTES" "$BX_SHA"
  mkdir -p "/opt/tools/blext/$BX_ID"
  python3 -I -m zipfile -e /tmp/blext.zip "/opt/tools/blext/$BX_ID"
  # Some archives hold the extension inside one top folder (14 Dec 2026: stop_motion_style_animator): lift it up.
  if [ ! -f "/opt/tools/blext/$BX_ID/blender_manifest.toml" ]; then
    BX_INNER="$(find "/opt/tools/blext/$BX_ID" -mindepth 2 -maxdepth 2 -name blender_manifest.toml)"
    if [ "$(printf '%s\n' "$BX_INNER" | grep -c .)" = 1 ]; then
      BX_DIR="$(dirname "$BX_INNER")"
      mv "$BX_DIR" "/opt/tools/blext/.$BX_ID.inner" && rm -rf "/opt/tools/blext/$BX_ID" \
        && mv "/opt/tools/blext/.$BX_ID.inner" "/opt/tools/blext/$BX_ID"
    fi
  fi
  [ -f "/opt/tools/blext/$BX_ID/blender_manifest.toml" ] \
    || render_fail "the $BX_ID archive did not unpack to /opt/tools/blext/$BX_ID/blender_manifest.toml"
  render_record_binary "blext-$BX_ID" "$BX_VERSION" "$BX_SPDX" "$BX_URL" /tmp/blext.zip
  rm -f /tmp/blext.zip
done < /tmp/blext.tsv
[ "$(find /opt/tools/blext -mindepth 1 -maxdepth 1 -type d | wc -l)" = "$(wc -l < /tmp/blext.tsv)" ] \
  || render_fail "/opt/tools/blext does not hold one folder for each pinned extension"
BLENDER_PY="$(find "$TOOLS/blender" -maxdepth 4 -path '*/python/bin/python3.[0-9]*' ! -name '*-config' -type f | sed -n 1p)"
[ -n "$BLENDER_PY" ] || render_fail "Blender ships no Python under $TOOLS/blender"
"$BLENDER_PY" -I -m compileall -q -j 0 /opt/tools/blext > /dev/null \
  || echo "WARNING: some extension files did not precompile; Python compiles them in memory on each call" >&2
if [ -d "$LICENCE_SRC" ]; then
  [ -s "$LICENCE_SRC/blender-extensions/NOTICE.txt" ] || render_fail "images/licenses/blender-extensions/NOTICE.txt is missing"
  install -m 644 "$LICENCE_SRC/blender-extensions/NOTICE.txt" /opt/tools/blext/NOTICE.txt
fi
chmod -R a+rX /opt/tools/blext
mkdir -p /tmp/blextsmoke && chmod 777 /tmp/blextsmoke
# The proof runs as the worker's user with HOME=/work/home before the ownership row hands /work to it: a fresh bake
# failed here on /work/home/.config (15 Dec 2026, g13; a resumed builder had passed on an earlier run's ownership).
chown -R agent:agent /work/home /work/tmp
BX_ALL="$(cut -f1 /tmp/blext.tsv | jq -Rsc 'split("\n") | map(select(length > 0))')"
su agent -s /bin/bash -c "cd /tmp/blextsmoke && HOME=/work/home TMPDIR=/work/tmp $BLENDER -b --factory-startup --disable-autoexec -noaudio \
  --python-exit-code 3 --python /opt/render/render/worker/blender_extensions.py -- --extensions '$BX_ALL' --prove" >/tmp/blextsmoke/prove.log 2>&1 \
  || { tail -n 20 /tmp/blextsmoke/prove.log >&2; render_fail "a pinned Blender extension did not register with its operators in background Blender"; }
[ "$(grep -c '^BLENDER_EXTENSION ' /tmp/blextsmoke/prove.log)" = "$(( $(wc -l < /tmp/blext.tsv) ))" ] \
  || { tail -n 20 /tmp/blextsmoke/prove.log >&2; render_fail "background Blender did not enable every pinned extension"; }
# h_style_rbd_nodes measured, not only registered: worker/blender_rbd_proof.py fractures and bakes a 2 m cube through
# it and exits non-zero unless the pieces keep the cube's volume within 5% and fall; its RBD_PROOF line is kept.
su agent -s /bin/bash -c "cd /tmp/blextsmoke && HOME=/work/home TMPDIR=/work/tmp $BLENDER -b --factory-startup --disable-autoexec -noaudio \
  --python-exit-code 3 --python /opt/render/render/worker/blender_extensions.py --python /opt/render/render/worker/blender_rbd_proof.py \
  -- --extensions '[\"h_style_rbd_nodes\"]'" >/tmp/blextsmoke/rbd.log 2>&1 \
  && grep -q '^RBD_PROOF ' /tmp/blextsmoke/rbd.log \
  || { tail -n 20 /tmp/blextsmoke/rbd.log >&2; render_fail "h_style_rbd_nodes did not fracture and bake a cube that keeps its volume"; }
grep '^RBD_PROOF ' /tmp/blextsmoke/rbd.log
rm -rf /tmp/blext.tsv /tmp/blextsmoke
fi
# Each pack's image lines, as root in this shell: what its rows need of the image beyond the core tools.
for lines in /opt/render/packs/*/image.sh; do
  [ -f "$lines" ] || continue
  echo "== the ${lines#/opt/render/packs/} lines"
  . "$lines"
done
# The worker's own table, built as a worker builds it when it starts (render_worker.op_table): every pack must load
# beside the core, and every absolute path a pack's environment names must be in the image, or nothing is baked.
(cd /opt/render && python3 - <<'PY'
import os
import render_worker
from render import ops
core = {spec.name for spec in ops.CORE.rows}
packs = {pack.name: pack for pack in render_worker.PACK_OF.values()}
assert set(render_worker.OPS) - core == set(render_worker.PACK_OF), "a pack row is missing from the worker's table"
for pack in packs.values():
    for key, value in pack.env.items():
        for path in value.split(":"):
            assert not path.startswith("/") or os.path.exists(path), f"pack {pack.name}: {key} names {path}, not in the image"
print(f"the worker's table: {len(render_worker.OPS)} ops, {len(core)} core, packs {sorted(packs) or 'none'}")
PY
) || render_fail "the worker's op table does not build from its packs"
python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read())' /opt/render/render_worker.py || { echo "render_worker.py does not parse" >&2; exit 1; }
(cd /opt/render && python3 -c 'import ast, sys; ast.parse(open("session_server.py").read()); from render.worker import scene_rule, blender_scene') || { echo "session_server.py, scene_rule.py or blender_scene.py is not in place" >&2; exit 1; }
render_record_binary util-linux-setpriv "$(dpkg-query -W -f='${Version}' util-linux)" GPL-2.0-or-later "apt:util-linux" "$(command -v setpriv)"
(cd /opt/render && python3 -c 'from render.worker import ops_cpu, ops_gpu, ops_media, ops_tools, call_inputs, media_measure') || { echo "the CPU tool builders do not import" >&2; exit 1; }
# Without a verb it prints its usage and exits 2; read that code in a condition, since this recipe stops on any failure.
tool_rc=0; python3 -I /opt/render/render/worker/tool_run.py 2>/dev/null || tool_rc=$?
[ "$tool_rc" = 2 ] || render_fail "tool_run.py does not start (exit $tool_rc, usage is 2)"

# motion.match's library (/opt/tools/motion): the clips images/motion_library.json pins (the Universal Animation
# Library 1 and 2, CC0-1.0, and 149 CMU motion-capture takes, free for any use), retargeted once onto one skeleton by
# worker/motion_library.py and saved as library.npz and index.json, about 14 MB. Every file is pinned by size and
# sha256 (the builder checks them again) and the downloads, about 120 MB, are deleted after the build.
echo "== motion.match: the motion library (/opt/tools/motion)"
MOTION_SPEC=/opt/render/render/images/motion_library.json
[ -s "$MOTION_SPEC" ] || render_fail "images/motion_library.json is not in the render package"
rm -rf /tmp/motion_dl /opt/tools/motion && mkdir -p /tmp/motion_dl
# opengameart.org refuses a client that names no browser
jq -r '.downloads[] | [.url, .file, (.bytes|tostring), .sha256] | @tsv' "$MOTION_SPEC" | while IFS=$'\t' read -r url file bytes sha; do
  curl -fsSL --retry 5 --retry-all-errors -A "Mozilla/5.0 (X11; Linux x86_64)" -o "/tmp/motion_dl/$file" "$url" \
    || render_fail "could not fetch $url (curl exit $?)"
  [ "$(stat -c %s "/tmp/motion_dl/$file")" = "$bytes" ] || render_fail "$url is $(stat -c %s "/tmp/motion_dl/$file") bytes, pinned $bytes"
  echo "$sha  /tmp/motion_dl/$file" | sha256sum -c --strict --quiet - || render_fail "$url is not the pinned file (sha256 $sha)"
done
jq -r '.extract[] | [.zip, .member, .file] | @tsv' "$MOTION_SPEC" | while IFS=$'\t' read -r zip member file; do
  python3 -I - "/tmp/motion_dl/$zip" "$member" "/tmp/motion_dl/$file" <<'PY_EXTRACT' || render_fail "$zip has no $member"
import shutil, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as z, z.open(sys.argv[2]) as src, open(sys.argv[3], "wb") as dst:
    shutil.copyfileobj(src, dst)
PY_EXTRACT
done
/opt/tools/gfx/bin/python -I /opt/render/render/worker/motion_library.py build "$MOTION_SPEC" /tmp/motion_dl /opt/tools/motion \
  || render_fail "the motion library did not build"
motion_clips="$(jq '.clips | length' /opt/tools/motion/index.json)"
[ "$motion_clips" -ge 200 ] && [ -s /opt/tools/motion/library.npz ] || render_fail "the motion library has $motion_clips clips, fewer than 200"
LICENCE_MOTION=/opt/render/render/images/licenses/motion-library/NOTICE.txt
[ -s "$LICENCE_MOTION" ] || render_fail "images/licenses/motion-library/NOTICE.txt is missing"
install -m 644 "$LICENCE_MOTION" /opt/tools/motion/NOTICE.txt
# The two CC0 sources as the GLBs the zips hold, and the built library (its CMU takes are pinned one by one in
# images/motion_library.json, from the BVH conversion at commit 09a07f54).
render_record_weight motion-library-ual1 standard CC0-1.0 "$(jq -r '.sources.ual1.from' "$MOTION_SPEC")" /tmp/motion_dl/ual1.glb
render_record_weight motion-library-ual2 standard CC0-1.0 "$(jq -r '.sources.ual2.from' "$MOTION_SPEC")" /tmp/motion_dl/ual2.glb
render_record_weight motion-library 1 "CC0-1.0 AND LicenseRef-CMU-Mocap" images/motion_library.json /opt/tools/motion/library.npz
chmod -R a+rX /opt/tools/motion
rm -rf /tmp/motion_dl
echo "the motion library: $motion_clips clips, $(du -sh /opt/tools/motion | cut -f1)"

# The people tools' Kokoro voice (21 Dec 2026; Rhubarb, which face.visemes' audio also uses, is in the light
# set below). With the revision left empty, the image carries no Kokoro and audio.speak.cpu refuses NOT_IN_IMAGE.
# misaki's English extra asks for phonemizer-fork and espeakng-loader, which load GPL espeak-ng into the Python process.
# Neither is installed (an override no platform meets, checked after the install): kokoro_speak.py runs the
# distribution's espeak-ng program on its own instead.
echo "== Kokoro-82M (audio.speak.cpu): its own venv on the pinned CPU PyTorch, the model at a pinned commit"
KOKORO_VERSION=0.9.4
KOKORO_PIN_TIME=2026-12-12T00:00:00Z
KOKORO_REVISION="f3ff3571791e39611d31c381e3a41a3af07b4987"
KOKORO_SHA256=496dba118d1a58f5f3db2efc88dbdc216e0483fc89fe6e47ee1f2c53f18ad1e4
KOKORO_VOICES="af_heart af_bella af_nicole af_sarah af_sky am_adam am_michael am_fenrir am_puck bf_emma bf_isabella bm_george bm_lewis bm_fable"
if [ -n "$KOKORO_REVISION" ] && [ "$(uname -m)" = "x86_64" ]; then
  uv venv --python "$RENDER_PYTHON" /opt/tools/kokoro
  mkdir -p /tmp/wheels
  curl -fsSL --retry 5 --retry-all-errors -o "/tmp/wheels/$TORCH_WHEEL" "https://download.pytorch.org/whl/cpu/${TORCH_WHEEL/+/%2B}"
  echo "$TORCH_SHA256  /tmp/wheels/$TORCH_WHEEL" | sha256sum -c --strict --quiet - || render_fail "the PyTorch CPU wheel is not the pinned file"
  apt_install espeak-ng
  # kokoro imports attr without declaring it: it came with phonemizer-fork, which is left out here.
  printf "%s ; sys_platform == 'never'\n" phonemizer-fork espeakng-loader > /tmp/kokoro_overrides.txt
  UV_EXCLUDE_NEWER="$KOKORO_PIN_TIME" uv pip install --python /opt/tools/kokoro/bin/python --overrides /tmp/kokoro_overrides.txt "/tmp/wheels/$TORCH_WHEEL" "kokoro==${KOKORO_VERSION}" "attrs==26.1.0" "https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl"
  rm -rf /tmp/wheels /tmp/kokoro_overrides.txt
  /opt/tools/kokoro/bin/python -I -c 'import importlib.util as u, sys; sys.exit(any(u.find_spec(m) for m in ("phonemizer", "espeakng_loader")))' \
    || render_fail "the Kokoro venv holds phonemizer or espeakng_loader, which load GPL espeak-ng in process"
  mkdir -p /opt/tools/kokoro/model
  KOKORO_REVISION="$KOKORO_REVISION" KOKORO_VOICES="$KOKORO_VOICES" /opt/tools/kokoro/bin/python -I - <<'PY_KOKORO' || render_fail "the Kokoro-82M files did not download at the pinned commit"
import os
from huggingface_hub import hf_hub_download
files = ["config.json", "kokoro-v1_0.pth"] + [f"voices/{v}.pt" for v in os.environ["KOKORO_VOICES"].split()]
for name in files:
    hf_hub_download("hexgrad/Kokoro-82M", name, revision=os.environ["KOKORO_REVISION"], local_dir="/opt/tools/kokoro/model")
PY_KOKORO
  echo "$KOKORO_SHA256  /opt/tools/kokoro/model/kokoro-v1_0.pth" | sha256sum -c --strict --quiet - || render_fail "the Kokoro-82M weights are not the pinned file"
  printf '{"script": "/tmp/kokoro_smoke.json"}' > /tmp/kokoro_params.json
  printf '{"lines": [{"text": "You can look it up on Wikipedia."}, {"text": "You can look it up on Wikipedia.", "voice": "bf_emma"}]}' > /tmp/kokoro_smoke.json
  (cd /tmp && HF_HUB_OFFLINE=1 /opt/tools/kokoro/bin/python -I /opt/render/render/worker/kokoro_speak.py /tmp/kokoro_params.json /opt/tools/kokoro/model) \
    || render_fail "Kokoro-82M did not speak its smoke line"
  # Wikipedia is in neither of misaki's word lists: espeak-ng spelled it, and whisper must hear it in both accents
  jq -e '.outside_lexicon.Wikipedia | length > 4' /tmp/out/report.json > /dev/null || render_fail "Kokoro-82M's word outside the lexicon was not spelled out by espeak-ng"
  for n in 01 02; do
    ffmpeg -v error -y -i "/tmp/out/line_${n}_take_01.wav" -ar 16000 "/tmp/out/heard_$n.wav" || render_fail "Kokoro-82M wrote no smoke line $n"
    heard="$(/opt/tools/bin/whisper-cli -m /opt/tools/models/ggml-small.bin -f "/tmp/out/heard_$n.wav" -nt 2>/dev/null)"
    grep -qi 'look it up on wikipedia' <<<"$heard" || render_fail "Kokoro-82M's smoke line $n was heard as: ${heard:0:200}"
  done
  rm -rf /tmp/out /tmp/kokoro_params.json /tmp/kokoro_smoke.json
  render_record_pip /opt/tools/kokoro/bin/python kokoro Apache-2.0
  render_record_pip /opt/tools/kokoro/bin/python misaki Apache-2.0
  render_record_weight kokoro-82m "$KOKORO_REVISION" Apache-2.0 "https://huggingface.co/hexgrad/Kokoro-82M" /opt/tools/kokoro/model/kokoro-v1_0.pth
  chmod -R a+rX /opt/tools/kokoro
else
  echo "kokoro: no pinned model commit (or not x86_64): left out"
fi

case "${RENDER_LIGHT_SET:-}" in 0|1) ;; *) render_fail "RENDER_LIGHT_SET is '${RENDER_LIGHT_SET:-}', not 0 or 1 (carries.env)" ;; esac
# Wave two (RENDER_WAVE2=1): more tools of the same kind, one include file per group in images/open/wave2/, each defining
# wave2_<group>_install and wave2_<group>_check. They use the light set's helpers, so wave two needs the light set.
case "${RENDER_WAVE2:-}" in 0|1) ;; *) render_fail "RENDER_WAVE2 is '${RENDER_WAVE2:-}', not 0 or 1 (carries.env)" ;; esac
[ "$RENDER_WAVE2" = 0 ] || [ "$RENDER_LIGHT_SET" = 1 ] || render_fail "RENDER_WAVE2=1 needs RENDER_LIGHT_SET=1 (carries.env)"
# A carry may name fewer groups (RENDER_WAVE2_GROUPS): cli_tools builds MLT against the recipe's own LGPL FFmpeg.
# godot is the Godot binary alone (cli_tools installs it too, through open/wave2/godot.sh): the hosted image's choice.
WAVE2_GROUPS="${RENDER_WAVE2_GROUPS:-python_media web_libs cli_tools threed}"
if [ "$RENDER_LIGHT_SET" = 1 ]; then
  echo "== the light set: supporting tools for sandbox.run, no engine operation of their own (open)"
  # Their pins are at the top of this file; the arm64 ones are the flavour's (open.env, KEY_ARM64), as for torch.
  if [ "$RENDER_ARCH" = arm64 ]; then
    for key in TORCHAUDIO_WHEEL TORCHAUDIO_BYTES TORCHAUDIO_SHA256 VMAF_URL VMAF_BYTES VMAF_SHA256; do
      arm="${key}_ARM64"
      [ -n "${!arm:-}" ] || render_fail "carries.env has no ${arm}: the light set has no arm64 pin for ${key}"
      printf -v "$key" '%s' "${!arm}"
    done
  fi
  LIGHT=/opt/render/render/images
  # light_fetch URL FILE BYTES SHA256: one pinned download with the recipe's curl retries; a failed fetch, a wrong size
  # or a wrong sha256 stops the bake and names the URL.
  light_fetch() {
    curl -fsSL --retry 5 --retry-all-errors -o "$2" "$1" || render_fail "could not fetch $1 (curl exit $?)"
    [ "$(stat -c %s "$2")" = "$3" ] || render_fail "$1 is $(stat -c %s "$2") bytes, pinned $3"
    echo "$4  $2" | sha256sum -c --strict --quiet - || render_fail "$1 is not the pinned file (sha256 $4)"
  }
  # light_hold PYTHON FILE: what the venv holds before the set, and the requirements it already left unmet (FILE.unmet).
  # light_held PYTHON FILE [PACKAGE>REQUIREMENT...]: nothing it held changed, and uv pip check names no unmet requirement
  # the set brought but the ones given (each left out on purpose). An unmet requirement the venv had before the set is
  # not the set's: 9 Dec 2026, a builder resumed after the ML set had added supervision and python-doctr to the ml venv,
  # and their own unmet requirements failed this row on a rerun.
  light_unmet() {
    uv pip check --python "$1" > /tmp/light-pip-check.txt 2>&1 || true
    grep -Eq '^Checked [0-9]+ package' /tmp/light-pip-check.txt || render_fail "uv pip check did not run on $1: $(head -c 300 /tmp/light-pip-check.txt)"
    grep '^The package ' /tmp/light-pip-check.txt | sed -E 's/^The package `([^`]+)` requires `([^`]+)`, but it.s not installed$/\1>\2/' \
      | LC_ALL=C sort -u || true
  }
  light_hold() { uv pip freeze --python "$1" | LC_ALL=C sort > "$2"; light_unmet "$1" > "$2.unmet"; }
  light_held() {
    local python="$1" held="$2" moved unmet
    shift 2
    moved="$(uv pip freeze --python "$python" | LC_ALL=C sort | comm -23 "$held" - | tr '\n' ' ')"
    [ -z "${moved// /}" ] || render_fail "the light set changed what $python held: $moved"
    unmet="$(light_unmet "$python" | comm -23 - "$held.unmet" | grep -vxF -f <(printf '%s\n' "$@") | tr '\n' ' ' || true)"
    [ -z "${unmet// /}" ] || render_fail "$python: requirements the light set does not meet: $unmet"
  }
  mkdir -p /tmp/light

  # The graphics venv: ThorVG's bindings, trimesh, OpenImageIO, OpenColorIO and colour-science.
  light_hold /opt/tools/gfx/bin/python /tmp/light/gfx.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "thorvg-python==${THORVG_PYTHON_VERSION}" "trimesh==${TRIMESH_VERSION}" "openimageio==${OPENIMAGEIO_VERSION}" "opencolorio==${OPENCOLORIO_VERSION}" "colour-science==${COLOUR_SCIENCE_VERSION}"
  light_held /opt/tools/gfx/bin/python /tmp/light/gfx.held
  render_record_pip /opt/tools/gfx/bin/python thorvg-python "LGPL-2.1-only AND MIT"
  render_record_pip /opt/tools/gfx/bin/python trimesh MIT
  render_record_pip /opt/tools/gfx/bin/python openimageio Apache-2.0
  render_record_pip /opt/tools/gfx/bin/python opencolorio BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python colour-science BSD-3-Clause

  # mesh.collision's set in the graphics venv (pins at the top): CoACD, manifold3d and rtree, SciPy and NetworkX for
  # trimesh, and the schema tools. Every dist named and installed with --no-deps, so nothing the venv holds can move.
  light_hold /opt/tools/gfx/bin/python /tmp/light/mesh.held
  UV_EXCLUDE_NEWER="$MESH_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "coacd==${COACD_VERSION}" "manifold3d==${MANIFOLD3D_VERSION}" "rtree==${RTREE_VERSION}" "scipy==${SCIPY_VERSION}" "networkx==${NETWORKX_VERSION}" "jsonschema==${JSONSCHEMA_VERSION}" "jsonschema-specifications==2025.9.1" "referencing==0.37.0" "rpds-py==2026.9.1" "attrs==26.1.0" "typing-extensions==4.16.0" "tomlkit==${TOMLKIT_VERSION}" "pyyaml==${PYYAML_VERSION}"
  light_held /opt/tools/gfx/bin/python /tmp/light/mesh.held
  render_record_pip /opt/tools/gfx/bin/python coacd MIT
  render_record_pip /opt/tools/gfx/bin/python manifold3d Apache-2.0
  render_record_pip /opt/tools/gfx/bin/python rtree MIT
  render_record_pip /opt/tools/gfx/bin/python scipy BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python networkx BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python jsonschema MIT
  render_record_pip /opt/tools/gfx/bin/python tomlkit MIT
  light_hold /opt/tools/gfx/bin/python /tmp/light/structure.held
  UV_EXCLUDE_NEWER="$STRUCTURE_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "PyNiteFEA==${PYNITE_VERSION}" "prettytable==${PRETTYTABLE_VERSION}" "wcwidth==${WCWIDTH_VERSION}"
  light_held /opt/tools/gfx/bin/python /tmp/light/structure.held
  /opt/tools/gfx/bin/python -I -c 'from Pynite import FEModel3D; FEModel3D()' || render_fail "PyNite does not import in the graphics venv"
  render_record_pip /opt/tools/gfx/bin/python PyNiteFEA MIT
  render_record_pip /opt/tools/gfx/bin/python prettytable BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python wcwidth MIT
  UV_EXCLUDE_NEWER="$FMU_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "fmpy==${FMPY_VERSION}" "lark==1.3.1" "msgpack==1.2.4" "jinja2==3.1.6" "markupsafe==3.0.4"
  render_record_pip /opt/tools/gfx/bin/python fmpy BSD-2-Clause
  render_record_pip /opt/tools/gfx/bin/python pyyaml MIT

  # The robotics tools in the graphics venv (pins at the top), each at its measured version and with --no-deps, so the
  # venv's MuJoCo, NumPy, SciPy, trimesh and Pillow cannot move; light_held proves it. robosuite is carried for its MJCF
  # assets and never imported: its simulation stack (numba, OpenCV, input devices) is not installed, and it pins an
  # older mink than the image's (uv pip check's own sentence for a version it does not accept, passed through as it is).
  apt-get update -y
  apt_install mesa-vulkan-drivers
  ls /usr/share/vulkan/icd.d/lvp_icd*.json >/dev/null 2>&1 || render_fail "mesa-vulkan-drivers installed no lavapipe ICD"
  render_record_binary mesa-vulkan-drivers "$(dpkg-query -W -f '${Version}' mesa-vulkan-drivers)" MIT \
    "apt:mesa-vulkan-drivers" /usr/share/doc/mesa-vulkan-drivers/copyright
  light_hold /opt/tools/gfx/bin/python /tmp/light/robotics.held
  # yourdfpy's lxml is the one the gfx venv already holds (python-pptx's, row 13): 14 Dec 2026, pinning lxml 6.2.1 here
  # moved row 13's 6.1.3 and the light set's guard stopped the bake.
  UV_EXCLUDE_NEWER="$ROBOTICS_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "pin==${PINOCCHIO_VERSION}" "libpinocchio==${PINOCCHIO_VERSION}" "coal==${COAL_VERSION}" "libcoal==${COAL_VERSION}" "eigenpy==${EIGENPY_VERSION}" "cmeel==0.62.0" "cmeel-boost==1.90.0" "cmeel-urdfdom==6.0.0" "cmeel-console-bridge==1.0.2.3" "cmeel-tinyxml2==11.0.0" "cmeel-assimp==6.0.5" "cmeel-octomap==1.10.0" "cmeel-qhull==8.0.2.1" "cmeel-zlib==1.3.2" "mink==${MINK_VERSION}" "qpsolvers==${QPSOLVERS_VERSION}" "daqp==${DAQP_VERSION}" "gymnasium==${GYMNASIUM_VERSION}" "cloudpickle==3.1.3" "farama-notifications==0.0.6" "yourdfpy==${YOURDFPY_VERSION}" "six==1.17.0" "robosuite==${ROBOSUITE_VERSION}"
  light_held /opt/tools/gfx/bin/python /tmp/light/robotics.held "robosuite>numba>=0.49.1" "robosuite>opencv-python" \
    "robosuite>pynput" "robosuite>termcolor" "robosuite>pytest" "robosuite>tqdm" \
    'The package `robosuite` requires `mink==0.0.5`, but `1.4.0` is installed'
  [ "$(/opt/tools/gfx/bin/python -I -c 'import mujoco; print(mujoco.__version__)')" = "${MUJOCO_VERSION}" ] \
    || render_fail "the robotics tools moved the gfx venv's MuJoCo off ${MUJOCO_VERSION}"
  # The toolkits in the graphics venv (pins at the top), each at its version and with --no-deps.
  light_hold /opt/tools/gfx/bin/python /tmp/light/toolkits.held
  UV_EXCLUDE_NEWER="$TOOLKIT_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "py360convert==${PY360CONVERT_VERSION}" "skia-pathops==${SKIA_PATHOPS_VERSION}" "svgpathtools==${SVGPATHTOOLS_VERSION}" "svgwrite==${SVGWRITE_VERSION}" "pyroomacoustics==${PYROOMACOUSTICS_VERSION}" "noisereduce==${NOISEREDUCE_VERSION}" "tqdm==${TQDM_VERSION}" "joblib==${JOBLIB_VERSION}" "cloudpickle==${CLOUDPICKLE_VERSION}" "pillow-lut==${PILLOW_LUT_VERSION}" "pmtiles==${PMTILES_VERSION}" "picosvg==${PICOSVG_VERSION}" "absl-py==${ABSL_PY_VERSION}" "pyoxipng==${PYOXIPNG_VERSION}" "vtk==${VTK_VERSION}"
  if [ "$RENDER_ARCH" = amd64 ]; then
    UV_EXCLUDE_NEWER="$TOOLKIT_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps "poselib==${POSELIB_VERSION}"
    render_record_pip /opt/tools/gfx/bin/python poselib BSD-3-Clause
    # The hash file is a constraint (-c): uv takes the hash from it for the package the line names, and refuses a name
    # beside -r because that name carries no hash of its own.
    printf 'pysplishsplash==%s --hash=sha256:%s\n' "$PYSPLISHSPLASH_VERSION" "$PYSPLISHSPLASH_SHA256" > /tmp/light/sph.txt
    UV_EXCLUDE_NEWER="$SPH_PIN_TIME" uv pip install --python /opt/tools/gfx/bin/python --no-deps --require-hashes -c /tmp/light/sph.txt "pysplishsplash==${PYSPLISHSPLASH_VERSION}"
    render_record_pip /opt/tools/gfx/bin/python pysplishsplash MIT
  else
    echo "no SPlisHSPlasH on $RENDER_ARCH: ${PYSPLISHSPLASH_VERSION} has no Linux arm64 wheel, so fluid.sph refuses NOT_IN_IMAGE here"
    echo "no PoseLib on $RENDER_ARCH: release ${POSELIB_VERSION} has no Linux arm64 wheel and no source package, so image.camera_pose refuses NOT_IN_IMAGE here"
  fi
  light_held /opt/tools/gfx/bin/python /tmp/light/toolkits.held
  render_record_pip /opt/tools/gfx/bin/python py360convert MIT
  render_record_pip /opt/tools/gfx/bin/python skia-pathops BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python picosvg Apache-2.0
  render_record_pip /opt/tools/gfx/bin/python absl-py Apache-2.0
  render_record_pip /opt/tools/gfx/bin/python pyoxipng MIT
  render_record_pip /opt/tools/gfx/bin/python svgpathtools MIT
  render_record_pip /opt/tools/gfx/bin/python svgwrite MIT
  render_record_pip /opt/tools/gfx/bin/python pyroomacoustics MIT
  render_record_pip /opt/tools/gfx/bin/python noisereduce MIT
  render_record_pip /opt/tools/gfx/bin/python tqdm "MPL-2.0 AND MIT"
  render_record_pip /opt/tools/gfx/bin/python joblib BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python cloudpickle BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python pillow-lut MIT
  render_record_pip /opt/tools/gfx/bin/python pmtiles BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python vtk BSD-3-Clause
  # Real robot models for the example packages' stand-ins (rbenv uses one when robot.json's stand_in.real names it and
  # its names and widths agree with the stand-in; otherwise the stand-in runs and the record says why). Each is a
  # directory of one repository at one commit, kept whole with its licence: /opt/tools/share/robot-models/<key>.
  # key, repository, commit, directory, licence, licence file, model file (- where no one file drops in).
  mkdir -p /opt/tools/share/robot-models /opt/tools/share/licenses/robot-models /tmp/robot-src
  while read -r key repo commit dir licence licence_file model; do
    [ -n "$key" ] || continue
    src="/tmp/robot-src/$(echo "$repo" | tr / _)-$commit"
    if [ ! -d "$src" ]; then
      mkdir -p "$src"
      curl -fsSL --retry 3 "https://codeload.github.com/$repo/tar.gz/$commit" | tar -xz -C "$src" --strip-components=1 \
        || render_fail "robot models: $repo at $commit did not download"
    fi
    [ -d "$src/$dir" ] && [ -f "$src/$licence_file" ] || render_fail "robot models: $repo has no $dir or no $licence_file"
    cp -R "$src/$dir" "/opt/tools/share/robot-models/$key"
    cp "$src/$licence_file" "/opt/tools/share/licenses/robot-models/$key.LICENSE"
    alone=none
    if [ "$model" != "-" ]; then
      # Alone, outside a package scene: a model whose meshes sit in a sibling directory compiles only in a scene, so
      # this is recorded, not required. rbenv decides again for each package, and falls back to the stand-in.
      alone=no
      /opt/tools/gfx/bin/python -I -c 'import sys, mujoco; mujoco.MjModel.from_xml_path(sys.argv[1])' \
        "/opt/tools/share/robot-models/$key/$model" >/dev/null 2>&1 && alone=yes
      echo "robot models: $key/$model compiles alone on MuJoCo ${MUJOCO_VERSION}: $alone"
    fi
    printf '{"model": "%s", "repository": "%s", "commit": "%s", "directory": "%s", "licence": "%s", "file": "%s", "compiles_alone": "%s"}\n' \
      "$key" "$repo" "$commit" "$dir" "$licence" "$model" "$alone" > "/opt/tools/share/robot-models/$key/SOURCE.json"
  done <<'ROBOT_MODELS'
franka_emika_panda google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a franka_emika_panda Apache-2.0 franka_emika_panda/LICENSE panda.xml
aloha google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a aloha BSD-3-Clause aloha/LICENSE aloha.xml
trossen_wx250s google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a trossen_wx250s BSD-3-Clause trossen_wx250s/LICENSE wx250s.xml
hello_robot_stretch_3 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a hello_robot_stretch_3 Apache-2.0 hello_robot_stretch_3/LICENSE stretch.xml
unitree_h1 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a unitree_h1 BSD-3-Clause unitree_h1/LICENSE h1.xml
unitree_go1 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a unitree_go1 BSD-3-Clause unitree_go1/LICENSE go1.xml
unitree_g1 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a unitree_g1 BSD-3-Clause unitree_g1/LICENSE g1_with_hands.xml
universal_robots_ur5e google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a universal_robots_ur5e BSD-3-Clause universal_robots_ur5e/LICENSE ur5e.xml
robotiq_2f85 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a robotiq_2f85 BSD-2-Clause robotiq_2f85/LICENSE 2f85.xml
robotstudio_so101 google-deepmind/mujoco_menagerie c78175e250ba36b0c131b8886bdce64eb77bb22a robotstudio_so101 Apache-2.0 robotstudio_so101/LICENSE so101.xml
adroit_hand Farama-Foundation/Gymnasium-Robotics 600a0b425b5a8df64927c88feb9f8b36d9bfeeb6 gymnasium_robotics/envs/assets/adroit_hand MIT LICENSE -
playground_policies google-deepmind/mujoco_playground 34f0cd4029b05e2d9b724d6b413b8fe653dd7604 rss2025/mujoco_playground/experimental/sim2sim/onnx Apache-2.0 LICENSE -
nv_ant isaac-sim/IsaacGymEnvs aeed298638a1f7b5421b38f5f3cc2d1079b6d9c3 assets/mjcf BSD-3-Clause LICENSE.txt nv_ant.xml
myo_elbow MyoHub/myo_sim 5cd36ee4d823bced6cbd7c02424458ed0fefb2b2 myo_sim/models/legacy/elbow Apache-2.0 LICENSE myoelbow_1dof6muscles.xml
myo_models MyoHub/myo_sim 5cd36ee4d823bced6cbd7c02424458ed0fefb2b2 myo_sim/models Apache-2.0 LICENSE -
ROBOT_MODELS
  rm -rf /tmp/robot-src
  chmod -R a+rX /opt/tools/share/robot-models
  # Loaded as env.rollout loads them: worker/robot_model_proof.py puts the real Panda and UR5e in a package's scene, and each
  # must keep the integrator its file asks for and hold still at home (23 Dec 2026: the Panda swung 2.5 mm without it).
  ROBOT_PROOF="$(/opt/tools/gfx/bin/python -I /opt/render/render/worker/robot_model_proof.py 2>/tmp/robot-proof.err)" \
    || render_fail "a real robot model does not run as its file asks: $(tail -c 600 /tmp/robot-proof.err)"
  echo "$ROBOT_PROOF"; rm -f /tmp/robot-proof.err
  # One MuJoCo: no second simulator or renderer binding rides in with the assets.
  bad="$(uv pip freeze --python /opt/tools/gfx/bin/python | grep -Ei '^(mujoco-mjx|mujoco-python-viewer|dm-control|pybullet|numba|opencv-python)==' || true)"
  [ -z "$bad" ] || render_fail "the gfx venv holds a second simulator or robosuite's runtime: $bad"
  render_record_pip /opt/tools/gfx/bin/python pin BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python libpinocchio BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python coal BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python eigenpy BSD-2-Clause
  render_record_pip /opt/tools/gfx/bin/python cmeel-boost BSL-1.0
  render_record_pip /opt/tools/gfx/bin/python cmeel-urdfdom BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python cmeel-assimp BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python cmeel-octomap BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python cmeel-qhull Qhull
  render_record_pip /opt/tools/gfx/bin/python mink Apache-2.0
  render_record_pip /opt/tools/gfx/bin/python qpsolvers LGPL-3.0-or-later
  render_record_pip /opt/tools/gfx/bin/python daqp MIT
  render_record_pip /opt/tools/gfx/bin/python gymnasium MIT
  render_record_pip /opt/tools/gfx/bin/python yourdfpy MIT
  render_record_pip /opt/tools/gfx/bin/python lxml BSD-3-Clause
  render_record_pip /opt/tools/gfx/bin/python robosuite MIT

  # The tool venv: PySceneDetect and Roboflow's trackers with supervision on the venv's own opencv-contrib-python (they
  # ask for opencv-python, which would overwrite cv2; this is the one venv that holds OpenCV), mido, pysubs2 and
  # OpenTimelineIO. supervision goes without PyAV: PyPI's av wheel bundles an FFmpeg with x264, which this image carries
  # nowhere; only supervision's video readers import it. The other pins are the versions the ml venv already holds.
  light_hold /opt/tools/venv/bin/python /tmp/light/tools.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "scenedetect==${SCENEDETECT_VERSION}" "click==8.5.1" "platformdirs==4.14.8" "tqdm==4.70.1" "mido==${MIDO_VERSION}" "pysubs2==${PYSUBS2_VERSION}" "opentimelineio==${OPENTIMELINEIO_VERSION}" "trackers==${TRACKERS_VERSION}" "supervision==${SUPERVISION_VERSION}" "scipy==1.18.1" "rich==15.0.0" "markdown-it-py==4.3.0" "mdurl==0.1.2" "pygments==2.21.0" "requests==2.34.2" "charset-normalizer==3.5.2" "idna==3.20" "urllib3==2.8.0" "pyyaml==6.0.3" "defusedxml==0.7.1" "pydeprecate==0.15.0" "jsonargparse==4.53.0" "docstring-parser==0.18.0" "h5py==${H5PY_VERSION}" "pyarrow==${PYARROW_VERSION}"
  light_held /opt/tools/venv/bin/python /tmp/light/tools.held "scenedetect>opencv-python" "trackers>opencv-python>=4.8.0" "supervision>av>=14.2"
  render_record_pip /opt/tools/venv/bin/python scenedetect BSD-3-Clause
  render_record_pip /opt/tools/venv/bin/python mido MIT
  render_record_pip /opt/tools/venv/bin/python pysubs2 MIT
  render_record_pip /opt/tools/venv/bin/python opentimelineio Apache-2.0
  render_record_pip /opt/tools/venv/bin/python trackers Apache-2.0
  render_record_pip /opt/tools/venv/bin/python supervision MIT
  render_record_pip /opt/tools/venv/bin/python h5py BSD-3-Clause
  render_record_pip /opt/tools/venv/bin/python pyarrow Apache-2.0
  # yt-dlp and its challenge scripts (its other extras are optional: without them it reads YouTube with the standard library and merges with the
  # tool FFmpeg the op names), for media.fetch; --no-deps, so nothing the venv holds moves.
  UV_EXCLUDE_NEWER="$YTDLP_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "yt-dlp==${YTDLP_VERSION}" "yt-dlp-ejs==${YTDLP_EJS_VERSION}"
  render_record_pip /opt/tools/venv/bin/python yt-dlp Unlicense
  render_record_pip /opt/tools/venv/bin/python yt-dlp-ejs Unlicense

  # Real2Sim's set in the tool venv (pins at the top), with --no-deps. The three requirements left unmet are Open3D's
  # Jupyter widget and its command-line argument reader, which no import of the package reaches. Open3D's library loads
  # libGL and libEGL (it links its viewer in; nothing opens a window) and on arm64 libgfortran: the hosted amd64 image
  # holds the first two already, Ubuntu's arm64 minimal image none of them (a t2a, 10 Dec 2026: ImportError
  # libgfortran.so.5, then libGL.so.1). The amd64 open3d-cpu wheel also links libusb-1.0 (its RealSense reader), which the
  # open image lacks (render-box#26's amd64 Docker door, 11 Dec 2026: libusb-1.0.so.0 => not found). ldd's answer is
  # captured, as the 3D group checks MVE: a grep -q cut short under pipefail reads as a pass.
  light_hold /opt/tools/venv/bin/python /tmp/light/r2s.held
  UV_EXCLUDE_NEWER="$REALSIM_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "scikit-image==${SKIMAGE_VERSION}" "networkx==3.6" "imageio==2.38.2" "tifffile==2025.12.12" "lazy-loader==0.4" "openexr==${OPENEXR_VERSION}" "plotly==7.2.0" "narwhals==2.31.0" "dash==4.5.2" "flask==3.1.3" "werkzeug==3.1.9" "jinja2==3.1.6" "markupsafe==3.0.4" "itsdangerous==2.2.0" "blinker==1.9.0" "importlib-metadata==10.2.0" "zipp==4.1.2" "retrying==1.4.2" "nest-asyncio==1.6.0" "comm==0.2.3" "janus==2.1.1" "lazy-importer==0.1.0" "pydantic==2.14.4" "pydantic-core==2.50.5" "annotated-types==0.8.0" "typing-inspection==0.4.5" "typing-extensions==4.16.0" "setuptools==84.2.1"
  if [ "$RENDER_ARCH" = amd64 ]; then
    UV_EXCLUDE_NEWER="$REALSIM_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "open3d-cpu==${OPEN3D_VERSION}"
    R2S_OPEN3D=open3d-cpu R2S_APT="libgl1 libegl1 libusb-1.0-0"
  else
    UV_EXCLUDE_NEWER="$REALSIM_PIN_TIME" uv pip install --python /opt/tools/venv/bin/python --no-deps "open3d==${OPEN3D_VERSION}"
    R2S_OPEN3D=open3d R2S_APT="libgl1 libegl1 libgfortran5"
  fi
  light_held /opt/tools/venv/bin/python /tmp/light/r2s.held "${R2S_OPEN3D}>configargparse" "${R2S_OPEN3D}>ipywidgets>=8.0.4" "${R2S_OPEN3D}>nbformat>=5.7.0" "scenedetect>opencv-python" "trackers>opencv-python>=4.8.0" "supervision>av>=14.2"
  apt_install $R2S_APT
  r2s_missing="$(ldd /opt/tools/venv/lib/python3.12/site-packages/open3d/pybind.cpython-312-*-linux-gnu.so | grep 'not found' || true)"
  [ -z "$r2s_missing" ] || render_fail "Open3D's library misses a library: $(head -n 3 <<<"$r2s_missing")"
  render_record_pip /opt/tools/venv/bin/python "$R2S_OPEN3D" MIT
  render_record_pip /opt/tools/venv/bin/python scikit-image BSD-3-Clause
  render_record_pip /opt/tools/venv/bin/python openexr BSD-3-Clause
  render_record_pip /opt/tools/venv/bin/python plotly MIT
  render_record_pip /opt/tools/venv/bin/python dash MIT

  # The ml venv: librosa and beat_this with torchaudio's CPU wheel.
  mkdir -p /tmp/wheels
  light_fetch "https://download.pytorch.org/whl/cpu/${TORCHAUDIO_WHEEL/+/%2B}" "/tmp/wheels/$TORCHAUDIO_WHEEL" "$TORCHAUDIO_BYTES" "$TORCHAUDIO_SHA256"
  light_hold /opt/tools/ml/bin/python /tmp/light/ml.held
  UV_EXCLUDE_NEWER="$LIGHT_PIN_TIME" uv pip install --python /opt/tools/ml/bin/python --no-deps "/tmp/wheels/$TORCHAUDIO_WHEEL" "librosa==${LIBROSA_VERSION}" "cffi==2.1.1" "cloudpickle==3.1.3" "decorator==5.3.2" "joblib==1.6.0" "msgpack==1.2.4" "narwhals==2.29.0" "pycparser==3.12" "scikit-learn==1.9.1" "soundfile==0.14.0" "soxr==1.1.0" "threadpoolctl==3.8.0" "beat-this==${BEAT_THIS_VERSION}" "einops==0.8.2" "rotary-embedding-torch==0.9.2"
  rm -rf /tmp/wheels
  light_held /opt/tools/ml/bin/python /tmp/light/ml.held
  [ "$(/opt/tools/ml/bin/python -c 'import torch; print(torch.__version__)')" = "${TORCH_VERSION}+cpu" ] || render_fail "the light set moved the ml venv's torch"
  [ "$(/opt/tools/ml/bin/python -c 'import importlib.metadata as m; print(m.version("torchaudio"))')" = "${TORCHAUDIO_VERSION}+cpu" ] || render_fail "the ml venv's torchaudio is not ${TORCHAUDIO_VERSION}+cpu"
  # Wave two's python_media group puts pretty_midi in the ml venv (a resumed builder already holds it there), and its
  # own check keeps the GPL SoundFont and pyfluidsynth out; everywhere else none of the three may be installed.
  for py in /opt/tools/venv/bin/python /opt/tools/gfx/bin/python /opt/tools/ml/bin/python /opt/tools/manim/bin/python; do
    banned='pyfluidsynth|pretty[-_]midi|madmom'
    [ "$py" != /opt/tools/ml/bin/python ] || banned='pyfluidsynth|madmom'
    ! uv pip freeze --python "$py" | grep -Ei "^($banned)==" >/dev/null || render_fail "$py holds one of $banned"
  done
  render_record_pip /opt/tools/ml/bin/python librosa ISC
  if [ -d /opt/tools/models/lavasr/enhancer_v2 ]; then
    /opt/tools/ml/bin/python -c 'from LavaSR.model import LavaEnhance2; LavaEnhance2("/opt/tools/models/lavasr", "cpu")' \
      || render_fail "LavaSR does not load its baked weights"
  fi
  render_record_pip /opt/tools/ml/bin/python scikit-learn BSD-3-Clause
  render_record_pip /opt/tools/ml/bin/python soundfile BSD-3-Clause
  render_record_pip /opt/tools/ml/bin/python soxr LGPL-2.1-or-later
  render_record_pip /opt/tools/ml/bin/python beat-this MIT
  render_record_pip /opt/tools/ml/bin/python torchaudio BSD-2-Clause

  # glTF Transform with the image's Node.js; the tree must be the measured one, package by package. The prefix starts
  # empty: npm run again over its own package-lock.json adds sharp's musl packages, which a fresh resolve leaves out.
  rm -rf /opt/tools/gltf
  npm_config_before="$LIGHT_PIN_TIME" npm install --prefix /opt/tools/gltf "@gltf-transform/cli@${GLTF_TRANSFORM_VERSION}" --omit=dev --no-audit --no-fund
  [ -x /opt/tools/gltf/node_modules/.bin/gltf-transform ] || render_fail "@gltf-transform/cli installed no gltf-transform"
  # sharp's WebAssembly build compiles libvips (LGPL-3.0) statically into one module. On Linux sharp loads the native
  # @img/sharp-linux-* addon with the separate libvips-cpp shared library instead, so the wasm package is removed and
  # the tree below must not hold it.
  rm -rf /opt/tools/gltf/node_modules/@img/sharp-wasm32
  [ -z "$(find /opt/tools/gltf -name '*.wasm' -path '*sharp*' -print -quit)" ] || render_fail "a sharp WebAssembly module (static libvips) is still in /opt/tools/gltf"
  python3 -I - /opt/tools/gltf/node_modules "$LIGHT/open/gltf-transform-tree.txt" "$RENDER_NODE_ARCH" <<'PY' || render_fail "the glTF Transform tree is not images/open/gltf-transform-tree.txt"
import json, os, sys
root, listing, arch = sys.argv[1:4]
want = {line.split()[0].replace("{arch}", arch) for line in open(listing) if line.strip() and not line.startswith("#")}
got = set()
for here, _dirs, files in os.walk(root):
    parent = os.path.dirname(here)
    if "package.json" in files and (os.path.basename(parent) == "node_modules"
                                    or (os.path.basename(parent).startswith("@") and os.path.basename(os.path.dirname(parent)) == "node_modules")):
        doc = json.load(open(os.path.join(here, "package.json")))
        if doc.get("name") and doc.get("version"):
            got.add(f"{doc['name']}@{doc['version']}")
if got != want:
    sys.exit(f"installed but not listed: {sorted(got - want)}; listed but not installed: {sorted(want - got)}")
print(f"glTF Transform: {len(got)} packages, as listed")
PY
  printf '#!/bin/sh\nexec /opt/tools/gltf/node_modules/.bin/gltf-transform "$@"\n' > /opt/tools/bin/gltf-transform
  chmod 755 /opt/tools/bin/gltf-transform
  GLTF=/opt/tools/gltf/node_modules
  render_record_binary gltf-transform "$GLTF_TRANSFORM_VERSION" MIT "npm:@gltf-transform/cli@${GLTF_TRANSFORM_VERSION}" "$GLTF/@gltf-transform/cli/package.json"
  # name=npm package:SPDX; sharp loads libvips from its own @img package at run time (LGPL-3.0, dynamically linked).
  for row in meshoptimizer=meshoptimizer:MIT draco3dgltf=draco3dgltf:Apache-2.0 gltf-validator=gltf-validator:Apache-2.0 \
             sharp=sharp:Apache-2.0 "sharp-libvips=@img/sharp-libvips-linux-${RENDER_NODE_ARCH}:LGPL-3.0-or-later"; do
    name="${row%%=*}" pkg="${row#*=}"; pkg="${pkg%%:*}"
    render_record_binary "$name" "$(jq -r .version "$GLTF/$pkg/package.json")" "${row##*:}" "npm:$pkg (a dependency of @gltf-transform/cli@${GLTF_TRANSFORM_VERSION})" "$GLTF/$pkg/package.json"
  done

  # ntsc-rs, the analogue-signal simulator, amd64 only: its command line program and the GStreamer it loads.
  if [ "$RENDER_ARCH" = amd64 ]; then
    # gst-libav (FFmpeg's decoders for H.264 input) only where the image's FFmpeg is Ubuntu's: it depends on libavcodec60,
    # which brings x264 and x265, and the open image carries no H.264 or HEVC encoder (its ntsc-rs reads VP9, AV1 and the rest).
    GST_APT="gstreamer1.0-plugins-base gstreamer1.0-plugins-good"
    [ "$RENDER_FFMPEG" != apt ] || GST_APT+=" gstreamer1.0-libav"
    # shellcheck disable=SC2086  # one package name per word
    apt_install $GST_APT
    light_fetch "$NTSC_RS_URL" /tmp/ntsc-rs.zip "$NTSC_RS_BYTES" "$NTSC_RS_SHA256"
    python3 -I -m zipfile -e /tmp/ntsc-rs.zip /tmp/ntsc-rs
    [ -f /tmp/ntsc-rs/ntsc-rs-linux-standalone/ntsc-rs-cli ] || render_fail "the ntsc-rs ${NTSC_RS_VERSION} zip has no ntsc-rs-linux-standalone/ntsc-rs-cli"
    install -m 755 /tmp/ntsc-rs/ntsc-rs-linux-standalone/ntsc-rs-cli /opt/tools/bin/ntsc-rs-cli
    rm -rf /tmp/ntsc-rs /tmp/ntsc-rs.zip
    /opt/tools/bin/ntsc-rs-cli --help > /tmp/light/ntsc-rs-help.txt 2>&1 || render_fail "ntsc-rs-cli does not start: $(head -c 300 /tmp/light/ntsc-rs-help.txt)"
    render_record_binary ntsc-rs "$NTSC_RS_VERSION" GPL-3.0-only "$NTSC_RS_URL" /opt/tools/bin/ntsc-rs-cli
    render_record_binary gstreamer "$(dpkg-query -W -f='${Version}' libgstreamer1.0-0)" LGPL-2.1-or-later "apt:$GST_APT" /usr/lib/x86_64-linux-gnu/libgstreamer-1.0.so.0
  fi

  # Rhubarb Lip Sync, the release tree (its res/ folder beside the executable), amd64 only.
  if [ "$RENDER_ARCH" = amd64 ]; then
    light_fetch "$RHUBARB_URL" /tmp/rhubarb.zip "$RHUBARB_BYTES" "$RHUBARB_SHA256"
    python3 -I -m zipfile -e /tmp/rhubarb.zip /tmp/rhubarb
    [ -f "/tmp/rhubarb/Rhubarb-Lip-Sync-${RHUBARB_VERSION}-Linux/rhubarb" ] && [ -f "/tmp/rhubarb/Rhubarb-Lip-Sync-${RHUBARB_VERSION}-Linux/LICENSE.md" ] \
      || render_fail "the Rhubarb ${RHUBARB_VERSION} zip has no Rhubarb-Lip-Sync-${RHUBARB_VERSION}-Linux/rhubarb or LICENSE.md"
    rm -rf /opt/tools/rhubarb
    mv "/tmp/rhubarb/Rhubarb-Lip-Sync-${RHUBARB_VERSION}-Linux" /opt/tools/rhubarb
    chmod 755 /opt/tools/rhubarb/rhubarb
    rm -rf /tmp/rhubarb /tmp/rhubarb.zip
    printf '#!/bin/sh\nexec /opt/tools/rhubarb/rhubarb "$@"\n' > /opt/tools/bin/rhubarb
    chmod 755 /opt/tools/bin/rhubarb
    /opt/tools/bin/rhubarb --version > /tmp/light/rhubarb-version.txt 2>&1 || render_fail "rhubarb does not start: $(head -c 300 /tmp/light/rhubarb-version.txt)"
    grep -q "$RHUBARB_VERSION" /tmp/light/rhubarb-version.txt || render_fail "rhubarb reports $(head -n 1 /tmp/light/rhubarb-version.txt)"
    render_record_binary rhubarb "$RHUBARB_VERSION" MIT "$RHUBARB_URL" /opt/tools/rhubarb/rhubarb
  else
    echo "no Rhubarb Lip Sync on $RENDER_ARCH: release ${RHUBARB_VERSION} has no Linux arm64 asset"
  fi

  # libvmaf's vmaf executable (the image's FFmpeg has no libvmaf filter).
  light_fetch "$VMAF_URL" /tmp/vmaf.zip "$VMAF_BYTES" "$VMAF_SHA256"
  python3 -I -m zipfile -e /tmp/vmaf.zip /tmp/vmaf
  [ -f /tmp/vmaf/vmaf ] || render_fail "the vmaf ${VMAF_VERSION} zip has no vmaf"
  install -m 755 /tmp/vmaf/vmaf /opt/tools/bin/vmaf
  rm -rf /tmp/vmaf /tmp/vmaf.zip
  /opt/tools/bin/vmaf --version > /tmp/light/vmaf-version.txt 2>&1 || render_fail "vmaf does not start: $(head -c 300 /tmp/light/vmaf-version.txt)"
  render_record_binary vmaf "$VMAF_VERSION" BSD-2-Clause-Patent "$VMAF_URL" /opt/tools/bin/vmaf

  # FluidSynth, as its own program only, with MuseScore General installed first: it then satisfies libfluidsynth3's
  # soundfont dependency (timgm6mb-soundfont | sf3-soundfont-gm), so apt never picks TimGM6mb (GPL-2.0).
  apt_install musescore-general-soundfont
  apt_install fluidsynth
  if dpkg-query -W -f='${Status}' timgm6mb-soundfont 2>/dev/null | grep 'install ok installed' >/dev/null; then
    render_fail "timgm6mb-soundfont (GPL-2.0) is installed: the light set carries MuseScore General only"
  fi
  [ -s "$LIGHT_SOUNDFONT" ] || render_fail "musescore-general-soundfont installed no $LIGHT_SOUNDFONT"
  fluidsynth --version > /tmp/light/fluidsynth-version.txt 2>&1 || render_fail "fluidsynth does not start: $(head -c 300 /tmp/light/fluidsynth-version.txt)"
  # The program as shipped is linked with libreadline8t64 through libfluidsynth3, so its licence is recorded with GPL-3.0.
  render_record_binary fluidsynth "$(dpkg-query -W -f='${Version}' fluidsynth)" "LGPL-2.1-or-later AND GPL-3.0-or-later" "apt:fluidsynth" /usr/bin/fluidsynth
  render_record_binary musescore-general-soundfont "$(dpkg-query -W -f='${Version}' musescore-general-soundfont)" MIT "apt:musescore-general-soundfont" "$LIGHT_SOUNDFONT"

  # Pure Data vanilla (BSD-3-Clause) for sound.patch: puredata-core alone, never the puredata metapackage (its GUI, Tcl
  # and extras). /usr/bin/puredata is the launcher of /usr/lib/puredata/bin/pd.
  apt_install puredata-core
  [ -x /usr/bin/puredata ] || render_fail "puredata-core installed no /usr/bin/puredata"
  /usr/bin/puredata -version > /tmp/light/pd-version.txt 2>&1 || true
  grep -q 'Pd-' /tmp/light/pd-version.txt || render_fail "puredata does not report a version: $(head -c 300 /tmp/light/pd-version.txt)"
  render_record_binary pd "$(dpkg-query -W -f='${Version}' puredata-core)" BSD-3-Clause "apt:puredata-core" /usr/lib/puredata/bin/pd

  # sfizz_render for music.render's lib: instruments, static, with JACK, LV2, VST, Pd, sndfile, tests and demos off. The
  # tarball's bundled code is permissive (licenses/sfizz/NOTICE.txt); its wavpack xmms plugin (GPL-2.0) is not built.
  light_fetch "$SFIZZ_URL" /tmp/sfizz.tgz "$SFIZZ_BYTES" "$SFIZZ_SHA256"
  tar -xzf /tmp/sfizz.tgz -C /tmp
  cmake -S "/tmp/sfizz-$SFIZZ_VERSION" -B /tmp/sfizz-build -DCMAKE_BUILD_TYPE=Release -DSFIZZ_JACK=OFF -DSFIZZ_RENDER=ON \
        -DSFIZZ_LV2=OFF -DSFIZZ_LV2_UI=OFF -DSFIZZ_VST=OFF -DSFIZZ_AU=OFF -DSFIZZ_PUREDATA=OFF -DSFIZZ_USE_SNDFILE=OFF \
        -DSFIZZ_TESTS=OFF -DSFIZZ_DEMOS=OFF -DSFIZZ_DEVTOOLS=OFF -DSFIZZ_BENCHMARKS=OFF -DSFIZZ_SHARED=OFF -DENABLE_LTO=OFF \
    > /tmp/light/sfizz-cmake.log 2>&1 || render_fail "sfizz's cmake failed: $(tail -c 600 /tmp/light/sfizz-cmake.log)"
  cmake --build /tmp/sfizz-build -j"$(nproc)" --target sfizz_render > /tmp/light/sfizz-build.log 2>&1 \
    || render_fail "sfizz_render did not build: $(tail -c 600 /tmp/light/sfizz-build.log)"
  SFIZZ_BIN="$(find /tmp/sfizz-build -type f -name sfizz_render -perm -u+x | sed -n 1p)"
  [ -n "$SFIZZ_BIN" ] || render_fail "the sfizz build made no sfizz_render"
  install -m 755 "$SFIZZ_BIN" /opt/tools/bin/sfizz_render
  /opt/tools/bin/sfizz_render --help > /tmp/light/sfizz-help.txt 2>&1 || true
  grep -qi -- '--sfz' /tmp/light/sfizz-help.txt || render_fail "sfizz_render does not start: $(head -c 300 /tmp/light/sfizz-help.txt)"
  mkdir -p /opt/tools/share/licenses/sfizz/bundled
  ( cd "/tmp/sfizz-$SFIZZ_VERSION" && find . -path ./external/st_audiofile/thirdparty/wavpack/xmms -prune -o -type f \
      \( -iname 'LICENSE*' -o -iname 'COPYING*' \) -print | while read -r f; do
        dest="/opt/tools/share/licenses/sfizz/bundled/$(echo "${f#./}" | tr / _)"; install -m 644 "$f" "$dest"; done )
  rm -rf /tmp/sfizz.tgz "/tmp/sfizz-$SFIZZ_VERSION" /tmp/sfizz-build
  render_record_binary sfizz_render "$SFIZZ_VERSION" "BSD-2-Clause AND BSD-3-Clause AND Apache-2.0 AND MIT AND BSL-1.0 AND Zlib AND WTFPL" \
    "$SFIZZ_URL" /opt/tools/bin/sfizz_render

  # Surge XT's surgepy for music.render's surge: instruments (GPL-3.0): common.sh's render_stage_surge, or taken prebuilt
  # at its key. It runs only as its own program (worker/surge_xt_render.py, with /opt/tools/surge on PYTHONPATH); nothing
  # else imports it. The build's headers (python3-dev, and the X11, FreeType and ALSA ones JUCE's juceaide helper compiles
  # against) and what they brought are purged after the row: the module links no libpython.
  if ! render_stage_take surge; then
    dpkg-query -W -f='${Package}\n' | LC_ALL=C sort > /tmp/light/apt-before-surge.txt
    apt_install $RENDER_STAGE_APT_surge
    render_stage_surge
    SURGE_ADDED="$(dpkg-query -W -f='${Package}\n' | LC_ALL=C sort | comm -13 /tmp/light/apt-before-surge.txt - | tr '\n' ' ')"
    # shellcheck disable=SC2086
    [ -z "${SURGE_ADDED// /}" ] || apt-get purge -y $SURGE_ADDED > /dev/null || render_fail "could not purge Surge XT's build packages: $SURGE_ADDED"
  fi
  SURGEPY="$(find /opt/tools/surge/surgepy -maxdepth 1 -name '_surgepy.cpython-312-*.so' | sed -n 1p)"
  [ -n "$SURGEPY" ] || render_fail "no cp312 _surgepy module in /opt/tools/surge/surgepy"
  SURGE_LDD="$(ldd "$SURGEPY")"   # captured: a grep -q cut short under pipefail reads as a pass
  ! grep 'not found' <<<"$SURGE_LDD" || render_fail "surgepy misses a library: $(grep 'not found' <<<"$SURGE_LDD" | tr -s ' \t\n' ' ')"
  ! grep 'libpython' <<<"$SURGE_LDD" || render_fail "surgepy links a libpython: the image's CPython must load it as a module"
  # The interpreter music.render starts it with (python.vision, -s, the module's folder on PYTHONPATH): the init patch
  # sounds for a held note.
  surge_ok=1
  PYTHONPATH=/opt/tools/surge /opt/tools/venv/bin/python -s - > /tmp/light/surge-check.txt 2>&1 <<'PY' || surge_ok=0
import surgepy
s = surgepy.createSurge(48000)
s.playNote(0, 60, 100, 0)
peak = 0.0
for _ in range(200):
    s.process()
    peak = max(peak, float(abs(s.getOutput()).max()))
assert peak > 1e-3, f"the init patch made no sound: peak {peak}"
print(f"surgepy {surgepy.getVersion()}: block {s.getBlockSize()}, peak {peak:.3f}")
PY
  [ "$surge_ok" = 1 ] || render_fail "surgepy does not run: $(tail -c 600 /tmp/light/surge-check.txt)"
  cat /tmp/light/surge-check.txt
  render_record_binary surgepy 1.3.4 GPL-3.0-or-later "git+https://github.com/surge-synthesizer/surge@${SURGE_COMMIT}" "$SURGEPY"

  # SADIE II's KEMAR set for sound.spatial's hrtf sadie_kemar, one file at /opt/tools/hrtf/sadie_d2_48k.sofa.
  light_fetch "$SADIE_URL" /tmp/sadie-d2.zip "$SADIE_BYTES" "$SADIE_SHA256"
  mkdir -p /opt/tools/hrtf
  python3 -I -c 'import shutil, sys, zipfile
with zipfile.ZipFile(sys.argv[1]) as z, z.open(sys.argv[2]) as src, open(sys.argv[3], "wb") as dst:
    shutil.copyfileobj(src, dst)' /tmp/sadie-d2.zip "$SADIE_MEMBER" /opt/tools/hrtf/sadie_d2_48k.sofa \
    || render_fail "D2_HRIR_SOFA.zip has no $SADIE_MEMBER"
  echo "$SADIE_MEMBER_SHA256  /opt/tools/hrtf/sadie_d2_48k.sofa" | sha256sum -c --strict --quiet - \
    || render_fail "$SADIE_MEMBER is not the pinned file (sha256 $SADIE_MEMBER_SHA256)"
  rm -f /tmp/sadie-d2.zip
  chmod -R a+rX /opt/tools/hrtf
  render_record_weight sadie-ii-d2-48k "zenodo 12092466" Apache-2.0 "$SADIE_URL" /opt/tools/hrtf/sadie_d2_48k.sofa

  # VCSL's twelve instruments for lib:<name>: /opt/tools/instruments/<name>/<name>.sfz with its samples below it, at the
  # paths the .sfz names, so they resolve unchanged. Each file by size and sha256 (licenses/vcsl/FILES.tsv).
  mkdir -p /opt/tools/instruments
  python3 -I - "$LIGHT/licenses/vcsl/FILES.tsv" "$VCSL_COMMIT" > /tmp/vcsl.fetch <<'VCSL'
import sys, urllib.parse
for line in open(sys.argv[1], encoding="utf-8"):
    if line.startswith("#") or not line.strip():
        continue
    dest, size, sha, src = line.rstrip("\n").split("\t")
    print("\t".join((f"https://raw.githubusercontent.com/sgossner/VCSL/{sys.argv[2]}/{urllib.parse.quote(src)}", dest, size, sha)))
VCSL
  while IFS=$'\t' read -r url dest size sha; do
    mkdir -p "$(dirname "/opt/tools/instruments/$dest")"
    light_fetch "$url" "/opt/tools/instruments/$dest" "$size" "$sha"
  done < /tmp/vcsl.fetch
  [ "$(find /opt/tools/instruments -name '*.sfz' | wc -l)" = 12 ] || render_fail "VCSL: not twelve instruments under /opt/tools/instruments"
  rm -f /tmp/vcsl.fetch
  render_record_weight vcsl-instruments "v1.2.2-RC" CC0-1.0 "https://github.com/sgossner/VCSL/tree/$VCSL_COMMIT" "$LIGHT/licenses/vcsl/FILES.tsv"

  # The weights: MediaPipe's pose and hand bundles beside the face landmarker, Depth Anything V2 Small, YuNet and SFace,
  # and beat_this's two checkpoints (also where beat_this looks for them by short name, in the worker's HOME).
  for entry in $MEDIAPIPE_TASKS; do
    path="${entry%%:*}"; sha="${entry##*:}"; bytes="${entry#*:}"; bytes="${bytes%%:*}"; file="${path##*/}"
    light_fetch "https://storage.googleapis.com/mediapipe-models/$path" "/opt/tools/models/$file" "$bytes" "$sha"
    render_record_weight "$file" float16/1 Apache-2.0 "https://storage.googleapis.com/mediapipe-models/$path" "/opt/tools/models/$file"
  done
  mkdir -p /opt/tools/models/depth-anything-v2-small /opt/tools/models/opencv-zoo/face_detection_yunet \
           /opt/tools/models/opencv-zoo/face_recognition_sface /opt/tools/models/beat_this /work/home/.cache/torch/hub/checkpoints
  hf_model "$DEPTH_REPO" "$DEPTH_REVISION" /opt/tools/models/depth-anything-v2-small "$DEPTH_FILES"
  render_record_weight depth-anything-v2-small "$DEPTH_REVISION" Apache-2.0 "https://huggingface.co/$DEPTH_REPO" /opt/tools/models/depth-anything-v2-small/model.safetensors
  hf_model "$YUNET_REPO" "$YUNET_REVISION" /opt/tools/models/opencv-zoo/face_detection_yunet "$YUNET_FILES"
  hf_model "$SFACE_REPO" "$SFACE_REVISION" /opt/tools/models/opencv-zoo/face_recognition_sface "$SFACE_FILES"
  render_record_weight yunet-2023mar "$YUNET_REVISION" MIT "https://huggingface.co/$YUNET_REPO/resolve/$YUNET_REVISION/face_detection_yunet_2023mar.onnx" \
    /opt/tools/models/opencv-zoo/face_detection_yunet/face_detection_yunet_2023mar.onnx
  render_record_weight sface-2021dec "$SFACE_REVISION" Apache-2.0 "https://huggingface.co/$SFACE_REPO/resolve/$SFACE_REVISION/face_recognition_sface_2021dec.onnx" \
    /opt/tools/models/opencv-zoo/face_recognition_sface/face_recognition_sface_2021dec.onnx
  for entry in $BEAT_THIS_WEIGHTS; do
    file="${entry%%:*}"; sha="${entry##*:}"; bytes="${entry#*:}"; bytes="${bytes%%:*}"
    light_fetch "$BEAT_THIS_WEIGHTS_URL/$file" "/opt/tools/models/beat_this/beat_this-$file" "$bytes" "$sha"
    ln -sf "/opt/tools/models/beat_this/beat_this-$file" "/work/home/.cache/torch/hub/checkpoints/beat_this-$file"
    render_record_weight "beat_this-${file%.ckpt}" "$BEAT_THIS_VERSION" MIT "$BEAT_THIS_WEIGHTS_URL/$file" "/opt/tools/models/beat_this/beat_this-$file"
  done

  if [ "$RENDER_WAVE2" = 1 ]; then
    for group in $WAVE2_GROUPS; do . "$LIGHT/open/wave2/$group.sh"; "wave2_${group}_install"; done
  fi

  # Nothing may load libfluidsynth (it links GNU readline, GPL-3.0) into another process.
  LINKED="$(find /opt/tools /opt/render -type f \( -name '*.so' -o -name '*.so.*' -o -name '*.node' \) -exec grep -l 'libfluidsynth\.so' {} + 2>/dev/null || true)"
  [ -z "$LINKED" ] || render_fail "these files name libfluidsynth, which the image allows only as the fluidsynth program: $LINKED"

  # No wheel or npm package may bring an H.264/HEVC encoder or a GPL-configured FFmpeg: the dpkg gate above sees apt
  # packages only. x264's and x265's own banner and entry points mark them, statically linked or not; an FFmpeg
  # library keeps its configure line as a string. An image with Ubuntu's own FFmpeg carries x264 on purpose.
  if [ "$RENDER_FFMPEG" = source ]; then
  ENC_ROOTS="/opt/tools/venv /opt/tools/gfx /opt/tools/ml /opt/tools/manim /opt/tools/gltf"
  [ ! -d /opt/tools/cad ] || ENC_ROOTS+=" /opt/tools/cad"
  [ ! -d /opt/tools/gmsh ] || ENC_ROOTS+=" /opt/tools/gmsh"
  [ "$RENDER_WAVE2" = 0 ] || ENC_ROOTS+=" /opt/tools/vendor /opt/tools/svgo /opt/tools/vex /opt/tools/chirp /opt/tools/mlt /opt/tools/imagemagick /opt/tools/gltfpack /opt/tools/kiln /opt/tools/mve"
  # shellcheck disable=SC2086  # one folder per word
  ENC="$(find $ENC_ROOTS -type f \( -name '*.so' -o -name '*.so.*' -o -name '*.node' \) \
           -exec grep -alE 'H\.264/MPEG-4 AVC codec - Copy|x264_encoder_open|x265_encoder_open|x265_api_get' {} + 2>/dev/null || true)"
  [ -z "$ENC" ] || render_fail "these packaged libraries carry x264 or x265: $ENC"
  # shellcheck disable=SC2086
  ENC="$(find $ENC_ROOTS -type f -name 'libavcodec*.so*' \
           -exec grep -alE -- '--enable-gpl|--enable-nonfree|--enable-libx264|--enable-libx265' {} + 2>/dev/null || true)"
  [ -z "$ENC" ] || render_fail "these packaged FFmpeg libraries are configured with GPL, nonfree, x264 or x265: $ENC"
  fi

  # Each tool's licence text and provenance note beside it, from images/licenses/ (an open bake has them, see below).
  WAVE2_LICENCES=""
  if [ "$RENDER_WAVE2" = 1 ]; then
    for group in $WAVE2_GROUPS; do
      case "$group" in
        python_media) WAVE2_LICENCES+=" vittrack:/opt/tools/models/opencv-zoo/object_tracking_vittrack lama:/opt/tools/models/lama
          pp-ocrv5:/opt/tools/models/pp-ocrv5 doctr-models:/opt/tools/models/doctr rf-detr:/opt/tools/models/rf-detr
          video-depth-anything-small:/opt/tools/models/video-depth-anything-small spkrec-ecapa-voxceleb:/opt/tools/models/spkrec-ecapa-voxceleb
          parakeet-tdt-0.6b-v3:/opt/tools/models/parakeet-tdt-0.6b-v3 uharfbuzz:/opt/tools/share/licenses/uharfbuzz" ;;
        web_libs) WAVE2_LICENCES+=" web-libs:/opt/tools/share/licenses/web-libs resvg-js:/opt/tools/share/licenses/resvg-js" ;;
        godot) WAVE2_LICENCES+=" godot:/opt/tools/godot" ;;
        cli_tools) WAVE2_LICENCES+=" godot:/opt/tools/godot shaka-packager:/opt/tools/share/licenses/shaka-packager mlt:/opt/tools/mlt/share/licenses/mlt
          imagemagick:/opt/tools/imagemagick/share/licenses/imagemagick supercollider-scsynth:/opt/tools/share/licenses/supercollider-scsynth" ;;
        threed) WAVE2_LICENCES+=" gltfpack:/opt/tools/gltfpack usd-core:/opt/tools/share/licenses/usd-core mve-texrecon:/opt/tools/mve/share/licenses
          kiln:/opt/tools/kiln/licenses" ;;
        *) render_fail "wave two has no group $group" ;;
      esac
    done
  fi
  for pair in thorvg:/opt/tools/share/licenses/thorvg gltf-transform:/opt/tools/share/licenses/gltf-transform \
              vmaf:/opt/tools/share/licenses/vmaf fluidsynth:/opt/tools/share/licenses/fluidsynth \
              puredata:/opt/tools/share/licenses/puredata sfizz:/opt/tools/share/licenses/sfizz vcsl:/opt/tools/instruments \
              surge:/opt/tools/surge/licenses sadie:/opt/tools/hrtf \
              mediapipe-models:/opt/tools/share/licenses/mediapipe-models \
              depth-anything-v2-small:/opt/tools/models/depth-anything-v2-small opencv-zoo:/opt/tools/models/opencv-zoo \
              beat-this:/opt/tools/models/beat_this rhubarb:/opt/tools/rhubarb ntsc-rs:/opt/tools/share/licenses/ntsc-rs \
              openimageio:/opt/tools/share/licenses/openimageio real2sim:/opt/tools/share/licenses/real2sim \
              robotics:/opt/tools/share/licenses/robotics $WAVE2_LICENCES; do
    name="${pair%%:*}" dest="${pair#*:}"
    [ "$name" != rhubarb ] || [ "$RENDER_ARCH" = amd64 ] || continue
    [ "$name" != ntsc-rs ] || [ "$RENDER_ARCH" = amd64 ] || continue
    [ -s "$LIGHT/licenses/$name/NOTICE.txt" ] || render_fail "images/licenses/$name/NOTICE.txt is missing"
    mkdir -p "$dest"
    install -m 644 "$LIGHT/licenses/$name"/* "$dest/"
  done
  for dir in face_detection_yunet face_recognition_sface; do
    [ -s "/opt/tools/models/opencv-zoo/$dir/LICENSE" ] || render_fail "opencv-zoo/$dir has no LICENSE"
  done
fi

if [ "$RENDER_SERVE" = 1 ]; then
  echo "== aiohttp for the engine's own server, render.serve (open)"
  # The wheel open.env pins, checked by its PyPI sha256; its dependencies resolve at common.sh's pin instant. It goes to
  # /opt/render/site, which python3 reads through one .pth file, and the installed files must be that wheel's.
  # Each architecture has its own wheel: AIOHTTP_{WHEEL,URL,SHA256}_{AMD64,ARM64} in carries.env.
  for key in WHEEL URL SHA256; do
    pin="AIOHTTP_${key}_${RENDER_ARCH^^}"
    [ -n "${!pin:-}" ] || render_fail "carries.env has no ${pin}"
    printf -v "AIOHTTP_${key}" '%s' "${!pin}"
  done
  curl -fsSL --retry 5 --retry-all-errors -o "/tmp/$AIOHTTP_WHEEL" "$AIOHTTP_URL"
  echo "$AIOHTTP_SHA256  /tmp/$AIOHTTP_WHEEL" | sha256sum -c --strict --quiet - || render_fail "aiohttp ${AIOHTTP_VERSION} is not the pinned wheel"
  uv pip install --python /usr/local/bin/python3 --target /opt/render/site "aiohttp==${AIOHTTP_VERSION}"
  python3 - "/tmp/$AIOHTTP_WHEEL" "$AIOHTTP_VERSION" <<'PY' || render_fail "the installed aiohttp is not the pinned wheel's files"
import base64, csv, hashlib, io, pathlib, sys, zipfile
wheel, version = sys.argv[1], sys.argv[2]
rows = csv.reader(io.StringIO(zipfile.ZipFile(wheel).read(f"aiohttp-{version}.dist-info/RECORD").decode()))
site, checked = pathlib.Path("/opt/render/site"), 0
for path, digest, _size in rows:
    if not digest.startswith("sha256="):
        continue
    got = base64.urlsafe_b64encode(hashlib.sha256((site / path).read_bytes()).digest()).rstrip(b"=").decode()
    assert got == digest[len("sha256="):], path
    checked += 1
assert checked > 10, checked
print(f"aiohttp {version}: {checked} files are the pinned wheel's")
PY
  echo /opt/render/site > "$(python3 -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')/render-serve.pth"
  rm -f "/tmp/$AIOHTTP_WHEEL"
  (cd /opt/render && python3 -c 'import aiohttp; from render import serve') || render_fail "render.serve does not import"
  render_record_pip /usr/local/bin/python3 aiohttp "Apache-2.0 AND MIT"
fi

echo "== wave3: v0.2.6 open toolpack"
WAVE3_SH="/opt/render/render/images/open/wave3/v026_tools.sh"
[ -f "$WAVE3_SH" ] || WAVE3_SH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/open/wave3/v026_tools.sh"
if [ -f "$WAVE3_SH" ]; then
  export PATH="/usr/local/bin:/root/.local/bin:/opt/tools/bin:$PATH"
  . "$WAVE3_SH"
  wave3_v026_install
fi

echo "== ownership"
chown -R root:root /opt/harness /opt/render /opt/tools
chmod -R a+rX /opt/harness /opt/render /opt/tools
chown -R agent:agent /work
chmod 755 /work

echo "== check as uid 1000 with the worker's HOME"
WAVE3_SH="/opt/render/render/images/open/wave3/v026_tools.sh"
[ -f "$WAVE3_SH" ] || WAVE3_SH="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/open/wave3/v026_tools.sh"
if [ -f "$WAVE3_SH" ]; then
  export PATH="/usr/local/bin:/root/.local/bin:/opt/tools/bin:$PATH"
  . "$WAVE3_SH"
  wave3_v026_check
fi
su agent -s /bin/bash -c ". /opt/tools/env.sh; HOME=/work/home \$HF --version" >/tmp/hf_agent_version 2>&1 || { cat /tmp/hf_agent_version >&2; echo "agent cannot run hyperframes" >&2; exit 1; }
su agent -s /bin/bash -c '/opt/tools/venv/bin/python - <<PY
import mediapipe, numpy, PIL
from mediapipe.tasks.python import BaseOptions, vision
opts = vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/face_landmarker.task"), output_face_blendshapes=True)
vision.FaceLandmarker.create_from_options(opts).close()
print("mediapipe", mediapipe.__version__)
PY' >/tmp/mp_version 2>/tmp/mp_err || { tail -n 5 /tmp/mp_err >&2; echo "face landmarker does not load" >&2; exit 1; }
# The heaviest process the image carries: the small model transcribing a tone, as uid 1000. bake.py sets it against the class.
ffmpeg -y -v error -f lavfi -i "sine=frequency=220:duration=3" -ar 16000 -ac 1 /tmp/tone.wav
chmod a+r /tmp/tone.wav
RSS_WHISPER="$(render_peak_rss_mib su agent -s /bin/bash -c ". /opt/tools/env.sh; /opt/tools/bin/whisper-cli -m \$VK_WHISPER_MODEL -f /tmp/tone.wav -nt")"
# A CPU Cycles frame of the factory scene at 4 samples, as blender.preview runs (CPU device, no GPU), as uid 1000.
# The open image holds no Blender until the person enables it.
RSS_BLENDER=0
if [ "$RENDER_TOOLS" = gpu-tools ]; then
mkdir -p /tmp/bsmoke && chmod 777 /tmp/bsmoke
cat > /tmp/bsmoke/run.sh <<EOF
#!/bin/bash
set -e
export HOME=/work/home TMPDIR=/work/tmp
cd /tmp/bsmoke
exec $BLENDER -b --factory-startup --disable-autoexec -noaudio --python-exit-code 3 -o /tmp/bsmoke/frame_#### \\
  --python /opt/render/render/worker/blender_scene.py -f 1 \\
  -- --compute cpu --patch '{"engine":"CYCLES","samples":4,"resolution_x":320,"resolution_y":180}'
EOF
chmod 755 /tmp/bsmoke/run.sh
RSS_BLENDER="$(render_peak_rss_mib su agent -s /bin/bash /tmp/bsmoke/run.sh)"
[ -s /tmp/bsmoke/frame_0001.png ] || render_fail "blender rendered no CPU Cycles frame"
# A world writer's render in a session reloads a changed file before it draws (10 Dec 2026): the session's own
# render_one, in this Blender, as worker/session_reload_check.py drives it.
su agent -s /bin/bash -c "cd /tmp/bsmoke && HOME=/work/home TMPDIR=/work/tmp $BLENDER -b --factory-startup --disable-autoexec -noaudio \
  --python-exit-code 3 --python /opt/render/render/worker/session_reload_check.py -- /tmp/bsmoke" >/tmp/bsmoke/reload.log 2>&1 \
  || { tail -n 20 /tmp/bsmoke/reload.log >&2; render_fail "a session render did not reload a changed file before it drew"; }
grep "^session reload" /tmp/bsmoke/reload.log
fi

echo "== the tool ops on fixtures"
# Every catalogue op once, as a worker runs it: the op table's own command for a call on fixture inputs, as uid 1000
# in a scratch folder with out/, the image's environment, HOME=/work/home. One that fails stops the bake.
rm -rf /tmp/toolsmoke && mkdir -p /tmp/toolsmoke && chmod 777 /tmp/toolsmoke   # a resumed row starts from no earlier fixtures
# The flavour's cases: the open image builds each command for what it carries (no GSAP, its own encoders), names its
# containers by its default codec, and leaves out the cases it cannot run (RENDER_SMOKE_SKIP). RENDER_SMOKE_FIRST (the GCE
# bake's risk list: ops whose cases no proven image ran) names the ops whose cases run first, so a new one fails early.
# RENDER_SMOKE_SKIP_MORE (a --matrix machine of the GCE bake) skips the ops other machines run.
# RENDER_SMOKE_RECORD_ONLY=1 (a GPU rehearsal only, which makes no image anyone boots) records the failed cases and goes
# on, so the GPU side's own steps run in the same attempt; every real bake stops on the first failed case.
jq -n --arg skip "$RENDER_SMOKE_SKIP ${RENDER_SMOKE_SKIP_MORE:-}" --arg video "$RENDER_FIXTURE_VIDEO" --arg gsap "$RENDER_GSAP" --arg ffmpeg "$RENDER_FFMPEG" \
  --argjson encoders "$FF_ENCODERS" --arg first "${RENDER_SMOKE_FIRST:-}" --arg record "${RENDER_SMOKE_RECORD_ONLY:-0}" \
  --argjson jobs "$(render_check_jobs)" \
  '{jobs: $jobs, skip: ($skip | split(" ") | map(select(length > 0))), fixture_video: $video, first: ($first | split(",") | map(select(length > 0))),
    record_only: ($record == "1"),
    carries: (if $ffmpeg == "apt" then null else {gsap: ($gsap == "1"), encoders: $encoders, openh264: false} end)}' \
  > /tmp/toolsmoke/flavour.json
chmod a+r /tmp/toolsmoke/flavour.json
cat > /tmp/toolsmoke/smoke.py <<'PY'
import hashlib, json, math, os, pathlib, re, shutil, struct, subprocess, sys, time, types, zipfile
sys.path.insert(0, "/opt/render")
from render import ops, protocol

ROOT = pathlib.Path("/tmp/toolsmoke")
FFMPEG = "/usr/bin/ffmpeg"
FLAVOUR = json.loads((ROOT / "flavour.json").read_text())
# Ops whose weights are in no image (images/weights/*.json name them): pulled on a machine's first call. The bake runs
# the cases of the sets it fetched for this smoke (SMOKE_WEIGHTS below); a live call proves the others once their set is
# mirrored (docs/weights-on-demand.md).
WEIGHTS_ROOT = os.environ.get("RENDER_WEIGHTS_DIR", "/opt/render/weights")
NEEDS_WEIGHTS = {op for m in sorted((pathlib.Path(ops.__file__).parent / "images" / "weights").rglob("*.json"))
                 if not os.path.isdir(os.path.join(WEIGHTS_ROOT, m.stem))
                 for op in json.loads(m.read_text()).get("operations", [])}
# The Real2Sim cases' room (robo-real2sim, 10 Dec 2026), drawn by the tool venv (NumPy, OpenCV, OpenEXR): a 0.4 m box on a
# floor from three cameras with known truth. r2s_cameras.json and r2s_points.ply are a camera solve at half the metric
# scale; r2s_geo_N.npz image.geometry's depth, off by 0, +2 and -2 per cent picture by picture; passes.json and depth_/object_id_
# blender.render's passes of a model whose box sits 3 cm farther back; r2s_box.ply a box mesh and r2s_box_ref.ply its
# surface turned 20 degrees and moved (0.1, -0.05) m; r2s_light_* two lights and an ambient alone and the reference lit
# by 0.7, 2.0 and 0.3 of them.
# video.tag_poses' card, drawn by the tool venv's OpenCV: tags 0 and 1 of DICT_APRILTAG_36h11, 120 px each with a white
# border, 200 px apart on a 640 x 480 white frame, the same in all 10 frames.
TAGS_FIXTURE = r'''import os, sys
import cv2
import numpy as np

out = os.path.join(sys.argv[1], "tagplate")
os.makedirs(out, exist_ok=True)
tags = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
card = np.full((480, 640), 255, np.uint8)
for tag, x in ((0, 140), (1, 380)):
    card[180:300, x:x + 120] = cv2.aruco.generateImageMarker(tags, tag, 120)
for k in range(10):
    cv2.imwrite(os.path.join(out, f"f{k:03d}.png"), cv2.cvtColor(card, cv2.COLOR_GRAY2BGR))
'''
R2S_FIXTURE = r'''import json, math, os, sys
import cv2
import numpy as np
import OpenEXR


def exr(path, img):
    key = "RGB" if img.ndim == 3 else "V"
    OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage},
                 {key: np.ascontiguousarray(img, np.float32)}).write(path)

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
W, H, F = 160, 120, 150.0
LO, HI = np.array([-0.2, 2.8, 0.0]), np.array([0.2, 3.2, 0.4])
SFM = 0.5                                  # the solve's world is half the metric one


def look(c, target):
    z = (target - c) / np.linalg.norm(target - c)
    x = np.cross(z, [0, 0, 1.0]); x /= np.linalg.norm(x)
    r = np.stack([x, np.cross(z, x), z])
    return np.hstack([r, (-r @ c)[:, None]])


def cast(w2c, lo, hi):
    """Depth along the view and whether the box was hit, for every pixel."""
    u, v = np.meshgrid(np.arange(W) + 0.5, np.arange(H) + 0.5)
    d = np.stack([(u - W / 2) / F, (v - H / 2) / F, np.ones_like(u)], -1) @ w2c[:, :3]
    c = -w2c[:, :3].T @ w2c[:, 3]
    with np.errstate(divide="ignore", invalid="ignore"):
        floor = np.where(d[..., 2] < 0, -c[2] / d[..., 2], np.inf)
        t1, t2 = (lo - c) / d, (hi - c) / d
        near = np.nanmax(np.minimum(t1, t2), -1); far = np.nanmin(np.maximum(t1, t2), -1)
    box = (far >= near) & (near > 0)
    depth = np.where(box & (near < floor), near, floor)
    return np.where(np.isfinite(depth), depth, 0.0), box & (near < floor)


centres = [np.array([1.2, 0.6, 1.1]), np.array([-1.0, 0.5, 1.2]), np.array([0.1, 0.2, 1.4])]
rows, frames, geos, masks, passes = [], [], [], {}, []
rng = np.random.default_rng(3)
sfm_pts = []
for i, c in enumerate(centres):
    w2c = look(c, np.array([0, 3.0, 0.2]))
    depth, box = cast(w2c, LO, HI)
    pic = np.where(box[..., None], [200, 90, 40], [90, 120, 160]).astype(np.uint8)
    pic = np.clip(pic.astype(int) + rng.integers(-20, 20, pic.shape), 0, 255).astype(np.uint8)
    cv2.imwrite(f"{out}/r2s_{i}.png", pic[..., ::-1])
    # image.geometry's depth: metric, a little off in scale picture by picture
    np.savez(f"{out}/r2s_geo_{i}.npz", depth=(depth * (1.0, 1.02, 0.98)[i]).astype(np.float32), mask=depth > 0)
    cv2.imwrite(f"{out}/r2s_box_{i}.png", box.astype(np.uint8) * 255)
    v, u = np.nonzero(depth > 0)
    pick = rng.choice(len(u), 150, replace=False)
    z = depth[v[pick], u[pick]]
    cam = np.stack([(u[pick] + 0.5 - W / 2) * z / F, (v[pick] + 0.5 - H / 2) * z / F, z], 1)
    sfm_pts.append(((cam - w2c[:, 3]) @ w2c[:, :3]) * SFM)
    s = w2c.copy(); s[:, 3] *= SFM
    m = np.eye(4); m[:3, :3] = s[:, :3].T @ np.diag([1, -1, -1]); m[:3, 3] = -s[:, :3].T @ s[:, 3]
    rows.append({"index": i, "source_frame": i, "time_s": i / 24, "solved": True, "rms_px": 0.3, "points": 150,
                 "w2c": s.tolist(), "matrix_world": m.tolist()})
    frames.append(f"r2s_{i}.png"); geos.append(f"r2s_geo_{i}.npz"); masks[f"r2s_{i}.png"] = f"r2s_box_{i}.png"
    # blender.render's passes of a model whose box sits 3 cm farther back (+y) than the filmed one
    rdepth, rbox = cast(w2c, LO + [0, 0.03, 0], HI + [0, 0.03, 0])
    exr(f"{out}/depth_{i + 1:04d}.exr", np.where(rdepth > 0, rdepth, 1e10))
    cv2.imwrite(f"{out}/object_id_{i + 1:04d}.png", rbox.astype(np.uint16))
    passes.append({"frame": i + 1, "rgb": f"frame_{i + 1:04d}.png", "depth": f"depth_{i + 1:04d}.exr",
                   "object_id": f"object_id_{i + 1:04d}.png", "fx": F, "fy": F, "cx": W / 2 - 0.5, "cy": H / 2 - 0.5,
                   "w2c": w2c.tolist()})
json.dump({"schema": "render.camera_solve.v1", "lens": {"fx": F, "fy": F, "cx": W / 2, "cy": H / 2, "k1": 0.0,
           "width": W, "height": H}, "frames": rows, "world": {"depth_m": 5.0}}, open(f"{out}/r2s_cameras.json", "w"))
pts = np.concatenate(sfm_pts).astype(np.float32)
head = ("ply\nformat binary_little_endian 1.0\nelement vertex %d\nproperty float x\nproperty float y\nproperty float z\n"
        "property uchar red\nproperty uchar green\nproperty uchar blue\nend_header\n" % len(pts)).encode()
rec = np.zeros(len(pts), [("xyz", "<f4", 3), ("rgb", "u1", 3)]); rec["xyz"] = pts
open(f"{out}/r2s_points.ply", "wb").write(head + rec.tobytes())
json.dump({"schema": "render.passes.v1", "depth_background": 1e10, "depth_none_at_or_above": 1e9, "objects": [{"index": 1, "name": "box"}],
           "frames": passes}, open(f"{out}/passes.json", "w"))
json.dump({"objects": [{"name": "box", "masks": masks}]}, open(f"{out}/r2s_objects.json", "w"))

# fit_pose: a unit-ish box mesh at the origin, and its surface turned 20 degrees and moved (0.1, -0.05) on the floor
corners = np.array([[x, y, z] for x in (-0.2, 0.2) for y in (-0.15, 0.15) for z in (0, 0.3)])
quads = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
tris = [t for a, b, c, d in quads for t in ((a, b, c), (a, c, d))]
with open(f"{out}/r2s_box.ply", "w") as fh:
    fh.write(f"ply\nformat ascii 1.0\nelement vertex 8\nproperty float x\nproperty float y\nproperty float z\n"
             f"element face {len(tris)}\nproperty list uchar int vertex_indices\nend_header\n")
    fh.writelines(" ".join(map(str, p)) + "\n" for p in corners)
    fh.writelines("3 %d %d %d\n" % t for t in tris)
samples = []
for a, b, c in tris:
    p, q, r = corners[a], corners[b], corners[c]
    s, t = rng.random((2, 400))
    flip = s + t > 1; s[flip], t[flip] = 1 - s[flip], 1 - t[flip]
    samples.append(p + s[:, None] * (q - p) + t[:, None] * (r - p))
yaw = math.radians(20)
rot = np.array([[math.cos(yaw), -math.sin(yaw), 0], [math.sin(yaw), math.cos(yaw), 0], [0, 0, 1]])
ref = np.concatenate(samples) @ rot.T + [0.1, -0.05, 0] + rng.normal(0, 0.002, (len(tris) * 400, 3))
rec = np.zeros(len(ref), [("xyz", "<f4", 3), ("rgb", "u1", 3)]); rec["xyz"] = ref
open(f"{out}/r2s_box_ref.ply", "wb").write(head.replace(b"%d" % len(pts), b"%d" % len(ref), 1) + rec.tobytes())

# fit_light: two lights and an ambient alone, and the reference lit by 0.7, 2.0 and 0.3 of them
yy, xx = np.mgrid[0:H, 0:W] / max(W, H)
key = np.stack([np.exp(-((xx - 0.2) ** 2 + (yy - 0.3) ** 2) * 8)] * 3, -1) * [1.0, 0.9, 0.8]
fill = np.stack([np.exp(-((xx - 0.8) ** 2 + (yy - 0.5) ** 2) * 5)] * 3, -1) * [0.6, 0.7, 0.9]
amb = np.full((H, W, 3), 0.05)
for name, img in (("key", key), ("fill", fill), ("amb", amb), ("ref", 0.7 * key + 2.0 * fill + 0.3 * amb)):
    exr(f"{out}/r2s_light_{name}.exr", img)
print(json.dumps({"fixture": "real2sim", "frames": 3}))
'''
# env.rollout's scene: a hand on two position-driven slides, a table site and a goal site (written for this check)
REACH_SCENE = """<mujoco model="reach">
  <worldbody>
    <geom name="floor" type="plane" size="2 2 0.1"/>
    <site name="table_top" pos="0.3 0 0" size="0.3 0.3 0.01" type="box"/>
    <site name="goal" pos="0.3 0 0.1" size="0.02"/>
    <body name="hand" pos="0 0 0.1">
      <joint name="slide_x" type="slide" axis="1 0 0" range="-1 1" damping="5"/>
      <joint name="slide_y" type="slide" axis="0 1 0" range="-1 1" damping="5"/>
      <geom name="tip_geom" type="sphere" size="0.02" mass="0.1"/>
      <site name="tip"/>
    </body>
  </worldbody>
  <actuator>
    <position name="ax" joint="slide_x" kp="200" ctrlrange="-1 1"/>
    <position name="ay" joint="slide_y" kp="200" ctrlrange="-1 1"/>
  </actuator>
</mujoco>
"""
# physics.run's model: MuJoCo's humanoid (Copyright 2021 DeepMind Technologies Limited, Apache-2.0), changed only by
# leaving out its comments and its visual, asset and material lines, which the physics never reads.
HUMANOID = """<mujoco model="Humanoid">
  <option timestep="0.005">
    <flag eulerdamp="disable"/>
  </option>
  <default>
    <motor ctrlrange="-1 1" ctrllimited="true"/>
    <default class="body">
      <geom type="capsule" condim="1" friction=".7" solimp=".9 .99 .003" solref=".015 1"/>
      <default class="thigh">
        <geom size=".06"/>
      </default>
      <default class="shin">
        <geom fromto="0 0 0 0 0 -.3"  size=".049"/>
      </default>
      <default class="foot">
        <geom size=".027"/>
        <default class="foot1">
          <geom fromto="-.07 -.01 0 .14 -.03 0"/>
        </default>
        <default class="foot2">
          <geom fromto="-.07 .01 0 .14  .03 0"/>
        </default>
      </default>
      <default class="arm_upper">
        <geom size=".04"/>
      </default>
      <default class="arm_lower">
        <geom size=".031"/>
      </default>
      <default class="hand">
        <geom type="sphere" size=".04"/>
      </default>
      <joint type="hinge" damping=".2" stiffness="1" armature=".01" limited="true" solimplimit="0 .99 .01"/>
      <default class="joint_big">
        <joint damping="5" stiffness="10"/>
        <default class="hip_x">
          <joint range="-30 10"/>
        </default>
        <default class="hip_z">
          <joint range="-60 35"/>
        </default>
        <default class="hip_y">
          <joint axis="0 1 0" range="-150 20"/>
        </default>
        <default class="joint_big_stiff">
          <joint stiffness="20"/>
        </default>
      </default>
      <default class="knee">
        <joint pos="0 0 .02" axis="0 -1 0" range="-160 2"/>
      </default>
      <default class="ankle">
        <joint range="-50 50"/>
        <default class="ankle_y">
          <joint pos="0 0 .08" axis="0 1 0" stiffness="6"/>
        </default>
        <default class="ankle_x">
          <joint pos="0 0 .04" stiffness="3"/>
        </default>
      </default>
      <default class="shoulder">
        <joint range="-85 60"/>
      </default>
      <default class="elbow">
        <joint range="-100 50" stiffness="0"/>
      </default>
    </default>
  </default>
  <worldbody>
    <geom name="floor" size="0 0 .05" type="plane" condim="3"/>
    <light name="spotlight" mode="targetbodycom" target="torso" diffuse=".8 .8 .8" specular="0.3 0.3 0.3" pos="0 -6 4" cutoff="30"/>
    <body name="torso" pos="0 0 1.282" childclass="body">
      <light name="top" pos="0 0 2" mode="trackcom"/>
      <camera name="back" pos="-3 0 1" xyaxes="0 -1 0 1 0 2" mode="trackcom"/>
      <camera name="side" pos="0 -3 1" xyaxes="1 0 0 0 1 2" mode="trackcom"/>
      <freejoint name="root"/>
      <geom name="torso" fromto="0 -.07 0 0 .07 0" size=".07"/>
      <geom name="waist_upper" fromto="-.01 -.06 -.12 -.01 .06 -.12" size=".06"/>
      <body name="head" pos="0 0 .19">
        <geom name="head" type="sphere" size=".09"/>
        <camera name="egocentric" pos=".09 0 0" xyaxes="0 -1 0 .1 0 1" fovy="80"/>
      </body>
      <body name="waist_lower" pos="-.01 0 -.26">
        <geom name="waist_lower" fromto="0 -.06 0 0 .06 0" size=".06"/>
        <joint name="abdomen_z" pos="0 0 .065" axis="0 0 1" range="-45 45" class="joint_big_stiff"/>
        <joint name="abdomen_y" pos="0 0 .065" axis="0 1 0" range="-75 30" class="joint_big"/>
        <body name="pelvis" pos="0 0 -.165">
          <joint name="abdomen_x" pos="0 0 .1" axis="1 0 0" range="-35 35" class="joint_big"/>
          <geom name="butt" fromto="-.02 -.07 0 -.02 .07 0" size=".09"/>
          <body name="thigh_right" pos="0 -.1 -.04">
            <joint name="hip_x_right" axis="1 0 0" class="hip_x"/>
            <joint name="hip_z_right" axis="0 0 1" class="hip_z"/>
            <joint name="hip_y_right" class="hip_y"/>
            <geom name="thigh_right" fromto="0 0 0 0 .01 -.34" class="thigh"/>
            <body name="shin_right" pos="0 .01 -.4">
              <joint name="knee_right" class="knee"/>
              <geom name="shin_right" class="shin"/>
              <body name="foot_right" pos="0 0 -.39">
                <joint name="ankle_y_right" class="ankle_y"/>
                <joint name="ankle_x_right" class="ankle_x" axis="1 0 .5"/>
                <geom name="foot1_right" class="foot1"/>
                <geom name="foot2_right" class="foot2"/>
              </body>
            </body>
          </body>
          <body name="thigh_left" pos="0 .1 -.04">
            <joint name="hip_x_left" axis="-1 0 0" class="hip_x"/>
            <joint name="hip_z_left" axis="0 0 -1" class="hip_z"/>
            <joint name="hip_y_left" class="hip_y"/>
            <geom name="thigh_left" fromto="0 0 0 0 -.01 -.34" class="thigh"/>
            <body name="shin_left" pos="0 -.01 -.4">
              <joint name="knee_left" class="knee"/>
              <geom name="shin_left" fromto="0 0 0 0 0 -.3" class="shin"/>
              <body name="foot_left" pos="0 0 -.39">
                <joint name="ankle_y_left" class="ankle_y"/>
                <joint name="ankle_x_left" class="ankle_x" axis="-1 0 -.5"/>
                <geom name="foot1_left" class="foot1"/>
                <geom name="foot2_left" class="foot2"/>
              </body>
            </body>
          </body>
        </body>
      </body>
      <body name="upper_arm_right" pos="0 -.17 .06">
        <joint name="shoulder1_right" axis="2 1 1"  class="shoulder"/>
        <joint name="shoulder2_right" axis="0 -1 1" class="shoulder"/>
        <geom name="upper_arm_right" fromto="0 0 0 .16 -.16 -.16" class="arm_upper"/>
        <body name="lower_arm_right" pos=".18 -.18 -.18">
          <joint name="elbow_right" axis="0 -1 1" class="elbow"/>
          <geom name="lower_arm_right" fromto=".01 .01 .01 .17 .17 .17" class="arm_lower"/>
          <body name="hand_right" pos=".18 .18 .18">
            <geom name="hand_right" zaxis="1 1 1" class="hand"/>
          </body>
        </body>
      </body>
      <body name="upper_arm_left" pos="0 .17 .06">
        <joint name="shoulder1_left" axis="-2 1 -1" class="shoulder"/>
        <joint name="shoulder2_left" axis="0 -1 -1"  class="shoulder"/>
        <geom name="upper_arm_left" fromto="0 0 0 .16 .16 -.16" class="arm_upper"/>
        <body name="lower_arm_left" pos=".18 .18 -.18">
          <joint name="elbow_left" axis="0 -1 -1" class="elbow"/>
          <geom name="lower_arm_left" fromto=".01 -.01 .01 .17 -.17 .17" class="arm_lower"/>
          <body name="hand_left" pos=".18 -.18 .18">
            <geom name="hand_left" zaxis="1 -1 1" class="hand"/>
          </body>
        </body>
      </body>
    </body>
  </worldbody>
  <actuator>
    <motor name="abdomen_y"       gear="40"  joint="abdomen_y"/>
    <motor name="abdomen_z"       gear="40"  joint="abdomen_z"/>
    <motor name="abdomen_x"       gear="40"  joint="abdomen_x"/>
    <motor name="hip_x_right"     gear="40"  joint="hip_x_right"/>
    <motor name="hip_z_right"     gear="40"  joint="hip_z_right"/>
    <motor name="hip_y_right"     gear="120" joint="hip_y_right"/>
    <motor name="knee_right"      gear="80"  joint="knee_right"/>
    <motor name="ankle_x_right"   gear="20"  joint="ankle_x_right"/>
    <motor name="ankle_y_right"   gear="20"  joint="ankle_y_right"/>
    <motor name="hip_x_left"      gear="40"  joint="hip_x_left"/>
    <motor name="hip_z_left"      gear="40"  joint="hip_z_left"/>
    <motor name="hip_y_left"      gear="120" joint="hip_y_left"/>
    <motor name="knee_left"       gear="80"  joint="knee_left"/>
    <motor name="ankle_x_left"    gear="20"  joint="ankle_x_left"/>
    <motor name="ankle_y_left"    gear="20"  joint="ankle_y_left"/>
    <motor name="shoulder1_right" gear="20"  joint="shoulder1_right"/>
    <motor name="shoulder2_right" gear="20"  joint="shoulder2_right"/>
    <motor name="elbow_right"     gear="40"  joint="elbow_right"/>
    <motor name="shoulder1_left"  gear="20"  joint="shoulder1_left"/>
    <motor name="shoulder2_left"  gear="20"  joint="shoulder2_left"/>
    <motor name="elbow_left"      gear="40"  joint="elbow_left"/>
  </actuator>
  <keyframe>
    <key name="squat" qpos="0 0 0.596
                            0.988015 0 0.154359 0
                            0 0.4 0
                            -0.25 -0.5 -2.5 -2.65 -0.8 0.56
                            -0.25 -0.5 -2.5 -2.65 -0.8 0.56
                            0 0 0 0 0 0"/>
    <key name="stand_on_left_leg" qpos="0 0 1.21948
                                        0.971588 -0.179973 0.135318 -0.0729076
                                        -0.0516 -0.202 0.23
                                        -0.24 -0.007 -0.34 -1.76 -0.466 -0.0415
                                        -0.08 -0.01 -0.37 -0.685 -0.35 -0.09
                                        0.109 -0.067 -0.7 -0.05 0.12 0.16"/>
    <key name="no_efc" qpos="0 0 2
                             1 0 0 0
                             0 0 0
                             0 0 0 0 0 0
                             0 0 0 0 0 0
                             0 0 0 0 0 0"/>
  </keyframe>
</mujoco>"""




def fixture(folder):
    """The shared inputs: a still, a 1 s clip, a tone, an SVG, a shader, a Lottie, a page and the programs."""
    f = folder
    sh = lambda *a: subprocess.run(a, check=True, capture_output=True)
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=white:s=640x480,drawbox=x=200:y=140:w=240:h=200:color=red:t=fill", "-frames:v", "1", str(f / "still.png"))
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=white:s=640x480,drawbox=x=0:y=0:w=320:h=480:color=black:t=fill", "-frames:v", "1", str(f / "mask.png"))
    # image.shadow_threshold's two nested masks: lit (white) on the left quarter, then the left half
    for name, lit in (("shade1.png", 160), ("shade2.png", 320)):
        sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=black:s=640x480,drawbox=x=0:y=0:w={lit}:h=480:color=white:t=fill", "-frames:v", "1", str(f / name))
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=duration=1:size=320x240:rate=10", "-f", "lavfi", "-i", "sine=duration=1", "-shortest", "-c:v", FLAVOUR["fixture_video"], "-c:a", "aac", str(f / "clip.mp4"))
    shutil.copy(f / "clip.mp4", f / "clip_again.mp4")   # measure.remake takes two videos
    (f / "cut.json").write_text(json.dumps({"schema": "render.edit.v1", "name": "smoke", "fps": 29.97, "size": [320, 240], "tracks": [   # edit.export
        {"kind": "video", "clips": [{"source": "clip.mp4", "in_s": 0, "out_s": 0.5005, "at_s": 0},
                                    {"source": "clip_again.mp4", "in_s": 0.1001, "out_s": 0.6006, "at_s": 1.001}]},
        {"kind": "audio", "clips": [{"source": "tone.wav", "in_s": 0, "out_s": 1.5015, "at_s": 0, "level_db": -6}]}]}))
    (f / "cut.srt").write_text("1\n00:00:00,100 --> 00:00:01,200\nsmoke\n")
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=440:duration=2", str(f / "tone.wav"))
    (f / "mypaint.json").write_text(json.dumps({"width": 160, "height": 120, "strokes": [
        {"brush": "classic/pencil", "color": "#202020", "radius": 3, "points": [[10, 20, 0.6], [80, 60, 0.9], [150, 100, 0.4]]},
        {"brush": "default", "color": "#c03020", "radius": 6, "points": [[20, 100, 0.8], [140, 20, 0.8]]}]}))
    # image.tonemap's scene-linear frame: FFmpeg's EXR encoder writes float gradients
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "gradients=s=64x48,format=gbrpf32le", "-frames:v", "1", "-c:v", "exr",
       str(f / "hdr.exr"))
    # audio.master_match's reference: a louder, brighter chord (220, 1760 and 3520 Hz)
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=220:duration=4", "-f", "lavfi", "-i",
       "sine=frequency=1760:duration=4", "-f", "lavfi", "-i", "sine=frequency=3520:duration=4", "-filter_complex",
       "amix=inputs=3:normalize=0,volume=0.8", str(f / "chord.wav"))
    # video.grade's LUT: the 2-point identity cube (red changes fastest), so the graded clip must still decode
    (f / "identity.cube").write_text("LUT_3D_SIZE 2\n" + "".join(f"{r} {g} {b}\n" for b in (0, 1) for g in (0, 1) for r in (0, 1)))
    # video.planar_track's plate: one still of a cellular automaton (corners everywhere; the test card is too plain to
    # follow) under a 320x240 window that slides 2 px right and 1 px down a frame, so everything in view moves 2 px left
    # and 1 px up a frame for 20 frames.
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i",
       "cellauto=size=640x480:rate=10:seed=7,trim=start_frame=30:end_frame=31,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=1.9,crop=320:240:20+2*n:40+n",
       "-frames:v", "20", "-c:v", FLAVOUR["fixture_video"], str(f / "slide.mp4"))
    # video.corner_pin's track: the sliding plate's own motion written out (2 px left and 1 px up a frame), so the case
    # needs no other case's output.
    (f / "slide.track.json").write_text(json.dumps({
        "op": "video.planar_track", "width": 320, "height": 240, "fps": 10, "frames": 20, "ref_frame": 0,
        "track": [{"frame": n, "corners": [[x - 2 * n, y - n] for x, y in ((120, 80), (240, 80), (240, 180), (120, 180))]}
                  for n in range(20)]}))
    # music.beats and music.sections' song: a click every half second (120 beats a minute) over a low tone for 16 s, then
    # over a chord two octaves up for 16 s, so the grid is known and the one section boundary is at 16 s.
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i",
       "aevalsrc=0.6*sin(2*PI*1000*t)*lt(mod(t\\,0.5)\\,0.03)+0.2*if(lt(t\\,16)\\,sin(2*PI*220*t)\\,sin(2*PI*880*t)+sin(2*PI*1320*t)):d=32:s=22050",
       str(f / "song.wav"))
    # image.pixel_clean's two frames: 32 x 24 cells of the test card, each cell drawn 8 px square as a generator would.
    # The second is mirrored: at 32 x 24 two neighbouring test-card frames are the same pixels, and sprite.pack's case
    # needs pix1 and pix2 to differ (two places) while pix1b is pix1's twin.
    # comic.balloons' page: two panels, a line in each, one speaker each.
    (f / "comic.json").write_text(json.dumps({"page": {"width": 800, "height": 600},
        "panels": [{"id": "a", "box": [0, 0, 390, 600]}, {"id": "b", "box": [410, 0, 800, 600]}],
        "lines": [{"panel": "a", "speaker": [200, 500], "text": "Hello there."},
                  {"panel": "b", "speaker": [600, 520], "text": "Hi."}]}))
    # image.die_cut's cut-out: a red square on a transparent ground (drawbox replace writes the colour's alpha).
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black@0.0:s=256x256,format=rgba,"
       "drawbox=x=64:y=64:w=128:h=128:color=red@1.0:t=fill:replace=1", "-frames:v", "1", str(f / "cutout.png"))
    for i in (1, 2):
        sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=duration=1:size=32x24:rate=10", "-vf",
           f"select=eq(n\\,{i}),{'hflip,' if i == 2 else ''}scale=256:192:flags=neighbor", "-frames:v", "1",
           str(f / f"pix{i}.png"))
    shutil.copyfile(f / "pix1.png", f / "pix1b.png")   # sprite.pack's twin: the same pixels under a second name
    # font.bitmap's face (fonts-dejavu-core), sprite.tilemap's two-layer map and sprite.slices' 2x2x3 MagicaVoxel model
    shutil.copyfile("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", f / "face.ttf")
    (f / "map.json").write_text(json.dumps({"legend": {"a": "pix1.png", "b": "pix2.png"},
                                            "layers": [{"name": "ground", "rows": ["ab", "ba"]}, {"name": "top", "rows": [".a"]}]}))
    vox = [(0, 0, 0, 1), (1, 0, 0, 2), (0, 1, 1, 1), (1, 1, 2, 2)]
    body = (b"SIZE" + struct.pack("<iiiii", 12, 0, 2, 2, 3) + b"XYZI" + struct.pack("<iii", 4 + 4 * len(vox), 0, len(vox))
            + b"".join(bytes(v) for v in vox) + b"RGBA" + struct.pack("<ii", 1024, 0) + bytes([255, 0, 0, 255, 0, 0, 255, 255] * 128))
    # procgen.room's plan, procgen.blocks' grid, puppet.export's two-part rig and its curves, liquid.surface's particles
    (f / "plan.json").write_text(json.dumps({"outline": [[0, 0], [4, 0], [4, 3], [0, 3]],
                                             "openings": [{"wall": 0, "kind": "door", "at": 1.0, "width": 0.9}]}))
    (f / "grid.json").write_text(json.dumps({"rows": ["123", "2a1"]}))
    (f / "rig.json").write_text(json.dumps({"size": [256, 192], "fps": 10, "parts": [
        {"id": "body", "image": "pix1.png", "pivot": [128, 96], "at": [128, 96]},
        {"id": "arm", "image": "pix2.png", "pivot": [0, 0], "at": [200, 50], "parent": "body", "z": 1}]}))
    (f / "rig.curves.jsonl").write_text('{"part": "arm", "ch": "rot", "f": 0, "v": 0}\n{"part": "arm", "ch": "rot", "f": 9, "v": 45}\n')
    (f / "shape_a.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                                   '<circle cx="50" cy="50" r="30" fill="#e04040"/></svg>')
    (f / "shape_b.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                                   '<path d="M50 10 L90 90 L10 90 Z" fill="#4040e0"/></svg>')
    (f / "drops.csv").write_text("".join(f"{0.01 * (i % 5)},{0.01 * (i // 25)},{0.01 * ((i // 5) % 5)}\n" for i in range(75)))
    (f / "model.vox").write_bytes(b"VOX " + struct.pack("<i", 150) + b"MAIN" + struct.pack("<ii", 0, len(body)) + body)
    # A steady 4 s voice-band tone at 48 kHz: the converter's source and its reference (no contrast reads as speech).
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "sine=frequency=180:duration=4", "-ar", "48000", "-ac", "1", str(f / "voice.wav"))
    # video.face_replace's composite-only path: an edited matte (white box) and a VP9 replacement with alpha, one second
    # each at the clip's 320x240 and 10 fps, so no face needs to be found.
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=black:s=320x240:r=10:d=1,drawbox=x=100:y=60:w=120:h=120:color=white:t=fill",
       "-c:v", "libvpx-vp9", "-pix_fmt", "yuv420p", "-b:v", "0", "-crf", "10", str(f / "matte_in.webm"))
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=duration=1:size=320x240:rate=10,format=yuva420p",
       "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-b:v", "0", "-crf", "20", str(f / "plate.webm"))
    (f / "pose.json").write_text('{"camera":{"model":"PINHOLE","width":640,"height":480,"params":[800,800,320,240]},"points2d":[[130.763,9.504],[218.168,55.637],[130.763,428.588],[218.168,390.843],[569.801,-32.715],[569.268,29.582],[569.801,463.13],[569.268,412.16]],"points3d":[[-1.0,-1.0,-0.5],[-1.0,-1.0,0.5],[-1.0,1.0,-0.5],[-1.0,1.0,0.5],[1.0,-1.0,-0.5],[1.0,-1.0,0.5],[1.0,1.0,-0.5],[1.0,1.0,0.5]]}')
    # structure.collapse's plain-concrete frame, two storeys on one bay, with a corner column gone at the start
    (f / "collapse.json").write_text(json.dumps({"frame": {"storeys": 2, "bays": [1, 1], "material": "concrete", "floor_load_kpa": 3},
                                                 "triggers": {"remove": {"names": ["column_0_0_0"]}}}))
    # ... and a small brick wall a ball breaks in the first quarter second: its dust is the late-starting smoke case below
    (f / "wall.json").write_text(json.dumps({"wall": {"length_m": 1.6, "height_m": 1.2}, "triggers": {"impact": {
        "radius_m": 0.2, "mass_kg": 150, "pos": [0, -0.9, 0.8], "vel": [0, 7, 0]}}}))
    # volume.vdb's grids: a plume over two frames, its densest cell 1 on the second
    sh(protocol.IMAGE_TOOLS["python.gfx"], "-I", "-c",
       "import numpy as np, sys; g = np.linspace(-1, 1, 33); x, y, z = np.meshgrid(g, g, g, indexing='ij'); "
       "d = np.exp(-6 * (x * x + y * y)) * (z < 0.5); np.savez(sys.argv[1], density=np.stack([d / 2, d]).astype('f4'), "
       "temperature=np.stack([d, d]).astype('f4') * 900)", str(f / "plume.npz"))
    # blender.rigid_drop's pieces: two 10 cm cubes, one object each, side by side.
    (f / "piece.obj").write_text("".join(f"o cube{k}\n" + "".join(f"v {x + 0.3 * k} {y} {z}\n" for x in (0, .1) for y in (0, .1) for z in (0, .1))
                                         + "".join(f"f {' '.join(str(8 * k + i) for i in face)}\n" for face in ((1, 3, 4, 2), (5, 6, 8, 7), (1, 2, 6, 5), (3, 7, 8, 4), (1, 5, 7, 3), (2, 4, 8, 6))) for k in range(2)))
    (f / "shape.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><circle cx="32" cy="32" r="24" fill="#e0533d"/></svg>')
    (f / "wave.frag").write_text("void mainImage(out vec4 c, in vec2 p){ vec2 uv = p / iResolution.xy; c = vec4(uv, 0.5 + 0.5 * sin(iTime), 1.0); }")
    (f / "noise.frag").write_text("void mainImage(out vec4 c, in vec2 p){ vec2 uv = p / iResolution.xy * 4.0; "
                                  "vec3 f = psrdnoise(uv, vec2(4.0), 6.2831853 * iTime); "
                                  "c = vec4(0.5 + 0.5 * snoise(vec3(uv, iTime)), cellular(uv).x, 0.5 + 0.5 * f.x, 1.0); }")
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=size=640x480:rate=1", "-frames:v", "1", str(f / "busy.png"))
    (f / "blank.json").write_text(json.dumps({"v": "5.7.4", "fr": 10, "ip": 0, "op": 10, "w": 64, "h": 64, "layers": []}))
    (f / "graph.dot").write_text("digraph { a -> b; b -> c; }")
    (f / "tokens.json").write_text(json.dumps({"color": {"brand": {"$value": "#0a66c2", "$type": "color"}}, "space": {"sm": {"$value": "0.25rem", "$type": "dimension"}}}))
    (f / "arch.d2").write_text("cloud: Cloud {\n  api: API\n  db: Orders {shape: cylinder}\n}\nphone -> cloud.api: order\ncloud.api -> cloud.db\n")
    # Directed dialogue: whisper.cpp's own speech sample (installed above for the served check) as a line to check, two
    # halves of it as two turns of one speaker, and its script.
    shutil.copyfile("/tmp/whisper-speech.wav", f / "speech.wav")
    # audio.isolate_voice's mix: that speech over the smoke song's clicks and chords, each at its own level
    sh(FFMPEG, "-y", "-v", "error", "-i", str(f / "speech.wav"), "-i", str(f / "song.wav"), "-filter_complex",
       "[0:a]volume=1.0[a];[1:a]volume=0.5[b];[a][b]amix=inputs=2:duration=first:normalize=0", "-ar", "48000",
       str(f / "speech_over_song.wav"))
    # audio.align's text: the words of that speech sample, as three displayed lines
    (f / "speech.txt").write_text("And so my fellow Americans\nask not what your country can do for you\nask what you can do for your country\n")
    # audio.voice_clone and video.portrait_speak: consent records bound by hash to the speech sample, its words and,
    # where the image holds LivePortrait's check face, that still. Both cases need weights (NEEDS_WEIGHTS below).
    def consent(name, roles, **inputs):
        import hashlib
        (f / name).write_text(json.dumps({
            "schema": "render.consent.v1", "project": "image smoke", "document": "the image's own check files",
            "disclosure": True, **dict.fromkeys(roles, True),
            "inputs": {k: hashlib.sha256((f / v).read_bytes()).hexdigest() for k, v in inputs.items()}}))
    consent("reference_consent.json", ("face_rights", "performance_rights", "non_deceptive"), video="clip.mp4", recording="speech.wav")
    consent("clone_consent.json", ("voice_owner", "script_rights", "non_deceptive"), voice="speech.wav", text="speech.txt")
    # The older people operations take the same record, bound to their own inputs.
    consent("replace_consent.json", ("face_rights", "target_rights", "non_deceptive"), video="clip.mp4", replacement="plate.webm")
    consent("sharp_consent.json", ("face_rights", "voice_rights", "non_deceptive"), video="clip.mp4", audio="speech.wav")
    consent("restore_consent.json", ("face_rights",), video="clip.mp4")
    consent("swap_consent.json", ("face_rights", "target_rights", "non_deceptive"), video="clip.mp4", face="still.png")
    consent("convert_consent.json", ("voice_owner", "performance_rights", "non_deceptive"), source="voice.wav", target="voice.wav")
    if os.path.isfile("/opt/tools/liveportrait/check_face.png"):
        shutil.copyfile("/opt/tools/liveportrait/check_face.png", f / "speak_face.png")
        consent("speak_consent.json", ("face_rights", "voice_rights", "non_deceptive"), source="speak_face.png", audio="speech.wav")
    sh(FFMPEG, "-y", "-v", "error", "-i", str(f / "speech.wav"), "-t", "3.5", "-ar", "48000", "-ac", "1", str(f / "speech_a.wav"))
    sh(FFMPEG, "-y", "-v", "error", "-ss", "4", "-i", str(f / "speech.wav"), "-t", "3.5", "-ar", "48000", "-ac", "1", str(f / "speech_b.wav"))
    (f / "jfk.json").write_text(json.dumps({"kind": "studio.direction.v1", "lines": [{"id": "l1", "text":
        "And so my fellow Americans, ask not what your country can do for you, ask what you can do for your country."}]}))
    (f / "turns.json").write_text(json.dumps({"kind": "studio.turns.v1", "fps": 24, "turns": [
        {"take": "speech_a.wav", "speaker": "a", "at_s": 0.5}, {"take": "speech_b.wav", "speaker": "b", "gap_s": -0.4, "interrupt": True}]}))
    (f / "humanoid.xml").write_text(HUMANOID)
    # env.rollout's package: a hand on two slides reaches a goal drawn on a table; its policy steers to the goal
    reach = {"env/scene.xml": REACH_SCENE,
             "env/objects.json": json.dumps({"objects": [{"body": "hand", "category": "hand", "role": "fixture",
                                                          "made_by": "carried", "licence": "CC0-1.0"}]}),
             "env/robot.json": json.dumps({"robot": "two-slide hand", "base": "hand", "end_effector": "tip",
                                           "actuators": ["ax", "ay"], "controller": {"type": "joint_position"},
                                           "action": {"low": [-1, -1], "high": [1, 1]}}),
             "env/task.json": json.dumps({"instructions": ["move the hand to the goal"], "goal": {}}),
             "env/reset.json": json.dumps({"kind": "render.reset.v1", "variables": [
                 {"target": "site:goal/pos.xy", "uniform": {"lo": [-0.1, -0.1], "hi": [0.1, 0.1]}, "on": "table_top"}]}),
             "env/observe.json": json.dumps({"keys": [{"name": "hand", "read": "site:tip/pos", "dim": 3},
                                                      {"name": "goal", "read": "site:goal/pos", "dim": 3}]}),
             "hidden/success.json": json.dumps({"kind": "render.predicate.v1", "success": {"held": {"steps": 3, "of": {
                 "atom": "distance", "a": "site:tip", "b": "site:goal", "lt": 0.02}}}}),
             "hidden/eval.json": json.dumps({"episodes": 4, "metric": "success_rate", "seeds": [1], "end_on_success": True})}
    reach["env/env.json"] = json.dumps({
        "kind": "render.robot_env.v1", "id": "reach", "units": {"length": "m", "mass": "kg", "time": "s"}, "sim_hz": 500,
        "control_hz": 20, "horizon": 60, "engine": {"name": "mujoco", "version": "4.1.0"},
        "files": {p: hashlib.sha256(d.encode()).hexdigest() for p, d in sorted(reach.items()) if p.startswith("env/")}})
    with zipfile.ZipFile(f / "reach.zip", "w") as bundle:
        for path, text in sorted(reach.items()):
            bundle.writestr(path, text)
    # demo.generate's waypoint table, log.read's MCAP (one JSON message) and a two-step record for log.write and
    # dataset.read, all written here with the standard library (a .npy is its magic, a header and the raw numbers)
    (f / "reach_waypoints.json").write_text(json.dumps({"steps": [0], "actions": [[0.2, 0.0]], "noise": 0.0}))
    rec = lambda op, body: struct.pack("<BQ", op, len(body)) + body
    s32 = lambda text: struct.pack("<I", len(text.encode())) + text.encode()
    (f / "run.mcap").write_bytes(b"\x89MCAP0\r\n" + rec(1, s32("") + s32("smoke"))
                                 + rec(3, struct.pack("<H", 1) + s32("arm") + s32("jsonschema") + struct.pack("<I", 2) + b"{}")
                                 + rec(4, struct.pack("<HH", 1, 1) + s32("/arm") + s32("json") + struct.pack("<I", 0))
                                 + rec(5, struct.pack("<HIQQ", 1, 0, 10**9, 10**9) + b'{"q": [0.5, 1.5]}')
                                 + rec(15, struct.pack("<I", 0)) + b"\x89MCAP0\r\n")

    def npy(code, shape, values, fmt=None):
        head = repr({"descr": code, "fortran_order": False, "shape": shape}).encode()
        head += b" " * ((-(len(head) + 11)) % 64) + b"\n"
        return b"\x93NUMPY\x01\x00" + struct.pack("<H", len(head)) + head + struct.pack("<" + (fmt or code[-1]) * len(values), *values)

    with zipfile.ZipFile(f / "record.npz", "w") as bundle:
        bundle.writestr("steps.npy", npy("<q", (1,), [2]))
        bundle.writestr("success.npy", npy("|b1", (1,), [True], "?"))
        bundle.writestr("actions.npy", npy("<d", (1, 2, 2), [0.1, 0.2, 0.3, 0.4]))
        bundle.writestr("observations.npy", npy("<d", (1, 3, 2), [0.0, 0.0, 0.1, 0.2, 0.3, 0.4]))
    # data.read's slice: a 2 x 2 CT image as a raw implicit-VR DICOM dataset (rows, columns, 16 bits, signed,
    # intercept -1024, then the pixels), written with struct
    el = lambda g, e, value: struct.pack("<HHI", g, e, len(value)) + value
    (f / "slice.dcm").write_bytes(el(0x0008, 0x0060, b"CT") + el(0x0028, 0x0010, struct.pack("<H", 2))
                                  + el(0x0028, 0x0011, struct.pack("<H", 2)) + el(0x0028, 0x0100, struct.pack("<H", 16))
                                  + el(0x0028, 0x0103, struct.pack("<H", 1)) + el(0x0028, 0x1052, b"-1024 ")
                                  + el(0x7FE0, 0x0010, struct.pack("<4h", 0, 1024, 2048, 40)))
    # labels.points' two points and camera, filter.state's table and export.fmu's plant
    with zipfile.ZipFile(f / "cloud.npz", "w") as bundle:
        bundle.writestr("points.npy", npy("<d", (1, 2, 3), [0.0, 0.0, 0.0, 0.2, 0.1, 0.1]))
    (f / "cloud_camera.json").write_text(json.dumps({"pos": [0, -2, 0], "look_at": [0, 0, 0], "fov_deg": 60}))
    (f / "crowd_env.json").write_text(json.dumps({"schema": "render.sim_env.v1", "simulator": "crowd.run", "horizon": 40,
        "dt": 0.25, "crowd": {"schema": "render.crowd.v1", "area": [0, 0, 20, 20], "groups": [
            {"id": "me", "count": 1, "spawn": [2, 9.5, 2.5, 10.5], "goal": [8, 9.8, 8.2, 10.2], "speed": [1.2, 0.0]},
            {"id": "walker", "count": 1, "spawn": [5, 9.9, 5.1, 10.1], "goal": [5, 9.9, 5.1, 10.1], "speed": [1.0, 0.0]}]}}))
    (f / "readings.csv").write_text("t,q\n" + "".join(f"{k * 0.1},{0.01 * k}\n" for k in range(20)))
    (f / "plant.json").write_text(json.dumps({"A": [[0.9]], "B": [[0.1]], "C": [[1.0]], "D": [[0.0]], "dt": 0.01}))
    (f / "reach_policy.py").write_text("def act(obs):\n    return obs['goal'][:2]\n")
    # its episodes differ a little: the drive's gain within a tenth, the action up to one control step late
    (f / "reach_ranges.json").write_text(json.dumps({"seed": 1, "actuator_gain": [0.9, 1.1], "action_delay_steps": [0, 1]}))
    # physics.fit's parameter (gravity, which physics.run's humanoid trace fell under) and crowd.run's two groups
    # crossing around a pillar (physics-batch session's cases, 8 Dec 2026)
    (f / "fit_gravity.json").write_text(json.dumps([{"name": "gravity_z", "lo": -12, "hi": -8, "init": -9}]))
    # physics.optimize's design (the gravity under which the falling humanoid's torso ends highest) and
    # measure.convergence's errors of a second-order scheme (simulation-fitting session, 14 Dec 2026)
    (f / "design_gravity.json").write_text(json.dumps({
        "params": [{"name": "gravity_z", "lo": -12, "hi": -8}], "steps": 100,
        "objective": {"quantity": "body_pos:torso:z", "reduce": "final", "goal": "max"}}))
    (f / "errors.json").write_text(json.dumps({
        "scheme_order": 2, "levels": [{"h": h, "error": 3 * h * h} for h in (0.1, 0.05, 0.025)],
        "conserved": {"name": "energy", "values": [1.0, 1.0002, 0.9999]}}))
    # mesh.volume's domain (a plate with a hole), fem.solve's mesh (the unit square in 20 x 20 squares, two triangles
    # each, written by the graphics Python the workers use) and problem (heat from x = 0 at 1 to x = 1 at 0, so the
    # exact answer is 1 - x), and flow.lbm's obstacle (a cylinder in a channel) (field solver session, 14 Dec 2026)
    (f / "plate.json").write_text(json.dumps({"dim": 2, "shapes": [{"kind": "rect", "min": [0, 0], "max": [2, 1]}],
                                              "subtract": [{"kind": "circle", "center": [1, 0.5], "radius": 0.2}]}))
    sh(protocol.IMAGE_TOOLS["python.gfx"], "-I", "-c",
       "import numpy as np, sys; n = 20; g = np.linspace(0, 1, n + 1); x, y = np.meshgrid(g, g, indexing='ij'); "
       "p = np.stack([x.ravel(), y.ravel()], 1); i, j = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); "
       "a = (i * (n + 1) + j).ravel(); b = a + n + 1; "
       "c = np.concatenate([np.stack([a, b, b + 1], 1), np.stack([a, b + 1, a + 1], 1)]); "
       "np.savez(sys.argv[1], points=p, cells=c)", str(f / "square.npz"))
    (f / "heat_square.json").write_text(json.dumps({"kind": "heat", "dirichlet": [{"where": {"x": 0}, "value": 1},
                                                                                  {"where": {"x": 1}, "value": 0}],
                                                    "probes": [[0.25, 0.5]]}))
    (f / "set.json").write_text(json.dumps({"defaults": {"scale": 0.01}, "parts": [
        {"mesh": "bracket.obj", "name": "left", "pos": [-0.1, 0, 0.02]},
        {"mesh": "bracket.obj", "name": "right", "pos": [0.1, 0, 0.02], "free": False}]}))
    sh(protocol.IMAGE_TOOLS["python.gfx"], "-I", "-c",
       "import json, sys, numpy as np, pathlib; f = pathlib.Path(sys.argv[1]); n, k, c = 48, 45.0, 23.5; views = []\n"
       "for i, e in enumerate([[1.5,0,0],[-1.5,0,0],[0,1.5,0],[0,-1.5,0],[0,0.2,1.5],[0,0.2,-1.5]]):\n"
       "  e = np.array(e); z = -e / np.linalg.norm(e); up = np.array([0, 0, 1.0]) if abs(z[2]) < 0.9 else np.array([0, 1.0, 0])\n"
       "  x = np.cross(z, up); x /= np.linalg.norm(x); y = np.cross(z, x); T = np.eye(4); T[:3, :3] = np.stack([x, y, z], 1); T[:3, 3] = e\n"
       "  j, r = np.meshgrid(np.arange(n), np.arange(n)); d = np.stack([(j - c) / k, (r - c) / k, np.ones((n, n))], -1) @ T[:3, :3].T\n"
       "  a = (d * d).sum(-1); b = 2 * d @ e; q = b * b - 4 * a * (e @ e - 0.09)\n"
       "  np.save(f / f'depth{i}.npy', np.where(q > 0, (-b - np.sqrt(np.maximum(q, 0))) / (2 * a), 0.0))\n"
       "  views.append({'depth': f'depth{i}.npy', 'pose': T.tolist()})\n"
       "(f / 'views.json').write_text(json.dumps({'intrinsics': {'fx': k, 'fy': k, 'cx': c, 'cy': c}, 'views': views,"
       " 'bounds': [[-0.4] * 3, [0.4] * 3], 'voxel': 0.025}))", str(f))
    (f / "cylinder.json").write_text(json.dumps({"shapes": [{"kind": "circle", "center": [40, 41], "radius": 8}]}))
    # cloth.sim, particles.cpu, waves.solve and tactile.patch (worker/media_sim.py, g8 session, 14 Dec 2026): a
    # sheet draped over a ball, a sand column that slumps, a double slit, one press on a pad
    media = {"schema": "render.media_scene.v1"}
    (f / "drape.media.json").write_text(json.dumps({**media, "cloth": {"shape": "sheet", "orient": "horizontal",
        "size": [1, 1], "resolution": [12, 12], "origin": [-0.5, -0.5, 1.0], "pins": "none"}, "floor": 0,
        "spheres": [[0, 0, 0.5, 0.3]]}))
    (f / "sand.media.json").write_text(json.dumps({**media, "box": [0, 0, 1, 0.6], "blocks": [[0.4, 0, 0.6, 0.4]]}))
    (f / "slits.media.json").write_text(json.dumps({**media, "grid": {"size": [1, 1], "dx": 0.005},
        "walls": [{"box": [0.3, 0, 0.32, 0.355]}, {"box": [0.3, 0.395, 0.32, 0.605]}, {"box": [0.3, 0.645, 0.32, 1]}],
        "sources": [{"line": [0.12, 0, 0.12, 1], "frequency": 20}], "screen": {"x": 0.87},
        "check": {"kind": "double_slit", "d": 0.25, "L": 0.56}}))
    # fluid.sph: a 150 ml cup tipped over a bowl in 3 s by a recorded MuJoCo motion (a slide and a hinge). Hosted, 23 Dec 2026:
    # 142 ml land in the bowl; tipped in 0.8 s from 8 cm higher, half of the liquid flies past it.
    (f / "pour.xml").write_text('<mujoco><worldbody><body name="hand" pos="0.035 0 0.184"><joint name="lift" type="slide" '
        'axis="0 0 1"/><joint name="tilt" type="hinge" axis="0 1 0"/><geom type="box" size=".02 .02 .02"/>'
        '<body name="mug" pos="-0.035 0 -0.104"><geom type="cylinder" size=".039 .052" pos="0 0 .052"/></body>'
        '</body></worldbody></mujoco>')
    sh(protocol.IMAGE_TOOLS["python.gfx"], "-I", "-c",
       "import sys, numpy as np; t = np.arange(0, 4.01, 0.02); a = np.radians(110) * np.clip((t - 0.1) / 3, 0, 1)\n"
       "np.savez(sys.argv[1], t=t, qpos=np.c_[np.zeros(len(t)), a][None], qvel=np.zeros((1, len(t), 2)))", str(f / "pour.npz"))
    (f / "pour.fluid.json").write_text(json.dumps({"schema": "render.fluid_scene.v1", "domain": [-0.1, -0.1, 0, 0.22, 0.1, 0.42],
        "bodies": [{"name": "mug", "shape": "cup", "radius": 0.035, "height": 0.1, "body": "mug"},
                   {"name": "bowl", "shape": "bowl", "radius": 0.08, "height": 0.07, "pos": [0.09, 0, 0]}],
        "fluid": [{"in": "mug", "volume_ml": 150}]}))
    # softbody.mpm: a knife through a block of soft fruit, off its middle
    (f / "slice.soft.json").write_text(json.dumps({"schema": "render.soft_scene.v1", "domain": [-0.05, -0.05, 0, 0.05, 0.05, 0.08],
        "objects": [{"name": "fruit", "shape": "box", "size": [0.05, 0.04, 0.03], "material": "fruit"}],
        "tools": [{"name": "knife", "shape": "box", "size": [0.002, 0.08, 0.05], "friction": 0.05, "cuts": True,
                   "path": [{"t": 0, "pos": [0.005, 0, 0.035]}, {"t": 0.25, "pos": [0.005, 0, 0]}, {"t": 0.27, "pos": [0.005, 0, 0]},
                            {"t": 0.4, "pos": [0.005, 0, 0.045]}]}]}))
    # points.grid: a two-step stair as an ascii .ply, binned into a heightfield
    (f / "stairs.ply").write_text("ply\nformat ascii 1.0\nelement vertex 400\nproperty float x\nproperty float y\n"
        "property float z\nend_header\n" + "".join(f"{x * 0.05:.3f} {y * 0.05:.3f} {0.15 if x >= 10 else 0.0:.3f}\n"
                                                  for x in range(20) for y in range(20)))
    (f / "press.contacts.json").write_text(json.dumps({"schema": "render.contacts.v1", "t": [0, 0.01, 0.02],
        "frames": [[], [{"p": [0.001, 0], "f": 1.0}], [{"p": [0.001, 0], "f": 2.0}]]}))
    # assembly.mjcf and ik.coupled: a four-bar linkage (crank 0.04, coupler 0.12, rocker 0.08, ground 0.10) at a
    # 60 degree crank; fit.actuator: two servo logs made from kp 40, kd 4 and a 15 ms delay
    pa, pb = [0.02, 0.034641], [0.133881, 0.072471]
    bar = lambda n, c, fx=False: {"name": n, "pos": [c[0], c[1], 0], "fixed": fx, "mass": 0.1,
                                  "geom": {"type": "sphere", "size": [0.005]}}
    (f / "fourbar.assembly.json").write_text(json.dumps({"schema": "render.assembly.v1",
        "parts": [bar("ground", [0, 0], True), bar("crank", [pa[0] / 2, pa[1] / 2]),
                  bar("coupler", [(pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2]), bar("rocker", [(pb[0] + 0.1) / 2, pb[1] / 2])],
        "joints": [{"name": "j_crank", "parent": "ground", "child": "crank", "anchor": [0, 0, 0]},
                   {"name": "j_rocker", "parent": "ground", "child": "rocker", "anchor": [0.1, 0, 0]},
                   {"name": "j_a", "parent": "crank", "child": "coupler", "anchor": [pa[0], pa[1], 0]},
                   {"name": "j_b", "parent": "coupler", "child": "rocker", "anchor": [pb[0], pb[1], 0]}],
        "targets": [{"part": "coupler", "point": [0.076941, 0.053556, 0], "target": [0.065836, 0.057843, 0]}]}))
    servo_logs = []
    for k in range(2):
        ts = [i * 0.002 for i in range(300)]
        us = [(0.5 + 0.2 * k) if t > 0.1 else 0.0 for t in ts]
        q = v = 0.0
        qs = []
        for i, t in enumerate(ts):
            qs.append(q)
            for _ in range(4):
                tt = t + _ * 0.0005 - 0.015
                cmd = (0.5 + 0.2 * k) if tt > 0.1 else 0.0
                v += (40 * (cmd - q) - 4 * v) / 0.1 * 0.0005
                q += v * 0.0005
        servo_logs.append({"t": ts, "u": us, "q": qs})
    (f / "servo.logs.json").write_text(json.dumps({"schema": "render.actuator_logs.v1", "logs": servo_logs,
        "model": {"kind": "servo", "inertia": 0.1, "kp": {"bounds": [5, 200]}, "kd": {"bounds": [0.1, 20]},
                  "delay_s": {"bounds": [0, 0.05]}}}))
    # video.camera_solve's plate (camera-solve session, 9 Dec 2026): 48 Cycles frames of textured blocks from a known
    # orbiting camera, and that camera (camplate_truth.json), made only where the image carries AliceVision and Blender
    if os.path.isdir(protocol.IMAGE_TOOLS["alicevision"]) and os.path.isfile(protocol.IMAGE_TOOLS["blender"]):
        (f / "camplate").mkdir()
        sh(protocol.IMAGE_TOOLS["blender"], "-b", "--factory-startup", "-noaudio", "--python-exit-code", "3",
           "--python", "/opt/render/render/worker/camera_solve_blend.py", "--", "plate", str(f / "camplate"))
        sh(FFMPEG, "-y", "-v", "error", "-framerate", "24", "-i", str(f / "camplate" / "f%03d.png"), "-c:v",
           FLAVOUR["fixture_video"], "-crf", "12", "-pix_fmt", "yuv420p", str(f / "camplate.mp4"))
        shutil.copyfile(f / "camplate" / "truth.json", f / "camplate_truth.json")
    # The Real2Sim room, drawn only where the tool venv carries OpenCV and OpenEXR: the canary runs this smoke on the
    # previous proven image, which has neither, and leaves the Real2Sim cases out there (they are new ops).
    if subprocess.run([protocol.IMAGE_TOOLS["python.vision"], "-I", "-c", "import cv2, OpenEXR"],
                      capture_output=True).returncode == 0:
        sh(protocol.IMAGE_TOOLS["python.vision"], "-I", "-c", R2S_FIXTURE, str(f))
        # video.tag_poses' clip: AprilTags 0 and 1 (36h11, OpenCV's own) side by side on a white card, 10 still frames
        sh(protocol.IMAGE_TOOLS["python.vision"], "-I", "-c", TAGS_FIXTURE, str(f))
        sh(FFMPEG, "-y", "-v", "error", "-framerate", "10", "-i", str(f / "tagplate" / "f%03d.png"), "-c:v",
           FLAVOUR["fixture_video"], "-crf", "12", "-pix_fmt", "yuv420p", str(f / "tags.mp4"))
        (f / "tags_camera.json").write_text(json.dumps({"fx": 600, "fy": 600, "cx": 320, "cy": 240}))
    # policy.chunks' record: two episodes of 12 steps, a 32 x 32 picture each step, three observations and two actions
    # (written with the standard library's npy(): the smoke's own Python has no NumPy)
    import random as _random
    _rng = _random.Random(0)
    with zipfile.ZipFile(f / "chunks.npz", "w") as bundle:
        bundle.writestr("images.npy", npy("|u1", (2, 12, 32, 32, 3), [_rng.randrange(255) for _ in range(2 * 12 * 32 * 32 * 3)], "B"))
        bundle.writestr("observations.npy", npy("<d", (2, 13, 3), [_rng.gauss(0, 1) for _ in range(2 * 13 * 3)]))
        bundle.writestr("actions.npy", npy("<d", (2, 12, 2), [_rng.gauss(0, 1) for _ in range(2 * 12 * 2)]))
    # orbit.run's satellite about the earth with one prograde burn, and mesh.fracture's convex tetrahedron (g11, 14 Dec 2026)
    (f / "orbit.json").write_text(json.dumps({"schema": "render.orbit.v1", "bodies": [
        {"id": "earth", "mass": 5.972e24, "pos": [0, 0, 0], "vel": [0, 0, 0], "radius": 6.371e6},
        {"id": "sat", "mass": 0, "pos": [7.0e6, 0, 0], "vel": [0, 7546, 0], "radius": 1}],
        "burns": [{"body": "sat", "t": 600, "dv": [0, 50, 0]}]}))
    (f / "heat.json").write_text(json.dumps({"schema": "render.heat.v1", "cells": [20, 20, 1], "cell_m": 0.001, "T0": 20,
        "materials": [{"id": "alu", "k": 205, "rho": 2700, "cp": 900}], "sources": [{"box": [9, 9, 0, 11, 11, 1], "power_W": 1.0}],
        "boundary": {"default": {"type": "convection", "h": 10, "T_inf": 20}}, "probes": [{"id": "chip", "cell": [10, 10, 0]}]}))
    (f / "ground.json").write_text(json.dumps({"image_points": [[100, 700], [900, 700], [800, 300], [200, 300]],
                                               "ground_points": [[0, 0], [8, 0], [8, 10], [0, 10]]}))
    (f / "people.json").write_text(json.dumps({"schema": "render.people_track.v1", "fps": 10, "frames": [
        {"people": [{"id": 1, "box": [480 + 10 * k, 400, 520 + 10 * k, 600], "keypoints": [[0, 0, 0]] * 133}]}
        for k in range(12)]}))
    (f / "pendulum.xml").write_text('<mujoco><worldbody><body><joint name="hinge" type="hinge" axis="0 1 0"/>'
                                    '<geom type="sphere" pos="0.5 0 0" size="0.02" mass="2"/></body></worldbody>'
                                    '<actuator><motor joint="hinge" gear="20" ctrlrange="-1 1" ctrllimited="true"/>'
                                    '</actuator></mujoco>')
    # pendulum.npz and cell.npz with the standard library too: the smoke's own Python has no NumPy
    ramp = [k / 19 for k in range(20)]
    with zipfile.ZipFile(f / "pendulum.npz", "w") as bundle:
        bundle.writestr("row_id.npy", npy("<q", (1,), [0]))
        bundle.writestr("t.npy", npy("<d", (20,), ramp))
        bundle.writestr("qpos.npy", npy("<d", (1, 20, 1), [0.0] * 20))
        bundle.writestr("qvel.npy", npy("<d", (1, 20, 1), [0.0] * 20))
    (f / "orbit2.json").write_text(json.dumps({"schema": "render.orbit.v1", "bodies": [
        {"id": "earth", "mass": 5.972e24, "pos": [0, 0, 0], "vel": [0, 0, 0], "radius": 6.371e6},
        {"id": "sat", "mass": 0, "pos": [7.0e6, 0, 0], "vel": [0, 7546, 0], "radius": 1},
        {"id": "station", "mass": 0, "pos": [0, 9.0e6, 0], "vel": [-6655, 0, 0], "radius": 1}]}))
    (f / "sats.tle").write_text("VANGUARD 1\n1 00005U 58002B   00179.78495062  .00000023  00000-0  28098-4 0  4753\n"
                                "2 00005  34.2682 348.7242 1859667 331.7664  19.3264 10.82419157413667\n")
    (f / "cell.xml").write_text('<mujoco><worldbody><body name="fence"><geom type="box" pos="1 0 0.5" size="0.02 1 0.5"/></body>'
                                '<body name="arm"><joint name="slide" type="slide" axis="1 0 0"/>'
                                '<geom type="sphere" size="0.05" mass="1"/></body></worldbody></mujoco>')
    with zipfile.ZipFile(f / "cell.npz", "w") as bundle:
        bundle.writestr("row_id.npy", npy("<q", (1,), [0]))
        bundle.writestr("t.npy", npy("<d", (20,), ramp))
        bundle.writestr("qpos.npy", npy("<d", (1, 20, 1), [0.5 * r for r in ramp]))
        bundle.writestr("qvel.npy", npy("<d", (1, 20, 1), [0.5] * 20))
    (f / "clearance.json").write_text(json.dumps({"pairs": [{"a": "arm", "b": "fence", "min_m": 0.1}],
                                                  "zones": [{"name": "operator", "box": [0.8, -1, 0, 2, 1, 2], "bodies": ["arm"]}]}))
    (f / "parts.obj").write_text("o base\nv 0 0 0\nv 1 0 0\nv 0 1 0\nv 0 0 1\nf 1 3 2\nf 1 2 4\nf 1 4 3\nf 2 3 4\n"
                                 "o lid\nv 0 0 2\nv 1 0 2\nv 0 1 2\nv 0 0 3\nf 5 7 6\nf 5 6 8\nf 5 8 7\nf 6 7 8\n")
    _t4 = [10.0 * k / 3 for k in range(4)]
    with zipfile.ZipFile(f / "heat_rows.npz", "w") as bundle:
        bundle.writestr("row_id.npy", npy("<U2", (1,), [ord("r"), ord("0")], "I"))
        bundle.writestr("t.npy", npy("<d", (4,), _t4))
        bundle.writestr("field.npy", npy("<d", (1, 4, 20, 10, 1), [20 + k * math.exp(-(x - 10.0) ** 2 / 20)
                                                                  for k in range(4) for x in range(20) for _ in range(10)]))
    with zipfile.ZipFile(f / "thermal.npz", "w") as bundle:
        bundle.writestr("t.npy", npy("<d", (4,), _t4))
        bundle.writestr("frames.npy", npy("<d", (4, 60, 100), [20 + k * math.exp(-(((u - 5) / 4.0 - 0.5) - 10.0) ** 2 / 20)
                                                               for k in range(4) for _ in range(60) for u in range(100)]))
    # policy.export: a 3-4-2 tanh policy; real2sim.mjcf: a box with a lid opened 60 degrees about its back edge
    with zipfile.ZipFile(f / "export_weights.npz", "w") as bundle:
        bundle.writestr("W0.npy", npy("<d", (3, 4), [-1 + 2 * k / 11 for k in range(12)]))
        bundle.writestr("b0.npy", npy("<d", (4,), [0.0] * 4))
        bundle.writestr("W1.npy", npy("<d", (4, 2), [-0.5 + k / 7 for k in range(8)]))
        bundle.writestr("b1.npy", npy("<d", (2,), [0.1, -0.1]))
    (f / "export_policy.json").write_text(json.dumps({"kind": "mlp", "obs": ["a", "b", "c"], "act_dim": 2, "hidden": [4],
                                                      "activation": "tanh", "weights": "export_weights.npz",
                                                      "obs_norm": {"mean": [0, 0, 0], "std": [1, 2, 1]},
                                                      "act_scale": [1.0, 0.5]}))
    _cube = "".join(f"v {x} {y} {z}\n" for x in (0, 1) for y in (0, 1) for z in (0, 1)) + \
        "f 1 2 4\nf 1 4 3\nf 5 7 8\nf 5 8 6\nf 1 5 6\nf 1 6 2\nf 3 4 8\nf 3 8 7\nf 1 3 7\nf 1 7 5\nf 2 6 8\nf 2 8 4\n"
    (f / "r2s_box.obj").write_text(_cube)
    (f / "r2s_lid.obj").write_text(_cube.replace(" 0\n", " 1.00\n").replace(" 1\n", " 1.05\n"))
    _c, _s = math.cos(math.radians(60)), math.sin(math.radians(60))
    _lid = [[1, 0, 0, 0], [0, _c, -_s, 1 - _c + _s], [0, _s, _c, 1 - _s - _c], [0, 0, 0, 1]]   # about x through (0, 1, 1)
    (f / "r2s_scene.json").write_text(json.dumps({"parts": [{"name": "box", "file": "r2s_box.obj"},
                                                            {"name": "lid", "file": "r2s_lid.obj", "parent": "box",
                                                             "poses": [sum(_lid, [])]}]}))
    (f / "line.json").write_text(json.dumps({"schema": "render.line.v1", "shift_s": 28800, "warmup_s": 1800, "stations": [
        {"id": "pick", "cycle_s": [9, 2]}, {"id": "pack", "cycle_s": 11, "buffer": 3, "transport_s": 6,
                                            "mtbf_s": 3600, "mttr_s": [120, 60]}]}))
    (f / "tetra.obj").write_text("v 0 0 0\nv 1 0 0\nv 0 1 0\nv 0 0 1\nf 1 3 2\nf 1 2 4\nf 1 4 3\nf 2 3 4\n")
    (f / "crowd.json").write_text(json.dumps({"schema": "render.crowd.v1", "area": [-10, -10, 10, 10],
        "obstacles": [{"center": [0, 0], "radius": 1}],
        "groups": [{"id": g, "count": 20, "spawn": a, "goal": b, "speed": [1.3, 0.2], "radius": 0.25,
                    "variants": ["red", "blue", "grey"]}
                   for g, a, b in (("a", [-9, -3, -7, 3], [7, -3, 9, 3]), ("b", [7, -3, 9, 3], [-9, -3, -7, 3]))]}))
    # vehicle.run's car round an octagon and plan.motion's minimum-snap flight (NumPy only)
    (f / "vehicle.json").write_text(json.dumps({"schema": "render.vehicle.v1", "system": "road", "loop": True, "speed": 10,
        "path": [[30, 0], [21.2, 21.2], [0, 30], [-21.2, 21.2], [-30, 0], [-21.2, -21.2], [0, -30], [21.2, -21.2], [30, 0]]}))
    (f / "problem.json").write_text(json.dumps({"schema": "render.plan.v1", "method": "min_snap", "speed": 1.5,
        "waypoints": [[0, 0, 1], [3, 0, 2], [3, 3, 2]], "mass": 1.0, "thrust_max_total": 24.0}))
    (f / "nav.json").write_text(json.dumps({"schema": "render.nav.v1", "method": "scan",
        "world": {"area": [0, 0, 10, 8], "obstacles": [{"box": [3, 2, 4, 6]}]}, "poses": [[1 + 0.1 * i, 1, 0] for i in range(40)]}))
    (f / "flow.json").write_text(json.dumps({"schema": "render.crowd_flow.v1", "method": "walls",
        "walls": [[6, 0, 6, 6]], "doors": [[6, 2.4, 6, 3.6]]}))
    # the measures' inputs: a moving joint trace and a run record (replayed against itself)
    (f / "motion.json").write_text(json.dumps({"fps": 10, "up": "z", "joints": {"hips": [[0.1 * i, 0, 0.9] for i in range(10)]}}))
    # measure.trace's object log (scored against itself) and score.from_cuts' cut of three hard hits under a.cue.json
    (f / "a.trace.json").write_text(json.dumps({"schema": "render.trace.v1", "width": 64, "height": 64, "frames": [
        {"t": k / 10, "frame": k, "elements": [{"id": "t", "kind": "text", "type": "Text", "text": "ok", "box": [8, 4, 40, 12], "color": "#000000"},
                                               {"id": "c", "kind": "box", "type": "Circle", "box": [8 + 2 * k, 30, 16, 16], "color": "#e0533d"}]}
        for k in range(5)]}))
    (f / "record.json").write_text(json.dumps({"schema": "render.run.v1", "op": "svg.render", "op_version": 1, "inputs": [{"name": "shape.svg", "sha256": "1" * 64}], "params_sha256": "2" * 64, "outputs": [], "times": {"op_started_at": "t1"}, "exit_code": 0}))
    # Sound and music as text: one hit cue, one region on General MIDI piano, and a Pd patch writing half a second of
    # a 440 Hz sine with writesf~ before it quits (sound.patch's contract: [r render-out] names the file).
    (f / "a.cue.json").write_text(json.dumps({"id": "a", "kind": "hit", "at": {"t_s": 0.1}, "length_s": 0.2}))
    (f / "a.region.json").write_text(json.dumps({"schema": "studio.midi_region.v1", "id": "a", "start_beat": "0",
                                                 "length_beats": "4", "instrument": "gm:0",
                                                 "notes": {"n1": {"pitch": 60, "start": "0", "dur": "1", "vel": 96}}}))
    (f / "osc.pd").write_text("#N canvas 0 0 450 300 12;\n#X obj 10 10 loadbang;\n#X msg 10 40 \\; pd dsp 1;\n"
                              "#X obj 10 70 r render-out;\n#X msg 10 100 open -bytes 4 \\$1 \\, start;\n"
                              "#X obj 200 70 osc~ 440;\n#X obj 200 100 *~ 0.2;\n#X obj 10 160 writesf~ 1;\n"
                              "#X obj 10 130 delay 500;\n#X msg 120 160 stop;\n#X obj 120 190 delay 50;\n"
                              "#X msg 120 220 \\; pd quit;\n#X connect 0 0 1 0;\n#X connect 2 0 3 0;\n"
                              "#X connect 3 0 6 0;\n#X connect 4 0 5 0;\n#X connect 5 0 6 0;\n#X connect 0 0 7 0;\n"
                              "#X connect 7 0 8 0;\n#X connect 8 0 6 0;\n#X connect 7 0 9 0;\n#X connect 9 0 10 0;\n")
    # A Surge XT lead (surge: instruments): one region on a patch written as parameter paths from the init patch.
    (f / "s.region.json").write_text(json.dumps({"schema": "studio.midi_region.v1", "id": "s", "start_beat": "0",
                                                 "length_beats": "4", "instrument": "surge:lead.surge.json",
                                                 "notes": {"n1": {"pitch": 64, "start": "0", "dur": "2", "vel": 100}}}))
    (f / "lead.surge.json").write_text(json.dumps({"schema": "studio.surge_patch.v1", "params": {
        "scene/0/filterunit/0/cutoff": -12.0, "scene/0/filterunit/0/resonance": 0.3, "scene/0/adsr/0/r": -2.0}}))
    # Designed sounds, foley and a mix, all made by code: one wood hit, one contact event, a mix of the tone in a
    # synthetic room.
    (f / "a.design.json").write_text(json.dumps({"sounds": [{"id": "hit", "kind": "impact", "material": "wood",
                                                             "length_s": 0.3}]}))
    (f / "contacts.json").write_text(json.dumps({"rows": [{"id": 0, "contact_events_dropped": 0, "contact_events": [
        {"t": 0.2, "body1": "box", "body2": "world", "geom1": "box", "geom2": "floor", "force_n": 500,
         "impulse_ns": 1.0, "pos": [0, 0, 0]}]}]}))
    (f / "a.foley.json").write_text(json.dumps({"materials": {"*": "wood"}}))
    (f / "a.mix.json").write_text(json.dumps({"profile": "streaming", "lanes": {"dialogue": {"clips": [
        {"src": "tone.wav", "at_s": 0}]}}, "room": {"ir": {"rt60_s": 0.3}, "sends": {"dialogue": -20}}}))
    # A spatial render: the tone passing the listener from left to right, binaural and ambisonic.
    (f / "a.spatial.json").write_text(json.dumps({"listener": {"keys": [{"t": 0, "location": [0, 0, 1.6],
                                                                        "look_at": [0, 5, 1.6]}]},
                                                 "sources": [{"id": "tone", "audio": "tone.wav", "keys": [
                                                     {"t": 0, "location": [-3, 2, 1.6]}, {"t": 2, "location": [3, 2, 1.6]}]}]}))
    (f / "flow.mmd").write_text("graph TD; A-->B; B-->C;")
    (f / "doc.typ").write_text("= Render\nOne page of Typst.")
    (f / "probe.sh").write_text("ffmpeg -version | head -n 1 > out/v.txt\n")
    (f / "plot.py").write_text("import matplotlib.pyplot as plt\nplt.plot([1, 2, 3], [1, 4, 9])\nplt.savefig('out/plot.png')\n")
    # chem.run's script: the build-time probes of the chemistry interpreter (benzene sanitises, H2's SCF converges,
    # GRI-Mech 3.0's equilibrium keeps every element, NaCl is space group 225, and, where tblite is, water's GFN2-xTB
    # energy), written to out/result.json with NaCl as out/nacl.cif for chem.measure.
    (f / "chem_probe.py").write_text('import json, os\nos.environ["OMP_NUM_THREADS"] = "1"  # PySCF and tblite each bring an OpenMP runtime\nfrom pathlib import Path\nout = Path("out")\nprobes = {}\nfrom rdkit import Chem\nprobes["benzene_sanitises"] = Chem.MolFromSmiles("c1ccccc1") is not None\nfrom pyscf import gto, scf\nmf = scf.RHF(gto.M(atom="H 0 0 0; H 0 0 0.74", basis="sto-3g", verbose=0))\nenergy = mf.kernel()\nprobes["h2_scf_converged"] = bool(mf.converged)\nimport cantera as ct\ngas = ct.Solution("gri30.yaml")\ngas.TPX = 1500.0, ct.one_atm, "CH4:1, O2:2, N2:7.52"\nbefore = [gas.elemental_mass_fraction(e) for e in gas.element_names]\ngas.equilibrate("HP")\nafter = [gas.elemental_mass_fraction(e) for e in gas.element_names]\nprobes["gri30_elements_conserved"] = max(abs(a - b) for a, b in zip(before, after)) < 1e-7\nfrom pymatgen.core import Lattice, Structure\nfrom pymatgen.symmetry.analyzer import SpacegroupAnalyzer\nnacl = Structure.from_spacegroup("Fm-3m", Lattice.cubic(5.64), ["Na", "Cl"], [[0, 0, 0], [0.5, 0.5, 0.5]])\nprobes["nacl_spacegroup_225"] = SpacegroupAnalyzer(nacl).get_space_group_number() == 225\nnacl.to(filename=str(out / "nacl.cif"))\ntry:\n    from tblite.ase import TBLite\nexcept ImportError:\n    TBLite = None\nif TBLite is not None:\n    from ase.build import molecule\n    water = molecule("H2O")\n    water.calc = TBLite(method="GFN2-xTB", verbosity=0)\n    probes["water_gfn2_energy_ev"] = float(water.get_potential_energy())\n(out / "result.json").write_text(json.dumps({"converged": all(v is True for k, v in probes.items() if isinstance(v, bool)),\n                                             "scf_converged": bool(mf.converged), "energy_ev": float(energy) * 27.211386,\n                                             "seed": int(os.environ["RENDER_SEED"]), "probes": probes}, indent=1))\n')
    # cad.build's part: a 40 x 20 x 10 mm plate with a 4 mm hole and 2 mm vertical fillets (one solid, 7840 cubic
    # mm, measured), checked against its spec below; model.preview draws the STEP that case writes.
    (f / "plate.py").write_text("from build123d import *\nwith BuildPart() as p:\n    Box(40, 20, 10)\n"
                                "    with Locations((10, 0, 0)):\n        Hole(2)\n"
                                "    fillet(p.edges().filter_by(Axis.Z), 2)\nresult = p\n")
    # structure.frame's cantilever (a 2 m steel bar, 20 x 40 mm, 100 N at its tip: PL^3/3EI = 12.5 mm), and fea.solve's
    # problem on cad.build's plate: clamped at one end, pulled at the other with 10 MPa.
    (f / "cantilever.json").write_text(json.dumps({
        "nodes": {"A": [0, 0, 0], "B": [2, 0, 0]}, "supports": {"A": "fixed"}, "gravity": 0,
        "materials": {"steel": {"young": 200e9, "poisson": 0.3, "density": 7850, "yield": 250e6}},
        "sections": {"bar": {"shape": "rect", "b": 0.02, "h": 0.04}},
        "members": [{"name": "beam", "i": "A", "j": "B", "section": "bar", "material": "steel"}],
        "loads": [{"node": "B", "force": [0, 0, -100]}]}))
    (f / "pull.json").write_text(json.dumps({
        "kind": "static", "material": {"young": 200e9, "poisson": 0.3, "density": 7850, "yield": 250e6},
        "fixes": [{"where": {"x": -0.02}}], "loads": [{"where": {"x": 0.02}, "pressure": -1e7}]}))
    # mesh.collision's mesh: an L bracket as two overlapping boxes in one OBJ (3 x 1 x 1 and 1 x 1 x 3 units, sharing a
    # 1 x 1 x 1 corner), which the op unites into one solid of 5 cubic units and splits into at least two convex hulls.
    corners = [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0), (0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)]
    quads = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    obj = []
    for n, (low, size) in enumerate((((-1.5, -0.5, -0.5), (3, 1, 1)), ((-1.5, -0.5, -0.5), (1, 1, 3)))):
        obj += [f"v {low[0] + c[0] * size[0]} {low[1] + c[1] * size[1]} {low[2] + c[2] * size[2]}" for c in corners]
        obj += ["f " + " ".join(str(8 * n + i + 1) for i in q) for q in quads]
    (f / "bracket.obj").write_text("\n".join(obj) + "\n")
    # rig.build's spec: a two-bone arm along the bracket's long side, the second bone tracked by an IK control,
    # bound by weights given vertex by vertex (the bracket's corners lie 0.7 units off the bones, outside any
    # envelope): the long box's four far corners follow tip, every other corner root. nodes.build's spec: one
    # material and one geometry group, each read back.
    (f / "rig_spec.json").write_text(json.dumps({"schema": "render.rig_spec.v1", "bind": "weights", "bones": [
        {"name": "root", "head": [-1.5, 0, 0], "tail": [0, 0, 0]},
        {"name": "tip", "head": [0, 0, 0], "tail": [1.5, 0, 0], "parent": "root", "connect": True},
        {"name": "ik", "head": [1.5, 0, 0.5], "tail": [1.5, 0, 1.0], "deform": False}],
        "weights": {"bracket": {"tip": [[i, 1.0] for i in (1, 2, 5, 6)],
                                "root": [[i, 1.0] for i in (0, 3, 4, 7, *range(8, 16))]}},
        "constraints": [{"bone": "tip", "target": "ik", "type": "IK", "chain": 2}]}))
    # rig.spring's chains: rig.build's arm (rigged.blend, copied from its case) hangs under gravity for 24 frames.
    (f / "spring_chains.json").write_text(json.dumps({"schema": "render.spring_bones.v1", "chains": [
        {"bones": ["root", "tip"], "stiffness": 0.1, "damping": 0.1}]}))
    (f / "nodes_spec.json").write_text(json.dumps({"schema": "render.node_tree.v1", "trees": [
        {"name": "smoke_paint", "kind": "shader", "nodes": [
            {"name": "bsdf", "type": "ShaderNodeBsdfPrincipled", "inputs": {"Roughness": 0.3}},
            {"name": "out", "type": "ShaderNodeOutputMaterial", "location": [300, 0]}],
         "links": [["bsdf", "BSDF", "out", "Surface"]]},
        {"name": "smoke_grid", "kind": "geometry",
         "interface": [{"name": "Geometry", "in_out": "OUTPUT", "socket_type": "NodeSocketGeometry"}],
         "nodes": [{"name": "grid", "type": "GeometryNodeMeshGrid", "inputs": {"Vertices X": 4, "Vertices Y": 4}},
                   {"name": "out", "type": "NodeGroupOutput", "location": [300, 0]}],
         "links": [["grid", "Mesh", "out", "Geometry"]]}]}))
    # measure.mesh_match's candidate: the same bracket moved 0.02 units along x, so its six silhouettes and its Chamfer
    # distance against the bracket are close but not exact.
    (f / "bracket_shift.obj").write_text("\n".join(
        " ".join(["v", str(float(v.split()[1]) + 0.02), *v.split()[2:]]) if v.startswith("v ") else v for v in obj) + "\n")
    (f / "scene.py").write_text("from manim import *\nclass Dot1(Scene):\n    def construct(self):\n        self.add(Dot())\n")
    # No Blender API here: an empty scene script renders Blender's factory startup scene as it is.
    (f / "startup.py").write_text("# Blender's startup scene, rendered as it is\n")
    # blender.render's splat set: a 20 x 20 plane of red Gaussian splats in the 3D Gaussian splatting PLY layout
    # (position, normal, f_dc colour, logit opacity, log scale, rotation), which Blender imports as one point cloud.
    names = ("x", "y", "z", "nx", "ny", "nz", "f_dc_0", "f_dc_1", "f_dc_2", "opacity", "scale_0", "scale_1", "scale_2",
             "rot_0", "rot_1", "rot_2", "rot_3")
    rows = [(-2 + 4 * i / 19, -2 + 4 * j / 19, 0.0, 0.0, 0.0, 0.0, 1.418, -1.418, -1.418, 6.0, -1.7, -1.7, -6.2,
             1.0, 0.0, 0.0, 0.0) for i in range(20) for j in range(20)]
    (f / "splat_plane.ply").write_bytes(
        ("ply\nformat binary_little_endian 1.0\nelement vertex %d\n" % len(rows)
         + "".join("property float %s\n" % n for n in names) + "end_header\n").encode()
        + b"".join(struct.pack("<17f", *r) for r in rows))
    # blender.render's molecules: crambin's four cysteines (1CRN residues 3, 4, 32 and 40, 24 atoms) and their two
    # disulfides, 3-40 and 4-32, as a .pdb whose CONECT records state them and an mmCIF whose struct_conn rows do.
    # Molecular Nodes reads the .pdb's two bonds and misses the mmCIF's, which blender_molecules.py adds (added_bonds 2).
    cys = [(3, 13.488, 11.241, 8.417, 13.660, 10.707, 9.787, 12.269, 10.431, 10.323, 11.393, 11.308, 10.185,
            14.368, 11.748, 10.691, 15.885, 12.426, 10.016),
           (4, 12.019, 9.272, 10.928, 10.646, 8.991, 11.408, 10.654, 8.793, 12.919, 11.659, 8.296, 13.491,
            10.057, 7.752, 10.682, 9.837, 8.018, 8.904),
           (32, 6.710, 11.631, 9.992, 8.140, 11.694, 9.635, 8.500, 13.141, 9.206, 7.581, 13.949, 8.944,
            8.504, 10.686, 8.530, 8.048, 8.987, 8.881),
           (40, 19.827, 12.110, 11.642, 18.504, 12.312, 12.298, 18.684, 12.451, 13.784, 19.533, 11.718, 14.362,
            17.582, 11.117, 11.996, 17.199, 10.929, 10.237)]
    atoms = [(k * 6 + j + 1, name, name[0], row[0], row[1 + 3 * j:4 + 3 * j]) for k, row in enumerate(cys)
             for j, name in enumerate(("N", "CA", "C", "O", "CB", "SG"))]
    (f / "cys.pdb").write_text("".join(
        "ATOM  %5d  %-3s CYS A%4d    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n" % (n, name, res, *xyz, el)
        for n, name, el, res, xyz in atoms) + "CONECT    6   24\nCONECT   12   18\nEND\n")
    (f / "cys.cif").write_text("data_cys\nloop_\n" + "".join("_atom_site.%s\n" % c for c in (
        "group_PDB", "id", "type_symbol", "label_atom_id", "label_alt_id", "label_comp_id", "label_asym_id",
        "label_seq_id", "Cartn_x", "Cartn_y", "Cartn_z", "auth_seq_id", "auth_comp_id", "auth_asym_id",
        "auth_atom_id", "pdbx_PDB_model_num")) + "".join(
        "ATOM %d %s %s . CYS A %d %.3f %.3f %.3f %d CYS A %s 1\n" % (n, el, name, res, *xyz, res, name)
        for n, name, el, res, xyz in atoms) + "#\nloop_\n" + "".join("_struct_conn.%s\n" % c for c in (
        "id", "conn_type_id", "ptnr1_label_asym_id", "ptnr1_label_seq_id", "ptnr1_label_atom_id",
        "ptnr1_auth_asym_id", "ptnr1_auth_seq_id", "ptnr2_label_asym_id", "ptnr2_label_seq_id",
        "ptnr2_label_atom_id", "ptnr2_auth_asym_id", "ptnr2_auth_seq_id"))
        + "disulf1 disulf A 3 SG A 3 A 40 SG A 40\ndisulf2 disulf A 4 SG A 4 A 32 SG A 32\n#\n")
    (f / "box.json").write_text(json.dumps({"objects": [{"box": [200, 140, 440, 340], "label": "red box"}]}))
    # blender.render's liquid: a 32-resolution Mantaflow dam break, built by a GPL scene script that ships with the
    # worker (Blender Python stays out of this recipe).
    shutil.copyfile("/opt/render/render/worker/liquid_smoke_scene.py", f / "liquid_scene.py")
    shutil.copyfile("/opt/render/render/worker/gas_smoke_scene.py", f / "gas_scene.py")
    (f / "clipbox.json").write_text(json.dumps({"objects": [{"box": [60, 40, 260, 200]}]}))
    # motion.match's path (a 3 m walk, then a second's stand) and motion.retarget's source: a three-frame BVH with the CMU skeleton's
    # names (hips, spine, neck, head, arms, legs), rising and bending the knees a little; the figure is human.build's.
    (f / "walk_path.json").write_text(json.dumps({"schema": "render.motion_path.v1", "fps": 30, "points": [
        {"at": [0, 0], "intent": "walk"}, {"at": [0, -3], "intent": "walk", "hold_s": 1}]}))
    joints = [("Hips", None, (0, 0, 0)), ("LowerBack", "Hips", (0, 1, 0)), ("Spine", "LowerBack", (0, 2, 0)),
              ("Spine1", "Spine", (0, 2, 0)), ("Neck", "Spine1", (0, 2, 0)), ("Head", "Neck", (0, 1.5, 0))]
    for side, x in (("Left", 1), ("Right", -1)):
        joints += [(f"{side}Shoulder", "Spine1", (x, 1.5, 0)), (f"{side}Arm", f"{side}Shoulder", (x * 1.5, 0, 0)),
                   (f"{side}ForeArm", f"{side}Arm", (x * 3, 0, 0)), (f"{side}Hand", f"{side}ForeArm", (x * 3, 0, 0)),
                   (f"{side}UpLeg", "Hips", (x * 1.5, -0.5, 0)), (f"{side}Leg", f"{side}UpLeg", (0, -7, 0)),
                   (f"{side}Foot", f"{side}Leg", (0, -7, 0)), (f"{side}ToeBase", f"{side}Foot", (0, -0.5, 2))]
    order = []
    def bvh_joint(name, depth):
        order.append(name)
        offset = next(o for n, _, o in joints if n == name)
        kids = [n for n, parent, _ in joints if parent == name]
        head = "ROOT" if depth == 0 else "JOINT"
        channels = "6 Xposition Yposition Zposition" if depth == 0 else "3"
        text = f"{head} {name}\n{{\nOFFSET {offset[0]} {offset[1]} {offset[2]}\nCHANNELS {channels} Zrotation Xrotation Yrotation\n"
        text += "".join(bvh_joint(k, depth + 1) for k in kids) or "End Site\n{\nOFFSET 0 1 0\n}\n"
        return text + "}\n"
    hierarchy = bvh_joint("Hips", 0)
    def frame(k):
        values = {n: [0.0, 0.0, 0.0] for n in order}
        values["LeftLeg"][1] = values["RightLeg"][1] = 10.0 * k   # knees bend (X rotation)
        return " ".join(f"{v:g}" for v in [0, 15 - 0.2 * k, k] + [x for n in order for x in values[n]])
    (f / "step.bvh").write_text("HIERARCHY\n" + hierarchy + "MOTION\nFrames: 3\nFrame Time: 0.0333333\n"
                                + "".join(frame(k) + "\n" for k in range(3)))
    # puppet.render: a four-part puppet (torso, an arm the BVH's left arm turns, a head and a mouth with an open sprite)
    # drawn 10 frames at 10 fps over curves, step.bvh and a face whose jawOpen rises and falls.
    for name, size, colour in (("p_torso", "60x120", "0xc05030"), ("p_arm", "20x90", "0x3050c0"),
                               ("p_head", "50x50", "0xf0c8a0"), ("p_mouth", "20x4", "0x5a1414"),
                               ("p_mouth_open", "20x12", "0x5a1414")):
        sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", f"color=c={colour}:s={size}", "-frames:v", "1",
           str(f / f"{name}.png"))
    (f / "puppet_rig.json").write_text(json.dumps({
        "schema": "render.puppet_rig.v1", "size": [320, 240], "fps": 10, "background": "#e8e4d8", "px_per_m": 100,
        "ground_y": 230, "parts": [
            {"id": "torso", "image": "p_torso.png", "pivot": [30, 120], "at": [160, 200], "contact": [30, 120]},
            {"id": "arm", "image": "p_arm.png", "pivot": [10, 5], "at": [55, 10], "parent": "torso", "z": 1,
             "joint": "LeftArm", "toward": "LeftForeArm", "aim": [10, 85], "limits": [-180, 180]},
            {"id": "head", "image": "p_head.png", "pivot": [25, 50], "at": [30, 0], "parent": "torso"},
            {"id": "mouth", "image": "p_mouth.png", "sprites": {"open": "p_mouth_open.png"}, "pivot": [10, 2],
             "at": [25, 38], "parent": "head", "z": 2}],
        "mouth": {"part": "mouth", "sprites": [["image", 0], ["open", 0.3]]}}))
    (f / "puppet.curves.jsonl").write_text("".join(json.dumps(r) + "\n" for r in (
        {"part": "head", "ch": "rot", "f": 0, "v": 0}, {"part": "head", "ch": "rot", "f": 9, "v": 12})))
    (f / "puppet_face.json").write_text(json.dumps({"schema": "render.face_curves.v1", "fps": 30, "skin": {
        "jawOpen": [round(0.5 + 0.5 * math.sin(k / 3), 4) for k in range(30)]}}))
    # human.build's cast: the smallest figure (the pack's plain face parts, the game skeleton, the 52 ARKit keys).
    (f / "smoke_cast.json").write_text(json.dumps({"schema": "render.human_cast.v1", "name": "smoke",
                                                   "skin": "young_caucasian_male.mhmat"}))
    # previs.render, matte.render and board.from_previs (worker/previs.py, worker/board.py): one proxy figure on a floor
    # in one 10-frame shot at 160x90 (clay, its three key frames), a matte of one painted card with the figure on the
    # ground, and a one-panel board over a stand-in dump (resolution and one shot, no frames: B00 fails, the op exits 0).
    previs_scene = {"schema": "render.previs_scene.v1", "fps": 10, "resolution": [160, 90],
                    "set": [{"id": "floor", "kind": "plane", "location": [0, 0, 0], "size": [6, 6, 0]}],
                    "figures": [{"id": "a", "keys": [{"f": 0, "location": [0, 0, 0], "facing_deg": 0}]}],
                    "lights": [{"id": "sun", "kind": "sun", "location": [2, -2, 4], "aim": [0, 0, 0], "energy": 3}],
                    "shots": [{"id": "S01", "frame_in": 0, "frame_out": 9, "size": "MS", "subjects": ["a"],
                               "camera": {"focal_mm": 35, "keys": [{"f": 0, "location": [0, -4, 1.4],
                                                                    "look_at": [0, 0, 1.2]}]}}]}
    (f / "smoke_previs.json").write_text(json.dumps(previs_scene))
    (f / "smoke_matte.json").write_text(json.dumps({
        "schema": "render.matte.v1", "resolution": [160, 90],
        "camera": {"location": [0, -20, 1.6], "look_at": [0, 0, 1.6], "focal_mm": 35},
        "layers": [{"id": "plate", "image": "still.png", "depth_m": 60}],
        "figures": [{"id": "walker", "height_m": 1.75, "location": [1, 4, 0]}], "key": {"azimuth_deg": 225}}))
    (f / "smoke_dump.json").write_text(json.dumps({"schema": "render.previs_dump.v1", "mode": "previs",
                                                   "resolution": [160, 90], "shots": [{"id": "S01", "frames": []}]}))
    (f / "smoke_panels.json").write_text(json.dumps({"schema": "studio.panels.v1", "panels": [
        {"id": "p01", "camera_ref": {"shot": "S01", "frame": 0}, "duration_frames": 10, "action": "A stands",
         "dialogue": [{"id": "l1", "speaker": "a", "text": "Hello."}]}]}))
    shutil.copyfile(f / "still.png", f / "S01_0000.png")
    # story.compile and interactive.play (worker/story.py, worker/play.py): a two-ending story with a told fact and a
    # handed prop (clean on every path), a two-choice ink, a web game that wins when it walks right ten ticks, and,
    # where the image carries Godot (the second tool wave), the same game as a Godot project.
    (f / "smoke_story.json").write_text(json.dumps({
        "schema": "studio.story.v1", "title": "Smoke", "fps": 24,
        "cast": {"mara": {"name": "Mara", "voice": "vivian"}, "ben": {"name": "Ben", "voice": "ryan"}},
        "places": {"kitchen": {"marks": {"mara": [0, 0], "ben": [1.6, 0.4]}}}, "props": ["key"], "facts": ["code"],
        "start": {"scene": "s1", "at": {"mara": "kitchen", "ben": "kitchen"}, "holds": {"mara": ["key"]},
                  "knows": {"mara": ["code"]}},
        "scenes": [
            {"id": "s1", "place": "kitchen", "beats": [
                {"id": "b1", "line": {"speaker": "mara", "to": "ben", "text": "The code is four ones."}, "tells": ["code"]},
                {"id": "b2", "action": "Mara slides the key across.", "who": "mara",
                 "effects": {"give": [{"from": "mara", "to": "ben", "prop": "key"}]}}],
             "choices": [{"text": "Open the door", "to": "s2"}, {"text": "Wait", "to": "s3"}]},
            {"id": "s2", "place": "kitchen", "beats": [{"id": "b3", "line": {"speaker": "ben", "to": "mara",
                                                                             "text": "Four ones. It opens."}, "uses": ["key"]}],
             "end": "inside"},
            {"id": "s3", "place": "kitchen", "beats": [{"id": "b4", "line": {"speaker": "ben", "text": "Later, then."}}],
             "end": "outside"}]}))
    (f / "smoke.ink").write_text("Mara waits by the door.\n* [Knock] -> knock\n* [Leave] -> leave\n=== knock ===\n"
                                 "Ben opens it.\n-> END\n=== leave ===\nThe hall is quiet.\n-> END\n")
    (f / "smoke_input.json").write_text(json.dumps({
        "schema": "studio.input_script.v1", "fps": 30, "ticks": 30, "stall_ticks": 20,
        "inputs": [{"tick": 0, "action": "right", "down": True}],
        "milestones": [{"name": "won", "key": "won", "equals": True}], "goal": "won"}))
    with zipfile.ZipFile(f / "smoke_web.zip", "w") as z:
        z.writestr("index.html", "<!doctype html><html><body><script>\n"
                   "const s = {x: 0, won: false, r: Math.random()}; const held = new Set();\n"
                   "window.__game = {actions: ['right'], sendAction(n, d) { d ? held.add(n) : held.delete(n); },\n"
                   "  step(dt) { if (held.has('right')) s.x += 1; s.won = s.x >= 10; }, getState() { return s; }};\n"
                   "</script></body></html>\n")
    # The same engine driving a page (the map's web.play): a click whose 100 ms timer runs on the player's clock turns
    # the page red and hides the button; four DOM assertions and a red reference frame must hold.
    with zipfile.ZipFile(f / "smoke_page.zip", "w") as z:
        z.writestr("index.html", "<!doctype html><html><head><style>body{margin:0;background:#22aa66}</style></head>"
                   "<body><button id='go' style='position:absolute;left:4px;top:4px'>Go</button>"
                   "<p id='msg' style='display:none'></p><script>\n"
                   "document.getElementById('go').addEventListener('click', () => setTimeout(() => {\n"
                   "  document.body.style.background = '#cc3333'; document.body.dataset.state = 'done';\n"
                   "  document.getElementById('go').style.display = 'none';\n"
                   "  document.getElementById('msg').textContent = 'done ' + performance.now(); }, 100));\n"
                   "</script></body></html>\n")
    (f / "smoke_page_input.json").write_text(json.dumps({
        "schema": "studio.input_script.v1", "fps": 10, "ticks": 5, "stall_ticks": 4, "drive": "page",
        "viewport": [64, 48], "steps": [{"tick": 1, "do": "click", "selector": "#go"}],
        "dom": [{"tick": 0, "selector": "#go", "visible": True}, {"tick": 2, "selector": "#go", "visible": False},
                {"tick": 2, "selector": "#msg", "text": "done 200"},
                {"tick": 2, "selector": "body", "attr": "data-state", "value": "done"}],
        "checkpoints": [{"tick": 3, "name": "after", "reference": "smoke_page_ref.png"}]}))
    sh(FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0xcc3333:s=64x48,format=rgb24", "-frames:v", "1",
       str(f / "smoke_page_ref.png"))
    # Determinism (web.play): a page that reads everything a page can read off the real clock or the machine (new
    # Date(), crypto ids, idle callbacks, element.animate, a smooth scroll, a lazily decoded image) is played twice;
    # the determinism blocker holds every tick's hash, three screenshots' hashes among them, equal in both runs.
    with zipfile.ZipFile(f / "smoke_jitter.zip", "w") as z:
        z.writestr("index.html", "<!doctype html><html><head><style>body{margin:0;height:400px;font:10px sans-serif}"
                   "#box{position:absolute;left:0;top:20px;width:16px;height:16px;background:#3366cc}"
                   "#far{position:absolute;top:300px}</style></head><body><p id='when'></p><div id='box'></div>"
                   "<img id='pic' loading='lazy' decoding='async' width='8' height='8' src=\"data:image/svg+xml,"
                   "%3Csvg xmlns='http://www.w3.org/2000/svg' width='8' height='8'%3E%3Crect width='8' height='8' "
                   "fill='%23cc9900'/%3E%3C/svg%3E\"><p id='far'>far</p><p id='ids'></p><script>\n"
                   "document.getElementById('when').textContent = new Date().toISOString();\n"
                   "document.getElementById('box').animate([{transform: 'translateX(0)'}, {transform: 'translateX(40px)'}],"
                   " {duration: 1000, fill: 'forwards'});\n"
                   "requestIdleCallback(() => { document.getElementById('ids').textContent = crypto.randomUUID() + ' '"
                   " + new Date().getMilliseconds(); });\n"
                   "document.addEventListener('click', () => document.getElementById('far').scrollIntoView("
                   "{behavior: 'smooth'}));\n"
                   "</script></body></html>\n")
    (f / "smoke_jitter_input.json").write_text(json.dumps({
        "schema": "studio.input_script.v1", "fps": 10, "ticks": 8, "stall_ticks": 8, "drive": "page",
        "viewport": [64, 48], "steps": [{"tick": 3, "do": "click", "selector": "body"}],
        "dom": [{"tick": 0, "selector": "#when", "text": "2026-01-01T00:00:00.000Z"}],
        "checkpoints": [{"tick": 1, "name": "early"}, {"tick": 4, "name": "scrolled"}, {"tick": 7, "name": "late"}]}))
    # material.synth (worker/material.py): a small brick wall with concrete joints must tile and stay measured.
    (f / "smoke_material.json").write_text(json.dumps({
        "schema": "studio.material_graph.v1", "name": "smoke_wall", "size": 256, "seed": 3, "tile_m": 1.0,
        "base": "Brick", "pattern": "bricks", "second": "Concrete", "rows": 8, "cols": 4, "joint": 0.1,
        "variation": 0.15, "relief_mm": 5, "dirt": 0.2, "objects": ["Wall"]}))
    with zipfile.ZipFile(f / "smoke_godot.zip", "w") as z:
        z.writestr("project.godot", 'config_version=5\n\n[application]\nconfig/name="smoke"\n'
                   'run/main_scene="res://main.tscn"\n\n[input]\nright={"deadzone": 0.5, "events": []}\n')
        z.writestr("main.tscn", '[gd_scene load_steps=2 format=3]\n\n[ext_resource type="Script" path="res://main.gd" '
                   'id="1"]\n\n[node name="Main" type="Node2D" groups=["render_state"]]\nscript = ExtResource("1")\n')
        z.writestr("main.gd", "extends Node2D\n\nvar x := 0\n\n\nfunc _physics_process(_delta: float) -> void:\n"
                   "\tif Input.is_action_pressed(\"right\"):\n\t\tx += 1\n\n\nfunc get_state() -> Dictionary:\n"
                   "\treturn {\"x\": x, \"won\": x >= 10}\n")
    # Two objects, a box and a point: every object after the first is prompted by a later call into the session, which
    # a one-object case never exercises (the "maskmem_features ... cannot be empty" stop of 2026-11-26).
    (f / "clipboxes.json").write_text(json.dumps({"objects": [{"box": [60, 40, 260, 200]},
                                                              {"points": [[160, 200]], "point_labels": [1]}]}))
    (f / "report.html").write_text('<!doctype html><html><head><meta charset="UTF-8"></head><body><h1>月度报告</h1><p>简体中文 text</p><img src="still.png" width="160"></body></html>', encoding="utf-8")
    # A page without GSAP that paints its colour on the body: every image captures it, and the frame must show it.
    (f / "plain.html").write_text('<!doctype html><html><body style="margin:0;background:#2a6"><div id="root" data-composition-id="main" data-width="320" data-height="240" data-duration="1" style="width:320px;height:240px"></div></body></html>')
    (f / "index.html").write_text('<!doctype html><html><head><meta charset="UTF-8"><script src="vendor/gsap.min.js"></script></head><body><div id="root" data-composition-id="main" data-width="64" data-height="64" data-duration="1" style="background:#123"></div><script>window.__timelines={main:gsap.timeline({paused:true})};</script></body></html>')
    # Fixtures of the 13 Dec 2026 rows: three bars on one baseline with their data, a page's tokens and its styles, a
    # 20 mm box as ASCII STL, three play summaries that reached their goal, a one-slide deck and three timed words.
    (f / "bars.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="120" height="110">'
                                '<rect x="10" y="90" width="20" height="10"/><rect x="40" y="80" width="20" height="20"/>'
                                '<rect x="70" y="60" width="20" height="40"/></svg>')
    (f / "bars.json").write_text(json.dumps([1, 2, 4]))
    # motion.spring's chain (a three-link cape under a moving anchor) and puppet.from_layers' one-layer drawing
    # an ICC profile for image.print_export's LittleCMS conversion: the built-in sRGB, written by Pillow's ImageCms
    sh("/opt/tools/gfx/bin/python", "-c", "import sys; from PIL import ImageCms; open(sys.argv[1], 'wb').write("
       "ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes())", str(f / "press.icc"))
    (f / "chains.json").write_text(json.dumps({"schema": "render.spring_chains.v1", "fps": 24, "frames": 24, "chains": [
        {"id": "cape", "anchor": [[0, 100, 100], [12, 300, 100]], "links": [40, 40, 30], "parts": ["c1", "c2", "c3"]}]}))
    (f / "lines.json").write_text(json.dumps({"schema": "render.perspective_lines.v1", "size": [640, 480], "groups": [
        {"axis": "x", "lines": [[0, 100, 300, 190], [0, 400, 300, 250]]},
        {"axis": "y", "lines": [[640, 120, 400, 190], [640, 380, 400, 260]]}]}))
    with zipfile.ZipFile(f / "puppet.ora", "w") as ora:
        ora.writestr("mimetype", "image/openraster")
        ora.writestr("stack.xml", '<image w="640" h="480"><stack><layer name="body" src="data/body.png" x="0" y="0"/></stack></image>')
        ora.write(f / "still.png", "data/body.png")
    # splat.camera_path's scene: 64 opaque points on a unit cube's corners and edges, ASCII PLY with opacity.
    (f / "cloud.ply").write_text("ply\nformat ascii 1.0\nelement vertex 64\nproperty float x\nproperty float y\n"
                                 "property float z\nproperty float opacity\nend_header\n"
                                 + "".join(f"{i % 4 - 1.5} {(i // 4) % 4 - 1.5} {i // 16 - 1.5} 4\n" for i in range(64)))
    # Fixtures of the 14 Dec 2026 delivery rows: named numbers and a one-section report, a lab's tests and its solution,
    # and a task scene of a table and a cabinet with three cubes.
    (f / "rep_numbers.json").write_text(json.dumps({"success": {"value": 0.92, "interval": [0.88, 0.95], "digits": 2}}))
    (f / "rep_doc.json").write_text(json.dumps({"title": "Smoke", "sections": [{"heading": "Result", "text": "Success {{success}}."}]}))
    (f / "lab_tests.py").write_text("def test_square():\n    assert sub.square(3) == 9\n")
    (f / "lab_solution.py").write_text("def square(x):\n    return x * x\n")
    (f / "asm_base.obj").write_text("v 0 0 0\nv 0 0 1\nv 0 1 0\nv 0 1 1\nv 1 0 0\nv 1 0 1\nv 1 1 0\nv 1 1 1\n"
                                    "f 1 2 4 3\nf 5 7 8 6\nf 1 5 6 2\nf 3 4 8 7\nf 1 3 7 5\nf 2 6 8 4\n")
    (f / "asm.json").write_text(json.dumps({"parts": [{"name": "base", "mesh": "asm_base.obj"}]}))
    (f / "odom.csv").write_text("t,left,right,x,y,yaw\n" + "".join(
        f"{k},{k * 0.1},{k * (0.1 if k < 10 else 0.2)},{0.005 * k},{0.0 if k < 10 else 0.0001 * (k - 9) ** 2},{0.0 if k < 10 else 0.02 * (k - 9)}\n"
        for k in range(20)))
    (f / "task_scene.json").write_text(json.dumps({"fixtures": [{"kind": "table", "name": "table"}, {"kind": "cabinet", "name": "cab", "pos": [1.2, 0]}],
                                                   "objects": [{"name": "cube", "shape": "box", "size": [0.025, 0.025, 0.025], "on": "table", "count": 3}]}))
    (f / "tokens.json").write_text(json.dumps({"color": {"ink": "#111111", "paper": "#ffffff"}, "size": [16], "space": [8],
                                               "pairs": [{"text": "ink", "on": "paper", "min": 4.5}]}))
    (f / "tokens.css").write_text("p { color: #111111; background: #ffffff; font-size: 16px; margin: 8px; }\n")
    corners = [(x, y, z) for x in (0, 20) for y in (0, 20) for z in (0, 20)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]   # outward, as quads
    stl = ["solid box"]
    for a, b, c, d in faces:
        for tri in ((a, b, c), (a, c, d)):
            stl += ["facet normal 0 0 0", "outer loop", *("vertex %d %d %d" % corners[i] for i in tri), "endloop", "endfacet"]
    (f / "box.stl").write_text("\n".join(stl + ["endsolid box"]) + "\n")
    # the robot model rows' arm: a base, a limited shoulder hinge with a geared motor, and a forearm
    (f / "arm.xml").write_text('<mujoco model="arm"><worldbody><body name="base" pos="0 0 0.5">'
                               '<geom name="base_box" type="box" size="0.05 0.05 0.05" mass="2"/>'
                               '<body name="upper" pos="0.1 0 0.05"><joint name="shoulder" axis="0 1 0" range="-1 1.5"/>'
                               '<geom name="tip" type="capsule" fromto="0 0 0 0.3 0 0" size="0.02" mass="1"/>'
                               '</body></body></worldbody><actuator><motor name="m" joint="shoulder" '
                               'ctrlrange="-1 1" gear="20"/></actuator></mujoco>\n')
    # that arm put into a room by robot.place, then moved there by robot.move; its range read in radians, since
    # MuJoCo's degrees leave the joint above 2.5 degrees of travel and both cases outside it
    (f / "arm_rad.xml").write_text((f / "arm.xml").read_text().replace('<worldbody>', '<compiler angle="radian"/><worldbody>'))
    (f / "room.xml").write_text('<mujoco model="room"><worldbody><geom name="floor" type="plane" size="2 2 0.1"/>'
                                '<body name="shelf" pos="0.4 0 0.1"><geom type="box" size="0.1 0.2 0.1"/></body></worldbody></mujoco>')
    (f / "arm_place.json").write_text(json.dumps({"tool": {"body": "upper", "pos": [0.3, 0, 0]}, "base": {"x": [-1, 0]},
                                                  "targets": [{"name": "low", "pos": [0.3866, 0, 0.4613]}]}))
    (f / "arm_moves.json").write_text(json.dumps({"tool": {"site": "tip_site"}, "steps": [
        {"name": "down", "joints": {"shoulder": 0.5}}]}))
    (f / "arm_site.xml").write_text((f / "arm_rad.xml").read_text().replace('size="0.02" mass="1"/>', 'size="0.02" mass="1"/><site name="tip_site" pos="0.3 0 0"/>'))
    # robot.walk's G1: the pinned model without its meshes, since its masses are written out and its soles are spheres
    g1 = pathlib.Path("/opt/tools/share/robot-models/unitree_g1/g1.xml")
    if g1.is_file():
        (f / "g1_plain.xml").write_text(re.sub(r'<(?:geom|mesh)\b[^>]*\b(?:mesh|file)="[^>]*/>', "", g1.read_text()))
    (f / "g1_walk.json").write_text(json.dumps({"steps": 5, "forward": 0.5}))
    (f / "g1_pose.json").write_text(json.dumps({"poses": [{"id": "stand", "clip": "cmu.82_08", "at_s": 0.5}]}))
    # a kitchen for physics.compose, a held cup for task.check, and a box on a ramp for contact.drake
    (f / "kitchen_scene.json").write_text(json.dumps({"drive_joints": True, "fixtures": [
        {"kind": "counter", "name": "counter"}, {"kind": "fridge", "name": "fridge", "pos": [1.1, 0]},
        {"kind": "microwave", "name": "oven", "on": "counter.top"}], "objects": [{"kind": "mug", "name": "mug", "on": "fridge.level1"}]}))
    (f / "held.xml").write_text('<mujoco><worldbody><body name="left" pos="-0.05 0 0.5"><geom type="box" size="0.01 0.02 0.03"/></body>'
                                '<body name="right" pos="0.05 0 0.5"><geom type="box" size="0.01 0.02 0.03"/></body>'
                                '<body name="cup"><freejoint/><geom type="box" size="0.0401 0.03 0.05"/></body></worldbody></mujoco>')
    (f / "held.json").write_text(json.dumps({"time": 0, "qpos": [0, 0, 0.5, 1, 0, 0, 0]}))
    (f / "held_goal.json").write_text(json.dumps({"goal": {"and": [{"is": "grasped", "a": "cup", "fingers": ["left", "right"]},
                                                                   {"is": "upright", "a": "cup"}]}}))
    (f / "ramp.xml").write_text('<mujoco><worldbody><body name="ramp" pos="0 0 -0.05"><geom type="box" size="1 0.5 0.05"/></body>'
                                '<body name="box" pos="0 0 0.02"><freejoint/><geom type="box" size="0.05 0.05 0.02" mass="0.5"/></body>'
                                '</worldbody></mujoco>')
    (f / "ramp_scene.json").write_text(json.dumps({"surface": {"friction": 0.5}, "slide": {"body": "box", "on": "ramp"}}))
    (f / "arm_limits.json").write_text(json.dumps({"clearance": [{"a": "tip", "b": "base_box", "min_m": 0.01}],
                                                   "motors": [{"joint": "shoulder", "stall_torque": 1.0,
                                                               "no_load_speed": 50, "ratio": 20}]}))
    for n, tick in enumerate((10, 12, 20), 1):
        (f / f"play{n}.json").write_text(json.dumps({"goal": "won", "goal_tick": tick, "milestones": {"won": tick},
                                                     "stalls": 0, "diverged": False}))
    (f / "deck.md").write_text("---\nmarp: true\n---\n\n# Smoke\n\none line\n\n---\n\n# Two\n\n- a point\n")
    # mesh.skin_transfer: a two-bone arm (a 0.05 m tube, 0 to 0.6 m) and a sleeve 1 cm outside it over its upper half.
    def tube(radius, z0, z1, rings=12, around=12):
        v = [[radius * math.cos(2 * math.pi * a / around), radius * math.sin(2 * math.pi * a / around),
              z0 + (z1 - z0) * r / rings] for r in range(rings + 1) for a in range(around)]
        faces = []
        for r in range(rings):
            for a in range(around):
                i, j = r * around + a, r * around + (a + 1) % around
                faces += [[i, j, i + around], [j, j + around, i + around]]
        return v, faces
    arm_v, arm_f = tube(0.05, 0.0, 0.6)
    upper = [[i, round(min(1.0, max(0.0, (0.4 - p[2]) / 0.2)), 4)] for i, p in enumerate(arm_v)]
    (f / "arm_skin.json").write_text(json.dumps({"vertices": arm_v, "faces": arm_f, "groups": {
        "upper": [[i, w] for i, w in upper if w > 0], "lower": [[i, round(1 - w, 4)] for i, w in upper if w < 1]}}))
    sleeve_v, sleeve_f = tube(0.06, 0.3, 0.6)
    (f / "sleeve.json").write_text(json.dumps({"vertices": sleeve_v, "faces": sleeve_f}))
    (f / "demo.tape").write_text("Output ignored.gif\nSet FontSize 20\nSet Width 640\nSet Height 320\n"
                                 "Type \"cat note.txt\"\nEnter\nSleep 1s\n")
    (f / "note.txt").write_text("Render Box records terminals\n")
    (f / "deck.json").write_text(json.dumps({"slides": [{"title": "Smoke", "bullets": ["one line", "a second line"],
                                                         "notes": "said aloud"}]}))
    said = [{"word": "hello", "start": 0.0, "end": 0.4}, {"word": "big", "start": 0.45, "end": 0.7},
            {"word": "world", "start": 0.9, "end": 1.4}]
    (f / "words.json").write_text(json.dumps({"words": said, "segments": [{"text": "hello big world", "words": said}]}))
    # motion.gesture's cues and face.expression's keys (the people tools, on step.bvh's figure)
    (f / "gesture_cues.json").write_text(json.dumps({"cues": [{"at_s": 0.0, "gesture": "wave_right"}]}))
    # one line for audio.speak.cpu
    (f / "kokoro_lines.json").write_text(json.dumps({"lines": [{"text": "The kettle is on the stove."}]}))
    (f / "expression_keys.json").write_text(json.dumps({"seconds": 2.0, "keys": [{"at_s": 0.0, "expression": "neutral"},
                                                                               {"at_s": 0.5, "expression": "joy"}]}))


#: interactive.play's engines that only an image's own bake proves (the worker's tool_run.BAKE_PROVEN_ENGINES, their one
#: list): a failing case is reported, with its log tail, and does not fail the bake. The image's IMAGE.json keeps this
#: report (versions.tool_ops), and the worker refuses an engine whose case did not pass here, and on any image with no
#: such report (tool_run.play_engines_proven).
from render.worker.tool_run import BAKE_PROVEN_ENGINES


# NEEDS_WEIGHTS: a case whose weight set (images/weights/<set>.json) is pulled on demand runs only on a machine that
# already holds the set, and is skipped until the set is mirrored. No image carries these weights.
def installed(path):
    """Whether this image holds a program or package (a glob under /opt/tools): its case runs only there. Imported away
    from an image (preflight.smoke_scope, which writes images/proven/), every case counts: else the record of a proven
    image leaves out what the bake ran (cad.build and mesh.collision, 21 Dec 2026)."""
    return __name__ != "__main__" or any(pathlib.Path("/").glob(path.lstrip("/")))


def mirrored(name):
    return os.path.isdir(os.path.join(WEIGHTS_ROOT, name))


CASES = [
    ("web.snapshot", {"at": 0}, ["index.html"], ["frame.png"]),
    ("web.capture", {"fps": 1}, ["plain.html"], ["capture.mp4"]),
    ("glsl.render", {"shader": "wave.frag", "seconds": 1, "width": 64, "height": 64, "fps": 10}, ["wave.frag"], ["shader.mp4"]),
    # glsl.render's webgl-noise libraries put in front of a shader that calls three of them
    ("glsl.render", {"shader": "noise.frag", "noise": ["simplex3d", "cellular2d", "psrdnoise2d"], "still": True, "width": 64,
                     "height": 64}, ["noise.frag"], ["frame.png"]),
    ("lottie.render", {"animation": "blank.json"}, ["blank.json"], ["lottie.mp4"]),
    ("manim.render", {"script": "scene.py", "scene": "Dot1", "quality": "l", "format": "png"}, ["scene.py"], ["Dot1.png"]),
    ("mermaid.render", {"diagram": "flow.mmd", "format": "png"}, ["flow.mmd"], ["diagram.png"]),
    ("graphviz.render", {"graph": "graph.dot", "format": "png"}, ["graph.dot"], ["graph.png"]),
    ("d2.render", {"diagram": "arch.d2", "layout": "elk"}, ["arch.d2"], ["diagram.svg"]),
    ("tokens.build", {"tokens": "tokens.json", "platforms": ["css", "android"]}, ["tokens.json"], ["css/variables.css", "android/tokens.xml", "tokens-report.json"]),
    # the measures write their report whatever its verdict
    ("measure.replay", {"record": "record.json", "rerun": "record.json"}, ["record.json"], ["metrics.json"]),
    ("measure.motion", {"motion": "motion.json"}, ["motion.json"], ["metrics.json"]),
    ("measure.cuts", {"video": "clip.mp4"}, ["clip.mp4"], ["metrics.json"]),
    # both timeline formats, the otio file read back by the image's own OpenTimelineIO
    ("edit.export", {"timeline": "cut.json", "captions": "cut.srt"}, ["cut.json", "cut.srt", "clip.mp4", "clip_again.mp4", "tone.wav"], ["edit.zip", "report.json"]),
    ("edit.export", {"timeline": "cut.json", "format": "edl"}, ["cut.json", "clip.mp4", "clip_again.mp4", "tone.wav"], ["edit.zip", "report.json"]),
    # a copy of the clip stands for the remake: the face finder, the report and the sheet all run
    ("measure.remake", {"candidate": "clip_again.mp4", "reference": "clip.mp4", "length": "free"}, ["clip_again.mp4", "clip.mp4"], ["metrics.json", "pairs.png"]),
    ("measure.layout", {"layout": "shape.svg"}, ["shape.svg"], ["metrics.json"]),
    # every lane, the learned two included: LPIPS and DINOv2 load from the models folder and read the clip against itself
    ("measure.visual", {"candidate": ["clip.mp4"], "reference": ["clip.mp4"],
                        "lanes": ["ssim", "psnr", "l2", "delta_e", "lpips", "dino"], "max_lpips": 0.01, "min_dino": 0.99},
     ["clip.mp4"], ["metrics.json", "heatmap.png"]),
    ("measure.trace", {"trace": "a.trace.json", "reference": "a.trace.json"}, ["a.trace.json"], ["metrics.json"]),
    # MuJoCo C: 16 humanoid rows x 1,000 steps with every measure and four verification frames of row 0 from its
    # camera (EGL on llvmpipe, as uid 1000), then the same measures again from its rows.npz (copied in as trace.npz
    # below), which must give the same measures.json byte for byte.
    ("physics.run", {"model": "humanoid.xml", "steps": 1000, "stride": 10, "count": 16, "seed": 1,
                     "measures": ["upright", "displacement", "energy", "penetration", "contacts", "limits", "speed"],
                     "frames": 4},
     ["humanoid.xml"], ["rows.npz", "measures.json", "report.json", "frames/back.png", "frames/frames.npz",
                        "frames/frames.json"]),
    # physics.control (worker/session_mujoco.py, the robotics label): 200 steps of the humanoid from its initial state
    # with one frame from its side camera; below, the same runner as a session process answers two calls, the second
    # continuing the first's state.
    ("physics.control", {"model": "humanoid.xml", "steps": 200, "frames": True, "cameras": ["side"]},
     ["humanoid.xml"], ["obs.json", "frames/side.png", "frames/frames.npz", "frames/frames.json"]),
    # physics.measure: the same measures from physics.run's trace, and the same four frames of row 0 drawn through
    # MuJoCo's Filament renderer on lavapipe (Vulkan in software) instead of EGL, compared below with physics.run's.
    ("physics.measure", {"model": "humanoid.xml", "trace": "trace.npz",
                         "measures": ["upright", "displacement", "energy", "penetration", "contacts", "limits", "speed"],
                         "frames": 4, "frame_renderer": "filament"},
     ["humanoid.xml", "trace.npz"], ["measures.json", "report.json", "frames/back.png", "frames/frames.npz",
                                     "frames/frames.json"]),
    # physics.fit finds the gravity the humanoid trace fell under from -9; measure.trajectory scores the trace
    # against itself (a pass at zero residual); crowd.run walks two groups through each other and exports row 0
    ("physics.fit", {"model": "humanoid.xml", "target": "trace.npz", "fit": "fit_gravity.json", "max_evals": 40},
     ["humanoid.xml", "trace.npz", "fit_gravity.json"], ["fit.json", "model_fit.xml", "rows.npz", "metrics.json", "report.json"]),
    ("measure.trajectory", {"model": "humanoid.xml", "target": "trace.npz", "candidate": "trace.npz"},
     ["humanoid.xml", "trace.npz"], ["metrics.json"]),
    # physics.optimize samples gravity on 8 Sobol rows and searches; measure.convergence gates a second-order table
    ("physics.optimize", {"model": "humanoid.xml", "design": "design_gravity.json", "samples": 8, "max_evals": 60},
     ["humanoid.xml", "design_gravity.json"], ["optimum.json", "samples.json", "model_best.xml", "rows.npz", "metrics.json", "report.json"]),
    ("measure.convergence", {"errors": "errors.json"}, ["errors.json"], ["metrics.json"]),
    # mesh.volume meshes a plate with a hole; fem.solve carries heat across a square; flow.lbm runs past a cylinder
    ("mesh.volume", {"domain": "plate.json", "h": 0.05}, ["plate.json"],
     ["mesh.npz", "mesh.vtu", "quality.json", "metrics.json"]),
    ("fem.solve", {"mesh": "square.npz", "problem": "heat_square.json"}, ["square.npz", "heat_square.json"],
     ["solution.npz", "solution.vtu", "field.png", "probes.json", "metrics.json"]),
    # mesh.flex makes the square a 2 mm sheet held at one edge; mesh.from_depth fuses six views of a 0.3 m sphere
    ("mesh.flex", {"mesh": "square.npz", "young": 1e5, "thickness": 0.002, "pin": [0, 0, 0.001, 1],
                   "pos": [0, 0, 0.5]}, ["square.npz"], ["flex.xml", "metrics.json"]),
    ("mesh.from_depth", {"views": "views.json"}, ["views.json"] + [f"depth{i}.npy" for i in range(6)],
     ["mesh.obj", "tsdf.npz", "metrics.json"]),
    ("flow.lbm", {"domain": "cylinder.json", "size": [240, 80], "steps": 2000, "reynolds": 20}, ["cylinder.json"],
     ["flow.npz", "forces.json", "field.png", "vorticity.png", "metrics.json"]),
    ("crowd.run", {"crowd": "crowd.json", "steps": 100, "count": 2, "export_row": 0},
     ["crowd.json"], ["rows.npz", "measures.json", "report.json", "cache/tracks.json"]),
    ("cloth.sim", {"scene": "drape.media.json", "steps": 60, "iterations": 8, "export_row": 0},
     ["drape.media.json"], ["rows.npz", "measures.json", "report.json", "cache/cloth.obj", "cache/tracks.json"]),
    ("particles.cpu", {"scene": "sand.media.json", "material": "sand", "steps": 300, "spacing": 0.02},
     ["sand.media.json"], ["rows.npz", "measures.json", "report.json"]),
    ("waves.solve", {"scene": "slits.media.json", "steps": 900, "frames": 2},
     ["slits.media.json"], ["rows.npz", "measures.json", "report.json", "field.png", "frames/f0000.png"]),
    ("points.grid", {"points": "stairs.ply", "cell_m": 0.05}, ["stairs.ply"],
     ["rows.npz", "measures.json", "report.json", "hfield.bin", "hfield.png", "hfield.xml"]),
    ("tactile.patch", {"contacts": "press.contacts.json"}, ["press.contacts.json"], ["rows.npz", "measures.json", "report.json"]),
    ("softbody.mpm", {"scene": "slice.soft.json", "seconds": 0.5, "cell": 0.005}, ["slice.soft.json"],
     ["particles.npz", "measures.json", "report.json", "tools/knife.obj"]),
    # fluid.sph where the image carries SPlisHSPlasH (amd64: the release has no Linux arm64 wheel).
    *([("fluid.sph", {"scene": "pour.fluid.json", "seconds": 4, "trace": "pour.npz", "model": "pour.xml"},
        ["pour.fluid.json", "pour.npz", "pour.xml"], ["particles.npz", "measures.json", "report.json", "bodies/mug.obj"])]
      if installed("/opt/tools/gfx/lib/python3*/site-packages/pysplishsplash*.so") else []),

    ("vehicle.run", {"vehicle": "vehicle.json", "steps": 500, "count": 2, "export_row": 0},
     ["vehicle.json"], ["rows.npz", "measures.json", "report.json", "cache/tracks.json"]),
    ("plan.motion", {"problem": "problem.json"}, ["problem.json"], ["plan.json", "trajectory.json", "metrics.json"]),
    ("nav.map", {"nav": "nav.json", "seed": 1}, ["nav.json"], ["scans.npz", "metrics.json"]),
    ("crowd.flow", {"flow": "flow.json"}, ["flow.json"], ["obstacles.json", "metrics.json"]),
    # orbit.run steps the satellite through its burn and exports its track; mesh.fracture cuts a box with an impactor
    # and a convex .obj into pieces and their MuJoCo model
    ("orbit.run", {"orbit": "orbit.json", "dt": 10.0, "steps": 600, "export_row": 0, "export_scale": 1e-6},
     ["orbit.json"], ["rows.npz", "measures.json", "report.json", "cache/tracks.json"]),
    ("mesh.fracture", {"box": [1, 0.5, 0.2], "pieces": 12, "impact": [0.4, 0, 0.1], "impactor_radius": 0.05,
                       "impactor_mass": 2, "impactor_pos": [0.8, 0, 0.1], "impactor_vel": [-5, 0, 0]},
     [], ["fracture.xml", "pieces.json", "report.json", "pieces/piece_000.obj"]),
    ("mesh.fracture", {"mesh": "tetra.obj", "pieces": 6}, ["tetra.obj"], ["fracture.xml", "pieces.json", "report.json"]),
    ("structure.collapse", {"structure": "collapse.json", "frames": 48}, ["collapse.json"],
     ["collapse.glb", "tracks.json", "breaks.json", "dust.json", "scene.py", "model.xml", "rows.npz", "report.json"]),
    # ... and the wall, whose own scene then renders with its dust: smoke that starts after frame 1, and crumbs
    ("structure.collapse", {"structure": "wall.json", "frames": 24, "crumbs": 40}, ["wall.json"],
     ["collapse.glb", "tracks.json", "breaks.json", "dust.json", "scene.py", "model.xml", "rows.npz", "report.json"]),
    ("blender.render", {"script": "collapse_scene.py", "smoke": True, "frame_start": 24, "frame_end": 24, "samples": 4,
                        "resolution_x": 160, "resolution_y": 90},
     ["collapse_scene.py", "collapse.glb", "tracks.json", "dust.json"], ["frame_0024.png", "smoke.json"]),
    # heat.grid sweeps a chip's power on an aluminium plate and draws frames; line.flow runs a two-station shift
    ("heat.grid", {"heat": "heat.json", "duration": 60, "samples": 10, "vary": "power", "target": "0", "values": [0.5, 1.0],
                   "frames": True}, ["heat.json"], ["rows.npz", "measures.json", "report.json", "frames/frame_000.png"]),
    ("line.flow", {"line": "line.json", "count": 2, "export_row": 0}, ["line.json"],
     ["rows.npz", "measures.json", "report.json", "events.json"]),
    ("line.flow", {"line": "line.json"}, ["line.json"], ["rows.npz", "measures.json", "report.json"]),
    # orbit.transfer plans a sat-to-station transfer; orbit.tle seeds a run from a TLE; mjcf.conveyor writes a belt;
    # measure.clearance checks an arm against a fence and an operator zone
    ("orbit.transfer", {"orbit": "orbit2.json", "body": "sat", "target": "station", "tof_values": [1500, 2500, 3500],
                        "rendezvous": True}, ["orbit2.json"], ["orbit.json", "transfer.json", "report.json"]),
    ("orbit.tle", {"tle": "sats.tle"}, ["sats.tle"], ["orbit.json", "states.json", "report.json"]),
    ("mjcf.conveyor", {"length": 2, "speed": 0.3}, [], ["conveyor.xml", "conveyor.json", "report.json"]),
    ("measure.clearance", {"model": "cell.xml", "trace": "cell.npz", "clearance": "clearance.json"},
     ["cell.xml", "cell.npz", "clearance.json"], ["clearance.json", "metrics.json", "report.json"]),
    # fracture.crack cracks a notched plate in tension; mesh.explode explodes and cuts two parts; thermal.register
    # lays a clip made from a heat.grid field back on it
    ("fracture.crack", {"size": [0.03, 0.03], "dx": 0.001, "E": 3e9, "density": 1200, "G_c": 300,
                        "notches": [0, 0.015, 0.008, 0.015], "speed": 1.0, "duration": 0.0002, "frames": 6}, [],
     ["crack.npz", "crack.json", "report.json"]),
    ("mesh.explode", {"model": "parts.obj", "frames": 8, "section_point": [0.2, 0.2, 0.2], "section_normal": [0, 0, 1]},
     ["parts.obj"], ["exploded.obj", "explode.json", "section.obj", "report.json"]),
    ("thermal.register", {"thermal": "thermal.npz", "sim": "heat_rows.npz", "cell_m": 0.001,
                          "marks": [5, 5, 85, 5, 85, 45, 5, 45], "grid_marks": [0, 0, 0.02, 0, 0.02, 0.01, 0, 0.01]},
     ["thermal.npz", "heat_rows.npz"], ["registered.npz", "metrics.json", "report.json"]),
    # policy.export writes and checks a small policy as ONNX; real2sim.mjcf hinges a lid on a box from two states
    ("policy.export", {"policy": "export_policy.json", "weights": "export_weights.npz", "samples": 256},
     ["export_policy.json", "export_weights.npz"], ["policy.onnx", "export.json", "metrics.json", "report.json"]),
    ("real2sim.mjcf", {"scene": "r2s_scene.json", "parts": ["r2s_box.obj", "r2s_lid.obj"]},
     ["r2s_scene.json", "r2s_box.obj", "r2s_lid.obj"], ["scene.xml", "scene.json", "meshes/lid.obj", "report.json"]),
    # track.ground puts a walker on a four-mark floor; measure.dynamics finds a held pendulum's torque
    ("track.ground", {"people": "people.json", "ground": "ground.json"}, ["people.json", "ground.json"],
     ["cache/tracks.json", "metrics.json", "report.json"]),
    ("measure.dynamics", {"model": "pendulum.xml", "trace": "pendulum.npz"}, ["pendulum.xml", "pendulum.npz"],
     ["dynamics.npz", "metrics.json", "report.json"]),
    ("assembly.mjcf", {"assembly": "fourbar.assembly.json", "drive": "j_crank", "drive_range": [0, 1], "steps": 11},
     ["fourbar.assembly.json"], ["model.xml", "rows.npz", "measures.json", "report.json"]),
    ("terrain.track", {"soil": "dry_sand", "mass_kg": 2000, "path": [0, 0, 2, 0]}, [],
     ["hfield.bin", "rows.npz", "measures.json", "report.json"]),
    ("fit.actuator", {"logs": "servo.logs.json", "holdout": [1], "substeps": 4}, ["servo.logs.json"],
     ["fit.json", "rows.npz", "measures.json", "report.json"]),
    ("ik.coupled", {"assembly": "fourbar.assembly.json"}, ["fourbar.assembly.json"],
     ["references.json", "rows.npz", "measures.json", "report.json"]),
    ("typst.compile", {"document": "doc.typ"}, ["doc.typ"], ["document.pdf"]),
    ("sandbox.run", {"runtime": "python", "entry": "plot.py"}, ["plot.py"], ["plot.png"]),
    ("sandbox.run", {"runtime": "bash", "entry": "probe.sh", "outputs": "declared", "paths": ["out/v.txt"]}, ["probe.sh"], ["v.txt"]),
    ("media.probe", {"files": ["clip.mp4", "tone.wav"]}, ["clip.mp4", "tone.wav"], ["probe.json"]),
    ("media.verify", {"file": "clip.mp4", "width": 320, "height": 240, "fps": 10, "audio": "required", "container": "mp4"}, ["clip.mp4"], ["verify.json"]),
    ("media.join", {"parts": ["clip.mp4", "clip.mp4"]}, ["clip.mp4"], ["join.mp4"]),
    ("media.join", {"parts": ["clip.mp4", "clip.mp4"], "reencode": True, "width": 320, "height": 240}, ["clip.mp4"], ["join.mp4"]),
    ("audio.transcribe", {"audio": "tone.wav", "language": "en"}, ["tone.wav"], ["transcript.json", "transcript.srt", "transcript.vtt", "transcript.ass"]),
    ("web.pdf", {"page": "index.html"}, ["index.html"], ["page.pdf"]),
    ("svg.render", {"svg": "shape.svg", "width": 128}, ["shape.svg"], ["image.png"]),
    ("svg.render", {"svg": "shape.svg", "format": "pdf"}, ["shape.svg"], ["image.pdf"]),
    ("svg.trace", {"image": "still.png"}, ["still.png"], ["trace.svg"]),
    *[("image.convert", {"image": "still.png", "format": f, "width": 320}, ["still.png"], [f"image.{s}"])
      for f, s in (("png", "png"), ("jpeg", "jpg"), ("webp", "webp"), ("avif", "avif"), ("tiff", "tif"), ("gif", "gif"))],
    ("image.cutout", {"image": "still.png", "mask": "mask.png", "feather": 2}, ["still.png", "mask.png"], ["cutout.png"]),
    # image.depth_layers with a given depth (mask.png: the left half near) and the edge-carried plate: no model needed.
    ("image.depth_layers", {"image": "still.png", "depth": "mask.png", "layers": 2, "plate_fill": "edge", "reveal": 8},
     ["still.png", "mask.png"], ["layer_00.png", "layer_01.png", "depth.png", "report.json"]),
    # image.camera_move slides past still.png with mask.png as its depth, the fill carried: a ten-frame clip, no LaMa needed
    ("image.camera_move", {"image": "still.png", "depth": "mask.png", "move": "slide_left", "seconds": 0.5, "fps": 20,
                           "width": 320, "height": 256, "fill": "carry", "keep_layers": True},
     ["still.png", "mask.png"], ["move.mp4", "depth.png", "behind.png", "report.json"]),
    # image.pixel_clean recovers both frames' 32 x 24 grid as one grid and one palette (checked below)
    ("image.pixel_clean", {"frames": ["pix1.png", "pix2.png"]}, ["pix1.png", "pix2.png"],
     ["frames/0001.png", "frames/0002.png", "preview.png", "pixel.json"]),
    # color.film_lut bakes Vision3 250D printed on 2393 at 17 points; its grey ramp must rise (checked below)
    ("color.film_lut", {"stocks": ["Kodak Vision3 250D 5207", "Kodak Vision Premier 2393"], "size": 17}, [],
     ["film.cube", "film.json"]),
    # image.qrcode draws a link at level H; OpenCV's detector in the tool venv must read it back (checked below)
    ("image.qrcode", {"texts": ["https://example.com/render-box?card=7", "card 8"], "error": "H", "box": 8}, [],
     ["qr/0001.png", "qr/0001.svg", "qr/0002.png", "qr.json"]),
    # image.dither turns two frames of the test card into four colours with a fixed pattern (checked below)
    ("image.dither", {"frames": ["pix1.png", "pix2.png"], "palette": ["#000000", "#ff0000", "#00ff00", "#ffffff"],
                      "method": "bayer8", "scale": 2}, ["pix1.png", "pix2.png"],
     ["frames/0001.png", "frames/0002.png", "dither.json"]),
    # env.rollout: the reach policy on four resets drawn from seed 1 succeeds on each (checked below)
    ("env.rollout", {"package": "reach.zip", "policy": "reach_policy.py", "count": 4, "seed": 1,
                     "randomize": "reach_ranges.json"},
     ["reach.zip", "reach_policy.py", "reach_ranges.json"], ["metrics.json", "rollouts.npz", "report.json"]),
    # policy.train: two iterations of the random search on the reach package write a linear policy file (checked below)
    ("policy.train", {"package": "reach.zip", "method": "search", "iterations": 2, "directions": 2, "resets": 1, "seed": 1},
     ["reach.zip"], ["policy.json", "weights.npz", "training.json"]),
    # sensor.simulate reads the humanoid's sensors at its initial state with seeded noise; dataset.labels labels it
    # from its side camera at 64 x 48
    ("sensor.simulate", {"model": "humanoid.xml", "noise_std": [0.01], "seed": 1}, ["humanoid.xml"],
     ["sensors.npz", "sensors.json"]),
    ("dataset.labels", {"model": "humanoid.xml", "cameras": ["side"], "size": [64, 48], "rgb": False}, ["humanoid.xml"],
     ["dataset.zip", "labels.json", "recipe.json"]),
    ("env.rollout", {"package": "reach.zip", "policy": "reach_policy.py", "count": 4, "seed": 1},
     ["reach.zip", "reach_policy.py"], ["metrics.json", "rollouts.npz", "report.json"]),
    # demo.generate: the waypoint expert on two resets, failures kept; log.read and log.write round an MCAP and a record;
    # dataset.read reads the record back to the rollout form
    ("demo.generate", {"package": "reach.zip", "expert": "waypoints", "waypoints": "reach_waypoints.json", "count": 2,
                       "keep": "all"}, ["reach.zip", "reach_waypoints.json"], ["rollouts.npz", "metrics.json", "report.json"]),
    ("log.read", {"log": "run.mcap"}, ["run.mcap"], ["topics.json", "report.json", "series/arm.csv"]),
    ("log.write", {"record": "record.npz", "hz": 10}, ["record.npz"], ["log.mcap", "report.json"]),
    ("dataset.read", {"dataset": "record.npz"}, ["record.npz"], ["rollouts.npz", "report.json"]),
    # data.read reads the CT slice to Hounsfield units
    ("data.read", {"data": "slice.dcm"}, ["slice.dcm"], ["arrays.npz", "data.json"]),
    # rl.train: a short PPO run on the reach package; labels.points, filter.state and export.fmu on their small inputs
    ("rl.train", {"package": "reach.zip", "steps": 512, "rollout_steps": 256}, ["reach.zip"],
     ["policy.json", "weights.npz", "training.json"]),
    ("labels.points", {"points": "cloud.npz", "camera": "cloud_camera.json"}, ["cloud.npz", "cloud_camera.json"],
     ["labels.json", "tracks.txt", "report.json"]),
    ("filter.state", {"series": "readings.csv", "columns": ["q"]}, ["readings.csv"], ["filtered.csv", "report.json"]),
    # dataset.render draws the cloud from the labels camera; demo.generate drives the crowd through its step adapter
    ("dataset.render", {"points": "cloud.npz", "camera": "cloud_camera.json", "width": 64, "height": 48},
     ["cloud.npz", "cloud_camera.json"], ["images.npz", "masks.npz", "sheet.png", "report.json"]),
    ("demo.generate", {"package": "crowd_env.json", "count": 1, "samples": 8, "plan_steps": 4, "iterations": 2,
                       "keep": "all"}, ["crowd_env.json"], ["rollouts.npz", "metrics.json", "report.json"]),
    ("export.fmu", {"model": "plant.json"}, ["plant.json"], ["model.fmu", "reference.csv", "report.json"]),
    # fmu.run simulates the FMU export.fmu just wrote; policy.chunks trains on a small random record; video.tag_poses
    # finds the two tags on the card
    ("fmu.run", {"fmu": "model.fmu", "stop_time": 1.0}, ["model.fmu"], ["rows.csv", "fmu.json"]),
    ("policy.chunks", {"record": "chunks.npz", "chunk": 4, "epochs": 2}, ["chunks.npz"],
     ["policy.json", "weights.npz", "training.json"]),
    ("video.tag_poses", {"video": "tags.mp4", "camera": "tags_camera.json", "size_m": 0.08, "pairs": [0, 1]},
     ["tags.mp4", "tags_camera.json"], ["cache/tracks.json", "tags.json", "report.json"]),
    # image.palette_lut builds a four-colour LUT and puts the test card on it (checked below)
    ("image.palette_lut", {"palette": ["#000000", "#ff0000", "#00ff00", "#ffffff"], "mode": "nearest", "apply": "pix1.png"},
     ["pix1.png"], ["palette.cube", "swatch.png", "lut.json", "applied.png"]),
    # font.bitmap draws printable ASCII from DejaVu Sans Bold; sprite.tilemap writes a two-layer orthogonal map;
    # sprite.slices cuts the 2x2x3 model into three slices holding its four voxels
    ("font.bitmap", {"font": "face.ttf", "size": 24}, ["face.ttf"], ["font.fnt", "font.png", "font.json"]),
    # font.msdf draws a word's letters as msdfgen fields and reads each back against FreeType (overlap in font.json)
    ("font.msdf", {"font": "face.ttf", "size": 32, "chars": ["Render Box 0.2"]}, ["face.ttf"],
     ["font.fnt", "font.png", "font.json"]),
    ("sprite.tilemap", {"map": "map.json", "tiles": ["pix1.png", "pix2.png"]}, ["map.json", "pix1.png", "pix2.png"],
     ["map.tmj", "tileset.png", "preview.png", "tilemap.json"]),
    ("sprite.slices", {"model": "model.vox", "scale": 4}, ["model.vox"], ["slices.png", "preview.png", "slices.json"]),
    # procgen.room, procgen.terrain and procgen.blocks write GLBs; measure.grain reads the test clip; image.streamlines hatches
    # the still; image.torn_edge tears the mask cut-out; puppet.export writes both formats; liquid.surface skins drops
    ("procgen.room", {"plan": "plan.json"}, ["plan.json"], ["room.glb", "room.json"]),
    ("procgen.terrain", {"cells": 32, "erosion": 3, "trees": 10, "rocks": 5}, [], ["terrain.glb", "height.png", "scatter.json", "terrain.json"]),
    ("procgen.blocks", {"grid": "grid.json"}, ["grid.json"], ["blocks.glb", "blocks.json"]),
    ("measure.grain", {"video": "clip.mp4", "frames": 10}, ["clip.mp4"], ["grain.json"]),
    ("image.streamlines", {"image": "still.png", "spacing": 4}, ["still.png"], ["lines.svg", "lines.png", "lines.json"]),
    ("image.torn_edge", {"image": "pix1.png", "rim": 4}, ["pix1.png"], ["torn.png", "torn.json"]),
    # svg.morph flattens a circle and a triangle and morphs one into the other
    ("svg.morph", {"from": "shape_a.svg", "to": "shape_b.svg", "frames": 6, "width": 320}, ["shape_a.svg", "shape_b.svg"],
     ["flat_from.svg", "flat_to.svg", "morph.mp4", "report.json"]),
    ("puppet.export", {"rig": "rig.json", "curves": "rig.curves.jsonl"}, ["rig.json", "rig.curves.jsonl", "pix1.png", "pix2.png"],
     ["skeleton_ske.json", "skeleton_tex.png", "skeleton_tex.json", "export.json"]),
    ("puppet.export", {"rig": "rig.json", "curves": "rig.curves.jsonl", "format": "lottie"},
     ["rig.json", "rig.curves.jsonl", "pix1.png", "pix2.png"], ["animation.json", "export.json"]),
    ("liquid.surface", {"particles": "drops.csv", "cell": 0.01}, ["drops.csv"], ["liquid.json"]),
    # sprite.pack packs the two pixel_clean frames and their twin into one atlas with two places (checked below)
    ("sprite.pack", {"frames": ["pix1.png", "pix2.png", "pix1b.png"], "trim": False}, ["pix1.png", "pix2.png", "pix1b.png"],
     ["atlas.png", "atlas.json", "pack.json"]),
    ("image.sheet", {"images": ["still.png", "mask.png"], "labels": ["1 the still", "2 its mask"], "mode": "pairs"}, ["still.png", "mask.png"], ["sheet.png", "sheet.json"]),
    ("image.edit", {"image": "still.png", "overlays": ["mask.png"], "format": "png", "ops": ['{"op":"crop","x":0,"y":0,"width":32,"height":32}', '{"op":"composite","image":"mask.png","x":0,"y":0,"opacity":0.5}', '{"op":"text","text":"ok","x":2,"y":2,"size":12}']}, ["still.png", "mask.png"], ["edited.png", "edit.json"]),
    *[("media.transcode", {"input": "clip.mp4", "container": c, "video": v}, ["clip.mp4"], [f"output.{c}"])
      for c, v in (("mp4", "h264"), ("mp4", "hevc"), ("webm", "vp9"), ("mkv", "av1"), ("mov", "prores"), ("gif", "gif"))],
    ("audio.process", {"audio": "tone.wav", "format": "mp3", "sample_rate": 44100, "loudness": -16}, ["tone.wav"], ["audio.mp3"]),
    ("audio.fx", {"audio": "tone.wav", "highpass_hz": 80, "denoise_db": 12, "gate_db": -50, "deess": 0.5, "eq_hz": 3000, "eq_gain_db": 2,
                  "compress_threshold_db": -20, "compress_ratio": 3, "tempo": 1.1, "echo_delay_ms": 60, "echo_decay": 0.3, "gain_db": -1,
                  "lowpass_hz": 12000, "limit_db": -1}, ["tone.wav"], ["fx.wav"]),
    ("video.grade", {"video": "clip.mp4", "lut": "identity.cube", "strength": 0.5, "container": "webm"}, ["clip.mp4", "identity.cube"], ["graded.webm"]),
    ("video.alpha", {"video": "clip.mp4", "matte": "clip.mp4"}, ["clip.mp4"], ["alpha.webm"]),
    ("video.gif", {"video": "clip.mp4", "fps": 8, "width": 160, "colors": 16, "dither": "bayer"}, ["clip.mp4"], ["anim.gif"]),
    ("video.stabilize", {"video": "clip.mp4", "range_px": 32, "container": "webm"}, ["clip.mp4"], ["stable.webm"]),
    ("audio.loudness", {"audio": "tone.wav", "target": -18}, ["tone.wav"], ["loudness.wav", "loudness.json"]),
    ("audio.master_match", {"audio": "tone.wav", "reference": "chord.wav"}, ["tone.wav", "chord.wav"], ["mastered.wav", "master.json"]),
    ("color.ocio_lut", {"transform": ["ACEScg", "sRGB - Display"], "size": 17}, [], ["ocio.cube", "ocio.json"]),
    ("image.tonemap", {"frames": ["hdr.exr"], "exposure": 1}, ["hdr.exr"], ["frames/frame_0001.png", "tonemap.json"]),
    # video.flow_raft on pix1 and its twin: the same pixels, so the flow is near zero and agrees almost everywhere.
    ("video.flow_raft", {"frames": ["pix1.png", "pix1b.png"], "iters": 2}, ["pix1.png", "pix1b.png"], ["flow.json", "flow.npz"]),
    ("audio.measure", {"audio": "tone.wav", "start_s": 0.0, "end_s": 0.5}, ["tone.wav"], ["audio_measure.json"]),
    ("sound.cues", {}, ["a.cue.json"], ["cues.json"]),
    ("score.from_cuts", {"hits": [12, 36, 60], "fps": 24}, ["a.cue.json"], ["tempo.json", "score.json", "metrics.json"]),
    ("music.midi", {}, ["a.region.json"], ["score.mid", "regions.json"]),
    ("music.render", {}, ["a.region.json"], ["render.wav", "score.mid", "report.json"]),
    ("music.render", {}, ["s.region.json", "lead.surge.json"], ["render.wav", "score.mid", "report.json"]),
    ("sound.resample", {"audio": "tone.wav", "semitones": 12, "slice": "grid", "bpm": 120, "grid_beats": "1/4"}, ["tone.wav"],
     ["resampled.wav", "instrument.sfz", "slices.json"]),
    ("sound.resample", {"audio": "tone.wav", "slice": "none"}, ["tone.wav"], ["resampled.wav", "slices.json"]),
    ("sound.measure", {"audio": "tone.wav", "target_lufs": -16, "tolerance_lu": 20}, ["tone.wav"], ["metrics.json"]),
    # music.beats reads the 120 beats a minute of song.wav; music.sections finds its one boundary at 16 s (checked below)
    ("music.beats", {"audio": "song.wav", "fps": 24}, ["song.wav"], ["beats.json", "click.wav"]),
    # audio.align places the 22 words of speech.txt on the speech sample; a low-score share over 0.1 fails the call
    ("audio.align", {"audio": "speech.wav", "text": "speech.txt"}, ["speech.wav", "speech.txt"], ["alignment.json", "captions.srt"]),
    # NEEDS_WEIGHTS chatterbox-nano: the speech sample's own words spoken again in its voice, the watermark read back
    *([("audio.voice_clone", {"text": "speech.txt", "voice": "speech.wav", "consent": "clone_consent.json", "seed": 1},
        ["speech.txt", "speech.wav", "clone_consent.json"], ["voice.wav", "report.json"])] if mirrored("chatterbox-nano") else []),
    # NEEDS_WEIGHTS talkinghead: LivePortrait's check face speaking the speech sample (only where that still exists)
    *([("video.portrait_speak", {"source": "speak_face.png", "audio": "speech.wav", "consent": "speak_consent.json"},
        ["speak_face.png", "speech.wav", "speak_consent.json"], ["speaking.mp4", "report.json"])]
      if mirrored("talkinghead") and installed("/opt/tools/liveportrait/check_face.png") else []),
    # NEEDS_WEIGHTS trustmark-q: an invisible mark in a test card, read back by the call itself (as written, JPEG 75,
    # half size; a mark that does not read back fails it), and the unmarked card read as not found
    *([("image.watermark", {"image": "busy.png", "payload": "smoke"}, ["busy.png"], ["marked.png", "watermark.json"]),
       ("image.watermark_read", {"image": "busy.png"}, ["busy.png"], ["watermark.json"])] if mirrored("trustmark-q") else []),
    ("music.sections", {"audio": "song.wav", "sections": 2, "min_section_s": 4}, ["song.wav"], ["sections.json"]),
    ("sound.patch", {"patch": "osc.pd", "seconds": 0.5}, ["osc.pd"], ["patch.wav", "report.json"]),
    # video.planar_track follows a quad on the sliding plate: 19 frames on it sits 38 px left and 19 px up (checked below)
    ("video.planar_track", {"video": "slide.mp4", "quad": ["120,80", "240,80", "240,180", "120,180"], "feature_region": "both"},
     ["slide.mp4"], ["track.json", "check.png"]),
    # video.corner_pin lays the red-and-white still on the plate's tracked quad for 20 frames (checked below)
    ("video.corner_pin", {"video": "slide.mp4", "track": "slide.track.json", "insert": "still.png", "feather": 0},
     ["slide.mp4", "slide.track.json", "still.png"], ["pin.json", "check.png"]),
    ("sound.design", {"design": "a.design.json"}, ["a.design.json"], ["design/hit.wav", "metrics.json"]),
    ("foley.events", {"events": "contacts.json", "map": "a.foley.json"}, ["contacts.json", "a.foley.json"],
     ["foley.wav", "hits.json", "metrics.json"]),
    ("mix.build", {"mix": "a.mix.json"}, ["a.mix.json", "tone.wav"], ["mix.wav", "mix.json", "metrics.json"]),
    ("sound.spatial", {"spatial": "a.spatial.json", "format": "both"}, ["a.spatial.json", "tone.wav"],
     ["spatial/binaural.wav", "spatial/foa.wav", "metrics.json"]),
    ("sound.spatial", {"spatial": "a.spatial.json", "hrtf": "sadie_kemar"}, ["a.spatial.json", "tone.wav"],
     ["spatial/binaural.wav", "metrics.json"]),
    ("video.frames", {"video": "clip.mp4", "count": 4, "sheet": True}, ["clip.mp4"], ["frame_0001.png", "sheet.png"]),
    ("video.frames", {"video": "clip.mp4", "times": [0.1, 0.5], "format": "jpeg"}, ["clip.mp4"], ["frame_0001.jpg", "frame_0002.jpg"]),
    ("image.convert", {"image": "still.png", "format": "webp", "width": 20, "height": 20, "fit": "cover", "quality": 50, "blur_sigma": 2}, ["still.png"], ["image.webp"]),
    ("media.evidence", {"source": "clip.mp4", "dense": [[0, 0.5]]}, ["clip.mp4"],
     ["probe.json", "cuts.json", "measure.json", "frames.tar", "audio/audio.json", "audio/audio-00.wav"]),
    ("web.pdf", {"page": "report.html"}, ["report.html", "still.png"], ["page.pdf"]),
    # video.transition wipes from the 2 s plate to the 1 s test card over 0.4 s: one cut at 1.6 s, 2.6 s in all (checked below)
    ("video.transition", {"clips": ["slide.mp4", "clip.mp4"], "transition": "wipeleft", "duration": 0.4, "fps": 10},
     ["slide.mp4", "clip.mp4"], ["transition.json"]),
    ("media.concat", {"clips": [{"input": "clip.mp4", "in_s": 0, "out_s": 0.5, "caption": "100% one\nline two"},
                                {"input": "clip.mp4", "in_s": 0.5, "cta": "Shop now"}], "width": 320, "height": 568},
     ["clip.mp4"], ["output.mp4"]),
    ("image.remove_background", {"image": "still.png", "model": "u2net"}, ["still.png"], ["cutout.png", "mask.png"]),
    # Keep this fixture within the build worker's memory. Exercise IS-Net and U2-Net.
    ("image.remove_background", {"image": "still.png", "model": "isnet-general-use"}, ["still.png"], ["cutout.png", "mask.png"]),
    ("image.detect", {"image": "still.png", "labels": ["a red square"]}, ["still.png"], ["detections.json"]),
    ("image.segment", {"image": "still.png", "prompts": "box.json", "max_objects": 1}, ["still.png", "box.json"], ["mask_01.png", "objects.json"]),
    ("video.segment", {"video": "clip.mp4", "prompts": "clipbox.json", "max_objects": 1, "max_frames": 6}, ["clip.mp4", "clipbox.json"], ["mask_01.mp4", "cutout_01.webm"]),
    ("video.segment", {"video": "clip.mp4", "prompts": "clipboxes.json", "frame": 2, "max_frames": 6}, ["clip.mp4", "clipboxes.json"], ["mask_01.mp4", "mask_02.mp4", "cutout_02.webm", "objects.json"]),
    # The identity ops: the face composite from an edited matte (its report must say 0 outside the matte, checked
    # below), a voice conversion of the tone onto itself, a clean with the FFmpeg method (16-bit behind its high-pass,
    # 24-bit without it) and, where the image carries deep-filter (amd64), the default.
    ("video.face_replace", {"video": "clip.mp4", "edited_matte": "matte_in.webm", "replacement": "plate.webm", "lossless": True,
      "consent": "replace_consent.json"}, ["clip.mp4", "matte_in.webm", "plate.webm", "replace_consent.json"], ["matte.mp4", "composite.mp4", "composite.mkv", "matte.json", "report.json"]),
    # video.remove_background: the clip's matte drawn and steadied with rembg, where the models folder holds it (the
    # models image.remove_background reads); a skipped case proves nothing.
    *([("video.remove_background", {"video": "clip.mp4", "max_frames": 12, "model": "u2net"}, ["clip.mp4"],
        ["matte.mp4", "cutout.mp4", "report.json"])] if installed("/opt/tools/models/rembg") else []),
    # video.inpaint: the matte's white box removed through the clip with LaMa, where the models folder holds it (the
    # model image.inpaint reads); a skipped case proves nothing.
    *([("video.inpaint", {"video": "clip.mp4", "mask": "matte_in.webm", "max_frames": 12}, ["clip.mp4", "matte_in.webm"],
        ["removed.mp4", "report.json"])] if installed("/opt/tools/models/lama/lama_fp32.onnx") else []),
    # face.readback on a clip with no face: it is measured, not refused (its report says no_face).
    ("face.readback", {"video": "clip.mp4", "max_frames": 24}, ["clip.mp4"], ["readback.json", "report.json"]),
    # video.lip_sync.sharp needs weights (NEEDS_WEIGHTS below): skipped until the bake names its set as mirrored. Its
    # first real run needs a clip with a face (the ML step's check face) in place of clip.mp4, on a GPU machine.
    ("video.lip_sync.sharp", {"video": "clip.mp4", "audio": "speech.wav", "consent": "sharp_consent.json", "max_frames": 16},
     ["clip.mp4", "speech.wav", "sharp_consent.json"],
     ["lip_sync.mp4", "matte.mp4", "report.json"]),
    # The three whole-clip people rows (NEEDS_WEIGHTS: flux2-klein-4b with bfs-head-swap-klein-4b, restoreformer-pp,
    # sd15-inpaint with handrefiner-depth-control): skipped until their sets are mirrored, then each runs on the shared
    # clip and reports its flicker. Their first real run needs a clip with a face (or a hand) in place of clip.mp4.
    ("video.face_swap", {"video": "clip.mp4", "face": "still.png", "consent": "swap_consent.json", "max_frames": 12},
     ["clip.mp4", "still.png", "swap_consent.json"], ["swapped.mp4", "report.json"]),
    ("video.face_restore", {"video": "clip.mp4", "consent": "restore_consent.json", "max_frames": 12},
     ["clip.mp4", "restore_consent.json"], ["restored.mp4", "report.json"]),
    ("video.hand_repair", {"video": "clip.mp4", "max_frames": 12}, ["clip.mp4"], ["report.json"]),
    # human.build: MPFB2 and the MakeHuman assets at /opt/tools/mpfb; a figure without all 52 ARKit keys exits 3.
    ("human.build", {"cast": "smoke_cast.json"}, ["smoke_cast.json"], ["smoke.blend", "smoke.glb", "report.json"]),
    # 13 Dec 2026 rows, each its smallest valid call on fixtures made above. None has run in an image yet: the first
    # bake with them is their first trial. The three Blender rows follow human.build, whose smoke.blend they read:
    # rig.auto rigs the figure's own mesh at rest (head.obj, a person, as its human template needs; the bracket lies
    # outside every envelope) by automatic weights, the same mesh takes the figure's shape keys, and the figure's own
    # mesh ("smoke", the cast's name) is draped for two frames.
    ("rig.auto", {"mesh": "head.obj", "template": "basic_human", "bind": "auto"}, ["head.obj"], ["report.json"]),
    # model.bake retopologises the bracket by QuadriFlow and bakes its normal and AO maps at 256 px (unrun)
    ("model.bake", {"high": "bracket.obj", "target_faces": 200, "size": 256, "samples": 4}, ["bracket.obj"],
     ["report.json", "normal.png", "ao.png"]),
    ("face.shapes_from_template", {"target": "head.obj", "template": "smoke.blend"}, ["head.obj", "smoke.blend"],
     ["report.json"]),
    ("cloth.drape", {"blend": "smoke.blend", "cloth": "smoke", "quality": 1, "self_collision": False, "frame_start": 1,
                     "frame_end": 3}, ["smoke.blend"], ["measures.json", "smoke.blend"]),
    ("face.visemes", {"transcript": "words.json"}, ["words.json"], ["cues.json", "frames.json", "face.json", "report.json"]),
    *([("audio.speak.cpu", {"script": "kokoro_lines.json"}, ["kokoro_lines.json"], ["line_01_take_01.wav", "report.json"])]
      if installed("/opt/tools/kokoro/model/config.json") else []),
    ("face.expression", {"keys": "expression_keys.json"}, ["expression_keys.json"], ["face.json", "report.json"]),
    ("motion.layer", {"base": "step.bvh", "gesture": "wave_right"}, ["step.bvh"], ["layered.bvh", "motion.json", "report.json"]),
    ("motion.gesture", {"base": "step.bvh", "cues": "gesture_cues.json"}, ["step.bvh", "gesture_cues.json"],
     ["gestured.bvh", "motion.json", "plan.json", "report.json"]),
    ("measure.gesture", {"motion": "step.bvh"}, ["step.bvh"], ["metrics.json"]),
    # 14 Dec 2026 Blender rows, unrun until this bake: the bracket drawn in a side view at 32 px a metre (its 3 units
    # of height must measure 96 px, else SPRITE_SCALE), the kit at its defaults, a scripted arm on the bracket, two
    # node trees built and read back, and the figure draped with its top tenth pinned against no collider.
    ("model.sprite_sheet", {"mesh": "bracket.obj", "projection": "side", "ppm": 32, "angles": 2, "samples": 4},
     ["bracket.obj"], ["sheet.png", "report.json"]),
    ("kit.isometric", {"ppm": 32, "samples": 4}, [], ["sheet.png", "kit.blend", "kit.glb", "report.json"]),
    ("rig.build", {"mesh": "bracket.obj", "spec": "rig_spec.json"}, ["bracket.obj", "rig_spec.json"], ["report.json"]),
    ("rig.spring", {"blend": "rigged.blend", "chains": "spring_chains.json", "frame_start": 1, "frame_end": 24},
     ["rigged.blend", "spring_chains.json"], ["rigged.blend", "rigged.glb", "report.json"]),
    ("nodes.build", {"spec": "nodes_spec.json"}, ["nodes_spec.json"], ["nodes.py", "nodes.json", "report.json"]),
    ("cloth.drape", {"blend": "smoke.blend", "cloth": "smoke", "quality": 1, "self_collision": False, "frame_start": 1,
                     "frame_end": 3, "pin_top": 0.1, "pin_stiffness": 2.0}, ["smoke.blend"], ["measures.json", "smoke.blend"]),
    ("audio.separate", {"audio": "song.wav", "stems": "vocals"}, ["song.wav"],
     ["stems/vocals.wav", "stems/instrumental.wav", "separate.json"]),
    # NEEDS_WEIGHTS inworld-voice-isolator: the whisper sample's speech pulled out from under the smoke song
    *([("audio.isolate_voice", {"audio": "speech_over_song.wav"}, ["speech_over_song.wav"],
        ["voice.wav", "background.wav", "isolate.json"])]
      if mirrored("inworld-voice-isolator") else []),
    # NEEDS_WEIGHTS audioseal-16bits: the whisper sample marked with 16 bits (read back as written and as MP3 by the
    # call itself; a mark that does not read back fails it), and the unmarked sample read as not found
    *([("audio.watermark", {"audio": "speech.wav", "message": 4242}, ["speech.wav"], ["marked.wav", "watermark.json"]),
       ("audio.watermark", {"audio": "speech.wav", "mode": "read"}, ["speech.wav"], ["watermark.json"])]
      if mirrored("audioseal-16bits") else []),
    # audio.restore on whisper.cpp's 16 kHz speech sample: the band above 8 kHz must come back (checked below)
    ("audio.restore", {"audio": "speech.wav", "input_rate": 16000}, ["speech.wav"], ["restored.wav", "restore.json"]),
    ("video.people_track", {"video": "clip.mp4", "max_seconds": 1}, ["clip.mp4"], ["people.json", "report.json"]),
    ("image.film_look", {"look": "warm_negative", "size": 17}, [], ["look.cube", "look.json"]),
    # media.credentials reads a plain still (present false): c2pa-python loads; signing needs a caller's chain (unrun)
    ("media.credentials", {"file": "still.png", "mode": "read"}, ["still.png"], ["credentials.json"]),
    # audio.stretch makes the song a quarter longer; stretch.json measures the ratio
    ("audio.stretch", {"audio": "song.wav", "duration_ratio": 1.25}, ["song.wav"], ["stretch.wav", "stretch.json"]),
    # image.calibrate needs its pulled weights (NEEDS_WEIGHTS: skipped until geocalib-pinhole is mirrored)
    ("image.calibrate", {"image": "still.png"}, ["still.png"], ["calibration.json", "horizon.png"]),
    # image.hatch, image.boil and image.datamosh work the test card's frames: lines from tone, a boil cycle, a mosh
    ("image.hatch", {"frames": ["pix1.png", "pix2.png"], "layers": 2}, ["pix1.png", "pix2.png"],
     ["frames/0001.png", "frames/0002.png", "hatch.json"]),
    ("image.boil", {"frames": ["pix1.png"], "count": 4}, ["pix1.png"], ["frames/0001.png", "frames/0004.png", "boil.json"]),
    ("image.datamosh", {"frames": ["pix1.png", "pix2.png", "pix1b.png"], "block": 8, "search": 4},
     ["pix1.png", "pix2.png", "pix1b.png"], ["frames/0001.png", "frames/0003.png", "datamosh.json"]),
    ("image.paint", {"image": "still.png", "brushes": [16, 8]}, ["still.png"], ["painted.png", "strokes.json"]),
    ("image.mypaint", {"strokes": "mypaint.json"}, ["mypaint.json"], ["painted.png", "paint_layer.png", "mypaint.json"]),
    ("measure.grade", {"image": "still.png"}, ["still.png"], ["grade.json", "scopes.png"]),
    ("image.print_export", {"image": "still.png"}, ["still.png"], ["print.tif", "print.json"]),
    ("image.print_export", {"image": "still.png", "output_profile": "press.icc", "intent": "relative"},
     ["still.png", "press.icc"], ["print.tif", "print.json"]),
    ("image.print_sheet", {"images": ["still.png", "still.png"], "card_mm": [80, 60]},
     ["still.png"], ["sheets.pdf", "pages/sheet-01.png", "sheets.json"]),
    ("image.die_cut", {"image": "cutout.png", "platform": "custom", "size": 256, "max_kb": 64},
     ["cutout.png"], ["sticker.webp", "cut.svg", "die_cut.json"]),
    ("comic.balloons", {"layout": "comic.json"}, ["comic.json"], ["balloons.svg", "balloons.png", "balloons.json"]),
    ("image.watercolour", {"image": "still.png"}, ["still.png"], ["watercolour.png", "watercolour.json"]),
    ("image.cel_ink", {"image": "still.png", "tones": 2, "line_colour": "141414"}, ["still.png"], ["cel_ink.png", "cel_ink.json"]),
    ("image.perspective", {"lines": "lines.json"}, ["lines.json"], ["perspective.json"]),
    # NEEDS_WEIGHTS lightglue-disk: two pictures paired by DISK and LightGlue, no geometry asked
    *([("image.match", {"image_a": "pix1.png", "image_b": "pix2.png", "model": "none"}, ["pix1.png", "pix2.png"],
       ["matches.json", "matches.png"])] if mirrored("lightglue-disk") else []),
    ("motion.spring", {"chains": "chains.json"}, ["chains.json"], ["spring.json", "spring.curves.jsonl"]),
    ("puppet.from_layers", {"drawing": "puppet.ora"}, ["puppet.ora"], ["rig.json", "layers.json", "parts/body.png"]),
    ("image.palette_lock", {"frames": ["pix1.png", "pix2.png"]}, ["pix1.png", "pix2.png"], ["palette_lock.json"]),
    # the drawn-look tools: a face shadow map, stepped face curves, a point track, a pen-order reveal, steadied paint
    ("image.shadow_threshold", {"masks": ["shade1.png", "shade2.png"]}, ["shade1.png", "shade2.png"],
     ["shadow_map.png", "shadow_map.json"]),
    ("motion.step", {"file": "puppet_face.json", "hold": 2, "levels": 5}, ["puppet_face.json"], ["puppet_face.json", "step.json"]),
    ("motion.step", {"file": "puppet.curves.jsonl", "hold": 3}, ["puppet.curves.jsonl"], ["puppet.curves.jsonl", "step.json"]),
    ("video.point_track", {"frames": ["pix1.png", "pix2.png"], "points": [4, 4], "patch": 7, "search": 2},
     ["pix1.png", "pix2.png"], ["tracks.json"]),
    ("svg.strokes", {"svg": "shape.svg", "rough": 1}, ["shape.svg"], ["strokes.svg", "strokes.json"]),
    ("svg.simplify", {"svg": "shape.svg"}, ["shape.svg"], ["simple.svg", "simple.json"]),
    # image.camera_pose where the image carries PoseLib (amd64: the release has no Linux arm64 wheel).
    *([("image.camera_pose", {"points": "pose.json"}, ["pose.json"], ["pose.json"])]
      if installed("/opt/tools/gfx/lib/python3*/site-packages/poselib") else []),
    ("image.png_shrink", {"image": "pix1.png"}, ["pix1.png"], ["shrunk.png", "shrunk.json"]),
    ("video.steady_style", {"source": ["pix1.png", "pix2.png"], "styled": ["pix1.png", "pix2.png"]},
     ["pix1.png", "pix2.png"], ["frames/0001.png", "frames/0002.png", "steady.json"]),
    ("image.ink_flow", {"width": 64, "height": 64, "frames": 3}, [], ["frames/0001.png", "frames/0003.png", "ink.json"]),
    ("image.anime_fx", {"kind": "focus_lines", "width": 96, "height": 64, "frames": 4}, [],
     ["frames/0001.png", "frames/0004.png", "fx.json"]),
    ("splat.camera_path", {"splats": "cloud.ply", "seconds": 1, "fps": 8}, ["cloud.ply"],
     ["path.json", "camera_path.py", "report.json"]),
    ("splat.animate", {"splats": "cloud.ply", "seconds": 0.5, "fps": 8}, ["cloud.ply"],
     ["motion.npz", "splat_motion.py", "report.json"]),
    ("splat.proxy", {"points": "cloud.ply", "cells": 4}, ["cloud.ply"], ["proxy.obj", "proxy.json", "proxy.py"]),
    ("sprite.flipbook", {"frames": ["pix1.png", "pix2.png"]}, ["pix1.png", "pix2.png"], ["flipbook.png", "flipbook.json"]),
    ("measure.chart_truth", {"svg": "bars.svg", "data": "bars.json"}, ["bars.svg", "bars.json"], ["chart_truth.json"]),
    ("report.build", {"doc": "rep_doc.json", "numbers": "rep_numbers.json"}, ["rep_doc.json", "rep_numbers.json"],
     ["report.pdf", "report.typ", "report.json"]),
    ("notebook.grade", {"tests": "lab_tests.py", "submissions": ["lab_solution.py"], "must_pass": ["lab_solution.py"]},
     ["lab_tests.py", "lab_solution.py"], ["grade.json"]),
    ("physics.assemble", {"assembly": "asm.json", "meshes": ["asm_base.obj"]}, ["asm.json", "asm_base.obj"],
     ["assembly.xml", "assembly.urdf", "assembly.json"]),
    # physics.keys reads physics.run's rows.npz of the smoke model above (copied in as trace.npz, as physics.fit does).
    ("physics.keys", {"model": "humanoid.xml", "trace": "trace.npz", "row": 0, "stride": 5, "contacts": True},
     ["humanoid.xml", "trace.npz"], ["keys.gltf", "keys.json"]),
    ("measure.odometry", {"log": "odom.csv", "wheel_radius": 0.05, "track_width": 0.3}, ["odom.csv"], ["odometry.json"]),
    ("physics.compose", {"scene": "task_scene.json", "resets": 5}, ["task_scene.json"], ["scene.xml", "resets.json", "scene.json"]),
    ("physics.compose", {"scene": "kitchen_scene.json", "resets": 5}, ["kitchen_scene.json"], ["scene.xml", "resets.json", "scene.json"]),
    ("task.check", {"model": "held.xml", "trace": "held.json", "goal": "held_goal.json"}, ["held.xml", "held.json", "held_goal.json"],
     ["task.json", "samples.csv"]),
    # contact.drake where the image carries Drake (the hosted image only): friction 0.5 slides at 26.57 degrees (checked below)
    *([("contact.drake", {"model": "ramp.xml", "scene": "ramp_scene.json"}, ["ramp.xml", "ramp_scene.json"],
        ["contact.json", "contact.csv"])] if pathlib.Path("/opt/tools/drake/pydrake").is_dir() else []),
    ("measure.tokens", {"tokens": "tokens.json", "styles": ["tokens.css"]}, ["tokens.json", "tokens.css"], ["tokens.json"]),
    ("measure.printability", {"mesh": "box.stl"}, ["box.stl"], ["printability.json"]),
    ("cad.drawing", {"mesh": "box.stl"}, ["box.stl"], ["drawing.svg", "drawing.json"]),
    ("robot.fetch", {"robot": "unitree_go1"}, [], ["fetch.json"]),
    ("robot.check", {"model": "arm.xml", "hold_s": 0.2}, ["arm.xml"], ["robot.json"]),
    ("robot.convert", {"model": "arm.xml"}, ["arm.xml"], ["model.urdf", "convert.json"]),
    ("robot.place", {"scene": "room.xml", "robot": "arm_rad.xml", "place": "arm_place.json"}, ["room.xml", "arm_rad.xml", "arm_place.json"],
     ["scene.xml", "place.json"]),
    ("robot.move", {"model": "arm_site.xml", "moves": "arm_moves.json"}, ["arm_site.xml", "arm_moves.json"],
     ["rows.npz", "move.json", "state.json"]),
    # the pinned G1 stands, takes five steps on the pinned policy and stops
    ("robot.walk", {"model": "g1_plain.xml", "walk": "g1_walk.json"}, ["g1_plain.xml", "g1_walk.json"], ["rows.npz", "walk.json"]),
    ("robot.pose", {"model": "g1_plain.xml", "pose": "g1_pose.json"}, ["g1_plain.xml", "g1_pose.json"], ["rows.npz", "pose.json"]),
    ("export.ros2", {"model": "arm.xml"}, ["arm.xml"], ["ros2.json", "ros2/arm_description/package.xml"]),
    ("measure.mechanism", {"model": "arm.xml", "limits": "arm_limits.json"}, ["arm.xml", "arm_limits.json"],
     ["mechanism.json"]),
    ("interactive.bots", {"script": "smoke_input.json", "genre": "platformer", "move": ["right"], "count": 2},
     ["smoke_input.json"], ["bots.json", "bots/0001.json", "bots/0002.json"]),
    ("measure.playtest", {"plays": ["play1.json", "play2.json", "play3.json"]}, ["play1.json", "play2.json", "play3.json"],
     ["playtest.json"]),
    # slides.write's deck.pptx is measure.slides' deck (copied to the fixtures below, as human.build's figure is)
    ("slides.write", {"deck": "deck.json"}, ["deck.json"], ["deck.pptx", "deck.json"]),
    ("slides.marp", {"deck": "deck.md"}, ["deck.md"], ["deck.pdf", "deck.json"]),
    ("mesh.skin_transfer", {"source": "arm_skin.json", "target": "sleeve.json"}, ["arm_skin.json", "sleeve.json"],
     ["weights.json", "transfer.json"]),
    *([("terminal.record", {"tape": "demo.tape", "files": ["note.txt"]}, ["demo.tape", "note.txt"], ["terminal.mp4", "terminal.json"])]
      if installed("/opt/tools/bin/vhs") else []),
    ("measure.slides", {"deck": "deck.pptx"}, ["deck.pptx"], ["slides.json"]),
    # Directed dialogue: a line heard back (its word error rate is checked below), two turns placed with an
    # interruption, one voice across two takes, and a line replaced in a clip with no face (lips not applicable).
    ("audio.line_check", {"audio": "speech.wav", "script": "jfk.json"}, ["speech.wav", "jfk.json"], ["check.json", "metrics.json"]),
    ("audio.dialogue_time", {"turns": "turns.json"}, ["turns.json", "speech_a.wav", "speech_b.wav"],
     ["scene.wav", "timing.json", "metrics.json"]),
    ("audio.voice_consistency", {"takes": ["speech_a.wav", "speech_b.wav"], "speakers": ["jfk", "jfk"]},
     ["speech_a.wav", "speech_b.wav"], ["metrics.json"]),
    ("audio.adr", {"mix": "clip.mp4", "line": "speech_a.wav", "start_s": 0.0, "end_s": 1.0}, ["clip.mp4", "speech_a.wav"],
     ["mix.wav", "adr.mp4", "report.json", "metrics.json"]),
    # previs, matte and board (their scores are in metrics.json; a failing check still exits 0)
    ("previs.render", {"scene": "smoke_previs.json", "tier": "clay"}, ["smoke_previs.json"],
     ["dump.json", "previs.blend", "metrics.json"]),
    ("matte.render", {"scene": "smoke_matte.json", "samples": 4}, ["smoke_matte.json", "still.png"],
     ["matte.png", "dump.json", "matte.blend", "metrics.json"]),
    ("matte.render", {"scene": "smoke_matte.json", "render": "none"}, ["smoke_matte.json", "still.png"],
     ["dump.json", "matte.blend", "metrics.json"]),
    # blender.lineart_svg draws matte.render's scene from its camera (copied in when that case passes; human.build's
    # figure has no camera, which the op refuses NO_CAMERA)
    ("blender.lineart_svg", {"blend": "matte.blend"}, ["matte.blend"], ["report.json", "lines.svg"]),
    ("blender.rigid_drop", {"pieces": ["piece.obj"], "frames": 48}, ["piece.obj"], ["report.json", "drop.glb", "tracks.json"]),
    # volume.vdb writes two frames of a plume, each read back equal, and the .blend that shows them
    ("volume.vdb", {"grids": "plume.npz", "voxel_m": 0.05}, ["plume.npz"], ["volume_0001.vdb", "volume_0002.vdb", "volume.blend", "report.json"]),
    ("board.from_previs", {"panels": "smoke_panels.json", "scene": "smoke_previs.json", "previs": "smoke_dump.json",
                           "frames": ["S01_0000.png"]},
     ["smoke_panels.json", "smoke_previs.json", "smoke_dump.json", "S01_0000.png"],
     ["board.png", "board.svg", "script.json", "animatic.timeline.json", "metrics.json"]),
    # story and interactive: a story compiled (its verdict is checked below), an ink explored, a web game and a Godot
    # game played by a script twice (Godot only where the image carries it).
    ("story.compile", {"story": "smoke_story.json"}, ["smoke_story.json"],
     ["story.ink", "paths.json", "report.json", "metrics.json", "previs/scene_01.json", "previs/panels_01.json",
      "direction/01.json"]),
    ("interactive.play", {"project": "smoke.ink"}, ["smoke.ink"], ["play.json", "play_log.jsonl", "metrics.json"]),
    ("interactive.play", {"project": "smoke_web.zip", "engine": "web", "input_script": "smoke_input.json"},
     ["smoke_web.zip", "smoke_input.json"], ["play.json", "play_log.jsonl", "metrics.json"]),
    ("interactive.play", {"project": "smoke_page.zip", "engine": "web", "input_script": "smoke_page_input.json"},
     ["smoke_page.zip", "smoke_page_input.json", "smoke_page_ref.png"],
     ["play.json", "play_log.jsonl", "metrics.json", "checkpoints/after.png"]),
    ("interactive.play", {"project": "smoke_jitter.zip", "engine": "web", "input_script": "smoke_jitter_input.json"},
     ["smoke_jitter.zip", "smoke_jitter_input.json"],
     ["play.json", "play_log.jsonl", "metrics.json", "checkpoints/early.png", "checkpoints/scrolled.png",
      "checkpoints/late.png"]),
    ("interactive.play", {"project": "smoke_godot.zip", "engine": "godot", "input_script": "smoke_input.json"},
     ["smoke_godot.zip", "smoke_input.json"], ["play.json", "play_log.jsonl", "metrics.json"]),
    ("material.synth", {"graph": "smoke_material.json"}, ["smoke_material.json"],
     ["albedo.png", "normal.png", "roughness.png", "metallic.png", "height.png", "preview.png", "material.json",
      "pb_material.py", "pb_materials.json", "metrics.json"]),
    # motion.match picks library clips along the path; motion.retarget puts the BVH on the figure human.build just made
    # (its smoke.blend, copied into the shared fixtures when that case passes).
    ("motion.match", {"path": "walk_path.json"}, ["walk_path.json"], ["strips.json", "motion.json", "report.json"]),
    ("motion.retarget", {"figure": "smoke.blend", "source": "step.bvh", "name": "step"}, ["smoke.blend", "step.bvh"],
     ["step.blend", "step.glb", "step.curves.jsonl", "motion.json", "report.json"]),
    # video.pose_track and face.head_fit on a clip with nobody in it: their models load and read every frame; their
    # reports say no_body / no_face (checked below). puppet.render draws the puppet over curves, the BVH and the face
    # (checked below).
    ("video.character_reference", {"mode": "prepare", "video": "clip.mp4", "recording": "speech.wav",
                                    "consent": "reference_consent.json"},
     ["clip.mp4", "speech.wav", "reference_consent.json"], ["report.json"]),
    ("video.pose_track", {"video": "clip.mp4", "max_seconds": 1}, ["clip.mp4"], ["report.json"]),
    ("face.head_fit", {"video": "clip.mp4", "max_seconds": 1}, ["clip.mp4"], ["fit.json"]),
    ("video.hand_check", {"subject": "clip.mp4", "max_stills": 2}, ["clip.mp4"], ["report.json"]),
    # video.reframe: the clip has no face, so the crop is the centre one; the path and the report are still written
    ("video.reframe", {"video": "clip.mp4", "height": 480}, ["clip.mp4"], ["crop_path.json", "report.json"]),
    # a 48-frame Cycles orbit of textured blocks with a known camera (camplate.mp4, camplate_truth.json): the solve
    # must pass its own blockers and land within 3% of the true focal and 1 degree of the true turn (checked below)
    ("video.camera_solve", {"video": "camplate.mp4", "fps": 24}, ["camplate.mp4"],
     ["cameras.json", "camera.blend", "points.ply", "metrics.json"]),
    # Real2Sim on the room R2S_FIXTURE draws, each checked against its truth below: reconstruct makes the world
    # measure.xray reads (copied in as world/), fit_pose snaps the box on the floor, fit_light finds the three gains.
    ("real2sim.reconstruct", {"cameras": "r2s_cameras.json", "points": "r2s_points.ply",
                              "frames": ["r2s_0.png", "r2s_1.png", "r2s_2.png"],
                              "geometry": ["r2s_geo_0.npz", "r2s_geo_1.npz", "r2s_geo_2.npz"], "indices": [0, 1, 2],
                              "objects": "r2s_objects.json"},
     ["r2s_cameras.json", "r2s_points.ply", "r2s_0.png", "r2s_1.png", "r2s_2.png", "r2s_geo_0.npz", "r2s_geo_1.npz",
      "r2s_geo_2.npz", "r2s_objects.json", "r2s_box_0.png", "r2s_box_1.png", "r2s_box_2.png"],
     ["world/world.json", "world/cameras.json", "world/reference/points.ply", "world/reference/objects/box.ply",
      "metrics.json", "report.json"]),
    ("measure.xray", {"world": "world/world.json", "passes": "passes.json"},
     ["world/world.json", *(f"world/{d}/{i:04d}.{e}" for d, e in (("frames", "png"), ("depth", "npz"), ("masks/box", "png"))
                            for i in range(3)),
      "passes.json", *(f"{k}_{i:04d}.{e}" for k, e in (("depth", "exr"), ("object_id", "png")) for i in (1, 2, 3))],
     ["queue.json", "metrics.json", "xray/0001.png", "xray/0002.png", "xray/0003.png"]),
    ("real2sim.fit_pose", {"mesh": "r2s_box.ply", "reference": "r2s_box_ref.ply", "dof": "floor"},
     ["r2s_box.ply", "r2s_box_ref.ply"], ["pose.json", "metrics.json", "report.json"]),
    ("real2sim.fit_light", {"reference": "r2s_light_ref.exr", "basis": ["r2s_light_key.exr", "r2s_light_fill.exr"],
                            "lights": ["key", "fill"], "ambient": "r2s_light_amb.exr", "colour": True},
     ["r2s_light_ref.exr", "r2s_light_key.exr", "r2s_light_fill.exr", "r2s_light_amb.exr"],
     ["lights.json", "fit.png", "metrics.json", "report.json"]),

    ("puppet.render", {"rig": "puppet_rig.json", "curves": "puppet.curves.jsonl", "motion": "step.bvh",
                       "face": "puppet_face.json"},
     ["puppet_rig.json", "puppet.curves.jsonl", "step.bvh", "puppet_face.json", "p_torso.png", "p_arm.png",
      "p_head.png", "p_mouth.png", "p_mouth_open.png"], ["puppet.mp4", "motion.json", "report.json"]),
    # blender.check reads the same figure's facts without rendering: meshes counted and closed-checked, and its camera.
    ("blender.check", {"blend": "smoke.blend"}, ["smoke.blend"], ["facts.json", "metrics.json"]),
    # cad.build: the plate built, measured, exported and drawn on Mesa's EGL device, judged against its own spec (every
    # check passes, read back below); model.preview draws the STEP it wrote (copied into the shared fixtures). amd64
    # only, as the CAD interpreter.
    *([("cad.build", {"script": "plate.py", "size": [40, 20, 10], "solids": 1, "volume": 7840.0,
                      "volume_tolerance": 0.01, "width": 320, "height": 240}, ["plate.py"],
        ["model.step", "model.stl", "preview.png", "facts.json", "metrics.json"]),
       ("model.preview", {"model": "plate.step", "view": "top", "width": 320, "height": 240}, ["plate.step"],
        ["preview.png", "preview.json"])]
      if installed("/opt/tools/cad/bin/python") else []),
    # structure.frame: the cantilever's tip against PL^3/3EI. mesh.from_cad fills cad.build's plate with a hole,
    # fea.solve pulls it and fea.view draws it, each reading what the one before wrote (all read back below).
    ("structure.frame", {"model": "cantilever.json"}, ["cantilever.json"],
     ["results.json", "failure.json", "frame.png", "metrics.json"]),
    *([("mesh.from_cad", {"part": "plate.step", "size": 0.004}, ["plate.step"],
        ["mesh.npz", "mesh.vtu", "faces.json", "faces.png", "metrics.json"]),
       ("fea.solve", {"mesh": "plate_mesh.npz", "problem": "pull.json"}, ["plate_mesh.npz", "pull.json"],
        ["result.npz", "result.vtu", "model.inp", "metrics.json"]),
       ("fea.view", {"result": "plate_result.npz", "width": 800, "height": 500}, ["plate_result.npz"],
        ["view.png", "metrics.json"])]
      if installed("/opt/tools/gmsh/bin/gmsh") else []),
    # mesh.collision: the bracket in centimetres (scale 0.01) united, split into convex hulls, written as MJCF and dropped
    # in MuJoCo, every blocker passing (read back below). Where the light set carries the mesh preparation set.
    *([("mesh.collision", {"mesh": "bracket.obj", "scale": 0.01, "density": 2700, "primitives": True}, ["bracket.obj"],
        ["repaired.obj", "collision.xml", "primitives.xml", "facts.json", "metrics.json", "hulls/hull_000.obj", "hulls/hull_001.obj"]),
        ("mesh.collision", {"mesh": "bracket.obj"}, ["bracket.obj"], ["repaired.obj", "collision.xml", "facts.json", "metrics.json"])]
      if installed("/opt/tools/gfx/lib/python3*/site-packages/coacd") else []),
    # mesh.collision_set: the bracket twice from a manifest, one free and one fixed, in one scene (read back below).
    *([("mesh.collision_set", {"manifest": "set.json"}, ["set.json", "bracket.obj"],
        ["scene.xml", "parts.json", "metrics.json", "parts/left/visual.obj", "parts/right/hulls/hull_000.obj"])]
      if installed("/opt/tools/gfx/lib/python3*/site-packages/coacd") else []),
    # measure.mesh_match: the shifted bracket against the bracket, six views and Chamfer (read back below). trimesh,
    # SciPy and Pillow are in the graphics venv wherever the light set's mesh set is.
    *([("measure.mesh_match", {"candidate": "bracket_shift.obj", "reference": "bracket.obj"},
        ["bracket_shift.obj", "bracket.obj"], ["views.png", "views/front.png", "views/bottom.png", "facts.json",
                                               "metrics.json"])]
      if installed("/opt/tools/gfx/lib/python3*/site-packages/scipy") else []),
    # chem.run: ethanol and benzene from SMILES, MMFF94-relaxed and moved 2000 Langevin steps at 10/ps (every row converged,
    # read back below), then the interpreter's own probes as a script; chem.measure grades ethanol's run (its
    # molecule against itself as reference: every blocker passes) and the probe's NaCl (space group 225).
    ("chem.run", {"smiles": ["CCO", "c1ccccc1"], "md_steps": 2000, "stride": 20, "friction_per_ps": 10, "seed": 1}, [],
     ["result.json", "report.json", "r0/molecule.sdf", "r0/relax.extxyz", "r0/traj.extxyz", "r1/molecule.sdf"]),
    ("chem.run", {"script": "chem_probe.py", "seed": 1}, ["chem_probe.py"], ["result.json", "report.json", "nacl.cif"]),
    ("chem.measure", {"structure": "chem_mol.sdf", "trajectory": "chem_traj.extxyz", "reference": "chem_mol.sdf",
                      "result": "chem_result.json", "row": "r0"},
     ["chem_mol.sdf", "chem_traj.extxyz", "chem_result.json"], ["metrics.json"]),
    ("chem.measure", {"structure": "nacl.cif", "reference": "nacl.cif", "spacegroup": 225}, ["nacl.cif"],
     ["metrics.json"]),
    ("audio.voice_convert", {"source": "voice.wav", "target": "voice.wav", "consent": "convert_consent.json", "seed": 1},
     ["voice.wav", "convert_consent.json"],
     ["converted.wav", "source_se.json", "target_se.json", "timing.json", "report.json"]),
    ("audio.clean", {"audio": "tone.wav", "method": "ffmpeg_afftdn"}, ["tone.wav"], ["cleaned.wav", "report.json"]),
    ("audio.clean", {"audio": "tone.wav", "method": "ffmpeg_afftdn", "bit_depth": 24, "highpass_hz": 0}, ["tone.wav"], ["cleaned.wav", "report.json"]),
    *([("audio.clean", {"audio": "tone.wav"}, ["tone.wav"], ["cleaned.wav", "report.json"])]
      if installed("/opt/tools/bin/deep-filter") else []),
    # Final Blender frames on the CPU through the shared scene rule: a script on the startup scene, denoised PNGs over
    # two frames, then one EXR frame.
    ("blender.render", {"script": "startup.py", "frame_start": 1, "frame_end": 2, "samples": 8, "denoise": True,
                        "resolution_x": 160, "resolution_y": 90}, ["startup.py"], ["frame_0001.png", "frame_0002.png"]),
    ("blender.render", {"script": "startup.py", "frame_start": 1, "frame_end": 1, "samples": 4, "format": "OPEN_EXR",
                        "resolution_x": 160, "resolution_y": 90}, ["startup.py"], ["frame_0001.exr"]),
    # ... and a splat set imported beside the startup cube (a PLY Blender read as a mesh would refuse the call).
    ("blender.render", {"script": "startup.py", "splats": ["splat_plane.ply"], "frame_start": 1, "frame_end": 1,
                        "samples": 4, "resolution_x": 160, "resolution_y": 90}, ["startup.py", "splat_plane.ply"],
     ["frame_0001.png"]),
    # ... and two molecules through Molecular Nodes, each checked against its file before the frame renders.
    ("blender.render", {"script": "startup.py", "molecules": ["cys.pdb", "cys.cif"], "frame_start": 1, "frame_end": 1,
                        "samples": 4, "resolution_x": 160, "resolution_y": 90}, ["startup.py", "cys.pdb", "cys.cif"],
     ["frame_0001.png", "molecules.json"]),
    # ... and a Mantaflow liquid baked from frame 1 and checked before frame 24 renders.
    ("blender.render", {"script": "liquid_scene.py", "liquid": True, "frame_start": 24, "frame_end": 24, "samples": 4,
                        "resolution_x": 160, "resolution_y": 90}, ["liquid_scene.py"], ["frame_0024.png", "liquid.json"]),
    # ... and a Mantaflow fire with smoke baked from frame 1 and checked before frame 24 renders.
    ("blender.render", {"script": "gas_scene.py", "smoke": True, "frame_start": 24, "frame_end": 24, "samples": 4,
                        "resolution_x": 160, "resolution_y": 90}, ["gas_scene.py"], ["frame_0024.png", "smoke.json"]),
]


def attempt(shared, work, op, params, names, carries, cores=None):
    """One case's command in its own new folder, as a real call runs it: (the finished process, its seconds, the command).
    ``cores`` keeps it to a slice of the machine when others run beside it: a program starts a thread for every core it
    sees, and several at once that each see all of them are no faster than one at a time."""
    # Only the case's own inputs, as a real call's folder holds: a page op reads every page file it is given (an
    # image without GSAP refuses a folder whose index.html loads it), so no other case's fixture may sit beside.
    shutil.rmtree(work, ignore_errors=True)
    (work / "out").mkdir(parents=True)
    if op == "web.capture":   # the op reads the page named index.html; its fixture is the page without GSAP
        shutil.copyfile(shared / "plain.html", work / "index.html")
    else:
        for n in names:
            (work / n).parent.mkdir(parents=True, exist_ok=True)   # measure.xray's world/ files sit in folders
            shutil.copyfile(shared / n, work / n)
    spec = ops.OPS[op]
    call = types.SimpleNamespace(op=op, params=params, inputs=[{"name": n} for n in names],
                                 slots=[{}] * spec.slot_count)
    started = time.monotonic()
    protocol.check_params(spec, params, set(names))  # the check every real call passes before its command is built
    argv = spec.command(call if carries is None else protocol.CarriedCall(call, carries))
    done = subprocess.run([*(["taskset", "-c", cores] if cores else []), "/usr/bin/time", "-f", "%M", "-o", str(work / "rss"), *argv],
                          cwd=work, capture_output=True, text=True, timeout=900)
    return done, round(time.monotonic() - started, 1), argv


def left_out(op, params, names):
    """Why this image does not run the case, or None."""
    # A skip names a whole op, one case by its video codec (media.transcode:h264) or one by its first input
    # (web.pdf:index.html), so an op keeps every case the image can run.
    if {op, f"{op}:{params.get('video')}", *(f"{op}:{n}" for n in names[:1])} & set(FLAVOUR["skip"]):
        return "not in this image"
    if op in NEEDS_WEIGHTS:
        return "needs weights pulled on demand: this bake does not hold them"
    if params.get("engine") == "godot" and not os.path.exists(protocol.IMAGE_TOOLS["godot"]):
        return "no Godot: the second tool wave is not in this image"
    if params.get("molecules") and not os.path.isdir(protocol.IMAGE_TOOLS["molnodes"]):
        return "no Molecular Nodes: only a gpu-tools bake installs it"
    if op == "video.camera_solve" and not os.path.isdir(protocol.IMAGE_TOOLS["alicevision"]):
        return "no AliceVision: its release is x86_64 Linux only"
    if params.get("engine") == "web" and not (os.environ.get("CHROME")
                                              and os.path.isdir(protocol.IMAGE_TOOLS["hyperframes"])):
        return "no Chrome or HyperFrames puppeteer in this image"
    return None


#: The cases that read what an earlier case of the CAD chain wrote: the shared file each needs, and what to say without it.
CAD_CHAIN = {"model.preview": ("plate.step", "cad.build made no model.step"),
             "mesh.from_cad": ("plate.step", "cad.build made no model.step"),
             "fea.solve": ("plate_mesh.npz", "mesh.from_cad made no mesh.npz"),
             "fea.view": ("plate_result.npz", "fea.solve made no result.npz")}


def lacking(work, wanted, carries):
    # Without H.264 an op names its container by the image's default codec (output.webm for output.mp4).
    return [w for w in wanted if not (work / "out" / w).is_file()
            and not (carries is not None and list((work / "out").glob(pathlib.Path(w).stem + ".*")))]


def promised(work, op, params):
    """The files the row holds this call to that are not there: a real call without one of them fails OUTPUT_MISSING. Without H.264 a
    film's own extension changes, so films are left to the case's list."""
    return [p.removeprefix("out/") for p in ops.OPS[op].declared(params) if ops.OPS[op].output_rule == "declared" and not p.endswith(("/", ".mp4", ".webm"))
            and not (work / p).is_file()]


def main():
    shared = ROOT / "fixtures"
    shared.mkdir()
    fixture(shared)
    report, failed = [], []
    # Every case runs and every failure is printed before the smoke exits non-zero, so one bake trial shows every
    # faulty case, not only the first (8 Dec 2026: a stop at audio.adr hid every case after it).
    # This run is interactive.play's web and Godot trial: the worker refuses them on an image whose IMAGE.json lacks
    # a passing case (tool_run.play_engines_proven), so only the smoke runs them unproven, by name.
    os.environ["RENDER_PLAY_TRIAL"] = "1"
    # The smoke runs its ops as agent, dropped from root as the worker drops an op, so it tells them what the driver
    # tells an isolated op (render_worker.op_environment): Chrome then has no sandbox of its own to use. A host that forbids
    # unprivileged user namespaces (Ubuntu's AppArmor) otherwise stops web.pdf with "No usable sandbox" (the farm,
    # 14 Dec 2026).
    os.environ["RENDER_OP_CONTAINED"] = "1"
    carries = FLAVOUR["carries"]
    if carries is not None:
        carries = {**carries, "tools": protocol.IMAGE_TOOLS}   # what protocol.image_carries gives a record with no tools
        # IMAGE.json is written after this smoke, and tool_run.carries() without one runs as the hosted image (GSAP,
        # x264): give the ops the flavour's record under RENDER_ROOT, as the worker gives them the image's.
        (ROOT / "root" / "opt" / "render").mkdir(parents=True)
        (ROOT / "root" / "opt" / "render" / "IMAGE.json").write_text(json.dumps({"carries": carries}))
        os.environ["RENDER_ROOT"] = str(ROOT / "root")
    # The risk list's cases first, each only when every input it names is a fixture already there (a case another
    # case's output feeds keeps its place after it).
    first, ready = set(FLAVOUR.get("first") or []), {p.name for p in shared.iterdir()} | {"index.html"}
    early = [c for c in CASES if c[0] in first and set(c[2]) <= ready]
    cases = [(k, *c, ROOT / f"{k:02d}-{c[0]}") for k, c in enumerate(early + [c for c in CASES if not any(c is e for e in early)])]
    # On a machine with room for several at once (render_check_jobs) every case whose inputs are all here already is
    # started ahead, side by side, as a worker runs its calls; a case another feeds runs in its turn below. One that
    # fails beside others is run again alone, and only that answer counts.
    ahead, jobs = {}, FLAVOUR.get("jobs") or 1
    if jobs > 1:
        import queue
        from concurrent.futures import ThreadPoolExecutor, wait
        slices, each = queue.SimpleQueue(), os.cpu_count() // jobs
        for n in range(jobs):
            slices.put(f"{n * each}-{(n + 1) * each - 1}")

        def beside(*case):
            cores = slices.get()
            try:
                return attempt(*case, cores=cores)
            finally:
                slices.put(cores)

        pool = ThreadPoolExecutor(jobs)
        ahead = {k: pool.submit(beside, shared, work, op, params, ["index.html"] if op == "web.capture" else names, carries)
                 for k, op, params, names, wanted, work in cases if not left_out(op, params, names) and set(names) <= ready}
    for k, op, params, names, wanted, work in cases:
        if skipped := left_out(op, params, names):
            report.append({"op": op, "params": params, "skipped": skipped})
            continue
        if op == "web.capture":
            names = ["index.html"]
        elif op in CAD_CHAIN and not (shared / CAD_CHAIN[op][0]).is_file():
            report.append({"op": op, "params": params, "exit": None, "missing": [CAD_CHAIN[op][1]]})
            failed.append(report[-1])
            print(json.dumps(report[-1]), file=sys.stderr)
            continue
        elif op in ("motion.retarget", "blender.check") and not (shared / "smoke.blend").is_file():
            # human.build was skipped or failed: the retarget has no figure, so this smoke fails here too.
            report.append({"op": op, "params": params, "exit": None, "missing": ["human.build made no smoke.blend"]})
            failed.append(report[-1])
            print(json.dumps(report[-1]), file=sys.stderr)
            continue
        elif [n for n in names if not (shared / n).is_file()]:
            # An input an earlier case makes (chem.run's nacl.cif, its molecule and trajectory) is missing because
            # that case failed: this case fails as missing its input, and the cases after it still run.
            report.append({"op": op, "params": params, "exit": None,
                           "missing": [f"no {n}: the case that makes it failed" for n in names
                                       if not (shared / n).is_file()]})
            failed.append(report[-1])
            print(json.dumps(report[-1]), file=sys.stderr)
            continue
        done = None
        if k in ahead:
            try:
                done, seconds, argv = ahead[k].result()
            except Exception as error:
                print(f"{op} beside others: {type(error).__name__}: {error}"[:600], file=sys.stderr)
            if done is None or done.returncode != 0 or lacking(work, wanted, carries):
                print(f"{op} failed beside others: run again alone", file=sys.stderr)
                wait(ahead.values())
                done = None
        try:
            if done is None:
                done, seconds, argv = attempt(shared, work, op, params, names, carries)
        except Exception as error:  # a refused call, an unbuildable command or a timeout fails this case only
            report.append({"op": op, "params": params, "exit": None, "error": f"{type(error).__name__}: {error}"[:600]})
            failed.append(report[-1])
            print(json.dumps(report[-1]), file=sys.stderr)
            continue
        missing = lacking(work, wanted, carries)
        if done.returncode == 0:
            missing += [f"promised by the row and not written: {p}" for p in promised(work, op, params)]
        rss = int((work / "rss").read_text().split()[-1]) // 1024 if (work / "rss").exists() else 0
        if op == "matte.render" and params.get("render") != "none" and done.returncode == 0:
            kept = [c["status"] for c in json.loads((work / "out" / "metrics.json").read_text())["checks"]
                    if c["id"] == "X08_painting_kept"]      # 23 Dec 2026: every ground was black and no check said so
            missing += [] if kept == ["pass"] else [f"the painting in out/matte.png: X08_painting_kept is {kept}"]
        report.append({"op": op, "params": params, "exit": done.returncode, "seconds": seconds, "rss_mib": rss,
                       "missing": missing})
        if op == "slides.write" and done.returncode == 0 and not missing:
            shutil.copyfile(work / "out" / "deck.pptx", shared / "deck.pptx")   # measure.slides' deck
        if op == "export.fmu" and done.returncode == 0 and not missing:
            shutil.copyfile(work / "out" / "model.fmu", shared / "model.fmu")   # fmu.run's unit
        if op == "matte.render" and done.returncode == 0 and not missing:
            shutil.copyfile(work / "out" / "matte.blend", shared / "matte.blend")   # blender.lineart_svg's scene
        if op == "rig.build" and done.returncode == 0 and not missing:
            shutil.copyfile(work / "out" / "bracket.blend", shared / "rigged.blend")   # rig.spring's rig
        if op == "human.build" and done.returncode == 0 and not missing:
            shutil.copyfile(work / "out" / "smoke.blend", shared / "smoke.blend")   # motion.retarget's figure
            # face.shapes_from_template's target: the figure's keyed mesh at rest as an OBJ (which keeps no shape
            # keys), so the target head lies exactly over the template's. Every key is set to 0 first: the export
            # writes the mixed shape, and a key left at a value moves the target off the template's rest (the farm's
            # first round, 14 Dec 2026: mouthPucker found no target lip to carry onto).
            subprocess.run([protocol.IMAGE_TOOLS["blender"], "-b", "--factory-startup", "-noaudio", str(shared / "smoke.blend"),
                            "--python-exit-code", "3", "--python",
                            str(pathlib.Path(ops.__file__).parent / "worker" / "blender_rest_obj.py"),
                            "--", str(shared / "head.obj")], check=False, capture_output=True, timeout=300)
        if op == "motion.retarget" and done.returncode == 0 and not missing:
            # The facts are read back: every frame keyed, the hips and both legs carried over.
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["retarget"] = {"frames": facts.get("frames"), "mapped": len(facts.get("bone_map") or {})}
            if facts.get("frames") != 3 or len(facts.get("bone_map") or {}) < 7:
                missing.append(f"retarget: {facts.get('frames')} frames, {len(facts.get('bone_map') or {})} bones mapped")
        if params.get("molecules") and done.returncode == 0 and not missing:
            # Each file read back: every check passed, the .pdb's CONECT bonds imported, the mmCIF's two added.
            facts = json.loads((work / "out" / "molecules.json").read_text())
            rows = {m["file"]: m for m in facts.get("molecules") or []}
            report[-1]["molecules"] = {n: {"ok": m.get("ok"), "atoms": m["atoms"]["scene"], "bonds": m["bonds"]["scene"],
                                           "added": m.get("added_bonds")} for n, m in rows.items()}
            if set(rows) != {"cys.pdb", "cys.cif"} or not all(m.get("ok") for m in rows.values()) \
                    or rows["cys.pdb"]["added_bonds"] != 0 or rows["cys.cif"]["added_bonds"] != 2 \
                    or any(m["atoms"]["scene"] != 24 for m in rows.values()):
                missing.append(f"molecules: {report[-1]['molecules']}, not 24 atoms each with the mmCIF's 2 bonds added")
        if params.get("liquid") and done.returncode == 0 and not missing:
            # The bake read back: one domain, all 24 frames, its volume held and nothing outside the domain.
            facts = json.loads((work / "out" / "liquid.json").read_text())
            domains = facts.get("domains") or []
            report[-1]["liquid"] = [{"domain": d.get("domain"), "frames": len(d.get("frames") or []), "ok": d.get("ok"),
                                     "volume_range": d.get("volume_range"), "bake_s": d.get("bake_s")} for d in domains]
            if len(domains) != 1 or not domains[0].get("ok") or len(domains[0].get("frames") or []) != 24:
                missing.append(f"liquid: {report[-1]['liquid']}, not one held domain of 24 frames")
        if params.get("smoke") and done.returncode == 0 and not missing:
            # The gas read back: one domain, all 24 frames, smoke in each after the first and the flame off the walls.
            facts = json.loads((work / "out" / "smoke.json").read_text())
            domains = facts.get("domains") or []
            report[-1]["smoke"] = [{"domain": d.get("domain"), "frames": len(d.get("frames") or []), "ok": d.get("ok"),
                                    "first": d.get("first_smoke_frame"), "bake_s": d.get("bake_s")} for d in domains]
            if len(domains) != 1 or not domains[0].get("ok") or len(domains[0].get("frames") or []) != 24:
                missing.append(f"smoke: {report[-1]['smoke']}, not one checked gas domain of 24 frames")
            elif params["script"] == "collapse_scene.py" and not 1 < (domains[0].get("first_smoke_frame") or 0) < 24:
                missing.append(f"smoke: {report[-1]['smoke']}, dust that does not start after the hit")
        if op == "video.character_reference" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "report.json").read_text())
            if facts.get("passed") is not False or "duration" not in facts.get("issueCodes", []):
                missing.append("the short test clip should ask for another recording")
            # No real identities in the image. Still prove its exact model files and font can be loaded.
            probe = subprocess.run([protocol.IMAGE_TOOLS["python.vision"], "-I", "-c",
                                    "import sys; sys.path.insert(0, '/opt/render/render/worker'); "
                                    "import reference_footage as ref; from PIL import ImageFont; "
                                    "detector = ref.Vision({'models': '/opt/tools/models'}); "
                                    "detector.mesh.close(); detector.bodies.close(); "
                                    "assert ImageFont.truetype(ref.LABEL_FONT, 24).getlength('AI video') > 0"],
                                   capture_output=True, text=True, timeout=90)
            if probe.returncode:
                missing.append("character reference models and font: " + probe.stderr[-300:])
        if op == "video.pose_track" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["pose_track"] = {k: facts.get(k) for k in ("frames", "frames_with_body", "frames_with_face")}
            if facts.get("frames") != 10 or facts.get("frames_with_body") != 0 or "no_body" not in facts \
                    or facts.get("frames_with_face") != 0:
                missing.append(f"pose_track: {report[-1]['pose_track']}, not 10 frames with nobody found")
        if op == "face.head_fit" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "fit.json").read_text())
            report[-1]["head_fit"] = {k: facts.get(k) for k in ("frames", "frames_with_face")}
            if facts.get("frames") != 10 or facts.get("frames_with_face") != 0 or "no_face" not in facts:
                missing.append(f"head_fit: {report[-1]['head_fit']}, not 10 frames with no face found")
        if op == "real2sim.reconstruct" and done.returncode == 0 and not missing:
            # The world is the room at its metric scale: the solve's half scale doubled, the box's points where it is.
            shutil.copytree(work / "out" / "world", shared / "world")
            world = json.loads((work / "out" / "world" / "world.json").read_text())
            box = next((o for o in world["objects"] if o["name"] == "box"), {})
            report[-1]["real2sim"] = {"scale": world["scale"], "spread": world["scale_spread"],
                                      "box": box.get("count"), "centroid": box.get("centroid")}
            if abs(world["scale"] - 2.0) > 0.04 or (box.get("count") or 0) < 100 \
                    or math.dist(box.get("centroid") or (9, 9, 9), (0, 3.0, 0.2)) > 0.15:
                missing.append(f"reconstruct: {report[-1]['real2sim']}, not scale 2 with the box near (0, 3, 0.2)")
        if op == "measure.xray" and done.returncode == 0 and not missing:
            # The model's box is 3 cm behind the filmed one: the queue's one object, its residual about that.
            queue = json.loads((work / "out" / "queue.json").read_text())["queue"]
            report[-1]["xray"] = queue[:1]
            if [q["object"] for q in queue] != ["box"] or not 0.02 <= (queue[0]["median_abs_m"] or 0) <= 0.05 \
                    or len(queue[0]["inspect"]) != 3:
                missing.append(f"xray: {queue}, not the box 2 to 5 cm off in three frames")
        if op == "real2sim.fit_pose" and done.returncode == 0 and not missing:
            # A box is the same turned half round: 20 or -160 degrees, the move (0.1, -0.05) m, and said ambiguous.
            pose = json.loads((work / "out" / "pose.json").read_text())
            yaw = pose["rotation_euler_xyz_deg"][2]
            report[-1]["pose"] = {"translation_m": pose["translation_m"], "yaw": yaw, "ambiguous": pose["ambiguous"]}
            if math.dist(pose["translation_m"][:2], (0.1, -0.05)) > 0.005 or abs((yaw - 20 + 90) % 180 - 90) > 1 \
                    or not pose["ambiguous"]:
                missing.append(f"fit_pose: {report[-1]['pose']}, not (0.1, -0.05) m at 20 degrees, ambiguous")
        if op == "real2sim.fit_light" and done.returncode == 0 and not missing:
            lights = json.loads((work / "out" / "lights.json").read_text())
            gains = {r["name"]: r["gain"] for r in lights["lights"]} | {"ambient": (lights["ambient"] or {}).get("gain")}
            report[-1]["lights"] = gains
            if any(abs((gains.get(k) or 0) - v) > 0.01 * v for k, v in (("key", 0.7), ("fill", 2.0), ("ambient", 0.3))):
                missing.append(f"fit_light: {gains}, not key 0.7, fill 2.0, ambient 0.3")
        if op == "video.camera_solve" and done.returncode == 0 and not missing:
            # The solve against the plate's own camera: its lens within 5% of the true focal, and the turn from the
            # first frame to the last within 1 degree of the true turn (rotation alone: the scale is the solve's own).
            # Global SfM's threads make runs on one plate differ: 0.64% on the rehearsal, 3.35% on pair 4's canary
            # (10 Dec 2026), so 3% failed a good solve; a wrong one is off by 5 to 52% (render-engine.md, Camera solve).
            solved = json.loads((work / "out" / "cameras.json").read_text())
            truth = json.loads((shared / "camplate_truth.json").read_text())
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            rows = solved["frames"]

            def turn(a, b):   # the angle of R_a^T R_b, from Blender matrix_world rows
                ra, rb = [r[:3] for r in a[:3]], [r[:3] for r in b[:3]]
                trace = sum(ra[k][i] * rb[k][i] for i in range(3) for k in range(3))
                return math.degrees(math.acos(max(-1.0, min(1.0, (trace - 1) / 2))))
            focal_err = abs(solved["lens"]["fx"] - truth["fx_px"]) / truth["fx_px"]
            turn_err = abs(turn(rows[0]["matrix_world"], rows[-1]["matrix_world"])
                           - turn(truth["frames"][0], truth["frames"][-1])) if rows[0]["solved"] and rows[-1]["solved"] else None
            report[-1]["camera_solve"] = {"solved": sum(r["solved"] for r in rows), "frames": len(rows),
                                          "focal_err": round(focal_err, 4), "turn_err_deg": turn_err,
                                          "rms_px": metrics["facts"]["reprojection_rms_px"], "verdict": metrics["verdict"]}
            # Every bake prints its reading, passed or not, so the solve's spread on this plate is measured, not guessed.
            print("camera solve: " + json.dumps(report[-1]["camera_solve"]), file=sys.stderr, flush=True)
            if len(rows) != 48 or metrics["verdict"] != "pass" or focal_err > 0.05 or turn_err is None or turn_err > 1.0:
                missing.append(f"camera_solve: {report[-1]['camera_solve']}, not 48 frames within 5% focal and 1 degree")
        if op == "image.pixel_clean" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "pixel.json").read_text())
            report[-1]["pixel_clean"] = {k: facts.get(k) for k in ("cols", "rows", "frames")}
            if (facts.get("cols"), facts.get("rows"), facts.get("frames")) != (32, 24, 2):
                missing.append(f"pixel_clean: {report[-1]['pixel_clean']}, not 32 x 24 cells in 2 frames")
        if op in ("robot.place", "robot.move") and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / ("place.json" if op == "robot.place" else "move.json")).read_text())
            if facts["verdict"] != "pass" or (op == "robot.place" and facts["base"]["x"] != 0):
                missing.append(f"{op}: {json.dumps(facts)[:300]}")
        if op == "task.check" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "task.json").read_text())
            if not facts.get("success"):
                missing.append(f"task_check: {facts.get('failing')} fail on a cup held between two fingers")
        if op == "contact.drake" and done.returncode == 0 and not missing:
            angle = json.loads((work / "out" / "contact.json").read_text())["slide"]["degrees"]
            report[-1]["contact_drake"] = {"slide_degrees": angle}
            if abs(angle - 26.565) > 1:
                missing.append(f"contact_drake: the box slides at {angle} degrees, not within 1 of 26.57")
        if op == "env.rollout" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["env_rollout"] = {k: facts.get(k) for k in ("episodes", "success_rate", "diverged")}
            if (facts.get("episodes"), facts.get("success_rate"), facts.get("diverged")) != (4, 1.0, 0):
                missing.append(f"env_rollout: {report[-1]['env_rollout']}, not 4 episodes all reached with none diverged")
        if op == "policy.train" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "training.json").read_text())
            policy = json.loads((work / "out" / "policy.json").read_text())
            report[-1]["policy_train"] = {"method": facts.get("method"), "curve": len(facts.get("curve") or []),
                                          "kind": policy.get("kind"), "obs": policy.get("obs")}
            if report[-1]["policy_train"] != {"method": "search", "curve": 2, "kind": "linear", "obs": ["hand", "goal"]}:
                missing.append(f"policy_train: {report[-1]['policy_train']}, not a linear policy on hand and goal after 2 iterations")
        if op == "image.palette_lut" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "lut.json").read_text())
            applied = facts.get("applied") or {}
            report[-1]["palette_lut"] = {"size": facts.get("size"), "on_palette_share": applied.get("on_palette_share")}
            lines = (work / "out" / "palette.cube").read_text().splitlines()
            if facts.get("size") != 33 or len(lines) != 4 + 33 ** 3 or (applied.get("on_palette_share") or 0) < 0.9:
                missing.append(f"palette_lut: {report[-1]['palette_lut']}, not a 33-point cube with the card on its four colours")
        if op == "color.film_lut" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "film.json").read_text())
            report[-1]["film_lut"] = {k: facts.get(k) for k in ("ramp_largest_fall", "black", "white",
                                                                  "mean_distance_from_identity")}
            lines = [l for l in (work / "out" / "film.cube").read_text().splitlines() if l[:1].isdigit() or l[:1] == "-"]
            if len(lines) != 17 ** 3 or facts.get("ramp_largest_fall", 1) > 1e-4 \
                    or (facts.get("mean_distance_from_identity") or 0) < 0.01:
                missing.append(f"film_lut: {report[-1]['film_lut']}, not a 17-point cube with a rising grey ramp and a look")
        if op == "audio.restore" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "restore.json").read_text())
            report[-1]["restore"] = {k: facts.get(k) for k in ("seconds", "high_share_before_db", "high_share_after_db",
                                                                "high_band_gain_db", "rms_after_db")}
            if (facts.get("high_band_gain_db") or 0) < 10 or facts.get("rate") != 48000:
                missing.append(f"restore: {report[-1]['restore']}, not 48 kHz speech with its band above 8 kHz back")
        if op == "image.qrcode" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "qr.json").read_text())
            decoded = subprocess.run([protocol.IMAGE_TOOLS["python.vision"], "-I", "-c",
                                      "import cv2,sys; i = cv2.imread(sys.argv[1]); print(cv2.QRCodeDetector().detectAndDecode(i)[0] or cv2.QRCodeDetectorAruco().detectAndDecode(i)[0])",
                                      str(work / "out" / "qr" / "0001.png")], capture_output=True, text=True).stdout.strip()
            codes = facts.get("codes") or []
            report[-1]["qrcode"] = {"decoded": decoded, "codes": len(codes),
                                    "modules_wrong": [c.get("modules_wrong") for c in codes]}
            if decoded != "https://example.com/render-box?card=7" or len(codes) != 2 \
                    or any(c.get("modules_wrong") != 0 for c in codes):
                missing.append(f"qrcode: {report[-1]['qrcode']}, not the link read back by OpenCV's detector")
        if op == "image.dither" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "dither.json").read_text())
            report[-1]["dither"] = {k: facts.get(k) for k in ("frames", "width", "height", "used")}
            if (facts.get("frames"), facts.get("width"), facts.get("height")) != (2, 256, 192) \
                    or not 2 <= len(facts.get("used") or []) <= 4:
                missing.append(f"dither: {report[-1]['dither']}, not 2 frames of 256 x 192 in 2 to 4 palette colours")
        if op == "sprite.pack" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "pack.json").read_text())
            report[-1]["sprite_pack"] = {k: facts.get(k) for k in ("frames", "places", "width", "height")}
            if (facts.get("frames"), facts.get("places")) != (3, 2) or facts.get("read_back") != "every frame equal":
                missing.append(f"sprite_pack: {report[-1]['sprite_pack']}, not 3 frames in 2 places read back equal")
        if op == "structure.collapse" and done.returncode == 0 and not missing:
            # The frame stood, its joints broke near the lost column, and the ledger never climbed.
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["collapse"] = {k: facts.get(k) for k in ("rest_utilisation_max", "broken", "collapse_start_s", "energy_rise_rel", "lowest_point_m")}
            if not facts["stands_at_rest"] or not facts["broken"] or (facts["collapse_start_s"] or 9) > 0.5 \
                    or facts["energy_rise_rel"] > 0.02 or facts["lowest_point_m"] < -0.02:
                missing.append(f"structure.collapse of a frame without its corner column: {report[-1]['collapse']}")
        if op == "structure.collapse" and params["structure"] == "wall.json" and done.returncode == 0 and not missing:
            for name, made in (("collapse_scene.py", "scene.py"), *((n, n) for n in ("collapse.glb", "tracks.json", "dust.json"))):
                shutil.copyfile(work / "out" / made, shared / name)
        if op == "volume.vdb" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["volume"] = {"frames": facts["frames"], "max": facts["frame_facts"][1]["density"]["max"]}
            if facts["frames"] != 2 or abs(facts["frame_facts"][1]["density"]["max"] - 1) > 1e-6:
                missing.append(f"volume.vdb of a two-frame plume: {report[-1]['volume']}")
        if op == "edit.export" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "report.json").read_text())
            back = facts.get("read_back") or {}
            report[-1]["edit_export"] = {"format": facts.get("format"), "frames": facts.get("duration_frames"), **back}
            if back.get("clips") != 3 or back.get("equal") is not True or facts.get("duration_frames") != 45 \
                    or (facts.get("format") == "otio" and not back.get("opentimelineio")):
                missing.append(f"edit_export: {report[-1]['edit_export']}, not 3 clips over 45 frames read back equal (otio: by OpenTimelineIO too)")
        if op == "video.transition" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "transition.json").read_text())
            cuts = facts.get("cuts") or [{}]
            report[-1]["transition"] = {"duration_s": facts.get("duration_s"), "starts_s": cuts[0].get("starts_s"),
                                        "output": facts.get("output")}
            if len(cuts) != 1 or abs((cuts[0].get("starts_s") or 0) - 1.6) > 0.15 \
                    or abs((facts.get("duration_s") or 0) - 2.6) > 0.25 or not (work / str(facts.get("output"))).is_file():
                missing.append(f"transition: {report[-1]['transition']}, not one cut near 1.6 s in a film of 2.6 s")
        if op == "video.corner_pin" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "pin.json").read_text())
            report[-1]["corner_pin"] = {k: facts.get(k) for k in ("frames", "readback_levels", "covered_share_last", "output")}
            if facts.get("frames") != 20 or not (work / str(facts.get("output"))).is_file() \
                    or not 0.1 < (facts.get("covered_share_last") or 0) < 0.2:
                missing.append(f"corner_pin: {report[-1]['corner_pin']}, not 20 frames with the insert on about 16% of the last")
        if op == "video.planar_track" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "track.json").read_text())
            last = (facts.get("track") or [{}])[-1]
            report[-1]["planar_track"] = {"frames": facts.get("frames"), "drift_px": facts.get("drift_px"),
                                          "last": (last.get("corners") or [None])[0]}
            x, y = (last.get("corners") or [[0, 0]])[0]
            if facts.get("frames") != 20 or abs(x - 82) > 1.5 or abs(y - 61) > 1.5:
                missing.append(f"planar_track: {report[-1]['planar_track']}, not 20 frames ending near 82,61")
        if op == "music.beats" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "beats.json").read_text())
            report[-1]["beats"] = {"tempo": facts.get("tempo_bpm_median"), "beats": len(facts.get("beats") or [])}
            if not 114 <= (facts.get("tempo_bpm_median") or 0) <= 126 or len(facts.get("beats") or []) < 48:
                missing.append(f"beats: {report[-1]['beats']}, not 120 beats a minute over 32 s")
        if op == "music.sections" and done.returncode == 0 and not missing:
            found = json.loads((work / "out" / "sections.json").read_text()).get("sections") or []
            report[-1]["sections"] = [(s.get("start_s"), s.get("label")) for s in found]
            if len(found) != 2 or abs(found[1]["start_s"] - 16) > 2 or found[0]["label"] == found[1]["label"]:
                missing.append(f"sections: {report[-1]['sections']}, not two unlike sections meeting at 16 s")
        if op == "puppet.render" and done.returncode == 0 and not missing:
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["puppet"] = {"frames": facts.get("frames"), "mouth_changes": facts.get("mouth_changes"),
                                    "drivers": facts.get("drivers")}
            if facts.get("frames") != 10 or not facts.get("mouth_changes") \
                    or "motion" not in (facts.get("drivers") or {}).get("arm", []):
                missing.append(f"puppet: {report[-1]['puppet']}, not 10 frames with the mouth and arm driven")
        if op == "blender.check" and done.returncode == 0 and not missing:
            # The facts are read back: the figure's meshes are listed and checked, and active_camera fails exactly
            # when the facts name no camera (a blocker in metrics.json; the call still exits 0). human.build starts
            # from Blender's factory scene, whose camera it keeps (8 Dec 2026: the first bake to reach this case).
            facts = json.loads((work / "out" / "facts.json").read_text())
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            meshes = facts.get("meshes") or []
            report[-1]["check"] = {"meshes": len(meshes), "checked": sum(1 for m in meshes if m.get("checked")),
                                   "camera": facts.get("camera"), "blockers": metrics.get("blockers_failed"),
                                   "collect_s": facts.get("collect_s")}
            if not meshes or not any(m.get("checked") for m in meshes) or ("active_camera" in metrics.get(
                    "blockers_failed", [])) == bool(facts.get("camera")) or metrics.get("schema") != "studio.report.v1":
                missing.append(f"check: {report[-1]['check']}")
        if op in ("structure.frame", "mesh.from_cad", "fea.solve", "fea.view") and done.returncode == 0 and not missing:
            scored = json.loads((work / "out" / "metrics.json").read_text())
            facts = scored.get("mesh") or scored.get("solution") or scored.get("view") or {}
            row = report[-1]["structure"] = {"verdict": scored.get("verdict")}
            if op == "structure.frame":
                tip = json.loads((work / "out" / "results.json").read_text())["combos"]["service"]["displacements_m"]["B"][2]
                row["tip_over_theory"] = tip / -0.0125
                wrong = abs(row["tip_over_theory"] - 1) > 0.01
            elif op == "mesh.from_cad":
                shutil.copyfile(work / "out" / "mesh.npz", shared / "plate_mesh.npz")
                row.update({k: facts.get(k) for k in ("nodes", "volume_error", "dihedral_min_deg", "size_m")})
                wrong = facts["dihedral_min_deg"] < 10 or abs(facts["size_m"][0] - 0.04) > 1e-6
            elif op == "fea.solve":
                shutil.copyfile(work / "out" / "result.npz", shared / "plate_result.npz")
                # 1,600 N over the 20 x 10 mm plate is 8 MPa; beside its 4 mm hole 3 to 4 times that (28.8 measured)
                row["peak_mpa"] = facts["peak_von_mises_pa"]["value"] / 1e6
                wrong = not 24 < row["peak_mpa"] < 32
            else:
                row["legend"] = facts.get("legend")
                wrong = facts.get("label") != "von Mises stress (MPa)"
            if wrong or scored.get("verdict") != "pass":
                missing.append(f"{op}: {row}")
        if op == "cad.build" and done.returncode == 0 and not missing:
            # The part is read back: one valid, watertight solid within its spec, and a preview F3D drew offscreen.
            shutil.copyfile(work / "out" / "model.step", shared / "plate.step")   # model.preview's model
            facts = json.loads((work / "out" / "facts.json").read_text())
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["cad"] = {"verdict": metrics.get("verdict"), "blockers": metrics.get("blockers_failed"),
                                 "volume": facts.get("volume"), "backend": (facts.get("preview") or {}).get("backend"),
                                 "build_s": facts.get("build_s"), "measure_s": facts.get("measure_s")}
            if metrics.get("verdict") != "pass" or metrics.get("schema") != "studio.report.v1":
                missing.append(f"cad: {report[-1]['cad']}")
        if op == "mesh.collision" and "scale" in params and done.returncode == 0 and not missing:
            # The bracket is read back: one closed solid of 5 cm^3 united from its two boxes, at least two convex hulls,
            # MuJoCo loaded them and the drop stayed on the floor, and every blocker passed.
            facts = json.loads((work / "out" / "facts.json").read_text())
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["collision"] = {"verdict": metrics.get("verdict"), "blockers": metrics.get("blockers_failed"),
                                       "volume": (facts.get("repaired") or {}).get("volume"),
                                       "hulls": len(facts.get("hulls") or []), "contact": facts.get("contact"),
                                       "uncovered": (facts.get("coverage") or {}).get("uncovered")}
            if (metrics.get("verdict") != "pass" or metrics.get("schema") != "studio.report.v1"
                    or len(facts.get("hulls") or []) < 2
                    or abs(((facts.get("repaired") or {}).get("volume") or 0) - 5e-6) > 1e-8):
                missing.append(f"collision: {report[-1]['collision']}")
        if op == "measure.mesh_match" and done.returncode == 0 and not missing:
            # Six views measured, each IoU high and their mean under 1 (the shift shows; a view along the shift may
            # round to whole pixels), the mean surface distance a small positive share of the diagonal, and every
            # blocker passed.
            facts = json.loads((work / "out" / "facts.json").read_text())
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            views = facts.get("views") or []
            report[-1]["mesh_match"] = {"verdict": metrics.get("verdict"), "iou_mean": metrics.get("iou_mean"),
                                        "ious": [v.get("iou") for v in views],
                                        "chamfer_rel": (facts.get("chamfer") or {}).get("mean_rel"),
                                        "views_s": facts.get("views_s"), "chamfer_s": facts.get("chamfer_s")}
            got = report[-1]["mesh_match"]
            if (metrics.get("verdict") != "pass" or metrics.get("schema") != "studio.report.v1" or len(views) != 6
                    or not all(isinstance(v, (int, float)) and 0.9 < v <= 1 for v in got["ious"])
                    or not (isinstance(got["iou_mean"], float) and got["iou_mean"] < 1)
                    or not (isinstance(got["chamfer_rel"], float) and 0 < got["chamfer_rel"] < 0.01)):
                missing.append(f"mesh_match: {got}")
        if op == "chem.run" and done.returncode == 0 and not missing:
            result = json.loads((work / "out" / "result.json").read_text())
            if "smiles" in params:
                # Both molecules relaxed to fmax; ethanol's files become chem.measure's inputs.
                rows = result.get("rows") or []
                report[-1]["chem"] = [{k: (r.get("relax") or {}).get(k) for k in ("converged", "steps", "fmax")}
                                      for r in rows]
                for name, made in (("chem_mol.sdf", "r0/molecule.sdf"), ("chem_traj.extxyz", "r0/traj.extxyz")):
                    shutil.copyfile(work / "out" / made, shared / name)
                shutil.copyfile(work / "out" / "result.json", shared / "chem_result.json")
                if len(rows) != 2 or not all((r.get("relax") or {}).get("converged") for r in rows):
                    missing.append(f"chem.run rows: {report[-1]['chem']}")
            else:
                # Every build-time probe holds; NaCl's CIF becomes chem.measure's crystal.
                report[-1]["chem"] = result.get("probes")
                shutil.copyfile(work / "out" / "nacl.cif", shared / "nacl.cif")
                if not result.get("converged"):
                    missing.append(f"chem.run probes: {result.get('probes')}")
        if op == "chem.measure" and done.returncode == 0 and not missing:
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["chem"] = {"verdict": metrics.get("verdict"), "blockers": metrics.get("blockers_failed"),
                                  "measured": sum(1 for c in metrics.get("checks", []) if c.get("status") != "not_applicable")}
            if metrics.get("verdict") != "pass" or metrics.get("schema") != "studio.report.v1":
                missing.append(f"chem.measure: {report[-1]['chem']}")
        if op == "web.capture" and done.returncode == 0 and not missing:
            # The capture is opened, not matched by name: its first frame must show the page's body colour (#22aa66),
            # which an alpha capture that clears the page's backdrop turns black.
            video = sorted((work / "out").glob("capture.*"))[0]
            frame = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-frames:v", "1", "-f", "rawvideo",
                                    "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=120).stdout
            count = len(frame) // 3
            mean = [round(sum(frame[c::3]) / count) for c in range(3)] if count else None
            report[-1]["first_frame_rgb"] = mean
            if count != 320 * 240 or any(abs(m - t) > 40 for m, t in zip(mean, (0x22, 0xAA, 0x66))):
                missing.append(f"capture's first frame is {mean} over {count} pixels, not the page's (34, 170, 102)")
        if op == "video.face_replace" and done.returncode == 0 and not missing:
            # The op's own proof, read back: no pixel outside the matte changed, in memory and after the FFV1 encode.
            facts = json.loads((work / "out" / "report.json").read_text())
            outside = (facts.get("outside_matte_max_abs_diff"), (facts.get("lossless") or {}).get("outside_matte_max_abs_diff_after_ffv1"))
            report[-1]["outside_matte"] = outside
            if outside != (0, 0) or facts.get("replaced_frames") != 10:
                missing.append(f"face composite: outside the matte {outside}, {facts.get('replaced_frames')} of 10 frames")
        if op == "audio.clean" and done.returncode == 0 and not missing:
            # Each file's own header, not the report (which states both sides from the same variables): the cleaned
            # take must have the input's rate, channel count and number of samples.
            def wav_header(path):
                data, pos, fmt, size = path.read_bytes(), 12, None, None
                while pos + 8 <= len(data):
                    tag, length = data[pos:pos + 4], int.from_bytes(data[pos + 4:pos + 8], "little")
                    if tag == b"fmt ":
                        fmt = data[pos + 8:pos + 24]
                    elif tag == b"data":
                        size = min(length, len(data) - pos - 8)
                        break
                    pos += 8 + length + (length & 1)
                if data[:4] != b"RIFF" or fmt is None or size is None:
                    return None
                channels, rate = int.from_bytes(fmt[2:4], "little"), int.from_bytes(fmt[4:8], "little")
                block = int.from_bytes(fmt[12:14], "little")
                return {"rate": rate, "channels": channels, "samples": size // block if block else None}
            before, after = wav_header(work / "tone.wav"), wav_header(work / "out" / "cleaned.wav")
            report[-1]["wav"] = {"in": before, "out": after}
            # A filter run that needed the C-only, one-thread second try passes, but says so in the bake's log line
            # with the first try's failure (the op's stderr), so a fault in the image's FFmpeg stays visible.
            fallback = json.loads((work / "out" / "report.json").read_text()).get("ffmpeg_fallback")
            if fallback:
                report[-1]["ffmpeg_fallback"] = fallback
                report[-1]["first_try"] = done.stderr.strip()[-600:]
            if before is None or before != after:
                missing.append(f"clean: {before} in, {after} out (rate, channels, samples)")
        if op == "audio.line_check" and done.returncode == 0 and not missing:
            # The sample read back as its own words: the check's word error rate must pass on real speech.
            heard = json.loads((work / "out" / "check.json").read_text())
            report[-1]["wer"] = heard["wer"]
            if heard["wer"]["wer"] > 0.1:
                missing.append(f"line_check heard {heard['wer']} on whisper's own sample")
        if op in ("story.compile", "interactive.play", "material.synth") and done.returncode == 0 and not missing:
            # The smoke story is clean on every path, the ink reaches both endings, each game wins the same way
            # twice, the page holds its assertions and its reference, and the brick wall tiles within its measured
            # values: every blocker passes.
            facts = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["verdict"] = facts.get("verdict")
            report[-1]["failed"] = facts.get("blockers_failed")
            if facts.get("verdict") != "pass":
                missing.append(f"{op} {params.get('engine') or ''} scored {facts.get('verdict')}: {facts.get('blockers_failed')}")
        if op == "audio.voice_consistency" and done.returncode == 0 and not missing:
            # Two halves of one speech are one speaker by the model's own figure.
            facts = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["takes"] = facts.get("takes")
            if facts.get("verdict") != "pass":
                missing.append(f"one speaker read as two: {facts.get('takes')}")
        if op == "physics.run" and done.returncode == 0 and not missing:
            # physics.measure's input is this run's own trace; its report must name 16 rows and both hashes.
            shutil.copyfile(work / "out" / "rows.npz", shared / "trace.npz")
            facts = json.loads((work / "out" / "report.json").read_text())
            report[-1]["physics"] = {k: facts.get(k) for k in ("rows", "steps", "buffers", "state_hash", "output_hash")}
            if facts.get("rows") != 16 or not facts.get("state_hash") or not facts.get("output_hash"):
                missing.append(f"physics.run report: {report[-1]['physics']}")
            # The stability report judged all 16 rows, and the frames are pictures, not a blank framebuffer: the
            # humanoid stands lit against the black sky, so each frame's pixels vary.
            judged = facts.get("stability") or {}
            report[-1]["stability"] = {k: judged.get(k) for k in ("rows", "stable_rows", "worst")}
            if judged.get("rows") != 16:
                missing.append(f"physics.run stability: {report[-1]['stability']}")
            # (this harness has no NumPy: the PNG's rows and the depth's .npy are read with the standard library)
            import array, statistics, zlib
            png = (work / "out" / "frames" / "back.png").read_bytes()
            width, height = int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")
            at, idat = 8, b""
            while at < len(png):
                size, tag = int.from_bytes(png[at:at + 4], "big"), png[at + 4:at + 8]
                idat += png[at + 8:at + 8 + size] if tag == b"IDAT" else b""
                at += 12 + size
            raw = zlib.decompress(idat)
            stride = 1 + 3 * width
            quarter = width // 4   # four frames side by side: each one's own spread
            spread = [statistics.pstdev([raw[y * stride + 1 + x] for y in range(0, height, 4)
                                         for x in range(3 * k * quarter, 3 * (k + 1) * quarter, 7)]) for k in range(4)]
            with zipfile.ZipFile(work / "out" / "frames" / "frames.npz") as z:
                blob = z.read("back.depth.npy")
            depth = array.array("f", blob[10 + int.from_bytes(blob[8:10], "little"):])
            near = statistics.median(depth[:len(depth) // 4])
            report[-1]["frames"] = {"rgb_std": [round(v, 2) for v in spread], "depth_median_m": round(near, 3),
                                    "size": [width, height], "s_render": (facts.get("frames") or {}).get("s_render")}
            if (width, height) != (4 * 320, 240) or min(spread) < 2 or not 0.5 < near < 1000:
                missing.append(f"physics.run frames: {report[-1]['frames']}")
        if op == "physics.control" and done.returncode == 0 and not missing:
            # The one-shot call ran 200 steps from the initial state; then the session process (the same runner,
            # serve control) holds the state: its second call continues where its first ended.
            facts = json.loads((work / "out" / "obs.json").read_text())
            want_t = round(200 * facts["timestep"], 9)
            served = subprocess.Popen([argv[0], "-I", argv[2], "serve", "control"], cwd=work, stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
            asked = {"params": {"model": "humanoid.xml", "steps": 100}, "inputs": ["humanoid.xml"], "room": 8}
            hello = json.loads(served.stdout.readline())
            answers = []
            for seq in (1, 2):
                served.stdin.write(json.dumps({"seq": seq, "verb": "control", "spec": asked, "cwd": str(work)}) + "\n")
                served.stdin.flush()
                answers.append(json.loads(served.stdout.readline()))
                answers[-1]["obs"] = json.loads((work / "out" / "obs.json").read_text())
            served.stdin.write(json.dumps({"quit": True}) + "\n")
            served.stdin.close()
            served.wait(timeout=60)
            first, second = answers[0]["obs"], answers[1]["obs"]
            report[-1]["control"] = {"time": facts.get("time"), "diverged": facts.get("diverged"),
                                     "hello": hello.get("models"), "exits": [a.get("exit_code") for a in answers],
                                     "continued": [first.get("continued"), second.get("continued")],
                                     "session_time": second.get("time"), "s_step": second.get("timings", {}).get("s_step")}
            if (round(facts.get("time") or 0, 9) != want_t or facts.get("continued") or facts.get("diverged")
                    or not hello.get("hello") or [a.get("exit_code") for a in answers] != [0, 0]
                    or [first.get("continued"), second.get("continued")] != [False, True]
                    or second.get("from_state") != first.get("state") or round(second.get("time") or 0, 9) != want_t):
                missing.append(f"physics.control: {report[-1]['control']}")
        if op == "physics.measure" and done.returncode == 0 and not missing:
            ran = sorted(ROOT.glob("*-physics.run/out/measures.json"))
            if not ran or (work / "out" / "measures.json").read_bytes() != ran[-1].read_bytes():
                missing.append("physics.measure's measures.json differs from physics.run's on the same trace")
            # Its frames came from Filament: pictures (each frame's pixels vary), named so in frames.json, and the
            # right way up: their shapes line up with EGL's frames of the same samples (physics.run's back.png) better
            # than with those frames turned upside down, by a clear margin. Shapes, not brightness: the two renderers
            # light a classic model differently (EGL's spotlight pools on the floor under a dark sky; Filament's
            # fallback lights spread evenly), and whole-picture brightness then follows that lighting, not the
            # picture's orientation (12 Dec 2026: an upright Filament strip scored -0.22 upright and 0.29 flipped).
            # So each grey grid loses its local mean over a 7-cell box first (a high-pass), which keeps the bodies'
            # outlines and drops the lighting's slow gradients. (No NumPy here: the standard library reads the PNGs.)
            # -- orientation measure (test_render_physics reads this block) --
            import statistics, zlib

            def png_grey(path):
                data = path.read_bytes()
                width, height = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
                at, idat = 8, b""
                while at < len(data):
                    size, tag = int.from_bytes(data[at:at + 4], "big"), data[at + 4:at + 8]
                    idat += data[at + 8:at + 8 + size] if tag == b"IDAT" else b""
                    at += 12 + size
                raw, stride = zlib.decompress(idat), 1 + 3 * width   # physics.png_bytes writes filter 0 rows
                return width, height, [[sum(raw[y * stride + 1 + 3 * x:y * stride + 4 + 3 * x]) / 3 for x in range(0, width, 5)]
                                       for y in range(0, height, 5)]

            def highpass(grid, r=3):
                rows, cols = len(grid), len(grid[0])
                out = []
                for y in range(rows):
                    ys = range(max(0, y - r), min(rows, y + r + 1))
                    line = []
                    for x in range(cols):
                        xs = range(max(0, x - r), min(cols, x + r + 1))
                        line.append(grid[y][x] - sum(grid[j][i] for j in ys for i in xs) / (len(ys) * len(xs)))
                    out.append(line)
                return out

            def corr(a, b):
                fa, fb = [v for r in a for v in r], [v for r in b for v in r]
                ma, mb = statistics.fmean(fa), statistics.fmean(fb)
                num = sum((x - ma) * (y - mb) for x, y in zip(fa, fb))
                den = (sum((x - ma) ** 2 for x in fa) * sum((y - mb) ** 2 for y in fb)) ** 0.5
                return num / den if den else 0.0

            def orientation(egl, fil):
                ref, got = highpass(egl), highpass(fil)
                return {"upright": round(corr(ref, got), 3), "flipped": round(corr(ref, got[::-1]), 3)}

            def upright_enough(o):
                return o["upright"] >= 0.15 and o["upright"] - o["flipped"] >= 0.1
            # -- end orientation measure --

            framed = json.loads((work / "out" / "frames" / "frames.json").read_text())
            egl_png = sorted(ROOT.glob("*-physics.run/out/frames/back.png"))
            fw, fh, fil = png_grey(work / "out" / "frames" / "back.png")
            report[-1]["filament"] = {"renderer": framed.get("renderer"), "size": [fw, fh],
                                      "grey_std": round(statistics.pstdev([v for r in fil for v in r]), 2)}
            if egl_png:
                ew, eh, egl = png_grey(egl_png[-1])
                report[-1]["filament"].update(orientation(egl, fil))
            got = report[-1]["filament"]
            if (framed.get("renderer") != {"rgb": "filament", "depth": "egl"} or (fw, fh) != (4 * 320, 240)
                    or got["grey_std"] < 2 or not egl_png or not upright_enough(got)):
                missing.append(f"physics.measure Filament frames: {got}")
        if op == "physics.fit" and done.returncode == 0 and not missing:
            # The fitted gravity is the one the trace fell under, and its own run passes measure.trajectory.
            fitted = json.loads((work / "out" / "fit.json").read_text())
            scored = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["fit"] = {"value": fitted["params"][0]["value"], "evals": fitted.get("evals"),
                                 "verdict": scored.get("verdict")}
            if abs(fitted["params"][0]["value"] + 9.81) > 0.05 or scored.get("verdict") != "pass":
                missing.append(f"physics.fit: {report[-1]['fit']}, not gravity -9.81 with a passing run")
        if op == "measure.trajectory" and done.returncode == 0 and not missing:
            scored = json.loads((work / "out" / "metrics.json").read_text())
            if scored.get("op") != "measure.trajectory" or scored.get("verdict") != "pass":
                missing.append(f"measure.trajectory of a trace against itself: {scored.get('verdict')}")
        if op == "physics.optimize" and done.returncode == 0 and not missing:
            # The weakest gravity in bounds leaves the torso highest, and a fresh model repeats the optimum.
            best = json.loads((work / "out" / "optimum.json").read_text())
            scored = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["optimize"] = {"value": best["params"][0]["value"], "evals": best.get("evals"),
                                      "verdict": scored.get("verdict")}
            if best["params"][0]["value"] < -8.5 or scored.get("verdict") != "pass":
                missing.append(f"physics.optimize: {report[-1]['optimize']}, not gravity near -8 with a passing rerun")
        if op == "measure.convergence" and done.returncode == 0 and not missing:
            scored = json.loads((work / "out" / "metrics.json").read_text())
            if scored.get("verdict") != "pass" or abs(scored.get("observed_order", 0) - 2) > 0.01:
                missing.append(f"measure.convergence of a second-order table: {scored.get('observed_order')}")
        if op == "mesh.volume" and done.returncode == 0 and not missing:
            # The plate's area (2 minus the hole's 0.126) within 3 per cent, and nothing folded.
            stats = json.loads((work / "out" / "quality.json").read_text())
            report[-1]["mesh"] = {k: stats[k] for k in ("nodes", "cells", "measure", "measure_error", "inverted")}
            if stats["inverted"] or stats["measure_error"] > 0.03:
                missing.append(f"mesh.volume of a plate with a hole: {report[-1]['mesh']}")
        if op == "fem.solve" and done.returncode == 0 and not missing:
            # Linear elements carry a linear field exactly: 0.75 at x = 0.25, and the heat balances.
            probe = json.loads((work / "out" / "probes.json").read_text())[0].get("value")
            scored = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["fem"] = {"probe": probe, "verdict": scored.get("verdict")}
            if probe is None or abs(probe - 0.75) > 1e-9 or scored.get("verdict") != "pass":
                missing.append(f"fem.solve heat across a square: {report[-1]['fem']}, not 0.75 with a passing report")
        if op in ("mesh.flex", "mesh.from_depth") and done.returncode == 0 and not missing:
            # flex: every blocker passes (MuJoCo compiled the sheet where the image has it); depth: the fused sphere
            # is closed, faces out and holds 4/3 pi 0.3^3 = 0.1131 m^3 within 5 percent
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            shape = metrics.get("mesh") or metrics.get("flex") or {}
            report[-1][op] = {"verdict": metrics.get("verdict"), "facts": shape}
            if metrics.get("verdict") != "pass" or (op == "mesh.from_depth"
                                                    and abs(shape.get("volume", 0) / 0.1131 - 1) > 0.05):
                missing.append(f"{op}: {report[-1][op]}")
        if op == "mesh.collision_set" and done.returncode == 0 and not missing:
            # Both parts built and MuJoCo compiled the scene with two bodies; every blocker passed.
            metrics = json.loads((work / "out" / "metrics.json").read_text())
            scene = (metrics.get("set") or {}).get("scene") or {}
            report[-1]["collision_set"] = {"verdict": metrics.get("verdict"), "scene": scene}
            if metrics.get("verdict") != "pass" or scene.get("bodies") != 2:
                missing.append(f"collision_set: {report[-1]['collision_set']}")
        if op == "flow.lbm" and done.returncode == 0 and not missing:
            # The cylinder takes a positive drag and the run stays finite, stable and below the Mach limit.
            forces = json.loads((work / "out" / "forces.json").read_text())
            scored = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["flow"] = {"drag": forces.get("drag_coefficient"), "verdict": scored.get("verdict")}
            if not (forces.get("drag_coefficient") or 0) > 0 or scored.get("verdict") == "fail":
                missing.append(f"flow.lbm past a cylinder: {report[-1]['flow']}")
        if op == "crowd.run" and done.returncode == 0 and not missing:
            # Every agent is a track of the export, and no row diverged.
            tracks = json.loads((work / "out" / "cache" / "tracks.json").read_text())
            rows = json.loads((work / "out" / "measures.json").read_text())["rows"]
            report[-1]["crowd"] = {"tracks": len(tracks.get("tracks") or {}), "collisions": [r["collisions"] for r in rows]}
            if len(tracks.get("tracks") or {}) != 40 or any(r["diverged"] for r in rows):
                missing.append(f"crowd.run: {report[-1]['crowd']}")
        if op == "fluid.sph" and done.returncode == 0 and not missing:
            # The mug emptied, most of it landed in the bowl, and every millilitre is accounted for.
            row = json.loads((work / "out" / "measures.json").read_text())["rows"][0]
            held = row["container_ml"]
            books = sum(held.values()) + row["spilled_ml"] + row["airborne_ml"]
            report[-1]["fluid"] = {"held_ml": held, "spilled_ml": row["spilled_ml"], "verdict": row["verdict"]}
            if row["verdict"] != "pass" or held["mug"] > 12 or held["bowl"] < 130 or abs(books - row["volume_ml"]) > 0.1:
                missing.append(f"fluid.sph: {report[-1]['fluid']}")
        if op == "softbody.mpm" and done.returncode == 0 and not missing:
            # The knife left two pieces whose volumes add up to the block's.
            row = json.loads((work / "out" / "measures.json").read_text())["rows"][0]
            fruit = row["objects"]["fruit"]
            report[-1]["soft"] = {"pieces_ml": fruit["pieces_ml"], "verdict": row["verdict"]}
            if row["verdict"] != "pass" or len(fruit["pieces_ml"]) != 2 or abs(sum(fruit["pieces_ml"]) - 60) > 1.8:
                missing.append(f"softbody.mpm: {report[-1]['soft']}")
        if op in ("cloth.sim", "particles.cpu", "waves.solve", "tactile.patch", "points.grid", "assembly.mjcf", "terrain.track",
                  "fit.actuator", "ik.coupled") and done.returncode == 0 and not missing:
            # Each media engine's own verdict passes on its smoke scene.
            rows = json.loads((work / "out" / "measures.json").read_text())["rows"]
            report[-1]["verdicts"] = [r.get("verdict") for r in rows]
            if any(r.get("verdict") != "pass" for r in rows):
                missing.append(f"{op}: {[r.get('failed') for r in rows]}")
        if op == "video.segment" and done.returncode == 0 and not missing and params["prompts"] == "clipboxes.json":
            # Both objects tracked over all six frames, each with some area: forward from frame 2 and back to 0.
            rows = json.loads((work / "out" / "objects.json").read_text()).get("objects") or []
            report[-1]["mean_area_px"] = [r.get("mean_area_px") for r in rows]
            if len(rows) != 2 or any(r.get("frames") != 6 or not r.get("mean_area_px") for r in rows):
                missing.append(f"two-object segment: {report[-1]['mean_area_px']} mean px over {len(rows)} objects")
        if op == "music.render" and done.returncode == 0 and not missing and "lead.surge.json" in names:
            # Surge XT itself played the region, and it sounds.
            played = json.loads((work / "out" / "report.json").read_text())
            report[-1]["surge"] = {"engines": [s.get("engine") for s in played.get("stems") or []],
                                   "peak_dbfs": played.get("peak_dbfs")}
            if report[-1]["surge"]["engines"] != ["surge-xt"] or not (played.get("peak_dbfs") or -999) > -60:
                missing.append(f"music.render surge: {report[-1]['surge']}")
        if op == "sound.spatial" and done.returncode == 0 and not missing and params.get("hrtf") == "sadie_kemar":
            # The measured KEMAR pairs rendered the pass, and the louder ear followed the source.
            scored = json.loads((work / "out" / "metrics.json").read_text())
            report[-1]["sadie"] = {"hrtf": scored.get("hrtf"), "verdict": scored.get("verdict")}
            if report[-1]["sadie"] != {"hrtf": "sadie_kemar", "verdict": "pass"}:
                missing.append(f"sound.spatial sadie_kemar: {report[-1]['sadie']}")
        if params.get("engine") in BAKE_PROVEN_ENGINES and (done.returncode != 0 or missing):
            # The web and Godot drivers' first run on a machine: the log shows what failed, the image is kept.
            report[-1]["first_run_failed"] = True
            report[-1]["tail"] = (done.stderr or done.stdout)[-1500:]
            print(json.dumps(report[-1]), file=sys.stderr)
            continue
        if done.returncode != 0 or missing:
            print(done.stdout[-1500:], done.stderr[-1500:], file=sys.stderr)
            print(json.dumps(report[-1]), file=sys.stderr)
            failed.append(report[-1])
    print(json.dumps(report))
    if failed:
        # The recipe's log shows this file's tail and names its last line: every failed case, in one line.
        print("FAILED CASES (each above with its output): "
              + json.dumps([{k: f.get(k) for k in ("op", "params", "exit", "missing", "error")} for f in failed]),
              file=sys.stderr)
        if FLAVOUR.get("record_only"):
            print(f"REHEARSAL: {len(failed)} failed cases recorded; the rehearsal goes on", file=sys.stderr)
            return 0
        return 1
    return 0


sys.exit(main())
PY
chmod a+r /tmp/toolsmoke/smoke.py
# The small sets of two CPU ops (0.35 GB together), from their publishers by size and hash, as a worker's first call
# keeps them: held for this smoke, so the bake proves audio.isolate_voice and audio.watermark, and removed after it.
SMOKE_WEIGHTS=/tmp/toolsmoke/weights
python3 - "$SMOKE_WEIGHTS" inworld-voice-isolator audioseal-16bits <<'PY' || render_fail "a weight set of the smoke did not arrive whole"
import json, pathlib, sys
sys.path.insert(0, "/opt/render")
from render.worker import weights
for name in sys.argv[2:]:
    files = json.loads(pathlib.Path(f"/opt/render/render/images/weights/{name}.json").read_text())["files"]
    weights.ensure(name, files, root=sys.argv[1])
PY
# The op's environment is env.sh's with the worker's HOME and TMPDIR, as IMAGE.json gives it.
TOOL_SMOKE="$(su agent -s /bin/bash -c '. /opt/tools/env.sh; export HOME=/work/home TMPDIR=/work/tmp RENDER_WEIGHTS_DIR=/tmp/toolsmoke/weights; cd /tmp/toolsmoke && python3 /tmp/toolsmoke/smoke.py' 2>/tmp/toolsmoke.err | tail -n 1)" \
  || { tail -c 30000 /tmp/toolsmoke.err >&2; render_fail "a tool op failed on its fixture: $(tail -n 1 /tmp/toolsmoke.err)"; }
jq -e 'type == "array" and length > 0' >/dev/null <<<"$TOOL_SMOKE" || render_fail "the tool ops' smoke printed no report"
if grep -q '^REHEARSAL: ' /tmp/toolsmoke.err; then   # a rehearsal's failed cases, kept in the log and on the builder
  grep -E '^(FAILED CASES|REHEARSAL)' /tmp/toolsmoke.err | tee /root/smoke-failures.txt >&2
fi
echo "tool ops: $TOOL_SMOKE"
rm -rf "$SMOKE_WEIGHTS"   # no image carries these weights

LIGHT_REPORT=null WAVE2_REPORT=null
if [ "$RENDER_LIGHT_SET" = 1 ]; then
echo "== the light set's checks, as uid 1000 with the worker's HOME"
# One small real task per tool, run the way a sandbox.run script would run it. Any failure stops the bake.
mkdir -p /tmp/lightcheck && chmod 777 /tmp/lightcheck
cp /tmp/whisper-speech.wav /tmp/lightcheck/speech.wav
# Fixtures, made as root with the image's FFmpeg and the standard library: a two-shot clip with one cut, a 720p-ish
# pair for VMAF, a Lottie with one animated box, and a small binary glTF sphere.
ffmpeg -y -v error -f lavfi -i "testsrc2=s=320x240:r=24:d=2,format=yuv420p" -f lavfi -i "smptebars=s=320x240:r=24:d=2,format=yuv420p" \
  -filter_complex "[0][1]concat=n=2:v=1:a=0,format=yuvj420p[v]" -map "[v]" -c:v mjpeg -q:v 4 /tmp/lightcheck/cuts.avi
ffmpeg -y -v error -f lavfi -i "testsrc2=s=640x360:r=24:d=0.5" -pix_fmt yuv420p /tmp/lightcheck/ref.y4m
ffmpeg -y -v error -i /tmp/lightcheck/ref.y4m -vf "noise=alls=12:allf=t,gblur=sigma=1" -pix_fmt yuv420p /tmp/lightcheck/dist.y4m
python3 -I - /tmp/lightcheck <<'PY'
import json, math, struct, sys
from array import array
from pathlib import Path
d = Path(sys.argv[1])
key = lambda t, s: {"t": t, "s": s, "i": {"x": [0.5], "y": [0.5]}, "o": {"x": [0.5], "y": [0.5]}}
box = {"ty": "gr", "nm": "g", "it": [
    {"ty": "rc", "nm": "r", "d": 1, "p": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [220, 220]}, "r": {"a": 0, "k": 32}},
    {"ty": "fl", "nm": "f", "c": {"a": 0, "k": [0.9, 0.3, 0.2, 1]}, "o": {"a": 0, "k": 100}, "r": 1},
    {"ty": "tr", "p": {"a": 0, "k": [0, 0]}, "a": {"a": 0, "k": [0, 0]}, "s": {"a": 0, "k": [100, 100]}, "r": {"a": 0, "k": 0}, "o": {"a": 0, "k": 100}}]}
(d / "box.json").write_text(json.dumps({"v": "5.7.4", "fr": 30, "ip": 0, "op": 60, "w": 512, "h": 512, "nm": "check", "ddd": 0, "assets": [],
    "layers": [{"ddd": 0, "ind": 1, "ty": 4, "nm": "box", "sr": 1, "ip": 0, "op": 60, "st": 0, "bm": 0,
                "ks": {"o": {"a": 0, "k": 100}, "r": {"a": 1, "k": [key(0, [0]), {"t": 60, "s": [360]}]},
                       "p": {"a": 0, "k": [256, 256, 0]}, "a": {"a": 0, "k": [0, 0, 0]},
                       "s": {"a": 1, "k": [key(0, [60, 60, 100]), key(30, [120, 120, 100]), {"t": 60, "s": [60, 60, 100]}]}},
                "shapes": [box]}]}))
seg, pos, idx = 16, array("f"), array("I")      # a UV sphere: positions, normals (the same), 32-bit indices
for i in range(seg + 1):
    for j in range(seg + 1):
        th, ph = math.pi * i / seg, 2 * math.pi * j / seg
        pos.extend([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)])
for i in range(seg):
    for j in range(seg):
        a = i * (seg + 1) + j
        b = a + seg + 1
        if i != 0:
            idx.extend([a, a + 1, b])
        if i != seg - 1:
            idx.extend([a + 1, b + 1, b])
n, pb, ib = len(pos) // 3, pos.tobytes(), idx.tobytes()
blob = pb + pb + ib
doc = {"asset": {"version": "2.0"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}],
       "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "indices": 2, "mode": 4}]}],
       "buffers": [{"byteLength": len(blob)}],
       "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pb), "target": 34962},
                       {"buffer": 0, "byteOffset": len(pb), "byteLength": len(pb), "target": 34962},
                       {"buffer": 0, "byteOffset": 2 * len(pb), "byteLength": len(ib), "target": 34963}],
       "accessors": [{"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3",
                      "min": [min(pos[k::3]) for k in range(3)], "max": [max(pos[k::3]) for k in range(3)]},
                     {"bufferView": 1, "componentType": 5126, "count": n, "type": "VEC3"},
                     {"bufferView": 2, "componentType": 5125, "count": len(idx), "type": "SCALAR"}]}
js = json.dumps(doc, separators=(",", ":")).encode()
js += b" " * (-len(js) % 4)
blob += b"\0" * (-len(blob) % 4)
(d / "sphere.glb").write_bytes(struct.pack("<III", 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack("<II", len(js), 0x4E4F534A)
                               + js + struct.pack("<II", len(blob), 0x004E4942) + blob)
(d / "faces.txt").write_text(str(len(idx) // 3))
PY
chmod -R a+rwX /tmp/lightcheck
# The graphics venv: ThorVG draws a shape and a Lottie frame, trimesh reads the sphere and writes a GLB, OpenImageIO
# round-trips a float EXR, OpenColorIO's built-in ACES config and colour-science convert it.
cat > /tmp/lightcheck/gfx.py <<'PY'
import io, json, os, re, sys
import importlib.metadata as md
import numpy as np
pins = json.loads(sys.argv[1])
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
report = {}
import thorvg_python as tvg
engine = tvg.Engine(threads=0)
canvas = tvg.SwCanvas(engine)
canvas.set_target(64, 64)                     # ABGR8888: a << 24 | b << 16 | g << 8 | r
rect = tvg.Shape(engine)
rect.append_rect(8, 8, 48, 48, 0, 0, True)
rect.set_fill_color(255, 0, 0, 255)
assert canvas.add(rect) == tvg.Result.SUCCESS
canvas.update(); canvas.draw(True); canvas.sync()
centre = canvas.buffer_arr[32 * 64 + 32]
assert (centre >> 24) == 0xFF and (centre & 0xFF) == 0xFF and (centre >> 8) & 0xFFFF == 0, hex(centre)
lottie = tvg.SwCanvas(engine)
lottie.set_target(64, 64)
anim = tvg.LottieAnimation(engine)
pic = anim.get_picture()
assert pic.load(os.path.abspath("box.json")) == tvg.Result.SUCCESS
pic.set_size(64, 64)
assert lottie.add(pic) == tvg.Result.SUCCESS
result, total = anim.get_total_frame()
assert result == tvg.Result.SUCCESS and total >= 59, (result, total)
assert anim.set_frame(30.0) == tvg.Result.SUCCESS
lottie.update(); lottie.draw(True); lottie.sync()
lit = sum(1 for v in lottie.buffer_arr if v >> 24)
assert lit > 200, lit
report["thorvg"] = {"shape_centre": hex(centre), "lottie_frames": total, "lottie_lit_px": lit}
import trimesh
mesh = trimesh.load("sphere.glb", force="mesh")
assert len(mesh.faces) == int(open("faces.txt").read()), len(mesh.faces)
ico = trimesh.creation.icosphere(subdivisions=3)
back = trimesh.load(io.BytesIO(ico.export(file_type="glb")), file_type="glb", force="mesh")
assert len(ico.faces) == len(back.faces) == 1280, (len(ico.faces), len(back.faces))
report["trimesh"] = {"sphere_faces": len(mesh.faces), "icosphere_roundtrip_faces": len(back.faces)}
import OpenImageIO as oiio
import PyOpenColorIO as OCIO
import colour
# What the OpenImageIO wheel carries, compiled into libOpenImageIO: its format plugins and the library behind each.
# FFmpeg, libheif (and its HEVC codecs) and LibRaw are not allowed in statically; the list is kept with the licences.
formats = set(oiio.get_string_attribute("format_list").split(","))
libraries = oiio.get_string_attribute("library_list")
banned = sorted(formats & {"ffmpeg", "heif", "raw"})
assert not banned, f"the OpenImageIO wheel has format plugins this image does not allow: {banned}"
for entry in filter(None, libraries.split(";")):
    assert not re.search(r"(?i)ffmpeg|libav|heif|de265|x264|x265|openh264|libraw", entry), f"OpenImageIO bundles {entry}"
report["openimageio"] = {"formats": sorted(formats), "library_list": libraries}
img = np.linspace(0.0, 2.0, 32 * 32 * 3, dtype=np.float32).reshape(32, 32, 3)
out = oiio.ImageOutput.create("plate.exr")
assert out is not None and out.open("plate.exr", oiio.ImageSpec(32, 32, 3, "float")), oiio.geterror()
assert out.write_image(img), out.geterror()
out.close()
inp = oiio.ImageInput.open("plate.exr")
assert inp is not None, oiio.geterror()
back = inp.read_image("float")
inp.close()
assert back.shape == img.shape and np.array_equal(back, img), "the EXR did not read back the same pixels"
cfg = OCIO.Config.CreateFromFile("ocio://cg-config-latest")
display = cfg.getDefaultDisplay()
view = cfg.getDefaultView(display)
cpu = cfg.getProcessor(OCIO.DisplayViewTransform(src="ACEScg", display=display, view=view)).getDefaultCPUProcessor()
shown = np.ascontiguousarray(back, dtype=np.float32).copy()
cpu.applyRGB(shown)
assert np.isfinite(shown).all() and not np.array_equal(shown, back), "OCIO changed nothing"
srgb = colour.RGB_to_RGB(back, colour.RGB_COLOURSPACES["ACEScg"], colour.RGB_COLOURSPACES["sRGB"], apply_cctf_encoding=True)
assert srgb.shape == back.shape and np.isfinite(srgb).all()
report["colour"] = {"ocio": f"ACEScg -> {display} / {view}", "exr_roundtrip": True}
print(json.dumps({"venv": "gfx", **report}), flush=True)
os._exit(0)   # ThorVG's ctypes objects are freed with the process, not by interpreter shutdown in arbitrary order
PY
# The tool venv: PySceneDetect on the image's OpenCV, mido and FluidSynth rendering a MIDI file with MuseScore General,
# pysubs2, OpenTimelineIO, MediaPipe's pose and hand bundles, OpenCV Zoo's YuNet and SFace, and ByteTrack from trackers
# keeping two boxes apart.
cat > /tmp/lightcheck/tools.py <<'PY'
import json, os, subprocess, sys, wave
import importlib.metadata as md
import numpy as np
pins, soundfont = json.loads(sys.argv[1]), sys.argv[2]
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
report = {}
import cv2
from scenedetect import ContentDetector, detect
scenes = detect("cuts.avi", ContentDetector())
assert len(scenes) >= 2, f"{len(scenes)} scenes in a clip with one cut"
report["scenedetect"] = {"scenes": len(scenes), "opencv": cv2.__version__}
import mido
mid = mido.MidiFile(ticks_per_beat=480)
track = mido.MidiTrack()
mid.tracks.append(track)
track.append(mido.Message("program_change", program=0, channel=0, time=0))
for note in (60, 64, 67, 72):
    track.append(mido.Message("note_on", note=note, velocity=90, channel=0, time=0))
    track.append(mido.Message("note_off", note=note, velocity=0, channel=0, time=480))
mid.save("song.mid")
assert abs(mido.MidiFile("song.mid").length - 2.0) < 0.01
done = subprocess.run(["fluidsynth", "-ni", "-q", "-r", "44100", "-g", "0.7", "-T", "wav", "-F", "song.wav", soundfont, "song.mid"],
                      capture_output=True, text=True, timeout=120)
assert done.returncode == 0 and os.path.exists("song.wav"), (done.returncode, done.stderr[-400:])
with wave.open("song.wav") as w:
    frames, rate = w.getnframes(), w.getframerate()
    peak = int(np.abs(np.frombuffer(w.readframes(frames), dtype="<i2")).max())
assert rate == 44100 and frames >= 44100 * 2 and peak > 1000, (rate, frames, peak)
report["fluidsynth"] = {"seconds": round(frames / rate, 2), "peak": peak}
import pysubs2
subs = pysubs2.SSAFile()
for k in range(3):
    subs.append(pysubs2.SSAEvent(start=k * 2000, end=k * 2000 + 1500, text=f"line {k + 1}"))
subs.save("cues.srt")
back = pysubs2.load("cues.srt")
back.shift(s=1.5)
back.save("cues.ass")
again = pysubs2.load("cues.ass")
assert [e.start for e in again] == [1500, 3500, 5500] and again[2].text == "line 3", [e.start for e in again]
report["pysubs2"] = {"cues": len(again)}
import opentimelineio as otio
rt = otio.opentime.RationalTime
timeline = otio.schema.Timeline(name="check")
track = otio.schema.Track(name="V1")
for k in range(3):
    track.append(otio.schema.Clip(name=f"shot{k}", media_reference=otio.schema.ExternalReference(target_url=f"shot{k}.mp4"),
                                  source_range=otio.opentime.TimeRange(rt(0, 24), rt(48, 24))))
timeline.tracks.append(track)
again = otio.adapters.read_from_string(otio.adapters.write_to_string(timeline, "otio_json"), "otio_json")
assert again.is_equivalent_to(timeline) and len(list(again.find_clips())) == 3 and again.duration().to_seconds() == 6.0
report["opentimelineio"] = {"clips": 3, "seconds": 6.0}
import mediapipe as mp
from mediapipe.tasks.python import BaseOptions, vision
image = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.full((256, 256, 3), 128, dtype=np.uint8))
for name in ("pose_landmarker_lite", "pose_landmarker_full"):
    opts = vision.PoseLandmarkerOptions(base_options=BaseOptions(model_asset_path=f"/opt/tools/models/{name}.task"),
                                        running_mode=vision.RunningMode.IMAGE)
    with vision.PoseLandmarker.create_from_options(opts) as marker:
        assert isinstance(marker.detect(image).pose_landmarks, list)
opts = vision.HandLandmarkerOptions(base_options=BaseOptions(model_asset_path="/opt/tools/models/hand_landmarker.task"),
                                    running_mode=vision.RunningMode.IMAGE, num_hands=2)
with vision.HandLandmarker.create_from_options(opts) as marker:
    assert isinstance(marker.detect(image).hand_landmarks, list)
report["mediapipe"] = {"tasks": ["pose_landmarker_lite", "pose_landmarker_full", "hand_landmarker"]}
zoo = "/opt/tools/models/opencv-zoo"
grey = np.full((240, 320, 3), 128, dtype=np.uint8)
detector = cv2.FaceDetectorYN.create(f"{zoo}/face_detection_yunet/face_detection_yunet_2023mar.onnx", "", (320, 240), 0.6, 0.3, 5000)
detector.detect(grey)
recognizer = cv2.FaceRecognizerSF.create(f"{zoo}/face_recognition_sface/face_recognition_sface_2021dec.onnx", "")
feature = recognizer.feature(np.full((112, 112, 3), 128, dtype=np.uint8))
assert feature.shape == (1, 128), feature.shape
report["opencv_zoo"] = {"sface_feature": list(feature.shape)}
import supervision as sv
from trackers import ByteTrackTracker
bytetrack, ids = ByteTrackTracker(), set()
for frame in range(20):
    boxes = np.array([[10 + 2 * frame, 10, 60 + 2 * frame, 60], [200 - 2 * frame, 100, 260 - 2 * frame, 160]], dtype=np.float32)
    tracked = bytetrack.update(sv.Detections(xyxy=boxes, confidence=np.array([0.9, 0.9], dtype=np.float32),
                                             class_id=np.zeros(2, dtype=int)))
    if frame >= 3:
        ids.update(int(i) for i in tracked.tracker_id if i >= 0)
assert len(ids) == 2, ids
report["trackers"] = {"track_ids": sorted(ids)}
print(json.dumps({"venv": "tools", **report}), flush=True)
PY
# The ml venv: librosa and beat_this on a click track, and Depth Anything V2 Small on a gradient.
cat > /tmp/lightcheck/ml.py <<'PY'
import json, sys
import importlib.metadata as md
import numpy as np
pins, models = json.loads(sys.argv[1]), sys.argv[2]
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
report = {}
sr = 22050
t = np.arange(int(sr * 20)) / sr                 # 20 s: a click every 0.5 s (120 bpm), an accent every 2 s, a low tone
y = (0.5 * np.sin(2 * np.pi * 1000 * t) * ((t % 0.5) < 0.03) + 0.3 * np.sin(2 * np.pi * 1500 * t) * ((t % 2) < 0.03)
     + 0.15 * np.sin(2 * np.pi * (220 + 55 * (np.floor(t / 4) % 4)) * t)).astype(np.float32)
import librosa
onsets = librosa.onset.onset_detect(y=y, sr=sr)
tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
tempo = float(np.atleast_1d(tempo)[0])
assert 30 <= len(onsets) <= 50 and len(beats) >= 10 and tempo > 0, (len(onsets), len(beats), tempo)
report["librosa"] = {"onsets": int(len(onsets)), "beats": int(len(beats)), "tempo": round(tempo, 1)}
from beat_this.inference import Audio2Beats
found = {}
for name in ("final0", "small0"):
    tracker = Audio2Beats(checkpoint_path=f"{models}/beat_this/beat_this-{name}.ckpt", device="cpu", dbn=False)
    beats_s, downbeats_s = tracker(y, sr)
    found[name] = [len(beats_s), len(downbeats_s)]
assert found["final0"][0] >= 20, found
report["beat_this"] = found
import torch
from PIL import Image
from transformers import AutoImageProcessor, AutoModelForDepthEstimation
src = f"{models}/depth-anything-v2-small"
processor = AutoImageProcessor.from_pretrained(src)
model = AutoModelForDepthEstimation.from_pretrained(src).eval()
ramp = np.linspace(0, 255, 160, dtype=np.uint8)
picture = Image.fromarray(np.stack([np.tile(ramp, (120, 1))] * 3, axis=-1))
with torch.inference_mode():
    depth = model(**processor(images=picture, return_tensors="pt")).predicted_depth
assert depth.ndim == 3 and bool(torch.isfinite(depth).all()) and float(depth.std()) > 0, (tuple(depth.shape), float(depth.std()))
report["depth_anything"] = {"shape": list(depth.shape)}
print(json.dumps({"venv": "ml", **report}), flush=True)
PY
# mesh.collision's set in the graphics venv: manifold3d unites two overlapping cubes, CoACD splits an L into convex
# hulls, rtree answers a box query and trimesh uses it (and SciPy, NetworkX) to count bodies, fill a hole and test
# points; jsonschema, tomlkit and PyYAML validate and round-trip a task file.
cat > /tmp/lightcheck/mesh.py <<'PY'
import json, sys
import importlib.metadata as md
import numpy as np
pins = json.loads(sys.argv[1])
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
import coacd, jsonschema, manifold3d as mf, rtree, tomlkit, trimesh, yaml
report = {}
a = mf.Manifold.cube((1.0, 1.0, 1.0))
united = mf.Manifold.batch_boolean([a, a.translate((0.5, 0.0, 0.0))], mf.OpType.Add)
assert united.status() == mf.Error.NoError and abs(united.volume() - 1.5) < 1e-6, (united.status(), united.volume())
out = united.to_mesh()
solid = trimesh.Trimesh(np.asarray(out.vert_properties)[:, :3], np.asarray(out.tri_verts))
assert solid.is_watertight and abs(solid.volume - 1.5) < 1e-6, solid.volume
report["manifold3d"] = {"union_volume": round(float(united.volume()), 6)}
arm = trimesh.creation.box((3, 1, 1))
leg = trimesh.creation.box((1, 1, 3))
leg.apply_translation((-1, 0, 1))
assert trimesh.util.concatenate([arm, leg]).body_count == 2
pieces = [mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, dtype=np.float32),
                              tri_verts=np.asarray(m.faces, dtype=np.uint32))) for m in (arm, leg)]
ell = mf.Manifold.batch_boolean(pieces, mf.OpType.Add).to_mesh()
coacd.set_log_level("error")
hulls = coacd.run_coacd(coacd.Mesh(np.asarray(ell.vert_properties, dtype=np.float64)[:, :3],
                                   np.asarray(ell.tri_verts, dtype=np.int32)), threshold=0.05, seed=0)
meshes = [trimesh.Trimesh(v, f) for v, f in hulls]
assert len(meshes) >= 2 and all(m.is_convex and m.is_watertight for m in meshes), \
    [(m.is_convex, m.is_watertight) for m in meshes]
report["coacd"] = {"l_hulls": len(meshes), "hull_volume": round(sum(float(m.volume) for m in meshes), 4)}
index = rtree.index.Index()
for i, box in enumerate([(0, 0, 1, 1), (2, 2, 3, 3), (0.5, 0.5, 2.5, 2.5)]):
    index.insert(i, box)
assert sorted(index.intersection((0.9, 0.9, 1.1, 1.1))) == [0, 2]
cube = trimesh.creation.box((1, 1, 1))
assert cube.contains([[0, 0, 0], [2, 2, 2]]).tolist() == [True, False]
opened = trimesh.Trimesh(cube.vertices, cube.faces[2:])
trimesh.repair.fill_holes(opened)
assert opened.is_watertight, len(opened.faces)
report["rtree"] = {"version": rtree.__version__, "query": [0, 2], "filled_faces": len(opened.faces)}
task = tomlkit.parse('schema_version = "1.4+ale.1"\nartifacts = ["/home/user/submission"]\n'
                     '[verifier]\nenvironment_mode = "separate"\n')
schema = {"type": "object", "required": ["schema_version", "artifacts", "verifier"],
          "properties": {"verifier": {"type": "object",
                                      "properties": {"environment_mode": {"enum": ["shared", "separate", "snapshot"]}}}}}
jsonschema.Draft202012Validator(schema).validate(task.unwrap())
assert len(list(jsonschema.Draft202012Validator(schema).iter_errors({"artifacts": []}))) == 2
assert tomlkit.dumps(tomlkit.parse(tomlkit.dumps(task))) == tomlkit.dumps(task)
assert yaml.safe_load(yaml.safe_dump({"assets": ["a.obj"], "mass": 0.5})) == {"assets": ["a.obj"], "mass": 0.5}
report["schema"] = {"toml_keys": sorted(task.unwrap()), "refused_errors": 2}
print(json.dumps({"venv": "gfx-mesh", **report}), flush=True)
PY
# Real2Sim's set: ICP recovers a known move of a sampled box; Canny finds a square's edges and nothing else; an
# OpenEXR float round-trips to the bit; OpenCV finds AprilTag 36h11 id 7 drawn by its own dictionary.
cat > /tmp/lightcheck/real2sim.py <<'PY'
import importlib.metadata as md, json, os, tempfile, time
t0 = time.monotonic()
import open3d as o3d
import_s = round(time.monotonic() - t0, 2)
import cv2
import numpy as np
import OpenEXR
from skimage import feature

rng = np.random.default_rng(0)
o3d.utility.random.seed(0)
mesh = o3d.geometry.TriangleMesh.create_box(0.4, 0.3, 0.2)
src = mesh.sample_points_uniformly(5000)
move = np.eye(4)
move[:3, :3] = o3d.geometry.get_rotation_matrix_from_xyz((0.0, 0.0, np.radians(8)))
move[:3, 3] = (0.03, -0.02, 0.01)
dst = o3d.geometry.PointCloud(src).transform(move)
dst.estimate_normals()
icp = o3d.pipelines.registration.registration_icp(src, dst, 0.05, np.eye(4),
                                                  o3d.pipelines.registration.TransformationEstimationPointToPlane())
err = float(np.abs(icp.transformation - move).max())
assert icp.fitness > 0.99 and err < 1e-3, (icp.fitness, err)
voxels = len(dst.voxel_down_sample(0.02).points)

square = np.zeros((64, 64))
square[16:48, 16:48] = 1
found = feature.canny(square, sigma=1.0)
edges = int(found.sum())
ring = np.zeros_like(found)
ring[13:51, 13:51] = True
ring[19:45, 19:45] = False
assert edges >= 120 and not (found & ~ring).any(), edges   # the outline, and nothing more than 3 px from it

depth = rng.random((24, 32)).astype(np.float32)
path = os.path.join(tempfile.mkdtemp(), "z.exr")
OpenEXR.File({"compression": OpenEXR.ZIP_COMPRESSION, "type": OpenEXR.scanlineimage}, {"Z": depth}).write(path)
assert np.array_equal(OpenEXR.File(path).channels()["Z"].pixels, depth)

tags = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_APRILTAG_36h11)
tag = cv2.copyMakeBorder(cv2.aruco.generateImageMarker(tags, 7, 160), 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255)
_corners, ids, _ = cv2.aruco.ArucoDetector(tags).detectMarkers(tag)
assert ids is not None and ids.ravel().tolist() == [7], ids

print(json.dumps({"venv": "tools-real2sim", "tool": "open3d", "version": o3d.__version__, "import_s": import_s,
                  "icp_fitness": round(icp.fitness, 4), "icp_error": err, "voxels": voxels,
                  "scikit_image": md.version("scikit-image"), "canny_edges": edges, "openexr": md.version("openexr"),
                  "apriltag": ids.ravel().tolist()}))
PY
# The toolkits: a panorama cut to cube faces, a path union, a path length, a room's impulse response, a noisy tone
# cleaned, an identity LUT that leaves a still unchanged and a map tile id.
cat > /tmp/lightcheck/toolkits.py <<'PY'
"""The light set's toolkits in the graphics venv: one small real task each; prints one JSON line."""
import json, sys
import importlib.metadata as md
import numpy as np
pins = json.loads(sys.argv[1])
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
import cloudpickle, joblib, noisereduce, pathops, pmtiles.tile, py360convert, pyroomacoustics as pra, svgpathtools, svgwrite, tqdm
from PIL import Image
from pillow_lut import identity_table
faces = py360convert.e2c(np.random.default_rng(0).random((64, 128, 3)), face_w=16, cube_format="list")
assert len(faces) == 6 and faces[0].shape == (16, 16, 3)
a, b = pathops.Path(), pathops.Path()
for p, x in ((a, 0), (b, 5)):
    p.moveTo(x, 0); p.lineTo(x + 10, 0); p.lineTo(x + 10, 10); p.lineTo(x, 10); p.close()
union = pathops.op(a, b, pathops.PathOp.UNION)
assert tuple(round(v) for v in union.bounds) == (0, 0, 15, 10), union.bounds
length = svgpathtools.parse_path("M0 0 L3 4").length()
assert abs(length - 5) < 1e-9 and "<svg" in svgwrite.Drawing(size=(10, 10)).tostring()
room = pra.ShoeBox([4, 3, 2.5], fs=16000, max_order=3, materials=pra.Material(0.3))
room.add_source([1, 1, 1]); room.add_microphone([3, 2, 1.5]); room.compute_rir()
rir = len(room.rir[0][0])
assert rir > 100
t = np.arange(16000) / 16000
noisy = np.sin(2 * np.pi * 440 * t) + 0.3 * np.random.default_rng(1).normal(size=t.size)
clean = noisereduce.reduce_noise(y=noisy, sr=16000)
assert clean.shape == noisy.shape
still = Image.fromarray((np.random.default_rng(2).random((8, 8, 3)) * 255).astype(np.uint8))
moved = int(np.abs(np.asarray(still.filter(identity_table(17)), dtype=int) - np.asarray(still, dtype=int)).max())
assert moved <= 1, moved
assert pmtiles.tile.zxy_to_tileid(0, 0, 0) == 0
from picosvg.svg import SVG
pico = SVG.fromstring('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 10 10"><g transform="translate(1 1)">'
                      '<line x1="0" y1="0" x2="8" y2="0" stroke="#000" stroke-width="2"/></g></svg>').topicosvg()
assert pico.tostring().count("<path") == 1 and "stroke" not in pico.tostring() and "<g" not in pico.tostring()
if "poselib" in pins:   # the amd64 image alone
    import poselib
    _k = np.array([[800, 0, 320], [0, 800, 240], [0, 0, 1.0]])
    _x3 = np.array([[a, b, c] for a in (-1, 1) for b in (-1, 1) for c in (-0.5, 0.5)], float)
    _cam = _x3 + np.array([0.2, -0.1, 4.0])
    _x2 = (_cam @ _k.T)[:, :2] / _cam[:, 2:]
    _pose, _info = poselib.estimate_absolute_pose(_x2, _x3, {"model": "PINHOLE", "width": 640, "height": 480, "params": [800, 800, 320, 240]}, {"max_reproj_error": 2.0}, {})
    assert np.allclose(_pose.t, [0.2, -0.1, 4.0], atol=1e-6) and _info["num_inliers"] == 8
import io, oxipng
from PIL import Image as PngImage
_png = io.BytesIO(); PngImage.new("RGBA", (32, 32), (200, 40, 40, 255)).save(_png, "PNG", compress_level=0)
_small = bytes(oxipng.optimize_from_memory(_png.getvalue(), level=2, strip=oxipng.StripChunks.safe()))
assert len(_small) < len(_png.getvalue()) and PngImage.open(io.BytesIO(_small)).convert("RGBA").tobytes() == PngImage.new("RGBA", (32, 32), (200, 40, 40, 255)).tobytes()
assert joblib.Parallel(n_jobs=1)(joblib.delayed(abs)(-k) for k in range(3)) == [0, 1, 2]
assert cloudpickle.loads(cloudpickle.dumps(lambda v: v + 1))(1) == 2 and tqdm.__version__
# VTK: the isosurface of a sphere's distance field at radius 10 has the sphere's area, 4 pi 100, within 2 percent.
from vtkmodules.vtkCommonDataModel import vtkImageData
from vtkmodules.vtkFiltersCore import vtkFlyingEdges3D, vtkMassProperties, vtkTriangleFilter
from vtkmodules.util.numpy_support import numpy_to_vtk
n = 48
g = np.mgrid[0:n, 0:n, 0:n].astype(np.float64) - (n - 1) / 2
field = np.sqrt((g ** 2).sum(axis=0))
volume = vtkImageData(); volume.SetDimensions(n, n, n)
volume.GetPointData().SetScalars(numpy_to_vtk(field.transpose(2, 1, 0).ravel(), deep=1))
iso = vtkFlyingEdges3D(); iso.SetInputData(volume); iso.SetValue(0, 10.0)
tri = vtkTriangleFilter(); tri.SetInputConnection(iso.GetOutputPort())
mass = vtkMassProperties(); mass.SetInputConnection(tri.GetOutputPort()); mass.Update()
area_error = abs(mass.GetSurfaceArea() / (4 * np.pi * 100) - 1)
assert area_error < 0.02, area_error
print(json.dumps({"venv": "toolkits", "cube_faces": 6, "union_bounds": [0, 0, 15, 10], "path_length": 5,
                  "rir_samples": rir, "lut_max_change": moved, "vtk_area_error": round(area_error, 5)}))
PY
# The sci venv: a saved street grid read back with its names and lengths and drawn, a sphere's scalar range on the
# offscreen frame and a VTK file read back, a bent bar's bones and weights refitted, a sung scale heard back as its
# notes, and camera damage that grows with its severity.
cat > /tmp/lightcheck/sci.py <<'PY'
"""The sci venv's adopted toolkits: one small measured task each; prints one JSON line."""
import json, math, os, sys, tempfile
import importlib.metadata as md
import numpy as np
from PIL import Image
pins = json.loads(sys.argv[1]) if len(sys.argv) > 1 else {}
for dist, version in pins.items():
    assert md.version(dist) == version, (dist, md.version(dist), version)
work = tempfile.mkdtemp()
report = {"venv": "sci"}
# OSMnx: a 3 x 3 street grid saved as .osm, read with no network
import osmnx as ox
lat0, lon0, step = 37.77, -122.42, 0.001
xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<osm version="0.6" generator="check">']
xml += [f'<node id="{1 + i * 3 + j}" lat="{lat0 + i * step}" lon="{lon0 + j * step}" version="1"/>' for i in range(3) for j in range(3)]
ways = [(100 + i, f"Row {i} Street", [1 + i * 3 + j for j in range(3)]) for i in range(3)]
ways += [(200 + j, f"Column {j} Avenue", [1 + i * 3 + j for i in range(3)]) for j in range(3)]
for wid, name, refs in ways:
    xml.append(f'<way id="{wid}" version="1">' + "".join(f'<nd ref="{r}"/>' for r in refs)
               + f'<tag k="highway" v="residential"/><tag k="name" v="{name}"/></way>')
xml.append("</osm>")
osm = os.path.join(work, "grid.osm")
open(osm, "w").write("\n".join(xml))
G = ox.graph_from_xml(osm, simplify=False, retain_all=True)
names = {d.get("name") for _, _, d in G.edges(data=True)}
assert names == {w[1] for w in ways} and G.number_of_nodes() == 9, (names, G.number_of_nodes())
def metres(a, b):
    (p1, l1), (p2, l2) = (math.radians(a[0]), math.radians(a[1])), (math.radians(b[0]), math.radians(b[1]))
    h = math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin((l2 - l1) / 2) ** 2
    return 2 * 6371009 * math.asin(math.sqrt(h))
expect = sum(metres((lat0 + i * step, lon0 + j * step), (lat0 + i * step, lon0 + (j + 1) * step)) for i in range(3) for j in range(2))
expect += sum(metres((lat0 + i * step, lon0 + j * step), (lat0 + (i + 1) * step, lon0 + j * step)) for i in range(2) for j in range(3))
total = sum(d["length"] for _, _, d in ox.convert.to_undirected(G).edges(data=True))
assert abs(total - expect) / expect < 0.005, (total, expect)
png = os.path.join(work, "streets.png")
ox.plot_graph(G, show=False, save=True, close=True, filepath=png, bgcolor="#ffffff", edge_color="#000000", node_size=0, dpi=100)
dark = int((np.asarray(Image.open(png).convert("L")) < 128).sum())
assert dark > 200, dark
report["osmnx"] = {"nodes": 9, "streets": len(names), "length_m": round(total, 1), "expected_m": round(expect, 1), "dark_px": dark}
# PyVista on VTK, offscreen: the scalar bar's range is the data's, the frame is drawn, a VTK file reads back
import pyvista as pv
pv.OFF_SCREEN = True
mesh = pv.Sphere(theta_resolution=48, phi_resolution=48)
mesh["height"] = mesh.points[:, 2] * 10.0
lo, hi = float(mesh["height"].min()), float(mesh["height"].max())
plotter = pv.Plotter(off_screen=True, window_size=(320, 240))
actor = plotter.add_mesh(mesh, scalars="height", cmap="viridis", show_scalar_bar=True)
shown = [float(v) for v in actor.mapper.scalar_range]
frame = plotter.screenshot(return_img=True)
window = plotter.render_window.GetClassName()
plotter.close()
assert abs(shown[0] - lo) < 1e-6 and abs(shown[1] - hi) < 1e-6, (shown, lo, hi)
assert frame.shape[:2] == (240, 320) and float(frame.std()) > 5, (frame.shape, frame.std())
vtk_file = os.path.join(work, "sphere.vtk")
mesh.save(vtk_file)
back = pv.read(vtk_file)
assert back.n_points == mesh.n_points and np.allclose(back["height"], mesh["height"])
report["pyvista"] = {"scalar_range": shown, "data_range": [lo, hi], "frame_std": round(float(frame.std()), 1), "window": window}
# Dem Bones: a bar bent at its middle by a known two-bone skin, refitted from the frames alone
from py_dem_bones import solve_skinning
xs = np.linspace(0.0, 2.0, 21)
corners = [(-0.1, -0.1), (0.1, -0.1), (0.1, 0.1), (-0.1, 0.1)]
rest = np.array([[x, y, z] for x in xs for (y, z) in corners])
faces = []
for k in range(len(xs) - 1):
    for c in range(4):
        a, b = 4 * k + c, 4 * k + (c + 1) % 4
        faces += [[a, b, b + 4], [a, b + 4, a + 4]]
w = np.clip((rest[:, 0] - 0.8) / 0.4, 0.0, 1.0)
w = w * w * (3 - 2 * w)
poses = []
for f in range(6):
    t = math.radians(12 * f)
    rot = np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]])
    turned = (rest - [1.0, 0, 0]) @ rot.T + [1.0, 0, 0]
    poses.append((1 - w)[:, None] * rest + w[:, None] * turned)
poses = np.stack(poses)
fit = solve_skinning(rest, poses, bone_count=2, faces=np.array(faces))
redo = np.einsum("fbxy,vy,bv->fvx", fit.transforms[:, :, :3, :3], rest, fit.weights)
redo += np.einsum("fbx,bv->fvx", fit.transforms[:, :, :3, 3], fit.weights)
rmse = float(np.sqrt(np.mean((redo - poses) ** 2)))
assert fit.weights.shape == (2, len(rest)) and np.allclose(fit.weights.sum(axis=0), 1.0, atol=1e-4), fit.weights.shape
assert rmse < 0.02, rmse
report["dem_bones"] = {"bones": int(fit.weights.shape[0]), "vertices": len(rest), "frames": 6, "rmse": round(rmse, 5), "bar_length": 2.0}
# Basic Pitch on its ONNX model: a C major scale of harmonic tones comes back as its eight notes
import soundfile as sf
from basic_pitch import ICASSP_2022_MODEL_PATH
from basic_pitch.inference import predict
sr, dur, scale = 22050, 0.5, [60, 62, 64, 65, 67, 69, 71, 72]
t = np.arange(int(sr * dur)) / sr
env = np.minimum(1.0, np.minimum(t / 0.01, (dur - t) / 0.05))
tone = lambda m: sum(0.3 / k * np.sin(2 * np.pi * k * 440 * 2 ** ((m - 69) / 12) * t) for k in (1, 2, 3)) * env
wav = os.path.join(work, "scale.wav")
sf.write(wav, np.concatenate([tone(m) for m in scale] + [np.zeros(sr // 2)]), sr)
_, _, events = predict(wav, ICASSP_2022_MODEL_PATH, minimum_frequency=200, maximum_frequency=1100)  # the scale's range: overtones above it read as ghost notes
heard = [e for e in sorted(events, key=lambda e: e[0]) if e[1] - e[0] > 0.2]
notes = [int(e[2]) for e in heard]
merged = [n for i, n in enumerate(notes) if i == 0 or n != notes[i - 1]]
assert str(ICASSP_2022_MODEL_PATH).endswith(".onnx") and merged == scale, (ICASSP_2022_MODEL_PATH, notes)
onset = max(abs(e[0] - scale.index(int(e[2])) * dur) for e in heard)
assert onset < 0.08, onset
report["basic_pitch"] = {"notes": merged, "worst_onset_s": round(float(onset), 3), "model": os.path.basename(str(ICASSP_2022_MODEL_PATH))}
# imagecorruptions: the error against the clean picture grows with every severity step
from imagecorruptions import corrupt
yy, xx = np.mgrid[0:240, 0:320]
base = np.stack([xx * 255 // 319, yy * 255 // 239, ((xx // 40 + yy // 40) % 2) * 200 + 30], axis=-1)
base = np.clip(base + np.random.default_rng(4).integers(-40, 41, base.shape), 0, 255).astype(np.uint8)   # fine detail
np.random.seed(0)
errors = {}
for name in ("gaussian_noise", "motion_blur", "jpeg_compression", "pixelate", "contrast"):
    errors[name] = [round(float(np.mean((corrupt(base, corruption_name=name, severity=s).astype(float) - base) ** 2)), 1) for s in range(1, 6)]
# every curve is measured before any is judged; on a textured picture each rises at every step (farm, 14 Dec: JPEG
# 617, 623, 632, 683, 735), while a smooth gradient left JPEG's first three steps and pixelate's flat
for name, curve in errors.items():
    assert all(b > a for a, b in zip(curve, curve[1:])), errors
report["imagecorruptions"] = errors
print(json.dumps(report))
PY
# The nodekit: Leonardo's colours for a brand blue on a light grey meet the contrast ratios asked, by the WCAG 2 formula.
cat > /tmp/lightcheck/leonardo.mjs <<'JS'
import { Theme, Color, BackgroundColor } from "/opt/tools/nodekit/node_modules/@adobe/leonardo-contrast-colors/index.js";
const lum = (hex) => {
  const c = [1, 3, 5].map((i) => parseInt(hex.slice(i, i + 2), 16) / 255)
    .map((v) => (v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4));
  return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2];
};
const ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
const asked = [3, 4.5, 7];
const grey = new BackgroundColor({ name: "grey", colorKeys: ["#cacaca"], ratios: [1, 2] });
const brand = new Color({ name: "brand", colorKeys: ["#0060d6"], ratios: asked });
const theme = new Theme({ colors: [grey, brand], backgroundColor: grey, lightness: 97, output: "HEX" });
const background = theme.contrastColors[0].background;
const values = theme.contrastColors.find((c) => c.name === "brand").values.map((v) => v.value);
const measured = values.map((v) => Math.round(ratio(v, background) * 100) / 100);
measured.forEach((m, i) => { if (m < asked[i] - 0.05 || m > asked[i] + 0.15) { console.error("contrast", asked[i], m); process.exit(1); } });
console.log(JSON.stringify({ venv: "nodekit", background, brand: values, asked, measured }));
JS
# The robotics tools: MuJoCo's EGL and Filament (lavapipe) frames, SciPy, Pinocchio and yourdfpy on one URDF, mink's IK,
# Gymnasium's checker on a MuJoCo environment and robosuite's Panda MJCF.
cat > /tmp/lightcheck/robotics.py <<'PY'
"""The light set's robotics tools: one small real task per tool, run as the worker's user; prints one JSON line."""
import importlib.metadata as md, json, os, sys, tempfile, time
os.environ["MUJOCO_GL"] = "egl"
# Filament prints to stdout from C++ (flushed at exit, after this report): native output goes to stderr, the report to a copy
report = os.fdopen(os.dup(1), "w")
os.dup2(2, 1)
import numpy as np
work = tempfile.mkdtemp()
URDF = """<robot name="arm2">
 <link name="base"><visual><geometry><box size="0.1 0.1 0.1"/></geometry></visual></link>
 <link name="l1"><inertial><mass value="1"/><inertia ixx="0.01" iyy="0.01" izz="0.01" ixy="0" ixz="0" iyz="0"/></inertial>
  <visual><origin xyz="0 0 0.25"/><geometry><cylinder radius="0.03" length="0.5"/></geometry></visual></link>
 <link name="l2"><inertial><mass value="1"/><inertia ixx="0.01" iyy="0.01" izz="0.01" ixy="0" ixz="0" iyz="0"/></inertial>
  <visual><origin xyz="0 0 0.25"/><geometry><cylinder radius="0.03" length="0.5"/></geometry></visual></link>
 <link name="tip"/>
 <joint name="j1" type="revolute"><parent link="base"/><child link="l1"/><axis xyz="0 1 0"/><limit lower="-3" upper="3" effort="10" velocity="5"/></joint>
 <joint name="j2" type="revolute"><parent link="l1"/><child link="l2"/><origin xyz="0 0 0.5"/><axis xyz="0 1 0"/><limit lower="-3" upper="3" effort="10" velocity="5"/></joint>
 <joint name="jt" type="fixed"><parent link="l2"/><child link="tip"/><origin xyz="0 0 0.5"/></joint>
</robot>"""
MJCF = """<mujoco model="arm2"><compiler angle="radian"/><option timestep="0.002"/><worldbody><light pos="0 0 3" dir="0 0 -1"/>
 <geom name="floor" type="plane" size="2 2 .1" rgba=".7 .7 .7 1"/>
 <body name="l1" pos="0 0 0.1"><joint name="j1" axis="0 1 0" range="-3 3"/><geom type="capsule" fromto="0 0 0 0 0 0.5" size="0.03"/>
  <body name="l2" pos="0 0 0.5"><joint name="j2" axis="0 1 0" range="-3 3"/><geom type="capsule" fromto="0 0 0 0 0 0.5" size="0.03"/>
   <site name="tip" pos="0 0 0.5"/></body></body>
 <body name="box" pos="0.6 0 0.3"><freejoint/><geom type="box" size=".05 .05 .05" rgba="1 0 0 1"/></body>
 <camera name="front" pos="0 -2 0.6" xyaxes="1 0 0 0 0 1"/><camera name="top" pos="0 0 3" xyaxes="1 0 0 0 1 0"/>
</worldbody><actuator><motor joint="j1"/><motor joint="j2"/></actuator></mujoco>"""
open(f"{work}/arm2.urdf", "w").write(URDF)
open(f"{work}/arm2.xml", "w").write(MJCF)
r = {"venv": "gfx-robotics"}
v = lambda p: md.version(p)

# MuJoCo: load, step 10x, EGL offscreen RGB + depth from each camera (llvmpipe on CPU)
import mujoco
m = mujoco.MjModel.from_xml_path(f"{work}/arm2.xml"); d = mujoco.MjData(m)
for _ in range(10):
    mujoco.mj_step(m, d)
t = time.perf_counter()
ren = mujoco.Renderer(m, 240, 320)
ren.update_scene(d, camera="front"); rgb = ren.render()
ren.enable_depth_rendering(); ren.update_scene(d, camera="front"); depth = ren.render(); ren.close()
assert rgb.shape == (240, 320, 3) and rgb.std() > 1, rgb.std()
assert depth.shape == (240, 320) and np.isfinite(depth).all() and 0.5 < float(np.median(depth)) < 100, float(np.median(depth))
r["mujoco"] = {"version": mujoco.__version__, "egl_s": round(time.perf_counter() - t, 3), "rgb_mean": round(float(rgb.mean()), 2),
               "depth_median_m": round(float(np.median(depth)), 3)}

# MuJoCo's Filament renderer on Vulkan, lavapipe (Mesa's CPU Vulkan driver)
from mujoco import mjrf
from mujoco.rendering.filament.model_scene import ModelScene
from mujoco.rendering.filament.renderer import Renderer, View
t = time.perf_counter()
ctx = mjrf.Context(mjrf.ContextConfig(graphics_api=mjrf.GraphicsApi.GRAPHICS_API_VULKAN, software_rendering=True))
scene = ModelScene(ctx, m); scene.update(d)
fr = Renderer(ctx); fr._scenes["s"] = scene.scene
frgb = np.zeros((240, 320, 3), np.uint8); fr.target("t", frgb)
cam = mujoco.MjvCamera(); cam.type = mujoco.mjtCamera.mjCAMERA_FIXED; cam.fixedcamid = 0
vs = mujoco.MjvScene(m, 1000); mujoco.mjv_updateScene(m, d, mujoco.MjvOption(), None, cam, mujoco.mjtCatBit.mjCAT_ALL, vs)
fr.render([View(scene="s", target="t", camera=vs.camera[0])])
assert frgb.std() > 1, frgb.std()
r["filament"] = {"api": "vulkan-lavapipe", "s": round(time.perf_counter() - t, 3), "rgb_mean": round(float(frgb.mean()), 2)}

# SciPy: a least-squares fit
from scipy.optimize import least_squares
x = np.linspace(0, 1, 50); y = 2.0 * x + 0.5
fit = least_squares(lambda p: p[0] * x + p[1] - y, [0.0, 0.0])
assert np.allclose(fit.x, [2.0, 0.5], atol=1e-6), fit.x
r["scipy"] = {"version": v("scipy")}

# Pinocchio: the URDF's forward kinematics and the tip's Jacobian
import pinocchio as pin
pm = pin.buildModelFromUrdf(f"{work}/arm2.urdf"); pd = pm.createData()
q = np.array([0.3, -0.5]); pin.forwardKinematics(pm, pd, q); pin.updateFramePlacements(pm, pd)
tip = pm.getFrameId("tip"); pos = pd.oMf[tip].translation
want = np.array([0.5 * np.sin(0.3) + 0.5 * np.sin(-0.2), 0.0, 0.5 * np.cos(0.3) + 0.5 * np.cos(-0.2)])
assert np.allclose(pos, want, atol=1e-9), (pos, want)
J = pin.computeFrameJacobian(pm, pd, q, tip, pin.LOCAL_WORLD_ALIGNED)
assert J.shape == (6, 2)
r["pinocchio"] = {"version": pin.__version__, "tip": [round(float(a), 6) for a in pos]}

# yourdfpy: load and validate the same URDF, and its forward kinematics agrees with Pinocchio's
import yourdfpy
u = yourdfpy.URDF.load(f"{work}/arm2.urdf", build_scene_graph=True, load_meshes=False)
assert u.validate(), "yourdfpy says the URDF is not valid"
u.update_cfg({"j1": 0.3, "j2": -0.5})
assert np.allclose(u.get_transform("tip", "base")[:3, 3], want, atol=1e-9)
r["yourdfpy"] = {"version": v("yourdfpy"), "joints": len(u.actuated_joint_names)}

# mink: differential IK on the MJCF arm drives its tip site to a pose the arm reaches at a known configuration
import mink
cfg = mink.Configuration(m)
want_q = m.qpos0.copy(); want_q[:2] = (0.4, 0.6)
cfg.update(want_q); goal = cfg.get_transform_frame_to_world("tip", "site")
start = m.qpos0.copy(); start[1] = 0.2   # bent a little: a straight arm is a singular start
cfg.update(start)
task = mink.FrameTask("tip", "site", position_cost=1.0, orientation_cost=1.0)
task.set_target(goal)
for _ in range(300):
    vel = mink.solve_ik(cfg, [task], 0.05, solver="daqp", damping=1e-3)
    cfg.integrate_inplace(vel, 0.05)
err = float(np.linalg.norm(cfg.get_transform_frame_to_world("tip", "site").translation() - goal.translation()))
assert err < 1e-4, err
r["mink"] = {"version": v("mink"), "qpsolvers": v("qpsolvers"), "daqp": v("daqp"), "ik_error_m": float(f"{err:.3g}")}

# Gymnasium: a minimal environment on MuJoCo passes the library's own checker
import gymnasium as gym
from gymnasium.utils.env_checker import check_env
class Arm(gym.Env):
    def __init__(self):
        self.observation_space = gym.spaces.Box(-np.inf, np.inf, (4,), np.float64)
        self.action_space = gym.spaces.Box(-1.0, 1.0, (2,), np.float32)
        self.d = mujoco.MjData(m)
    def _obs(self):
        return np.concatenate([self.d.qpos[:2], self.d.qvel[:2]]).astype(np.float64)
    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed); mujoco.mj_resetData(m, self.d); return self._obs(), {}
    def step(self, a):
        self.d.ctrl[:] = a; mujoco.mj_step(m, self.d); return self._obs(), 0.0, False, False, {}
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore")   # the checker's note on an unbounded Box
    check_env(Arm(), skip_render_check=True)
r["gymnasium"] = {"version": v("gymnasium")}

# robosuite's robot assets (the package is installed without its dependencies and never imported): Panda's MJCF compiles
root = os.path.dirname(str(md.distribution("robosuite").locate_file("robosuite/__init__.py")))
panda = os.path.join(root, "models", "assets", "robots", "panda", "robot.xml")
assert os.path.isfile(panda), panda
pm2 = mujoco.MjModel.from_xml_path(panda)
r["robosuite"] = {"version": v("robosuite"), "panda_njnt": int(pm2.njnt), "panda_nmesh": int(pm2.nmesh)}
print(json.dumps(r), file=report, flush=True)
PY
chmod a+r /tmp/lightcheck/*.py
LIGHT_ENV=". /opt/tools/env.sh; export HOME=/work/home TMPDIR=/work/tmp HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1; cd /tmp/lightcheck"
GFX_PINS="$(jq -cn --arg a "$THORVG_PYTHON_VERSION" --arg b "$TRIMESH_VERSION" --arg c "$OPENIMAGEIO_VERSION" --arg d "$OPENCOLORIO_VERSION" --arg e "$COLOUR_SCIENCE_VERSION" \
  '{"thorvg-python": $a, trimesh: $b, openimageio: $c, opencolorio: $d, "colour-science": $e}')"
MESH_PINS="$(jq -cn --arg a "$COACD_VERSION" --arg b "$MANIFOLD3D_VERSION" --arg c "$RTREE_VERSION" --arg d "$SCIPY_VERSION" --arg e "$NETWORKX_VERSION" --arg f "$JSONSCHEMA_VERSION" --arg g "$TOMLKIT_VERSION" --arg h "$PYYAML_VERSION" \
  '{coacd: $a, manifold3d: $b, rtree: $c, scipy: $d, networkx: $e, jsonschema: $f, tomlkit: $g, pyyaml: $h}')"
TOOLS_PINS="$(jq -cn --arg a "$SCENEDETECT_VERSION" --arg b "$MIDO_VERSION" --arg c "$PYSUBS2_VERSION" --arg d "$OPENTIMELINEIO_VERSION" --arg e "$NUMPY_VERSION" --arg f "$OPENCV_CONTRIB_VERSION" --arg g "$TRACKERS_VERSION" --arg h "$SUPERVISION_VERSION" \
  '{scenedetect: $a, mido: $b, pysubs2: $c, opentimelineio: $d, numpy: $e, "opencv-contrib-python": $f, trackers: $g, supervision: $h}')"
ML_PINS="$(jq -cn --arg a "$LIBROSA_VERSION" --arg b "$BEAT_THIS_VERSION" --arg e "${TORCH_VERSION}+cpu" --arg f "$TRANSFORMERS_VERSION" \
  '{librosa: $a, "beat-this": $b, torch: $e, transformers: $f}')"
# Checks run side by side where the machine has room for several (render_check_jobs). light_run NAME COMMAND starts one as
# uid 1000; light_wait reads every one started, in order. One that failed beside others is run again alone, and only that
# answer counts. A check's last stdout line is its report.
LIGHT_JOBS="$(render_check_jobs)" LIGHT_CORES="$(( $(nproc) / $(render_check_jobs) ))" LIGHT_PENDING=()
declare -A LIGHT_COMMAND=()
light_try() {  # NAME [the command that keeps it to its slice of the cores]
  local code=0
  ${2:-} su agent -s /bin/bash -c "${LIGHT_COMMAND[$1]}" > "/tmp/lightcheck/$1.out" 2> "/tmp/lightcheck/$1.err" || code=$?
  echo "$code" > "/tmp/lightcheck/$1.exit"
}
light_passed() { [ "$(cat "/tmp/lightcheck/$1.exit")" = 0 ] && tail -n 1 "/tmp/lightcheck/$1.out" | jq -e 'type == "object"' >/dev/null 2>&1; }
light_run() {
  LIGHT_COMMAND[$1]="$LIGHT_ENV; $2"
  LIGHT_PENDING+=("$1")
  while [ "$(jobs -rp | wc -l)" -ge "$LIGHT_JOBS" ]; do wait -n || true; done
  light_try "$1" "taskset -c $(( ${#LIGHT_PENDING[@]} % LIGHT_JOBS * LIGHT_CORES ))-$(( ${#LIGHT_PENDING[@]} % LIGHT_JOBS * LIGHT_CORES + LIGHT_CORES - 1 ))" &
}
light_wait() {
  local name out
  while [ -n "$(jobs -rp)" ]; do wait -n || true; done
  for name in "${LIGHT_PENDING[@]}"; do
    if [ "$LIGHT_JOBS" -gt 1 ] && ! light_passed "$name"; then
      echo "the light set's $name check failed beside others: run again alone" >&2
      light_try "$name"
    fi
    [ "$(cat "/tmp/lightcheck/$name.exit")" = 0 ] \
      || { tail -c 3000 "/tmp/lightcheck/$name.err" >&2; render_fail "the light set's $name check failed: $(tail -n 1 "/tmp/lightcheck/$name.err")"; }
    light_passed "$name" || { tail -c 3000 "/tmp/lightcheck/$name.err" >&2; render_fail "the light set's $name check printed no report"; }
    out="$(tail -n 1 "/tmp/lightcheck/$name.out")"
    echo "light set $name: $out"
    LIGHT_REPORT="$(jq -c --argjson row "$out" '. + [$row]' <<<"${LIGHT_REPORT/#null/[]}")"
  done
  LIGHT_PENDING=()
}
light_run gfx "/opt/tools/gfx/bin/python -I gfx.py '$GFX_PINS'"
light_run mesh "/opt/tools/gfx/bin/python -I mesh.py '$MESH_PINS'"
light_run robotics "/opt/tools/gfx/bin/python -I robotics.py"
TOOLKIT_PINS="$(jq -cn --arg a "${PY360CONVERT_VERSION}" --arg b "${SKIA_PATHOPS_VERSION}" --arg c "${SVGPATHTOOLS_VERSION}" --arg d "${SVGWRITE_VERSION}" --arg e "${PYROOMACOUSTICS_VERSION}" --arg f "${NOISEREDUCE_VERSION}" --arg g "${TQDM_VERSION}" --arg h "${JOBLIB_VERSION}" --arg i "${CLOUDPICKLE_VERSION}" --arg j "${PILLOW_LUT_VERSION}" --arg k "${PMTILES_VERSION}" --arg l "${PICOSVG_VERSION}" --arg m "${ABSL_PY_VERSION}" --arg n "${PYOXIPNG_VERSION}" --arg o "${POSELIB_VERSION}" --arg p "${VTK_VERSION}" '{"py360convert": $a, "skia-pathops": $b, "svgpathtools": $c, "svgwrite": $d, "pyroomacoustics": $e, "noisereduce": $f, "tqdm": $g, "joblib": $h, "cloudpickle": $i, "pillow-lut": $j, "pmtiles": $k, "picosvg": $l, "absl-py": $m, "pyoxipng": $n, "poselib": $o, "vtk": $p}')"
[ "$RENDER_ARCH" = amd64 ] || TOOLKIT_PINS="$(jq -c 'del(.poselib)' <<<"$TOOLKIT_PINS")"
light_run toolkits "/opt/tools/gfx/bin/python -I toolkits.py '$TOOLKIT_PINS'"
SCI_PINS="$(jq -cn --arg a "${OSMNX_VERSION}" --arg b "${PYVISTA_VERSION}" --arg c "${VTK_VERSION}" --arg d "${PY_DEM_BONES_VERSION}" --arg e "${BASIC_PITCH_VERSION}" '{"osmnx": $a, "pyvista": $b, "vtk": $c, "py-dem-bones": $d, "basic-pitch": $e}')"
light_run sci "/opt/tools/sci/bin/python -I sci.py '$SCI_PINS'"
light_run nodekit "node leonardo.mjs"
light_wait
# The libraries compiled into this OpenImageIO, as it reports them, beside its licence note.
jq -er '.[] | select(.venv == "gfx") | .openimageio.library_list | gsub(";"; "\n")' <<<"$LIGHT_REPORT" \
  > /opt/tools/share/licenses/openimageio/library_list.txt || render_fail "the gfx check reported no OpenImageIO library list"
chmod 644 /opt/tools/share/licenses/openimageio/library_list.txt
light_run tools "/opt/tools/venv/bin/python -I tools.py '$TOOLS_PINS' $LIGHT_SOUNDFONT"
light_run real2sim "/opt/tools/venv/bin/python -I real2sim.py"
light_run ml "/opt/tools/ml/bin/python -I ml.py '$ML_PINS' /opt/tools/models"
# The command line tools: glTF Transform's inspect, meshopt, draco and validate on the sphere, sharp drawing a PNG with
# its libvips, vmaf scoring the pair, and (amd64) Rhubarb's mouth cues for the whisper.cpp speech sample.
cat > /tmp/lightcheck/cli.sh <<'EOF'
set -euo pipefail
gltf-transform inspect sphere.glb > inspect.txt
gltf-transform meshopt sphere.glb meshopt.glb > /dev/null
gltf-transform draco sphere.glb draco.glb > /dev/null
gltf-transform validate sphere.glb > validate.txt
[ -s meshopt.glb ] && [ -s draco.glb ] || { echo "glTF Transform wrote no meshopt.glb or draco.glb" >&2; exit 1; }
node -e "const m = require('/opt/tools/gltf/node_modules/sharp'); const sharp = m.default || m;
  sharp({create: {width: 8, height: 8, channels: 3, background: '#e0533d'}}).png().toBuffer()
    .then((b) => { if (b.length < 40) process.exit(3); console.error('sharp ' + sharp.versions.vips); })
    .catch((e) => { console.error(e); process.exit(2); });"
vmaf -r ref.y4m -d dist.y4m --json -o vmaf.json > /dev/null
python3 -I -c 'import json; s = json.load(open("vmaf.json"))["pooled_metrics"]["vmaf"]["mean"]; assert 0 < s <= 100, s; print("vmaf", s)' >&2
if [ -x /opt/tools/bin/rhubarb ]; then
  rhubarb -q -f json -o mouth.json speech.wav
  python3 -I -c 'import json; n = len(json.load(open("mouth.json"))["mouthCues"]); assert n >= 5, n; print("rhubarb cues", n)' >&2
fi
python3 -I -c 'import json, os; print(json.dumps({"cli": "ok", "meshopt_bytes": os.path.getsize("meshopt.glb"), "draco_bytes": os.path.getsize("draco.glb"),
  "vmaf": round(json.load(open("vmaf.json"))["pooled_metrics"]["vmaf"]["mean"], 3),
  "rhubarb_cues": len(json.load(open("mouth.json"))["mouthCues"]) if os.path.exists("mouth.json") else None}))'
EOF
chmod a+r /tmp/lightcheck/cli.sh
light_run cli "bash /tmp/lightcheck/cli.sh"
light_wait
if [ "$RENDER_WAVE2" = 1 ]; then
  # Wave two's checks run offline: every proxy variable points at a port nothing listens on, so a tool that would fetch
  # on a cache miss (Python's urllib, requests and httpx, curl, npm; the pages' Chrome has its own --proxy-server)
  # fails here instead of in an offline sandbox. Node's own fetch ignores these variables. What the checks leave in the
  # worker's HOME and TMPDIR (Chrome profiles, Godot's user data, mktemp folders) is removed, so none of it is baked in.
  find /work/home /work/tmp -mindepth 1 | LC_ALL=C sort > /tmp/lightcheck/work-before.txt
  LIGHT_ENV_SET="$LIGHT_ENV"
  LIGHT_ENV="$LIGHT_ENV; export http_proxy=http://127.0.0.1:9 https_proxy=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 HTTPS_PROXY=http://127.0.0.1:9 no_proxy=127.0.0.1,localhost NO_PROXY=127.0.0.1,localhost"
  for group in $WAVE2_GROUPS; do "wave2_${group}_check"; done
  light_wait
  LIGHT_ENV="$LIGHT_ENV_SET"
  find /work/home /work/tmp -mindepth 1 | LC_ALL=C sort | LC_ALL=C comm -13 /tmp/lightcheck/work-before.txt - | xargs -r -d '\n' rm -rf --
  # Wave two's rows (each tagged "wave2": its group) go to VERSIONS.wave2, the rest stay the light set's.
  WAVE2_REPORT="$(jq -c '[.[] | select(has("wave2"))]' <<<"$LIGHT_REPORT")"
  LIGHT_REPORT="$(jq -c '[.[] | select(has("wave2") | not)]' <<<"$LIGHT_REPORT")"
fi
fi
echo "== the served transcription against whisper-cli"
# audio.transcribe's warm state, as a session runs it: tool_run.py serve transcribe (whisper-server holding the model)
# answers the tone fixture call and the speech sample, auto-detected and named, then the tone and the speech again on
# the same server. Each answer must say the server heard it (notes.heard_by: a fallback to whisper-cli writes the
# one-shot bytes too, so sameness alone proves nothing) and its four files must be the one-shot call's bytes, the
# speech's from one-shot calls made here. The speech must give words. Any difference stops the bake: a state must
# never change a transcript.
cat > /tmp/toolsmoke/served.py <<'PY'
import hashlib, json, pathlib, shutil, subprocess, sys, time, types
sys.path.insert(0, "/opt/render")
from render import ops, protocol
from render.worker import ops_tools

ROOT = pathlib.Path("/tmp/toolsmoke")
SPEECH = pathlib.Path("/tmp/whisper-speech.wav")
FILES = ("transcript.json", "transcript.srt", "transcript.vtt", "transcript.ass")
spec = ops.OPS["audio.transcribe"]


def argv_for(params):
    return spec.command(types.SimpleNamespace(op="audio.transcribe", params=params, inputs=[{"name": params["audio"]}],
                                              slots=[{}] * spec.slot_count))


def folder(name, audio):
    work = ROOT / name
    shutil.copytree(ROOT / "fixtures", work)
    if audio == "speech.wav":
        shutil.copy(SPEECH, work / "speech.wav")
    (work / "out").mkdir()
    return work


CASES = {"tone-en": {"audio": "tone.wav", "language": "en"}, "speech-auto": {"audio": "speech.wav"},
         "speech-en": {"audio": "speech.wav", "language": "en"}}
once = {"tone-en": next(ROOT.glob("*-audio.transcribe"))}   # the tool smoke's one-shot call of the same params
for case in ("speech-auto", "speech-en"):
    work = folder(f"once-{case}", "speech.wav")
    done = subprocess.run(argv_for(CASES[case]), cwd=work, capture_output=True, text=True, timeout=900)
    if done.returncode != 0:
        print(done.stdout[-3000:], done.stderr[-3000:], file=sys.stderr)
        sys.exit(f"the one-shot {case} call exited {done.returncode}")
    once[case] = work
started = time.monotonic()
proc = subprocess.Popen(ops_tools.serve_command("audio.transcribe", protocol.IMAGE_TOOLS), stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                        text=True, cwd=ROOT)
hello = json.loads(proc.stdout.readline())
load_s = round(time.monotonic() - started, 2)
calls = []
for k, case in enumerate(("tone-en", "speech-auto", "speech-en", "tone-en", "speech-auto"), 1):
    params = CASES[case]
    work = folder(f"served-{k}-{case}", params["audio"])
    argv = argv_for(params)
    began = time.monotonic()
    proc.stdin.write(json.dumps({"seq": k, "verb": argv[3], "spec": json.loads(argv[4]), "cwd": str(work)}) + "\n")
    proc.stdin.flush()
    answer = json.loads(proc.stdout.readline())
    differ = [f for f in FILES if not (work / "out" / f).is_file()
              or (work / "out" / f).read_bytes() != (once[case] / "out" / f).read_bytes()]
    doc = json.loads((once[case] / "out" / "transcript.json").read_text())
    calls.append({"case": case, "exit": answer.get("exit_code"), "notes": answer.get("notes"), "differ": differ,
                  "seconds": round(time.monotonic() - began, 2), "words": len(doc.get("words") or []),
                  "language": doc.get("language")})
proc.stdin.write('{"quit": true}\n')
proc.stdin.close()
proc.wait(timeout=60)
served = all(c["exit"] == 0 and (c["notes"] or {}).get("heard_by") == "whisper-server" for c in calls)
same = all(not c["differ"] for c in calls)
speech = all(c["words"] >= 10 for c in calls if c["case"].startswith("speech"))
print(json.dumps({"same_bytes": same, "served": served, "speech_words": speech, "models": hello.get("models"),
                  "load_s": load_s, "speech_sha256": hashlib.sha256(SPEECH.read_bytes()).hexdigest(),
                  "calls": calls}))
PY
chmod a+r /tmp/toolsmoke/served.py
WHISPER_SERVED="$(su agent -s /bin/bash -c '. /opt/tools/env.sh; export HOME=/work/home TMPDIR=/work/tmp; cd /tmp/toolsmoke && python3 /tmp/toolsmoke/served.py' 2>/tmp/served.err | tail -n 1)" \
  || { tail -c 4000 /tmp/served.err >&2; render_fail "the served transcription did not run"; }
echo "served transcription: $WHISPER_SERVED"
jq -e '.served == true' >/dev/null <<<"$WHISPER_SERVED" \
  || { tail -c 4000 /tmp/served.err >&2; render_fail "whisper-server did not hear every served call itself: $WHISPER_SERVED"; }
jq -e '.same_bytes == true and .speech_words == true' >/dev/null <<<"$WHISPER_SERVED" \
  || { tail -c 4000 /tmp/served.err >&2; render_fail "whisper-server's transcription is not whisper-cli's: $WHISPER_SERVED"; }
rm -f /tmp/whisper-speech.wav
RSS_TOOLS="$(jq '[.[].rss_mib] | max' <<<"$TOOL_SMOKE")"
STARTUP_RSS_MIB="$(( RSS_WHISPER > RSS_BLENDER ? RSS_WHISPER : RSS_BLENDER ))"
STARTUP_RSS_MIB="$(( STARTUP_RSS_MIB > RSS_TOOLS ? STARTUP_RSS_MIB : RSS_TOOLS ))"

echo "== the WebGPU probe"
cat > /tmp/webgpu_probe.html <<'EOF'
<!doctype html><html><head><meta charset="UTF-8"></head><body>WebGPU probe</body></html>
EOF
cat > /tmp/webgpu_probe.cjs <<'EOF'
// Chrome with the flags in argv[2] asks for a WebGPU adapter and runs one compute shader that writes 42.
const where = ["/opt/tools/hf/node_modules/hyperframes", "/opt/tools/hf/node_modules"];
let puppeteer = null, found = null;
for (const name of ["puppeteer-core", "puppeteer"]) {
  try { found = require.resolve(name, { paths: where }); puppeteer = require(found); break; } catch (e) { /* next */ }
}
const done = (doc) => { process.stdout.write(JSON.stringify(doc) + "\n"); process.exit(0); };
if (!puppeteer) done({ pass: false, reason: "no puppeteer in the hyperframes install to drive Chrome" });
const flags = JSON.parse(process.argv[2]);
setTimeout(() => done({ pass: false, reason: "the probe did not finish in 90 s", flags }), 90000).unref();
(async () => {
  const browser = await puppeteer.launch({ executablePath: process.env.CHROME, headless: true, args: flags });
  try {
    const page = await browser.newPage();
    await page.goto("file:///tmp/webgpu_probe.html");
    const result = await page.evaluate(async () => {
      if (!("gpu" in navigator)) return { pass: false, reason: "navigator.gpu is absent" };
      const adapter = await navigator.gpu.requestAdapter();
      if (!adapter) return { pass: false, reason: "requestAdapter returned no adapter" };
      const i = adapter.info || {};
      const info = { vendor: i.vendor, architecture: i.architecture, device: i.device, description: i.description };
      const device = await adapter.requestDevice();
      const module = device.createShaderModule({ code:
        "@group(0) @binding(0) var<storage, read_write> out: array<u32>; @compute @workgroup_size(1) fn main() { out[0] = 42u; }" });
      const pipeline = device.createComputePipeline({ layout: "auto", compute: { module, entryPoint: "main" } });
      const store = device.createBuffer({ size: 4, usage: GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_SRC });
      const read = device.createBuffer({ size: 4, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST });
      const group = device.createBindGroup({ layout: pipeline.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: store } }] });
      const encoder = device.createCommandEncoder();
      const pass = encoder.beginComputePass();
      pass.setPipeline(pipeline); pass.setBindGroup(0, group); pass.dispatchWorkgroups(1); pass.end();
      encoder.copyBufferToBuffer(store, 0, read, 0, 4);
      device.queue.submit([encoder.finish()]);
      await read.mapAsync(GPUMapMode.READ);
      const value = new Uint32Array(read.getMappedRange())[0];
      return { pass: value === 42, reason: value === 42 ? "a compute shader ran and wrote 42" : `the compute shader wrote ${value}`, adapter: info };
    });
    done({ ...result, flags, chrome: await browser.version(), driver: found });
  } catch (e) {
    done({ pass: false, reason: String(e && e.message || e).slice(0, 300), flags });
  } finally {
    await browser.close().catch(() => {});
  }
})().catch((e) => done({ pass: false, reason: String(e && e.message || e).slice(0, 300), flags }));
EOF
chmod a+r /tmp/webgpu_probe.html /tmp/webgpu_probe.cjs
WEBGPU="$(su agent -s /bin/bash -c ". /opt/tools/env.sh; HOME=/work/home TMPDIR=/work/tmp timeout 120 node /tmp/webgpu_probe.cjs '$WEBGPU_FLAGS'" 2>/tmp/webgpu_probe.err | tail -n 1)" || true
jq -e 'has("pass")' >/dev/null 2>&1 <<<"$WEBGPU" || WEBGPU="$(jq -cn --arg e "$(tail -c 300 /tmp/webgpu_probe.err)" --argjson f "$WEBGPU_FLAGS" '{pass: false, reason: ("the probe printed no answer: " + $e), flags: $f}')"
echo "WebGPU probe: $WEBGPU"

echo "== versions and image report"
CHROME_VERSION="$("$CHROME" --version 2>/dev/null || echo unreadable)"
VERSIONS="$(jq -n --arg node "$(node --version)" --arg hf "$(tail -n 1 /tmp/hf_agent_version)" \
  --arg chrome "$CHROME_VERSION" --arg chrome_path "$CHROME" --arg ffmpeg "$(ffmpeg -hide_banner -version | sed -n 1p)" \
  --arg ffmpeg_config "$(ffmpeg -hide_banner -version | sed -n 's/^configuration: //p')" \
  --arg tesseract "$(tesseract --version 2>&1 | sed -n 1p)" \
  --arg whisper "$WHISPER_TAG" --arg whisper_help "$WHISPER" --arg mediapipe "$(tail -n 1 /tmp/mp_version)" \
  --arg fonts "$FONT_COUNT" --arg python "$(python3 --version)" \
  --arg tool_ffmpeg "$(head -n 1 /tmp/tool_ffversion.txt)" --arg tool_ffmpeg_spdx "$TOOL_FF_SPDX" \
  --arg blender "$(head -n 1 /tmp/blender_version.txt)" --arg tools_sha256 "$TOOLS_SHA256" --argjson webgpu "$WEBGPU" \
  --argjson rss "$(jq -n --argjson w "$RSS_WHISPER" --argjson b "$RSS_BLENDER" --argjson t "$RSS_TOOLS" '{whisper: $w, blender_preview: $b, tool_ops: $t}')" \
  --argjson tool_ops "$TOOL_SMOKE" --argjson whisper_served "$WHISPER_SERVED" --arg manim "$MANIM_VERSION" --arg torch "$TORCH_VERSION" --arg transformers "$TRANSFORMERS_VERSION" \
  --arg rembg "$REMBG_VERSION" --arg typst "$TYPST_VERSION" --arg resvg "$RESVG_VERSION" --arg mermaid_cli "$MERMAID_CLI_VERSION" \
  --argjson light_set "$LIGHT_REPORT" --argjson wave2 "$WAVE2_REPORT" \
  '{light_set: $light_set, wave2: $wave2, node: $node, hyperframes: $hf, chrome: $chrome, chrome_path: $chrome_path, ffmpeg: $ffmpeg, ffmpeg_config: $ffmpeg_config,
    tesseract: $tesseract, whisper: $whisper, whisper_help: $whisper_help, mediapipe: $mediapipe, font_files: $fonts, python: $python,
    tool_ffmpeg: $tool_ffmpeg, tool_ffmpeg_spdx: $tool_ffmpeg_spdx, blender: $blender, gpu_tools_sha256: $tools_sha256,
    webgpu: $webgpu, peak_rss_mib: $rss, tool_ops: $tool_ops, whisper_served: $whisper_served, manim: $manim, torch: $torch, transformers: $transformers,
    rembg: $rembg, typst: $typst, resvg: $resvg, mermaid_cli: $mermaid_cli}')"
# The open image's report lists its FFmpeg's encoders (protocol.image_carries reads them; it records no GSAP).
if [ "$RENDER_FFMPEG" = source ]; then
  VERSIONS="$(jq -c --argjson encoders "$FF_ENCODERS" '. + {ffmpeg_encoders: $encoders, h264: {encoder_in_ffmpeg: false, openh264: "opt-in: /opt/render/codecs.sh enable-openh264 (Cisco binary into /data/.engine/codecs); not in the image"}}' <<<"$VERSIONS")"
fi
du -sh /opt/harness /opt/render /opt/render/blender/ /opt/tools /opt/tools/hfhome /opt/tools/models /opt/tools/venv /opt/tools/ml /opt/tools/manim /opt/tools/gfx || true
df -h / /dev/shm
apt_store_keep
render_cleanup
render_write_image_json "$RENDER_IMAGE" /opt/tools/env.sh "$STARTUP_RSS_MIB" "$VERSIONS" \
  PATH HF CHROME HYPERFRAMES_BROWSER_PATH PRODUCER_HEADLESS_SHELL_PATH PUPPETEER_EXECUTABLE_PATH PUPPETEER_SKIP_DOWNLOAD \
  HYPERFRAMES_NO_TELEMETRY HYPERFRAMES_NO_UPDATE_CHECK HYPERFRAMES_FFMPEG_PATH HYPERFRAMES_FFPROBE_PATH HYPERFRAMES_WHISPER_PATH \
  VK_WHISPER_MODEL TZ HOME=/work/home TMPDIR=/work/tmp
echo SETUP_OK
