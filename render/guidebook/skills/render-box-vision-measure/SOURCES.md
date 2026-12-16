# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **MediaPipe**, https://github.com/google-ai-edge/mediapipe, Apache-2.0 (model bundles Apache-2.0 per Google's model cards): the Tasks pattern, VIDEO mode with increasing timestamps, the 33 pose landmarks and world landmarks, 21 hand landmarks, face blendshapes.
- **Pose landmarker guide for Python**, https://developers.google.com/edge/mediapipe/solutions/vision/pose_landmarker/python, unstated (facts only): running modes, confidence options, normalised and world coordinates.
- **Hand landmarker guide for Python**, https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker/python, unstated (facts only): `num_hands`, handedness as the subject's hand.
- **Face landmarker guide**, https://developers.google.com/edge/mediapipe/solutions/vision/face_landmarker, unstated (facts only): blendshapes off by default; left and right are the subject's.
- **MediaPipe agents page**, https://developers.google.com/edge/mediapipe/solutions/agents, SDK Apache-2.0, page unstated (facts only): look option names up rather than guessing them.
- **Depth Anything V2 Small (Transformers)**, https://huggingface.co/docs/transformers/model_doc/depth_anything_v2, Small weights Apache-2.0 (Base, Large and Giant CC BY-NC 4.0): relative depth, the processor and model route, normalising for viewing.
- **OpenCV Zoo YuNet**, https://github.com/opencv/opencv_zoo/tree/main/models/face_detection_yunet, MIT: detector inputs, the 2023mar model, the useful face size range.
- **OpenCV Zoo SFace**, https://github.com/opencv/opencv_zoo/tree/main/models/face_recognition_sface, Apache-2.0: align, feature and cosine match; the 0.363 cosine default comes from OpenCV's face tutorial as recalled by the research (not fetched), so it is a calibration start only.
- **Roboflow trackers**, https://trackers.roboflow.com/develop/guides/track/, Apache-2.0: `ByteTrackTracker.update`, `reset` between videos, the tuning parameters.
- **supervision**, https://supervision.roboflow.com/latest/how_to/track_objects/, MIT: `Detections` and dropping `tracker_id` -1.
- **PySceneDetect**, https://www.scenedetect.com/docs/latest/, BSD-3-Clause: `detect` with `ContentDetector`, scene lists as frame timecodes.
- **VMAF with FFmpeg**, https://github.com/Netflix/vmaf/blob/master/resource/doc/ffmpeg.md, BSD-2-Clause-Patent: aligned inputs at matched size and rate; the image's `vmaf` tool takes Y4M instead of an FFmpeg filter.
- **DINOv2**, https://github.com/facebookresearch/dinov2, Apache-2.0 code and backbone weights (XRay and Cell variants non-commercial): the similarity method the look and anchor gates name; installed as ViT-S/14 (`facebook/dinov2-small`, Apache-2.0 on its card) for `measure.visual`'s `dino` lane, its pooled class token at 224 x 224.
- **LPIPS**, https://github.com/richzhang/PerceptualSimilarity, BSD-2-Clause: the v0.1 linear heads on AlexNet behind `measure.visual`'s `lpips` lane: input scaling, the five ReLU taps, channel normalisation and the weighted squared difference (Zhang et al., "The Unreasonable Effectiveness of Deep Features as a Perceptual Metric", CVPR 2018).
- **torchvision AlexNet weights**, https://pytorch.org/vision/stable/models/generated/torchvision.models.alexnet.html, BSD-3-Clause (torchvision): LPIPS's backbone, `alexnet-owt-7be5be79.pth`, whose name carries the start of its sha256.
- **RAFT**, https://github.com/princeton-vl/RAFT, BSD-3-Clause: a finer flow alternative; not installed, CPU speed unknown.
- **Tesseract**, https://github.com/tesseract-ocr/tesseract, Apache-2.0: OCR behind the not-slide text check.
- **syncnet_python**, https://github.com/joonson/syncnet_python, MIT code, weights licence unstated: the LSE offset method, kept out because its weights are unverified and it is trained on real talking heads.

The jitter, limb-length, foot-slide, hand, flow-against-plan and mouth-lag formulas and every starting threshold are
this project's own working values from its research notes, not published figures: calibrate them before use.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.
