# Identity Shape Error (ISE)

Verifier · `verifier:identity-shape-error-for-face-reconstruction`

Scores a reconstructed head against its selfie: map 468 face landmarks to mesh vertices, similarity-align stable identity landmarks (no eyes or lips), take mean distance over interocular distance, compare with the unmorphed template floor. Ignores texture.

- Source: repo:nirholas/three.ws workers/avatar-reconstruction/eval/README.md
- Also called: face likeness metric, ise metric

## Links

- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)

## Linked from

- [Face harness: compare a rendered head with a reference picture feature by feature](face-feature-comparison-against-a-reference-picture.md) (`verifier:face-feature-comparison-against-a-reference-picture`) alternative to this
