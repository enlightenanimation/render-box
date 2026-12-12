# Sources

All text in this skill is our own. Sources were read for method only; nothing was copied or re-hosted.

- Morphic frames-to-video, https://github.com/morphicfilms/frames-to-video, Apache-2.0 (archived; needs many GPUs, not run): start, end and up to three middle keyframes placed on a 0 to 1 timeline; we keep the naming and allow at most one middle.
- VideoFrom3D, https://github.com/KIMGEONUNG/VideoFrom3D, Apache-2.0 (its model weights carry their own terms): coarse 3D render, then styled anchor frames, then generated in-betweens guided by the 3D camera.
- ComfyUI H3 Continuity Studio, https://github.com/KadoBOT/ComfyUI-H3-Continuity-Studio, MIT (code; model terms separate): reuse earlier frames so a room returns unchanged after a cut.
- ReCapture, https://generative-video-camera-controls.github.io/, licence not stated (learn only): a depth-lifted anchor video steers a model to a new camera path.
- MiniMax video generation API reference, https://platform.minimax.io/docs/api-reference/video-generation-v2-create, vendor documentation: up to 9 reference images, reference video and audio limits, and that reference mode and first/last-frame mode cannot be combined.
- Gemini Omni Flash skill in Google's gemini-skills repository, https://github.com/google-gemini/gemini-skills, licence not checked (paraphrased only): two-frame interpolation from 3 to 10 s, first frame required for a last frame, references attached at the start.
- Morphic's Omni guide, https://morphic.com/resources/how-to/gemini-omni-flash-1-2-guide, no licence stated (paraphrased only): stylised guide frames tend to be repainted toward photoreal, so the look must be named.
- DINOv2, https://github.com/facebookresearch/dinov2, Apache-2.0 (ViT-S/14). The `dino` lane of `measure.visual` compares board and anchor at a warning threshold of 0.85.
- OpenCV Zoo YuNet and SFace, https://github.com/opencv/opencv_zoo, MIT and Apache-2.0 (in the open image's light set): face detection and face similarity for identity evidence.
- Previs-to-final, storyboard-consistency and previs-following-video reports (this project's research folder, our own text): best-of-3 anchors, fixed reference packs, verbatim wardrobe phrases, chaining last frames forward.
