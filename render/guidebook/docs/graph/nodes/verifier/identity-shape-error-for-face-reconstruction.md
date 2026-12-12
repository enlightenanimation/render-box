# Identity Shape Error (ISE)

Verifier · `verifier:identity-shape-error-for-face-reconstruction`

Scores a reconstructed head against its selfie: map 468 face landmarks to mesh vertices, similarity-align stable identity landmarks (no eyes or lips), take mean distance over interocular distance, compare with the unmorphed template floor. Ignores texture.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/workers/avatar-reconstruction/eval/README.md
- Also called: face likeness metric, ise metric

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): graph-locators.json: definition read in nirholas/three.ws at 3c76d2481b49acd7e9072aab8da4246ec7d6ea6e, workers/avatar-reconstruction/eval/README.md
- uses [mediapipe](../tool/mediapipe.md) (`tool:mediapipe`): read in nirholas/three.ws at 3c76d2481b49: workers/avatar-reconstruction/eval/README.md names 'mediapipe'
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): read in nirholas/three.ws at 3c76d2481b49: workers/avatar-reconstruction/eval/README.md names 'glb'

## Linked from

- [Face harness: compare a rendered head with a reference picture feature by feature](face-feature-comparison-against-a-reference-picture.md) (`verifier:face-feature-comparison-against-a-reference-picture`) alternative to this
