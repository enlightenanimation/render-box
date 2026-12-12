# Sources: render-studio-shots

Every sentence in this skill is our own. Nothing below was copied; each line says what was learned and under what terms.

- MiniMax video generation API, https://platform.minimax.io/docs/api-reference/video-generation-v2-create, and guide, https://platform.minimax.io/docs/guides/video-generation.md, MiniMax API terms: H3's reference limits (9 images, 3 videos, 3 audio clips, 15 s in all), that reference mode excludes first and last frames, 4 to 15 s outputs, resolutions and polling.
- MiniMax pay-as-you-go pricing, https://platform.minimax.io/docs/guides/pricing-paygo, MiniMax API terms: per-second prices for draft and final tiers.
- Gemini Omni guide, https://aistudio.google.com/docs/omni.md, Google API terms: first and last frame interpolation of 3 to 10 s, reference image limits, no audio input, no seed or negative field, SynthID on outputs, per-second prices.
- Morphic's Omni guide, https://morphic.com/resources/how-to/gemini-omni-flash-1-2-guide, licence unstated (learn only): stylised guide frames tend to be repainted photoreal, so the look must be named in the prompt.
- H3 reference guides by apidot (https://apidot.ai/blog/minimax-h3-omni-reference-guide), hailuo3.me (https://hailuo3.me/blog/minimax-h3-prompt-guide) and Runware (https://runware.ai/docs/models/minimax-h3/guides/motion-camera-performance.md), licences unstated (learn only): one job per reference with "only" and "do not copy", one camera control, one speaker per short block, and the reference's voice leaking into the output.
- ComfyUI H3 Continuity Studio, https://github.com/KadoBOT/ComfyUI-H3-Continuity-Studio, MIT code: frames of earlier clips as references keep a set the same after a cut.
- Morphic frames-to-video, https://github.com/morphicfilms/frames-to-video, Apache-2.0: middle keyframes placed on a 0 to 1 timeline between first and last.
- seedance2-skill, https://github.com/dexhunter/seedance2-skill, MIT: role-labelled references and prompts written in time segments.
- gflow-cli, https://github.com/ffroliva/gflow-cli, MIT: spend guards (dry runs, a credit ceiling) and receipts that state whether a failed call was charged.
- OpenCV, https://github.com/opencv/opencv, Apache-2.0: corner tracking, pyramidal Lucas-Kanade flow and RANSAC similarity fits for the camera check, in the image's tool venv.
- MediaPipe, https://github.com/google-ai-edge/mediapipe, Apache-2.0: the Face Landmarker (core) and pose and hand landmarkers (light set) behind S06 and S08.
- OpenCV Zoo YuNet and SFace, https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface, MIT and Apache-2.0: face detection and identity cosine, with 0.363 as the real-face starting cut.
- DINOv2, https://github.com/facebookresearch/dinov2, Apache-2.0 (main weights only): ViT-S/14 embeddings in the `measure.visual` lane `dino` supplement the anchor check.
- THEval, https://arxiv.org/html/2511.04520, arXiv paper: SyncNet-style sync scores track human ratings poorly, so lip sync here is checked by onsets and closures instead.
