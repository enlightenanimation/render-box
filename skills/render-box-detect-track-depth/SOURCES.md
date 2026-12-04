# Sources: render-box-detect-track-depth

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest and build checks and from `docs/ml-models.md`.

- RF-DETR, https://github.com/roboflow/rf-detr, Apache-2.0 (the PML-1.0 sizes are not installed): `RFDETRSmall`, `RFDETRSegSmall`, `predict(image, threshold=...)`, the `xyxy` and `mask` fields.
- OpenCV Zoo VitTrack, https://github.com/opencv/opencv_zoo, Apache-2.0: the `object_tracking_vittrack_2023sep.onnx` weight and the `TrackerVit` calls in OpenCV, https://opencv.org, Apache-2.0.
- Video Depth Anything, https://github.com/DepthAnything/Video-Depth-Anything, Apache-2.0 for the Small model and code v1.3.1: `VideoDepthAnything`, `infer_video_depth`; the larger models are non-commercial and not installed.
- supervision, https://github.com/roboflow/supervision, MIT: `Detections`; installed without its video readers.
- PyTorch, https://pytorch.org, BSD-3-Clause: the CPU runtime of both models.
