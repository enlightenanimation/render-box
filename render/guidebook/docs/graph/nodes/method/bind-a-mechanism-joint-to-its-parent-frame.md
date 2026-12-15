# Bind a mechanism joint to its parent frame

Method · `method:bind-a-mechanism-joint-to-its-parent-frame`

An editable hinge should stay attached when its assembly is moved or turned after a part has been placed.

- Source: docs/methods-animation-motion.md#bind-a-mechanism-joint-to-its-parent-frame
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#bind-a-mechanism-joint-to-its-parent-frame)

## Decide

Store the joint origin and axis relative to the parent and the moving part's rest transform separately. Evaluate the joint angle on a copy of the rest transform. Give the rest frame and joint limits independent editable controls.

## Expected artifact

Read the pivot and two marked vertices from the transformed geometry. One landmark on the hinge stays fixed in parent space, the tip maintains its lever length, and the zero pose reproduces the authored rest geometry.

## Check

Use an asymmetrical flap whose hinge is away from the parent origin. Translate and turn the parent before applying the same 90° hinge pose. Compare a parent-space pivot with a pivot frozen at its original world position.

## Provenance

[Joint and local-frame API](https://github.com/Sandflow-ai/sand3d/blob/07f0e41d9c1cba1edd36e9cd4c76e27f11541e5d/docs/api.md) · [Apache-2.0 notice](https://github.com/Sandflow-ai/sand3d/blob/07f0e41d9c1cba1edd36e9cd4c76e27f11541e5d/LICENSE).
