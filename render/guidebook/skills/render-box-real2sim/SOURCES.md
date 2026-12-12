# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **AHa-3D**, https://github.com/KevinXu02/aha-3d, Apache-2.0, Copyright 2026 Congrong Xu: the loop of a reference world, an X-ray of model against film, a priority queue of objects with the frames that show them best, and pose and light solvers; the ops adapt the method, no code is copied.
- **Open3D**, https://www.open3d.org/docs/release/, MIT: point-to-plane ICP with a robust kernel, voxel downsampling, statistical outlier removal.
- **SciPy**, https://docs.scipy.org/doc/scipy/reference/optimize.html, BSD-3-Clause: bounded least squares (`least_squares` with soft-L1, `lsq_linear` BVLS) behind the pose refinement and the light gains.
- **scikit-image**, https://scikit-image.org/docs/stable/, BSD-3-Clause: Canny edges in the X-ray pictures.
- **OpenEXR**, https://openexr.com/en/latest/python.html, BSD-3-Clause: reading Blender's depth passes and linear renders.
- **MoGe-2**, https://github.com/microsoft/MoGe, MIT: metric depth from one picture, and its field-of-view input.
- **TUM RGB-D benchmark**, https://cvg.cit.tum.de/data/datasets/rgbd-dataset, CC BY 4.0: fr3 long office household, whose motion-capture cameras measured the scale error quoted here.
- **OpenCV ArUco**, https://docs.opencv.org/5.x/d5/dae/tutorial_aruco_detection.html, Apache-2.0: AprilTag 36h11 detection for a known size in the room.

The tolerances (0.15 spread, 0.1 depth error, 0.05 m residual, 0.8 IoU, 0.6 fitness, 0.1 light error) are this
project's starting values from the bench, not published figures: calibrate them on your own plates.
