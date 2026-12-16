# Bind a projection to the target clip-depth range

Method · `method:bind-a-projection-to-the-target-clip-depth-range`

Read back the near and far plane depths before handing a camera projection to another renderer.

- Source: docs/methods-3d-camera.md#bind-a-projection-to-the-target-clip-depth-range
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-3d-camera.md#bind-a-projection-to-the-target-clip-depth-range)

## Decide

Declare the camera’s forward axis and the receiving API’s clip-depth convention before handing over a projection. A conventional Vulkan projection uses normalized depth zero to one. Record a reversed-depth policy separately if it is chosen.

## Expected artifact

Save camera parameters, projection matrix, original positions and projected coordinates. Verify the test again after loading the camera in the renderer. A small matrix test is enough for the conventions when the Vulkan viewer is unavailable.

## Check

Project one point on each declared depth plane and a marker between them. With conventional Vulkan depth, verify numerical depth zero at the near plane and one at the far plane. Send a control matrix using OpenGL’s negative-one-to-one convention through the same check and catch the incompatible near-plane result.

## Failure clue

Send a control matrix using OpenGL’s negative-one-to-one convention through the same check and catch the incompatible near-plane result.

## Provenance

[Vulkan Samples perspective camera](https://github.com/KhronosGroup/Vulkan-Samples/blob/65d2ec562c5d34ab025e208b4588be102b9f86b7/framework/scene_graph/components/perspective_camera.cpp) · [Apache-2.0 notice](https://github.com/KhronosGroup/Vulkan-Samples/blob/65d2ec562c5d34ab025e208b4588be102b9f86b7/LICENSE) · [Khronos depth conventions](https://github.khronos.org/Vulkan-Site/guide/latest/depth.html)
