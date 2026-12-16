# Choose a GLB motion representation from the reopened asset

Method · `method:choose-a-glb-motion-representation-from-the-reopened-asset`

Start from the receiver’s motion requirements.

- Source: docs/methods-animation-motion.md#choose-a-glb-motion-representation-from-the-reopened-asset
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-animation-motion.md#choose-a-glb-motion-representation-from-the-reopened-asset)

## Decide

Start from the receiver’s motion requirements. An editable rigid part can move with a named node and local pivot. A receiver that requires imported skin data needs a real skin, joint indices, weights and inverse bind matrices. One influence per vertex preserves rigid motion through a skin. Deforming skin or morph controls need their own pose and attachment tests.

## Expected artifact

The reopened representation must meet the receiver’s requirements. Matching surface positions establish the measured pose agreement. An armature requirement still has to be checked directly. For a changing surface, inspect the actual deformation around the attachment.

## Check

Hold geometry, basis, units, rest transforms and the intended joint action. Reopen both versions if available. Inspect the actual nodes, skin influence counts and control clips. Compare a fixed hinge, the animated part, an unaffected sibling and one nested child at the same times. Measure: Read the emitted nodes, joints, influence counts and clip names. Compare rest, midpoint and endpoint positions around a named articulation and a held sibling. Control: Keep source geometry, scale, axes, pivot and animation time fixed while comparing exports. Inputs: Bind both candidate GLBs, the editable asset and pivot definitions, the axis and unit declaration, the receiver’s required representation, the named clip and its sample times. | Outcome | Pattern | Next step | | --- | --- | --- | | `rigid-parts` | Reopened movement is carried by named rigid nodes or by one joint influence per vertex, and fixed siblings stay fixed. The declared receiver can consume that representation. | Verify the reopened hinge at its named poses before scheduling the preview. | | `deforming-surface` | The receiver needs changing surface shape and the opened asset carries a deforming control through joint blends or morph deltas. | Measure the actual mesh bind and rig rest states before comparing the deformed pose. |

## Failure clue

Inspect the actual nodes, skin influence counts and control clips.

## Provenance

[Kiln exporter](https://github.com/uilianks/kiln/blob/48a65ab0b4bbfb956efb916e955be9d79c63b8a9/src/core/gltf.ts#L254-L276) · [Kiln terms](https://github.com/uilianks/kiln/blob/48a65ab0b4bbfb956efb916e955be9d79c63b8a9/LICENSE) · [AnyMachine import check](https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/backpacks/scripts/verify_glb.py#L1-L24) · [AnyMachine terms](https://github.com/apekshik/anymachine/blob/d7b9bbdba880cad7ea654f561956b08ac1252d23/LICENSE) (MIT).

## Links

- uses [kiln](../tool/kiln.md) (`tool:kiln`): docs/methods-animation-motion.md#choose-a-glb-motion-representation-from-the-reopened-asset names kiln
