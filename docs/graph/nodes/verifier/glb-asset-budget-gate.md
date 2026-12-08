# GLB asset budget gate

Verifier · `verifier:glb-asset-budget-gate`

CI gate for GLB files: valid container, zero Khronos validator errors, triangle ceiling and a triangle floor that catches collapsed generations, size and material limits; missing materials is advisory because vertex-coloured models are valid. Exit 0, 1 or 2.

- Source: repo:nirholas/three.ws docs/cookbook/asset-quality-gate.md
- Also called: asset gate, glb budget check

## Links

- uses [gltf-validator](../tool/gltf-validator.md) (`tool:gltf-validator`)
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`)

## Linked from

- [Art director, modeler, reviewer loop for generated 3D assets](../method/art-director-modeler-reviewer-loop-for-generated-3d-assets.md) (`method:art-director-modeler-reviewer-loop-for-generated-3d-assets`) uses this
- [Let a generation quality judge fail open with one retry](../method/let-a-generation-quality-judge-fail-open-with-one-retry.md) (`method:let-a-generation-quality-judge-fail-open-with-one-retry`) uses this
