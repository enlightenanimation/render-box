# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **AHa-3D**, https://github.com/KevinXu02/aha-3d, Apache-2.0, Copyright 2026 Congrong Xu: the loop of a reference world, an X-ray of model against film, a priority queue of objects with the frames that show them best, and pose and light solvers; the ops adapt the method, no code is copied.
- **Open3D**, https://www.open3d.org/docs/release/, MIT: point-to-plane ICP with a robust kernel, voxel downsampling, statistical outlier removal.
- **SciPy**, https://docs.scipy.org/doc/scipy/reference/optimize.html, BSD-3-Clause: bounded least squares (`least_squares` with soft-L1, `lsq_linear` BVLS) behind the pose refinement and the light gains.
- **scikit-image**, https://scikit-image.org/docs/stable/, BSD-3-Clause: Canny edges in the X-ray pictures.
- **OpenEXR**, https://openexr.com/en/latest/python.html, BSD-3-Clause: reading Blender's depth passes and linear renders.
- **Depth Anything 3**, https://github.com/ByteDance-Seed/Depth-Anything-3, Apache-2.0 (DA3-BASE's card: apache-2.0): a picture's depth shape and camera.
- **Metric Video Depth Anything**, https://github.com/DepthAnything/Video-Depth-Anything, Apache-2.0 (the Small card: apache-2.0): the metres image.geometry scales that depth to.
- **MoGe-2**, https://github.com/microsoft/MoGe, for reference only: its weights' card says CC BY-NC-SA 4.0 since 11 Dec 2026 (non-commercial), so no tool uses it; the scale errors measured with it on 10 and 12 Dec 2026 are history.
- **TUM RGB-D benchmark**, https://cvg.cit.tum.de/data/datasets/rgbd-dataset, CC BY 4.0: fr3 long office household, whose motion-capture cameras measured the scale error quoted here.
- **OpenCV ArUco**, https://docs.opencv.org/5.x/d5/dae/tutorial_aruco_detection.html, Apache-2.0: AprilTag 36h11 detection for a known size in the room.

The tolerances (0.15 spread, 0.1 depth error, 0.05 m residual, 0.8 IoU, 0.6 fitness, 0.1 light error) are this
project's starting values from the bench, not published figures: calibrate them on your own plates.
