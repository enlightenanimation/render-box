# Third-party notices

The Superdirector Render Box Docker image includes the tools, libraries, and model weights below.
The [image manifest](render/images/open/MANIFEST.json) records the declared versions and licenses. The engine code is
under the [Apache License 2.0](LICENSE).

Render Box's own files that run inside Blender (the engine's scene rule and session script, the example films' scene
scripts) use Blender's Python API, so they are GPL-3.0-or-later. They are not in this repository: they live in
[render-box-blender](https://github.com/enlightenanimation/render-box-blender), and `render setup --only blender`, the image build and `python3 render/blender_files.py examples` fetch them at
the commit `render/blender_files.json` pins, each checked by SHA-256. Blender itself is fetched the same way, by the
person, never shipped here.

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| aiohttp | tool or library | 3.14.5 | Apache-2.0 AND MIT |
| av | tool or library | 19.0.2 | BSD-3-Clause |
| babylonjs | tool or library | 9.35.0 | Apache-2.0 |
| basic-pitch | tool or library | 0.4.0 | Apache-2.0 |
| chrome-headless-shell | tool or library | Debian 13 chromium-headless-shell, as the build day's archive holds it | BSD-3-Clause |
| d2 (run as its own program) | tool or library | 0.11.0 | MPL-2.0 |
| d3 | tool or library | 7.9.2 | ISC |
| @antv/infographic (vendor/infographic.min.js) | tool or library | 0.2.20 | MIT |
| kaplay | tool or library | 3001.0.19 | MIT |
| maplibre-gl | tool or library | 6.18.0 | BSD-3-Clause |
| marp-cli | tool or library | 4.5.1 | MIT |
| ttyd | tool or library | 1.7.4 (apt) | MIT |
| vhs | tool or library | 2.0.0 | MIT |
| matchering | tool or library | 2.0.6 (its own Python, run as its own program) | GPL-3.0-only |
| pmtiles-js | tool or library | 4.5.0 | BSD-3-Clause |
| sea-raft (model code, core/) | tool or library | 9137517b | BSD-3-Clause |
| tony-mc-mapface (LUT) | data | 0f249d36 | MIT OR Apache-2.0 |
| vizzu | tool or library | 0.18.0 | Apache-2.0 |
| deep-filter | tool or library | 0.5.6 (amd64 image only) | MIT OR Apache-2.0 |
| ffmpeg | tool or library | 9.0.2 | LGPL-2.1-or-later |
| glslang | tool or library | apt snapshot 20261110T230000Z | BSD-3-Clause |
| graphviz | tool or library | apt snapshot 20261110T230000Z | EPL-1.0 |
| hyperframes | tool or library | 0.8.206 | Apache-2.0 |
| imagecorruptions | tool or library | 1.1.2 | Apache-2.0 |
| inkjs | tool or library | 2.4.0 | MIT |
| leonardo-contrast-colors | tool or library | 1.1.0 | Apache-2.0 |
| gifsicle | tool or library | apt snapshot 20261110T230000Z | GPL-2.0-only |
| libmypaint | tool or library | apt snapshot 20261110T230000Z | ISC |
| librsvg | tool or library | apt snapshot 20261110T230000Z | LGPL-2.1-or-later |
| libvips | tool or library | apt snapshot 20261110T230000Z | LGPL-2.1-or-later |
| llvmlite | tool or library | 0.50.0 | BSD-2-Clause AND Apache-2.0 WITH LLVM-exception |
| lottie-web | tool or library | 5.13.0 | MIT |
| manim | tool or library | 0.22.1 | MIT |
| manimpango | tool or library | 0.7.1 | MIT |
| matplotlib | tool or library | 3.11.2 | LicenseRef-Matplotlib |
| cmasher, colorspacious | tool or library | 1.9.4, 1.1.2 | BSD-3-Clause, MIT |
| inworld-voice-isolation (its weights pulled on demand, Apache-2.0) | tool or library | 1.0.0 | Apache-2.0 |
| audioseal (its weights pulled on demand, MIT) | tool or library | 0.2.1 | MIT |
| Qiji font (qiji.ttf, 齊伋體) | font | 0.0.4 | OFL-1.1 |
| vpype (its own venv; its dependencies resolved under the pin time) | tool or library | 1.15.0 | MIT |
| boxes (boxes.py, its own venv, run only as a separate program) | tool or library | 1.2 (git 84e392b391) | GPL-3.0-or-later |
| gmsh (its own venv, run only as a separate program; amd64 image only) | tool or library | 4.15.2 | GPL-2.0-or-later |
| calculix-ccx (run only as a separate program) | tool or library | 2.21-1 | GPL-2.0-or-later |
| pysplishsplash (SPlisHSPlasH; amd64 image only) | tool or library | 3.0.0 | MIT |
| PyNiteFEA, prettytable, wcwidth | tool or library | 3.3.0, 3.19.0, 0.9.6 | MIT, BSD-3-Clause, MIT |
| mediapipe | tool or library | 1.2.0 | Apache-2.0 |
| mermaid-cli | tool or library | 12.2.0 | MIT |
| node | tool or library | 22.23.2 | MIT |
| numba | tool or library | 0.68.1 | BSD-2-Clause |
| numpy | tool or library | 2.5.4 | BSD-3-Clause |
| onnxruntime | tool or library | 1.31.1 | MIT |
| opencv-contrib-python | tool or library | 5.0.0.93 | Apache-2.0 |
| openvoice-lite (vendored OpenVoice code, built on VITS) | source | 74a1d147b17a8c3092dd5430504bd83ef6c7eb23 | MIT |
| nara-wpe (vendored nara_wpe/wpe.py, the command line left out) | source | 0.0.11 | MIT |
| rea-video (modified transitions.py and one function of motion.py) | source | 951275620a906f2aa16bd071af1c50aecc89be0d | Apache-2.0 |
| render-box-blender (Render Box's Blender scripts, fetched by the image build) | source | the commit in render/blender_files.json | GPL-3.0-or-later |
| osmnx | tool or library | 2.2.0 | MIT |
| kaplay | tool or library | 3001.0.19 | MIT |
| model-viewer | tool or library | 4.4.0 | Apache-2.0 |
| ntsc-rs (ntsc-rs-cli, a separate program) | tool or library | 0.9.7 | GPL-3.0-only |
| mypaint-brushes | data | apt snapshot 20261110T230000Z | CC0-1.0 |
| p5 | tool or library | 2.3.4 | LGPL-2.1-only |
| p5.brush | tool or library | 3.0.0 | MIT |
| satori | tool or library | 0.63.2 | MPL-2.0 |
| svg2roughjs | tool or library | 3.2.3 | MIT |
| tactile-js | tool or library | 1.0.0 | BSD-3-Clause |
| turf | tool or library | 7.4.0 | MIT |
| pillow | tool or library | 13.0.0 | HPND |
| py-dem-bones | tool or library | 0.13.1 | BSD-3-Clause |
| pycairo | tool or library | 1.29.2 | LGPL-2.1-only OR MPL-1.1 |
| python | tool or library | 3.12 (3.12.12 in the sandbox images, common.sh's RENDER_PYTHON) | PSF-2.0 |
| pyvista | tool or library | 0.49.3 | MIT |
| qrcode | tool or library | 8.2 | BSD-3-Clause |
| vtk | tool or library | 9.7.2 | BSD-3-Clause |
| LavaSR | tool or library | 33ac040 | Apache-2.0 |
| vocos (langtech-bsc matcha fork) | tool or library | 451e522 | MIT |
| LavaSR v2 weights (enhancer_v2, denoiser) | model weight | b98dc8b | Apache-2.0 |
| quarks.core | tool or library | 0.16.0 | MIT |
| rembg | tool or library | 2.0.87 | MIT |
| resvg | tool or library | 0.49.0 | Apache-2.0 OR MIT |
| style-dictionary | tool or library | 5.8.0 | Apache-2.0 |
| spectral_film_lut | tool or library | 0.18.14 | MIT |
| tesseract-ocr | tool or library | apt snapshot 20261110T230000Z | Apache-2.0 |
| texlive | tool or library | apt snapshot 20261110T230000Z | LPPL-1.3c |
| three | tool or library | 0.147.0 | MIT |
| three.meshline | tool or library | 2.0.0 | MIT |
| three-gpu-pathtracer | tool or library | 0.0.24 | MIT |
| three-mesh-bvh | tool or library | 0.9.8 | MIT |
| three.quarks | tool or library | 0.16.0 | MIT |
| torch | tool or library | 2.14.1+cpu | BSD-3-Clause |
| torchvision | tool or library | 0.29.1+cpu | BSD-3-Clause |
| transformers | tool or library | 5.22.2 | Apache-2.0 |
| typst | tool or library | 0.15.1 | Apache-2.0 |
| util-linux-setpriv | tool or library | apt snapshot 20261110T230000Z | GPL-2.0-or-later |
| uv | tool or library | 0.9.5 | MIT OR Apache-2.0 |
| vtk | tool or library | 9.7.2 | BSD-3-Clause |
| vtracer | tool or library | 0.6.15 | MIT |
| whisper.cpp | tool or library | v1.9.5 | MIT |
| whisper.cpp-server | tool or library | v1.9.5 | MIT |
| thorvg-python (bindings; ThorVG 1.0.4 library inside) | tool or library, light set | 1.1.3 | LGPL-2.1-only AND MIT |
| trimesh | tool or library, light set | 5.2.2 | MIT |
| openimageio | tool or library, light set | 3.2.2.0 | Apache-2.0 |
| opencolorio | tool or library, light set | 2.6.0 | BSD-3-Clause |
| colour-science | tool or library, light set | 0.4.7 | BSD-3-Clause |
| coacd | tool or library, light set | 1.0.14 | MIT |
| manifold3d | tool or library, light set | 3.5.5 | Apache-2.0 |
| rtree (libspatialindex inside) | tool or library, light set | 1.4.1 | MIT |
| scipy (in /opt/tools/gfx) | tool or library, light set | 1.18.1 | BSD-3-Clause |
| networkx | tool or library, light set | 3.7 | BSD-3-Clause |
| jsonschema | tool or library, light set | 4.26.0 | MIT |
| tomlkit | tool or library, light set | 0.15.3 | MIT |
| pyyaml (in /opt/tools/gfx) | tool or library, light set | 6.0.3 | MIT |
| scenedetect (PySceneDetect) | tool or library, light set | 0.7.3 | BSD-3-Clause |
| mido | tool or library, light set | 1.3.3 | MIT |
| pysubs2 | tool or library, light set | 1.9.1 | MIT |
| opentimelineio | tool or library, light set | 0.18.1 | Apache-2.0 |
| librosa | tool or library, light set | 1.0.1 | ISC |
| scikit-learn | tool or library, light set | 1.9.1 | BSD-3-Clause |
| soundfile (libsndfile inside) | tool or library, light set | 0.14.0 | BSD-3-Clause (libsndfile LGPL-2.1-or-later) |
| soxr (libsoxr inside) | tool or library, light set | 1.1.0 | LGPL-2.1-or-later |
| beat-this | tool or library, light set | 1.1.0 | MIT |
| torchaudio | tool or library, light set | 2.11.1+cpu | BSD-2-Clause |
| trackers | tool or library, light set | 2.7.1 | Apache-2.0 |
| supervision | tool or library, light set | 0.32.3 | MIT |
| gltf-transform (@gltf-transform/cli) | tool or library, light set | 4.5.1 | MIT |
| meshoptimizer | tool or library, light set | 1.2.0 | MIT |
| draco3dgltf | tool or library, light set | 1.5.9 | Apache-2.0 |
| gltf-validator | tool or library, light set | 2.0.0-dev.3.10 | Apache-2.0 |
| sharp | tool or library, light set | 0.35.5 | Apache-2.0 |
| sharp-libvips (@img/sharp-libvips-linux-x64 or -arm64) | tool or library, light set | 1.3.4 | LGPL-3.0-or-later |
| rhubarb (Rhubarb Lip Sync) | tool or library, light set | 1.14.0 (amd64 image only) | MIT |
| vmaf (libvmaf's static executable) | tool or library, light set | 3.2.1 | BSD-2-Clause-Patent |
| fluidsynth (command line only) | tool or library, light set | apt snapshot (measured 2.3.4-1build3) | LGPL-2.1-or-later AND GPL-3.0-or-later (FLAGGED) |
| musescore-general-soundfont | tool or library, light set | apt snapshot (measured 0.2.1-1) | MIT |
| pd (Pure Data vanilla, puredata-core only) | tool or library, light set | apt snapshot (0.55.2) | BSD-3-Clause |
| sfizz_render (sfizz 1.2.3, built in the image) | tool or library, light set | 1.2.3 | BSD-2-Clause AND BSD-3-Clause AND Apache-2.0 AND MIT AND BSL-1.0 AND Zlib AND WTFPL |
| vcsl-instruments (twelve VCSL instruments) | sample data, light set | v1.2.2-RC | CC0-1.0 |
| surgepy (Surge XT's Python binding, built in the image) | tool or library, light set | 1.3.4 | GPL-3.0-or-later |
| h5py | tool or library, light set | 3.16.0 | BSD-3-Clause |
| sadie-ii-d2-48k (SADIE II KEMAR HRIRs, SOFA) | data, light set | D2 48 kHz | Apache-2.0 |
| pyloudnorm | tool or library, wave two | 0.2.0 | MIT |
| uharfbuzz | tool or library, wave two | 0.57.0 | Apache-2.0 AND MIT-Modern-Variant |
| pretty-midi | tool or library, wave two | 0.2.11.post0 | MIT |
| silero-vad | tool or library, wave two | 6.3 | MIT |
| opencv-python-headless | tool or library, wave two | 5.0.0.93 | Apache-2.0 |
| rapidocr | tool or library, wave two | 3.10.0 | Apache-2.0 |
| python-doctr | tool or library, wave two | 1.2.0 | Apache-2.0 |
| pypdfium2 | tool or library, wave two | 5.15.2 | Apache-2.0 OR BSD-3-Clause |
| rfdetr | tool or library, wave two | 1.12.1 | Apache-2.0 |
| speechbrain | tool or library, wave two | 1.1.2 | Apache-2.0 |
| sentencepiece | tool or library, wave two | 0.2.3 | Apache-2.0 |
| onnx-asr | tool or library, wave two | 0.12.0 | MIT |
| video-depth-anything-code | tool or library, wave two | v1.3.1 | Apache-2.0 |
| rapier3d-compat | tool or library, wave two | 0.21.0 | Apache-2.0 |
| rapier2d-compat | tool or library, wave two | 0.21.0 | Apache-2.0 |
| jolt-physics | tool or library, wave two | 1.1.2 | MIT |
| animejs | tool or library, wave two | 4.5.0 | MIT |
| onnxruntime-web | tool or library, wave two | 1.31.1 | MIT |
| 3dmol | tool or library, wave two | 3.0.0 | BSD-3-Clause |
| pixi.js | tool or library, wave two | 8.23.0 | MIT AND ISC AND BSD-3-Clause |
| kaplay | tool or library, wave two | 3001.0.19 | MIT |
| phaser | tool or library, wave two | 4.2.1 | MIT |
| playcanvas | tool or library, wave two | 2.24.3 | MIT |
| three-0.187.0 | tool or library, wave two | 0.187.0 | MIT |
| three-mesh-bvh | tool or library, wave two | 0.10.0 | MIT |
| react-three-fiber | tool or library, wave two | 9.8.2 | MIT AND BSD-3-Clause |
| react-postprocessing | tool or library, wave two | 3.2.2 | MIT AND Zlib AND ISC AND BSD-3-Clause AND Apache-2.0 |
| postprocessing | tool or library, wave two | 6.39.6 | Zlib |
| theatre-core | tool or library, wave two | 0.7.2 | Apache-2.0 AND MIT |
| tone | tool or library, wave two | 15.1.22 | MIT AND 0BSD |
| bone-2d | tool or library, wave two | 1.7.0 @ 9e7ddb2f6e4fa4afae8427491c98197fea2e6312 | MIT |
| svgo | tool or library, wave two | 4.1.0 | MIT AND BSD-2-Clause AND ISC AND CC0-1.0 AND BlueOak-1.0.0 AND BSD-3-Clause |
| vex | tool or library, wave two | 0.1.0 @ 4f9d9c7ad01c8d617cb58786e1ee2de55b544178 | MIT AND MPL-2.0 |
| chirp | tool or library, wave two | 0.1.0 @ cf19067075c345f2c400edb4ba30c10c3ba01791 | MIT AND MPL-2.0 |
| resvg-js | tool or library, wave two | 2.6.2 | MPL-2.0 |
| godot | tool or library, wave two | 4.7.2-stable | MIT |
| xvfb | tool or library, wave two | apt, at least 2:21.1.12-1ubuntu1.9 (noble-updates; measured 2:21.1.12-1ubuntu1.9) | MIT AND X11 |
| assimp | tool or library, wave two | 5.3.1+ds-2build1 | BSD-3-Clause AND BSD-2-Clause AND BSL-1.0 AND MIT |
| shaka-packager | tool or library, wave two | 3.9.3 | BSD-3-Clause |
| mediainfo | tool or library, wave two | 26.10-1 | BSD-2-Clause AND Zlib |
| csound | tool or library, wave two | 1:6.18.1+dfsg-1ubuntu4 | LGPL-2.1-or-later |
| supercollider-scsynth | tool or library, wave two | 1:3.13.0+repack-1ubuntu3 | GPL-3.0-or-later (FLAGGED) |
| mlt | tool or library, wave two | 7.42.0 | LGPL-2.1-or-later AND GPL-2.0-or-later (FLAGGED) |
| imagemagick | tool or library, wave two | 7.1.2-36 | ImageMagick |
| gltfpack | tool or library, wave two | 1.3.0 | MIT |
| usd-core | tool or library, wave two | 26.11 | LicenseRef-TOST-1.0 |
| mve | tool or library, wave two | git bf2279f161ba962072ecac85224c15e82bc5f52e | BSD-3-Clause AND BSD-2-Clause |
| mvs-texturing | tool or library, wave two | git f3374298ac959cb5afe47a14e4d35d2ac7fbdbb1 | BSD-3-Clause AND BSD-2-Clause AND Zlib AND MPL-2.0 |
| libtbb12 | tool or library, wave two | apt snapshot (measured 2021.11.0-2ubuntu2) | Apache-2.0 |
| kiln | tool or library, wave two | git 48a65ab0b4bbfb956efb916e955be9d79c63b8a9 | MIT |
| open3d (open3d-cpu on amd64) | tool or library, light set | 0.20.0 | MIT |
| scikit-image | tool or library, light set | 0.26.0 | BSD-3-Clause |
| openexr | tool or library, light set | 3.5.5 | BSD-3-Clause |
| plotly | tool or library, light set | 7.2.0 | MIT |
| dash | tool or library, light set | 4.5.2 | MIT |
| face_landmarker.task | model weight | float16/1 | Apache-2.0 (as a community mirror's card declares it; see below) |
| mpfb (MPFB2, the MakeHuman add-on for Blender) | Blender add-on, human.build | 2.0.18 | GPL-3.0-or-later |
| molnodes (Molecular Nodes, with the wheels it ships) | Blender extension, blender.render's molecules | 520.3.0 | GPL-3.0-or-later |
| makehuman-system-assets (MakeHuman skins, eyes, hair, clothes, proxies) | asset pack, human.build | cc0 | CC0-1.0 |
| faceunits01 (MakeHuman's 52 ARKit face unit targets) | asset pack, human.build | 1 | CC0-1.0 |
| motion-library-ual1, motion-library-ual2 (Quaternius's Universal Animation Library 1 and 2, Standard) | motion clips, motion.match | standard | CC0-1.0 |
| motion-library (those clips and 149 CMU Graphics Lab motion-capture takes, retargeted) | motion library, motion.match | 1 | CC0-1.0 AND LicenseRef-CMU-Mocap |
| ggml-small.bin | model weight | 5359861c739e955e79d9a303bcbc70fb988958b1 | MIT |
| rembg-u2net | model weight | v0.0.0 | Apache-2.0 |
| rembg-isnet-general-use | model weight | v0.0.0 | Apache-2.0 |
| birefnet-general | model weight | epoch_244 | MIT |
| birefnet-general-lite | model weight | epoch_232 | MIT |
| sam2.1-hiera-small | model weight | ee5bba1d82bb8749febdf90f45e84b687142ba03 | Apache-2.0 |
| grounding-dino-tiny | model weight | a2bb814dd30d776dcf7e30523b00659f4f141c71 | Apache-2.0 |
| sea-raft-m-spring (MemorySlices/Tartan-C-T-TSKH-spring540x960-M) | model weight | eb97ef34ba5d856c3fa2cdcd073150c057ac8b69 | BSD-3-Clause |
| openvoice-v2-converter | model weight | fd981100305a0e4291f93a9ad169c6d9f7bed54a | MIT (as the model card declares it; see below) |
| pose_landmarker_lite.task | model weight, light set | float16/1 | Apache-2.0 (Google's model card) |
| pose_landmarker_full.task | model weight, light set | float16/1 | Apache-2.0 (Google's model card) |
| hand_landmarker.task | model weight, light set | float16/1 | Apache-2.0 (Google's model card) |
| depth-anything-v2-small | model weight, light set | 5426e4f0f36572d16453bbda7a8389317b1bef99 | Apache-2.0 |
| yunet-2023mar (OpenCV Zoo YuNet) | model weight, light set | 3cc26e7f1014a5ee5d74a42acee58bafc9d0a310 | MIT |
| sface-2021dec (OpenCV Zoo SFace) | model weight, light set | 3d7082438a6e4551e840c9b2bb60b71e8da4b524 | Apache-2.0 |
| beat_this-final0 | model weight, light set | 1.1.0 | MIT (see below) |
| beat_this-small0 | model weight, light set | 1.1.0 | MIT (see below) |
| vittrack-2023sep | model weight, wave two | 868e4c941984c6363594ec34ee1c3ba0b75378a3 | Apache-2.0 |
| lama-fp32 | model weight, wave two | c3c0c9e468934d62e79c329e35d82dd09ff8c444 | Apache-2.0 |
| ch_PP-OCRv5_det_mobile | model weight, wave two | rapidocr-v3.10.0 | Apache-2.0 |
| ch_PP-OCRv5_rec_mobile | model weight, wave two | rapidocr-v3.10.0 | Apache-2.0 |
| en_PP-OCRv5_rec_mobile | model weight, wave two | rapidocr-v3.10.0 | Apache-2.0 |
| doctr-fast_base | model weight, wave two | v0.8.1 | Apache-2.0 |
| doctr-db_mobilenet_v3_large | model weight, wave two | v0.8.1 | Apache-2.0 |
| doctr-crnn_vgg16_bn | model weight, wave two | v0.12.0 | Apache-2.0 |
| doctr-crnn_mobilenet_v3_small_pt | model weight, wave two | v0.3.1 | Apache-2.0 |
| rf-detr-small | model weight, wave two | rfdetr-1.12.1 | Apache-2.0 |
| rf-detr-seg-small | model weight, wave two | rfdetr-1.12.1 | Apache-2.0 |
| video-depth-anything-small | model weight, wave two | 256875362cff76724b920335dfb4b29dd611f66e | Apache-2.0 |
| spkrec-ecapa-voxceleb | model weight, wave two | 0f99f2d0ebe89ac095bcc5903c4dd8f72b367286 | Apache-2.0 |
| parakeet-tdt-0.6b-v3-int8 | model weight, wave two | 96a516af41686ac16739edcdf3f3292d8cab5789 | CC-BY-4.0 (FLAGGED) |

This repository holds no font file. The image's fonts arrive with Ubuntu 24.04's packages, installed by your own build, each
with its copyright file at `/usr/share/doc/<package>/copyright`. Their licences, as those files state them (read on 4
December 2026): fonts-dejavu-core, the Bitstream Vera Fonts licence (DejaVu's changes are public domain); fonts-liberation,
fonts-noto-core and fonts-noto-cjk, SIL Open Font License 1.1; fonts-noto-color-emoji, SIL Open Font License 1.1 for the
font and Apache-2.0 for the rest of its source; fonts-inter, SIL Open Font License 1.1 and Apache-2.0; fonts-league-spartan (League Spartan 2.210, The League of Moveable Type) and fonts-junicode (Junicode 2.204, Peter S. Baker), SIL Open Font License 1.1 (read 14 December 2026). The recipe does not
check that the copyright files stay in the image.

Blender (GPL-3.0-or-later) is not in the image: `/opt/render/blender.sh enable-blender` downloads it from the Blender Foundation into your data volume, at your request.
On linux/arm64, where blender.org publishes no build, the same command installs Ubuntu's `blender` package (4.0.2) instead,
and with it Ubuntu's FFmpeg 6.1.1 libraries, which Ubuntu builds with `--enable-gpl`, x264 and x265.

Outside the image, `render setup` installs Manim (`python.manim`) with PyPI's `av` 19.0.2 wheel, which bundles its own
FFmpeg linked with libx264 and libx265 (GPL-2.0-or-later); setup's question for Manim says so before it downloads. The
image builds `av` from source against its own LGPL FFmpeg instead, so the `av` row above is that build.

The `opencv-contrib-python` wheel bundles its own builds of FFmpeg (LGPL) and Qt (LGPL); its licence files are inside the installed package.
FFmpeg is built from source as an LGPL-2.1-or-later shared build with no GPL filters and no H.264 or HEVC encoder. It links, as shared
libraries from the distribution, libvpx, SVT-AV1, dav1d, Opus, Vorbis, LAME, libwebp, zimg, libsoxr, libass, FreeType, FriBidi,
HarfBuzz and Fontconfig; they have no row in the table or the manifest, and their terms are the distribution packages' own copyright
files (open). A second build, `ffmpeg-openh264`, links FFmpeg's libopenh264 wrapper and runs only after you run `enable-openh264`,
which downloads Cisco's own binary into your data volume (BSD-2-Clause, with Cisco's MPEG LA patent grant for that binary;
https://www.openh264.org/BINARY_LICENSE.txt). OpenH264 Video Codec provided by Cisco Systems, Inc.

## Components added for the identity ops

Each entry gives what is redistributed, the source and revision, the licence, where the licence text ships, and what is open.

- **deep-filter** (DeepFilterNet's command line tool, with the DeepFilterNet 3 model embedded in the executable). Redistributed:
  the unmodified release executable `deep-filter-0.5.6-x86_64-unknown-linux-musl` (36417296 bytes, sha256
  `70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da`) from https://github.com/Rikorose/DeepFilterNet, tag
  v0.5.6, in the amd64 image only. Licence: MIT OR Apache-2.0 (the tag's `LICENSE-MIT`, Copyright (c) 2021 Hendrik
  Schröter, and `LICENSE-APACHE`). The tag's README licenses "all code in this repository" under those two; the model weights
  are named in that sentence only by a later commit on the repository's main branch (7b14b89, not part of the tag), so the
  weights' dual licence rests on the maintainer's later statement, not on the tagged tree. Both texts and a short provenance
  note ship at `/opt/tools/share/licenses/deep-filter/` (`LICENSE-MIT`, `LICENSE-APACHE`, `NOTICE.txt`), from
  `images/licenses/deep-filter/`. Open: the licence texts of the Rust crates statically linked into the executable are not
  shipped, and the release lists no bill of materials or checksums (only the executable's own sha256 is pinned, in
  `images/render_cpu.sh`).
- **OpenVoice V2 tone colour converter** (`checkpoint.pth` and `config.json`). Redistributed: the two weight files, unmodified,
  from https://huggingface.co/myshell-ai/OpenVoiceV2 at revision fd981100305a0e4291f93a9ad169c6d9f7bed54a, installed at
  `/opt/tools/models/openvoice-v2-converter/`. Licence: MIT, because the model repository's card (on its main branch,
  revision f36e7edfe1684461a8343844af60babc2efbb727) declares `license: mit`; the pinned revision has no card at all, so the
  declaration is from a later revision. The OpenVoice code repository's README says the same. The MIT text (Copyright 2024
  MyShell.ai, from the OpenVoice repository's `LICENSE`) and a statement of exactly this ship beside the weights as `LICENSE`
  and `LICENSE-STATEMENT.txt`, from `images/licenses/openvoice-v2/`. Open: neither repository states what terms apply to the
  training data.
- **OpenVoice and VITS code** (`worker/openvoice_lite/`: `models.py`, `modules.py`, `commons.py`, `mel_processing.py`). Redistributed:
  source, vendored from https://github.com/myshell-ai/OpenVoice at commit 74a1d147b17a8c3092dd5430504bd83ef6c7eb23 (MIT,
  Copyright 2024 MyShell.ai), which is built on https://github.com/jaywalnut310/vits (MIT, Copyright (c) 2021 Jaehyeon Kim). Both
  texts are the upstream files byte for byte and ship beside the code, in the engine folder and so in the image at
  `/opt/render/render/worker/openvoice_lite/LICENSE` and `LICENSE-VITS`.
- **face_landmarker.task** (MediaPipe Face Landmarker bundle, float16/1, 3758596 bytes, sha256
  `64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff`). Redistributed: the bundle, unmodified, from
  https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task. Google's
  documentation page for the task states no licence for the bundle (it states Creative Commons Attribution 4.0 for the page and
  Apache 2.0 for code samples). The Apache-2.0 declaration comes from the card of a community mirror,
  https://huggingface.co/litert-community/MediaPipe-FaceLandmarker (`license: apache-2.0`, which says Google's bundled model-card
  PDFs state it); that card lists the same size and sha256 as this recipe pins. Open: the card's claim has not been checked against Google's own PDFs, and no licence text
  ships beside this weight.

Open items for the weights and libraries as a whole: no licence text is installed beside the SAM 2.1, Grounding DINO, rembg,
BiRefNet, Whisper or Face Landmarker weights, and the page libraries (lottie-web, p5, p5.brush, d3, babylonjs) are installed as single
minified files without their package's licence file.

## Components added as the light set

The light set is a group of supporting tools in the image for scripts run by `sandbox.run`, with no engine operation of
their own. Each is pinned in `images/render_cpu.sh` (versions, and the bytes and sha256 of every downloaded file), and
the image build runs one small real task with each and fails if it does not work. Each entry gives what is
redistributed, the licence, where the licence text ships, and what is open.

- **ThorVG Python bindings** (thorvg-python 1.1.3, in the graphics venv `/opt/tools/gfx`). The bindings are LGPL-2.1
  (the wheel's own licence file, inside the installed package). They load the ThorVG 1.0.4 library bundled in the
  wheel, `libthorvg-1.so`, at run time with ctypes: dynamically, as a separate replaceable file. ThorVG is MIT; its
  licence text and a note ship at `/opt/tools/share/licenses/thorvg/`.
- **Python libraries** (`/opt/tools/gfx`: trimesh, OpenImageIO, OpenColorIO, colour-science, and for `mesh.collision` and schema
  work CoACD, manifold3d, Rtree, SciPy, NetworkX, jsonschema with its dependencies, tomlkit and PyYAML; `/opt/tools/venv`:
  PySceneDetect with click, platformdirs and tqdm, mido, pysubs2, OpenTimelineIO, Roboflow trackers and supervision
  with their dependencies; `/opt/tools/ml`: librosa with scikit-learn, soundfile, soxr and their dependencies,
  beat_this with torchaudio, einops and rotary-embedding-torch). Every version is in the manifest's notes. Each package's
  licence files are in its `.dist-info` folder in the venv. soundfile's wheel bundles libsndfile (LGPL-2.1-or-later)
  as a separate shared library; soxr's extension module contains libsoxr (LGPL-2.1-or-later); the OpenImageIO wheel
  links its image libraries statically (all permissive by its build recipes; the build fails on FFmpeg, libheif,
  LibRaw, x264 or x265 in it and records its library list at `/opt/tools/share/licenses/openimageio/`), but carries only
  its own licence files, so those libraries' licence texts are not yet shipped. The OpenColorIO wheel's static
  dependencies have not been inventoried.
  supervision is installed without PyAV, because PyPI's `av` wheel bundles an FFmpeg with x264.
- **glTF Transform** 4.5.1 and its npm tree (157 packages, listed with their declared licences in
  `images/open/gltf-transform-tree.txt`), in `/opt/tools/gltf`. sharp's libvips (`@img/sharp-libvips-linux-*`, LGPL-3.0-or-later)
  is a separate shared library that sharp loads at run time. npm's `@img/sharp-wasm32` (libvips compiled statically into
  WebAssembly) is deleted at build time and the build fails if it remains. Every package keeps its own licence file in its folder; a
  note ships at `/opt/tools/share/licenses/gltf-transform/`.
- **MPFB2** 2.0.18 and the **MakeHuman CC0 assets** with the **faceunits01** targets, in `/opt/tools/mpfb`: MPFB2's code
  is GPL-3.0-or-later and runs only inside the image's Blender, for `human.build`; the assets are CC0-1.0. Sources, sizes
  and hashes are in [`render/images/licenses/mpfb/NOTICE.txt`](render/images/licenses/mpfb/NOTICE.txt), which the image
  puts at `/opt/tools/mpfb/NOTICE.txt`.
- **Molecular Nodes** 520.3.0, in `/opt/tools/molnodes`: GPL-3.0-or-later, runs only inside the image's Blender, for
  `blender.render`'s `molecules`, with the Python wheels its release ships (biotite, MDAnalysis, SciPy, pandas and
  others, each with its licence in its `.dist-info`). Source, size and hash are in
  [`render/images/licenses/molnodes/NOTICE.txt`](render/images/licenses/molnodes/NOTICE.txt), which the image puts at
  `/opt/tools/molnodes/NOTICE.txt`.
- **The motion library** in `/opt/tools/motion`, for `motion.match` and `motion.retarget`'s strips: Quaternius's
  Universal Animation Library 1 and 2 (CC0-1.0) and 149 takes from the CMU Graphics Lab Motion Capture Database (its
  terms allow any use, ask for credit, and ask that the data not be resold), retargeted at bake time into one
  `library.npz`. Every source file is pinned by size and SHA-256 in
  [`render/images/motion_library.json`](render/images/motion_library.json); the notice with the credit is
  [`render/images/licenses/motion-library/NOTICE.txt`](render/images/licenses/motion-library/NOTICE.txt), which the
  image puts at `/opt/tools/motion/NOTICE.txt`.
- **Rhubarb Lip Sync** 1.14.0, amd64 image only (no Linux arm64 release asset): the unmodified release tree in
  `/opt/tools/rhubarb`, with the release's `LICENSE.md` (MIT, and the permissive licences of its bundled CMU Sphinx
  models, PocketSphinx, sphinxbase, Boost, Flite and the rest) and a note.
- **vmaf** (libvmaf 3.2.1's static executable): BSD-2-Clause-Patent, text and note at
  `/opt/tools/share/licenses/vmaf/`.
- **FluidSynth** (Ubuntu's package; LGPL-2.1-or-later AND GPL-3.0-or-later as shipped), **flagged**: its library links GNU
  readline (libreadline8t64, GPL-3.0-or-later), so the program as linked is under GPL-3.0, and it depends on
  distribution libraries whose copyright files name GPL parts. It is in the image only as the separate program
  `/usr/bin/fluidsynth`. No Python binding (pyfluidsynth, pretty_midi) is installed, and the build fails if any module under
  `/opt/tools` or `/opt/render` names libfluidsynth. Note at `/opt/tools/share/licenses/fluidsynth/`.
- **MuseScore General SoundFont** (Ubuntu's `musescore-general-soundfont`, MIT, parts public domain or CC0, per its copyright
  file): `/usr/share/sounds/sf3/MuseScore_General_Full.sf3`. TimGM6mb (GPL-2.0) is never installed; the build checks.
- **Pure Data** vanilla (Ubuntu's `puredata-core` alone, BSD-3-Clause; never the `puredata` metapackage with its GUI):
  `/usr/bin/puredata`, run by sound.patch as its own process. Note at `/opt/tools/share/licenses/puredata/`.
- **sfizz** 1.2.3's `sfizz_render`, built in the image from the pinned release tarball (BSD-2-Clause; its bundled code is
  Apache-2.0, MIT, BSL-1.0, BSD-3-Clause, Zlib and WTFPL, each text copied from the tarball). The wavpack xmms plugin in
  the tarball (GPL-2.0) is not built. Note and texts at `/opt/tools/share/licenses/sfizz/`.
- **VCSL** (Versilian Community Sample Library, CC0-1.0) at commit `b6e6ac82`: twelve instruments, 159 MB, every file by
  size and sha256 (`render/images/licenses/vcsl/FILES.tsv`), at `/opt/tools/instruments/<name>/<name>.sfz` with the note
  and the repository's README.
- **Surge XT** 1.3.4's Python binding `surgepy`, built in the image from tag `release_xt_1.3.4` (commit `f7b97c68`) with
  its submodules (GPL-3.0-or-later; JUCE 7.0.12's ISC and GPL-3.0 modules, never AGPL; MIT, BSD and 0BSD libraries).
  Run only as its own program by `music.render`'s `surge:` input. Note and texts at `/opt/tools/surge/licenses/`.
- **SADIE II** KEMAR (D2) 48 kHz HRIRs (University of York, Apache-2.0, Zenodo record 12092466), the one SOFA member
  of the pinned zip, by size and sha256, at `/opt/tools/hrtf/sadie_d2_48k.sofa` with its note and licence text; read
  by `sound.spatial` through h5py 3.16.0 (BSD-3-Clause).
- **MediaPipe pose (lite, full) and hand landmarker bundles**: unmodified, from Google's model storage. Apache-2.0, as
  Google's own model cards state ("Model Card BlazePose GHUM 3D" and "Model Card Hand Tracking (Lite/Full) with Fairness
  Oct 2021", both on https://storage.googleapis.com/mediapipe-assets/). Open: the cards name the models, not the exact
  `.task` revision. Apache-2.0 text and note at `/opt/tools/share/licenses/mediapipe-models/`.
- **Depth Anything V2 Small** (https://huggingface.co/depth-anything/Depth-Anything-V2-Small-hf at revision
  5426e4f0f36572d16453bbda7a8389317b1bef99): Apache-2.0 by its card and the upstream README, which puts Base, Large and Giant
  under CC-BY-NC-4.0; only Small is in the image. Text and note in `/opt/tools/models/depth-anything-v2-small/`.
- **OpenCV Zoo YuNet and SFace** (ONNX, from the opencv Hugging Face repositories at pinned revisions, the same bytes as
  opencv_zoo's objects): YuNet MIT, SFace Apache-2.0, by each model folder's LICENSE and README in
  https://github.com/opencv/opencv_zoo. Each LICENSE is fetched at the weight's own revision, checked by size and sha256,
  and installed beside the weight; it is not copied into this repository, because the YuNet text carries its author's
  contact address.
- **beat_this checkpoints** final0 and small0, from the address beat_this 1.1.0 itself names: MIT. The repository's LICENSE at
  tag v1.1.0 is MIT, and its README says code and published weights are MIT from commit b95c8ab0c5, later than the tag.
  Open: the same README says some training files are copyrighted or under limited Creative Commons licences and leaves that
  assessment to the user. madmom (non-commercial) is not installed. Text and note in `/opt/tools/models/beat_this/`.

Open for the light set as a whole: no training-data terms are stated for Depth Anything V2 Small, YuNet or SFace, and the
licence texts of the libraries statically linked into the vmaf and rhubarb executables are only those their releases ship.

## Components added in wave two

Wave two (`RENDER_WAVE2=1`, the open image only) is a second group of supporting tools for scripts run by
`sandbox.run`, with no engine operation of their own. Each group is pinned in its include file under
`images/open/wave2/` at what the 27 November 2026 measurement installed on amd64 and arm64 (versions, and the bytes and
sha256 of every download, or the commit a git fetch must reach), and the image build runs one small offline task with
each tool and fails if it does not work. The rows above give each licence; every row's note in the manifest says what
is redistributed and where its licence texts ship. Notes written for this release ship from `images/licenses/<name>/`
beside each tool.

GPL programs, each **flagged**, are in the image only as separately invoked programs; nothing links or loads them into
another process:

- **SuperCollider `scsynth`** (Ubuntu's `supercollider-server`, GPL-3.0-or-later), run non-real-time from an OSC
  score. It is linked with GPL libraries (FFTW, zita) and pulls JACK (jackd2, a GPL-2.0-or-later server program,
  installed as a package dependency but never started). Note at
  `/opt/tools/share/licenses/supercollider-scsynth/`.
- **MLT's `melt`** (GPL-2.0-or-later). MLT 7.42.0 is built with `GPL=OFF` and `GPL3=OFF` against the image's LGPL FFmpeg;
  `libmlt` and `libmlt++` are LGPL-2.1-or-later. The build fails if an MLT or ImageMagick library names libjbig,
  libfftw3, libreadline, libx264, libx265 or libfluidsynth. Texts at `/opt/tools/mlt/share/licenses/mlt/`.

Weak copyleft parts, shipped unmodified with their licence texts: Csound (LGPL-2.1-or-later, Ubuntu's package),
`@resvg/resvg-js` 2.6.2 (MPL-2.0, in Vex, Chirp and Kiln), Eigen headers compiled into texrecon (MPL-2.0).

Other points:

- **Parakeet TDT 0.6B v3** weights are CC-BY-4.0, **flagged for attribution**: NVIDIA's model, as the int8 ONNX export in the istupakov/parakeet-tdt-0.6b-v3-onnx repository at a pinned revision. Its
  attribution note ships at `/opt/tools/models/parakeet-tdt-0.6b-v3/`.
- **Real2Sim** (the light set's rows in `render_cpu.sh`, so in the open and hosted images): Open3D, scikit-image and OpenEXR in the tool venv, with
  Plotly and Dash only because Open3D imports them at package import, and their own requirements (each listed in the
  note at `/opt/tools/share/licenses/real2sim/`, all permissive). The X-ray, priority queue, frame proposer and pose and
  light solvers of `measure.xray` and `real2sim.*` are adapted from AHa-3D (Apache-2.0, Copyright 2026 Congrong Xu);
  no code of it is copied.
- **OpenUSD** (`usd-core` 26.11) is under the Tomorrow Open Source Technology License 1.0 (Apache-2.0 with its trademark
  section changed), recorded as `LicenseRef-TOST-1.0`; the wheel carries its `LICENSE.txt`.
- **ImageMagick** 7.1.2-36 is built without Ghostscript (AGPL), LibRaw, X or its JBIG coder; its `policy.xml`
  refuses PostScript, PDF, URLs and every delegate. The build-only packages its build adds are purged afterwards.
  **Flagged:** no wave-two file links JBIG-KIT (GPL-2.0-or-later) directly, but Ubuntu's libtiff6 depends on libjbig0,
  so ImageMagick's TIFF coder, MVE and texrecon load it indirectly through libtiff, as the base image's libvips already
  does. That is GPL code in another process; the policy decision on it is open.
- **Shaka Packager**'s binary links its third-party libraries statically; their licence files, at the submodule commits
  tag v3.9.3 pins, are fetched by size and sha256 at build time into `/opt/tools/share/licenses/shaka-packager/`.
- **pretty_midi**'s bundled TimGM6mb SoundFont (GPL-2.0) is deleted at build time and the build checks it is gone.
  Video Depth Anything's `easydict` import (LGPL-3.0) is replaced by a five-line MIT stand-in. RF-DETR's PML-licensed
  sizes (`rfdetr[plus]`) and Theatre.js's AGPL editor (`@theatre/studio`) are never installed, and the build checks both.
- **Godot**'s `COPYRIGHT.txt` (every component compiled into the engine, all permissive or MPL-2.0) is fetched at the
  release tag by its size and sha256 at build time and installed beside the executable.
- **Browser libraries** in `/opt/tools/vendor/` are only the bundles a page loads, each copied by its listed sha256; each
  folder holds a `THIRD-PARTY-LICENSES.txt` made from the npm tree it came from.
- Left out on licence grounds: faustwasm (AGPL-3.0-only Faust library code), dragonbones-pixijs (licence not confirmed
  from a primary source), KTX-Software (Ericsson's non-open-source ETC decoder), auto-editor (x264 and x265 compiled in),
  and skia-canvas until a licence check (its native module statically holds Skia and the libraries Skia builds in, and
  the package ships neither a list of them nor their notices).

Open for wave two: no training-data terms are stated for VitTrack, LaMa (Places2), PP-OCRv5, docTR, RF-DETR, Video Depth
Anything Small, ECAPA (VoxCeleb) or Parakeet; the licence texts of the Rust crates statically linked into resvg-js's
native module are not yet shipped; libjbig0 is loaded through libtiff6 (flagged above); and the corresponding source for
the LGPL and MPL parts (libmlt, GEOS in shapely, the OpenCV wheel's FFmpeg, libmms0, libheif, Eigen, resvg-js, Godot's
MPL files) is part of the open distribution preparation below.

## Components added for measure.text_match

The hosted image's ML set (`render/images/render_ml.sh`) adds these to the ML interpreter, `/opt/tools/ml`, by the
hashes in `render/images/ml/pe-core.txt` and `render/images/ml/models.txt`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| open-clip-torch | tool or library, hosted ML set | 4.2.2 | MIT |
| timm | tool or library, hosted ML set | 1.0.31 | Apache-2.0 |
| ftfy | tool or library, hosted ML set | 6.3.1 | Apache-2.0 |
| wcwidth | tool or library, hosted ML set | 0.9.6 | MIT |
| tiktoken | tool or library, hosted ML set | 0.14.0 | MIT |
| pe-core-s16-384 (Meta Perception Encoder Core S16-384, open_clip form) | model weight, hosted ML set | 3249a38eb1c432ec19231c6fe1774acb6a4e4efe | Apache-2.0 |

PE-Core's licence is declared by its model card (https://huggingface.co/timm/PE-Core-S-16-384, and Meta's
https://huggingface.co/facebook/PE-Core-S16-384); the card goes beside the weights as `README.md`.

## Components added on 8 December 2026

The image recipe (`render/images/render_cpu.sh`, which the Docker image builds) adds these for the physics and CAD
operations; each is recorded with its declared licence by `render_record_pip`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| mujoco (MuJoCo C and its Python binding, `physics.run`, `physics.measure`, `physics.fit`) | tool or library | 4.1.0 | Apache-2.0 |
| build123d (`cad.build`, amd64 images only) | tool or library | 0.14.0 | Apache-2.0 |
| cadquery-ocp-novtk (OCP, Python bindings to Open CASCADE Technology) | tool or library | 8.0.1.1.0 | Apache-2.0 AND LGPL-2.1-only WITH OCCT-exception-1.0 |
| f3d (`model.preview`, amd64 images only) | tool or library | 4.0.1 | BSD-3-Clause |

F3D's wheel bundles VTK (BSD-3-Clause) and its own LGPL FFmpeg built with OpenH264 as its only H.264 encoder; their
licence files are inside the installed package. F3D has no Linux arm64 wheel, so an arm64 image carries no CAD
interpreter and lists `cad.build` and `model.preview` unavailable.

The hosted service's GPU image (`render/images/render_gpu.sh`, by the hashes in `render/images/gpu/sim.txt` and
`openmm.txt`) adds these for `physics.batch`, `hair.batch`, `particles.batch` and `chem.batch`. The Docker image does
not carry them, so there those operations are unavailable:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| warp-lang (NVIDIA Warp) | tool or library, hosted GPU set | 1.20.0 | Apache-2.0 |
| mujoco-warp, mujoco-mjx, mujoco-core | tool or library, hosted GPU set | 4.1.0 | Apache-2.0 |
| jax, jaxlib, jax-cuda13-plugin, jax-cuda13-pjrt | tool or library, hosted GPU set | 0.12.1 | Apache-2.0 |
| openmm, openmm-cuda-13 | tool or library, hosted GPU set | 8.6.1 | MIT AND LGPL-3.0-or-later |
| NVIDIA CUDA runtime wheels (`nvidia-*`) | tool or library, hosted GPU set | as pinned | LicenseRef-NVIDIA-Software-License |

The NVIDIA CUDA wheels come under NVIDIA's own licences, which is why they are in the hosted image only.
The hosted GPU recipe also pins Newton 1.8.0 (Apache-2.0) for the MPM engine in `particles.batch` and the
MACE-MPA-0 medium weights (MIT) for `chem.batch`. See `render/images/gpu/sim.txt` and `render/images/gpu/weights.txt`.
The separate MACE interpreter uses mace-torch 0.3.17 and TorchSim 0.7.0. Its dependency lock
`render/images/gpu/mace.txt` records additional licences including LGPL for ASE and matscipy and
GPL-2.0-or-later for python-hostlist. Check the selected worker's capabilities before relying on either engine.

Surge XT's Python binding (`surgepy` 1.3.4, GPL-3.0-or-later, built from `release_xt_1.3.4` with its submodules,
including JUCE 7.0.12's ISC and GPL-3.0 modules) plays `music.render`'s `surge:` input and runs only as its own program;
its licence texts are in `/opt/tools/surge/licenses`. The SADIE II KEMAR (D2) 48 kHz HRIR set (Apache-2.0, University
of York, Zenodo record 12092466) is `sound.spatial`'s `hrtf: sadie_kemar`, read with h5py 3.16.0 (BSD-3-Clause). One
part an operation names is not in any image yet: NVIDIA's FLIP (`measure.visual`'s `flip` lane, which reports
`not_measured` without it).

## Components added for image.geometry and image.lift_to_splat

The hosted image's ML set (`render/images/render_ml.sh`) adds Depth Anything 3 Base and Metric Video Depth Anything
Small for `image.geometry`, their code from pinned GitHub archives (checked by sha256) and their weights by the bytes and
sha256 in `render/images/ml/models.txt`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| Depth Anything 3 (ByteDance-Seed/Depth-Anything-3; its DINOv2 code inside) | tool or library, hosted ML set | 3d835ec1a5802d64a8b8b15f817a1ab54809bfe4 | Apache-2.0 |
| Video Depth Anything (DepthAnything/Video-Depth-Anything) | tool or library, hosted ML set | 4f5ae23172ba60fd7bc11ef671cca678842c7072 | Apache-2.0 |
| addict | tool or library, hosted ML set | 2.4.0 | MIT |
| da3-base (Depth Anything 3 Base) | model weight, hosted ML set | f4a6c9b3c95e41c82048423d3493a81ec3fa810e | Apache-2.0 |
| metric-vda-small (Metric Video Depth Anything Small) | model weight, hosted ML set | 273d090f2ce17df50c2872d82c8322c45da5b4dd | Apache-2.0 |

Both model cards (https://huggingface.co/depth-anything/DA3-BASE,
https://huggingface.co/depth-anything/Metric-Video-Depth-Anything-Small) declare `license: apache-2.0` today and at the
pinned revisions (read 14 Dec 2026); the code's licences are its repositories' LICENSE files, which stay in
`/opt/tools/da3/da3` and `/opt/tools/da3/vda`. MoGe-2, which `image.geometry` used until 14 Dec 2026, was removed: its
weights' card was changed to CC BY-NC-SA 4.0 on 11 Dec 2026.

`image.lift_to_splat` (`render/worker/ml_media.py`, `rgbd_to_splats`) is ported from `convert_rgbd_to_gs` in WorldGen
(https://github.com/ZiYang-xie/WorldGen, `src/worldgen/utils/splat_utils.py`, revision
7ce7b2767fdf31e2727b69a2e61e2e950e3a017f), Copyright its authors, under the Apache License 2.0. The port is changed from
the source: it lifts a perspective picture where the source lifts an equirectangular one, it is written in NumPy, it
stores the opacity as a logit and it turns the points into a z-up frame. The function's docstring says so beside the
code.

## Components added for measure.audio_match

The hosted image's ML set (`render/images/render_ml.sh`) adds LAION's CLAP for `measure.audio_match`. Its tokenizer and
configuration files come by the bytes and sha256 in `render/images/ml/models.txt`; its published fp32 weights are
checked by sha256, reduced to the fp16 tensors the model loads, and checked again by the fp16 file's sha256:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| clap-general-fp16 (LAION CLAP larger_clap_general, stripped to fp16) | model weight, hosted ML set | ada0c23a36c4e8582805bb38fec3905903f18b41 | Apache-2.0 |

CLAP's licence is declared by its model card (https://huggingface.co/laion/larger_clap_general); LAION-CLAP's own code
and checkpoints (https://github.com/LAION-AI/CLAP) are CC0-1.0. The fp16 file is a change of the published weights:
the same tensors, each floating-point one cast to half precision.

## Components added for video.portrait_animate

The hosted image's ML set adds LivePortrait for `video.portrait_animate`, its code from a pinned GitHub archive (checked
by sha256) and its human weights by the bytes and sha256 in `render/images/ml/models.txt`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| LivePortrait (KlingTeam/LivePortrait), its human code | tool or library, hosted ML set | 9b294b3d0536135442ea73cb01e6cb3ca7029dd3 | MIT |
| liveportrait (its human weights and 203-point landmark model, six files) | model weight, hosted ML set | 82a4fa6735ca58432b6ce39301b4b9ee066dea47 | MIT |

The weights' licence is declared by their model card (https://huggingface.co/KlingTeam/LivePortrait) and the code's by
its repository's LICENSE, which stays in `/opt/tools/liveportrait`. The repository also carries InsightFace's code and
points at InsightFace's face models, which are for non-commercial research only, and X-Pose for its animal mode; the
image fetches neither model, and `render_ml.sh` removes that code and every file that imports it. Faces are found with
OpenCV Zoo's YuNet (MIT) instead, already in the image, and the op's identity check reads SFace (Apache-2.0).

The ML set's own check drives a synthetic face that the bake makes with the image's own `human.build` and
`blender.render` (`render/images/ml/portrait_cast.json` and `portrait_face.py`) from the MakeHuman system assets
(CC0-1.0); it shows no real person.

## Components added for video.mocap

The hosted image's ML set (`render/images/render_ml.sh`) adds MoCapAnything V2 for `video.mocap`, its code from a pinned
GitHub archive (checked by sha256; only `models/`, `utils/`, `examples/custom_rig/inference.yaml` and `LICENSE` are
kept) and its weights by the bytes and sha256 in `render/images/ml/models.txt`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| MoCapAnything (phongdaot/MocapAnything, MoCapAnything V2's code) | tool or library, hosted ML set | c99fb22c2f6001958c73c197065322b98ca0b93b | MIT |
| mocapanything-v2 (kehong/MoCapAnythingV2-weights) | model weight, hosted ML set | 4b8c28e69aea9e39610264818d83153d59219bd6 | MIT |
| dinov2-large (facebook/dinov2-large; kept in half precision) | model weight, hosted ML set | 47b73eefe95e8d44ec3623f8890bd894b6ea2d6c | Apache-2.0 |
| BiRefNet lite's model code (ZhengPeng7/BiRefNet_lite) | tool or library, hosted ML set | aa62cd87eafb9cc43056d08ef3615a14628b831d | MIT |

The weights' licences are declared by their model cards and the code's by its repository's LICENSE file, which stays in
`/opt/tools/mocap/code`. The matte's weights are the image's own rembg `birefnet-general-lite.onnx` (MIT), read into
BiRefNet lite's PyTorch code once at bake time; MoCapAnything's own matte, RMBG-1.4, is under a non-commercial licence
and is not used or shipped. `render/worker/mocap_human.json` is made by MoCapAnything's custom-rig steps from
`human.build`'s own figure moving on a procedural sway: it holds that skeleton, its motion, the t5-base (Apache-2.0) embeddings of its
joint names and DINOv2 tokens of one rendered frame of it, and no third-party footage or motion.

## Components added for splat.train

The Google GPU image (`render/images/render_gpu.sh`) adds Brush for `splat.train`, its Linux release archive checked by
sha256:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| Brush (ArthurBrussee/brush, `brush_app`) | tool or library, Google GPU image | 0.3.0 | Apache-2.0 |

Brush's licence is declared by its repository and its release archive's `LICENSE`, which stays in `/opt/tools/brush`.
It carries no learned weights. `render/worker/splat_train.py` runs the release binary as its own process and changes
none of it.

## Hosted image only

The hosted Superdirector Cloud Render Box image carries the ML set (`render/images/render_ml.sh`), which the Docker image
above does not. This row is under a licence that is not open source, so it is listed here on its own:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| audio2face-3d-v3.0 (NVIDIA Audio2Face-3D) | model weight, hosted ML set | b74132732fd9a9d29b237bec193ded64c9745e91 | LicenseRef-NVIDIA-Open-Model-License |

Licensed by NVIDIA Corporation under the NVIDIA Open Model License. The notice, the files and their hashes are in
[`render/images/licenses/audio2face-3d/NOTICE.txt`](render/images/licenses/audio2face-3d/NOTICE.txt); the hosted image
puts that notice and NVIDIA's own copy of the Agreement (version of 24 October 2025) beside the weights in
`/opt/tools/models/audio2face-3d-v3.0/`. ONNX Runtime runs it there as `onnxruntime-gpu` 1.32.0 (MIT).

### Drake, for contact.drake

The hosted image installs Drake 1.60.0 (BSD-3-Clause) from its PyPI wheel, in a folder of its own. That wheel carries
SNOPT, a proprietary solver that its authors allow in Drake's own binary releases. Render Box does not use SNOPT:
`contact.drake` steps a contact simulation and calls no mathematical-program solver. Mosek, which the wheel lists as a
dependency, is not installed. This image does not hold Drake, and the wheel is not redistributed with Render Box; here
`contact.drake` answers `NOT_IN_IMAGE` and names `physics.run` with friction settings in its place.

## Code adapted from other projects

- **RobustSkinWeightsTransferCode** (https://github.com/rin-23/RobustSkinWeightsTransferCode, MIT, Copyright (c) 2023
  Rinat Abdrashitov). `render/worker/skin_transfer.py` (`mesh.skin_transfer`) follows its `src/utils.py` step by step
  (closest-point match, Laplacian-energy inpainting, local smoothing), rewritten on NumPy and SciPy in place of libigl;
  no file of it is copied. The file says so in its header. The MIT licence: "Permission is hereby granted, free of
  charge, to any person obtaining a copy of this software ... The above copyright notice and this permission notice
  shall be included in all copies or substantial portions of the Software."

- **rea-video** (https://github.com/JuneYaooo/rea-video, commit 78160e053d378018e970d802d7bb7fa976c649f3, Apache-2.0, by
  its authors). `render/worker/media_measure.py` is a modified re-implementation of its frame measurement mechanics (the
  texture, noise-mask, scene-score and duplicate-frame measures and the thresholds it calibrated), written anew in this
  engine; no file of it is copied. The file says so in its header. The Apache-2.0 text is this repository's own
  [LICENSE](LICENSE). rea-video's NOTICE file at that commit reads, in full: "rea-video / Copyright 2026 JuneYaooo /
  Licensed under the Apache License, Version 2.0."

- **rea-video, copied code** (https://github.com/JuneYaooo/rea-video, commit 951275620a906f2aa16bd071af1c50aecc89be0d,
  Apache-2.0, Copyright 2026 JuneYaooo). `render/worker/rea_video/transitions.py` (`measure.remake`) is a modified copy of
  its `rea_video/transitions.py`, with `_easing` from `rea_video/motion.py`: OpenCV is replaced by NumPy, the camera
  tracking and the joining of boundaries are left out, and each change is marked CHANGED in the file. Its `LICENSE` and
  `NOTICE` are in the same folder, unchanged. The NOTICE reads, in full: "rea-video / Copyright 2026 JuneYaooo / Licensed
  under the Apache License, Version 2.0."

- **TrustMark** (https://github.com/adobe/trustmark, MIT, Copyright 2023 Adobe). `render/worker/trustmark_ecc.py` is its
  `python/trustmark/bchecc.py` and `python/trustmark/datalayer.py` copied unchanged except for datalayer's demo and its
  import switch; the file's header says so. Its model weights (variant Q, ONNX, 64.7 MB) are in no image: a worker pulls
  them on demand from the publisher's host (`render/images/weights/trustmark-q.json`). The MIT text is in that
  repository's `LICENSE`.
- **webgl-noise** (https://github.com/ashima/webgl-noise, commit 6abed1e77ed1e18b181627c35f688eb30c9fe75e, MIT, Copyright
  2011 Ashima Arts and 2011-2016 Stefan Gustavson). `render/worker/glsl_noise/` holds twelve of its `src/*.glsl` files
  and its `LICENSE`, unchanged; `glsl.render` puts the ones a call names in front of its shader with that notice.

## Recordings an example fetches

No example ships a model, texture or recording: each `build.py` fetches its files from the address, size and sha256
pinned in the example's `world/` and refuses any other bytes. Most are public-domain dedications (Poly Haven models and
textures, CC0 1.0; VSCO 2 Community Edition, CC0 1.0). One set asks for attribution:

- **Rain** (`examples/rain/`): five recordings, `rain+thunder1.mp3`, `rain+thunder2.mp3`, `rain+thunder3.mp3`,
  `watersplash1.mp3` and `watersplash2.mp3`, from the OLPC Sound Library by Berklee College of Music, licensed under
  [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/), fetched from
  [Tonejs/audio](https://github.com/Tonejs/audio) at commit `efd8296360f9526e379bfbe5c1698ff54d6a1d34`
  (`berklee/`). The film's `world/mix.py` trims, fades, filters and mixes them into its sound; the recordings are not
  changed otherwise. Its piano notes are from [Splendid Grand Piano](https://github.com/sfzinstruments/SplendidGrandPiano)
  (sfzinstruments), public domain. The example's `CREDITS.md` lists every file.

## Upstream source locations

- **Packages from the Linux distribution** (Graphviz, librsvg, libvips, util-linux, TeX Live, Tesseract and the rest of the
  `apt snapshot` rows): the build installs the version the distribution's archive holds on its day, not a pinned one; an
  image's own version is what `dpkg-query -W <package>` says in it. Source: `apt-get source <package>` against the same
  archive, or the distribution's source site.
- **FFmpeg**: the release tarball named in the table (https://ffmpeg.org/releases/) with the configure line recorded in
  the image's `IMAGE.json` (`versions.ffmpeg_config`); the image is built from nothing else.
- **Blender**: the Blender Foundation's own source (https://download.blender.org/source/), for the unmodified binary
  you fetch.
- **DeepFilterNet** (`deep-filter`, the DeepFilterNet 3 model inside it): https://github.com/Rikorose/DeepFilterNet at
  tag v0.5.6.
- **OpenVoice and VITS** (the vendored converter code): https://github.com/myshell-ai/OpenVoice at commit
  74a1d147b17a8c3092dd5430504bd83ef6c7eb23, and https://github.com/jaywalnut310/vits.
- **Gmsh**: https://gitlab.onelab.info/gmsh/gmsh at tag gmsh_4_15_2, for the unmodified program in its PyPI wheel.
- **CalculiX**: the source package `calculix-ccx` 2.21-1 in Ubuntu 24.04's archive (`apt-get source calculix-ccx`), for
  the unmodified program from the same archive.
- **p5.js, pycairo and the other libraries**: the upstream repositories and package pages named by their version above.

## Notices in the image

- FFmpeg's licence texts: `/opt/ffmpeg/share/licenses/ffmpeg/`.
- Chrome's runtime libraries, each with its Debian copyright file and a `LIBRARIES.txt` that maps libraries to packages:
  `/opt/tools/chromium/share/licenses/`.
- Distribution packages: `/usr/share/doc/<package>/copyright`.
- deep-filter's two licences and provenance note: `/opt/tools/share/licenses/deep-filter/` (amd64 image).
- OpenVoice V2 weights' licence and statement: `/opt/tools/models/openvoice-v2-converter/LICENSE` and `LICENSE-STATEMENT.txt`.
- The vendored code's licences: `/opt/render/render/worker/openvoice_lite/LICENSE` (OpenVoice) and `LICENSE-VITS`.
- OpenCV's bundled third-party licences: the `opencv_contrib_python-*.dist-info` folder in the tool venv.
- The light set's licence texts and notes: `/opt/tools/share/licenses/` (thorvg, gltf-transform, vmaf, fluidsynth,
  mediapipe-models, puredata, sfizz), `/opt/tools/instruments/` (VCSL), `/opt/tools/surge/licenses/` (Surge XT), `/opt/tools/hrtf/` (SADIE II), `/opt/tools/rhubarb/LICENSE.md` (amd64 image), and beside the weights in `/opt/tools/models/`
  (depth-anything-v2-small, opencv-zoo, beat_this).
- Wave two's notes: `/opt/tools/share/licenses/` (uharfbuzz, web-libs, resvg-js, shaka-packager,
  supercollider-scsynth, usd-core), beside the weights in `/opt/tools/models/`, and in each tool's own folder
  (`/opt/tools/godot`, `/opt/tools/mlt`, `/opt/tools/imagemagick`, `/opt/tools/gltfpack`, `/opt/tools/mve`, `/opt/tools/kiln`).

Distribution preparation (the corresponding source bundle for the components above that require one, and the licence texts of
the weights not listed in this section) is not done by anything in this repository; it is open.

## Components added on 10 December 2026

The image recipe adds this for `image.pixel_clean`, recorded with its declared licence by `render_record_binary`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| @xprite/pixelate (`image.pixel_clean`; its WebAssembly is built from the same package) | tool or library | 0.2.3 | MIT |

The light set's robotics tools (`render/images/render_cpu.sh`) add these beside the image's one MuJoCo, in the same
venv, with `--no-deps` (SciPy and typing-extensions are mesh.collision's rows above); their note is
`/opt/tools/share/licenses/robotics/NOTICE.txt` and each wheel's licence text is in its `.dist-info` folder:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| pin, libpinocchio (Pinocchio) | tool or library, light set | 4.1.0 | BSD-3-Clause |
| coal, libcoal | tool or library, light set | 3.0.3 | BSD-3-Clause |
| eigenpy, cmeel | tool or library, light set | 3.13.0, 0.62.0 | BSD-2-Clause |
| cmeel-boost | tool or library, light set | 1.90.0 | BSL-1.0 |
| cmeel-urdfdom, cmeel-assimp, cmeel-octomap | tool or library, light set | 6.0.0, 6.0.5, 1.10.0 | BSD-3-Clause |
| cmeel-console-bridge, cmeel-tinyxml2, cmeel-zlib | tool or library, light set | 1.0.2.3, 11.0.0, 1.3.2 | Zlib |
| cmeel-qhull | tool or library, light set | 8.0.2.1 | Qhull |
| mink | tool or library, light set | 1.4.0 | Apache-2.0 |
| qpsolvers | tool or library, light set | 4.13.0 | LGPL-3.0-or-later |
| daqp | tool or library, light set | 0.12.0 | MIT |
| gymnasium, farama-notifications | tool or library, light set | 1.4.0, 0.0.6 | MIT |
| cloudpickle, lxml | tool or library, light set | 3.1.3, 6.2.1 | BSD-3-Clause |
| yourdfpy, six | tool or library, light set | 0.0.60, 1.17.0 | MIT |
| robosuite (its robot and object assets; never imported) | tool or library, light set | 1.5.2 | MIT |
| mesa-vulkan-drivers (lavapipe, for MuJoCo's Filament renderer) | tool or library, light set | apt (measured 25.2.8-0ubuntu0.24.04.5) | MIT |

## Wave 3 (v0.2.6) Open Toolpack

- **bonedry** (v0.2.0, MIT): https://github.com/wrong-nebula/bonedry (`sha256` `bfde84eb3750ac05fd2ba50cca4dab8423e83b8ca3776bfcbca9ad2a5cafb1d1` amd64 / `717d7232d3433c2c97c7c461a1991b88b5af86584327fcb0359e628333e774ec` arm64).
- **hypbr** (83a0cb859ad0, MIT): https://github.com/wrong-nebula/hypbr (`sha256` `3e2b21958c0d52221f1d714dc8ad6ba8edff8b482234c43a932081f09b6d12db`).
- **partfit** (ca414f72081d, Apache-2.0): https://github.com/weilueluo/partfit (`sha256` `3ce286b421b1aba3e220fdd3f1c0cd988c691df5497bb4a267c57eabb7db3062`).
- **walzerjs** (0.2.0, MIT): https://github.com/dominikscholz/walzer (`sha256` `60f8f581128cbede2b4eac7c35416cb2a43b24519c5dab3b1e09122d4759e5bd`).
- **ply2d** (0.1.1, MIT): https://github.com/danielwh2/ply2d (`sha256` `437af7abade12d157696e39e2658e5f095a87fb67fa3770e78922ac3800123b5`).
- **lumenshaders** (3c5440002537, MIT): https://github.com/leonxlnx/lumenshaders (`sha256` `7696fe708e00d6060e3d9d0e6b7b8a1beff1f50d5e09047e65f950497340ada9`).
- **handcraft** (af2c578e6489, MIT): https://github.com/kevintngo/handcraft (`sha256` `d73bdd16623ff4e352fbf209774fc0d353fb5157b413a69ea8afb3f2b0e54bf4`).
- **reverse-animate-anything** (5aeda9f079b6, MIT): https://github.com/gamefxai/reverse-animate-anything (`sha256` `15b6395011b32a45476558305ade834f69a8dc68c3c6490b556c7e23c413e64e`).
- **kinesia** (0e5628d6462d, CC0-1.0, GPU image): https://github.com/flyaurelien/kinesia (`sha256` `7daf24681693290d188fb73b691f55f4c49261d6de5b8c559ef7419bfd14bfc4`).

## Components added for the people tools (21 December 2026)

The people tools use the light set's Rhubarb, and the CPU image (`render/images/render_cpu.sh`) adds Kokoro; an image
baked before it refuses `audio.speak.cpu` with `NOT_IN_IMAGE`:

| Name | Kind | Version | Licence (SPDX) |
| --- | --- | --- | --- |
| Rhubarb Lip Sync (`face.visemes` with `audio`) | the light set's release binary, above | 1.14.0 (amd64 image only) | MIT (PocketSphinx BSD-2-Clause) |
| kokoro, misaki (`audio.speak.cpu`) | Python packages, own venv | 0.9.4 | Apache-2.0 |
| Kokoro-82M (`hexgrad/Kokoro-82M`: `config.json`, `kokoro-v1_0.pth`, 14 English voice packs) | model weight | `f3ff357179` | Apache-2.0 |
| en_core_web_sm (misaki's English parser) | model | 3.8.0 | MIT |
| espeak-ng (`audio.speak.cpu`'s words outside the lexicon) | the distribution's program, run as a separate process | Ubuntu package | GPL-3.0-or-later |

misaki's own fallback for words outside its lexicon loads espeak-ng (GPL-3.0-or-later) into the Python process through
`phonemizer-fork` and `espeakng-loader`. Render Box installs neither: `render/worker/kokoro_speak.py` runs the
`espeak-ng` program on one word at a time and reads its output, and its phoneme table is misaki's (Apache-2.0). The gestures of `motion.layer` and
`motion.gesture` and the expressions of `face.expression` (`render/worker/people.py`) are written for Render Box, CC0-1.0.
