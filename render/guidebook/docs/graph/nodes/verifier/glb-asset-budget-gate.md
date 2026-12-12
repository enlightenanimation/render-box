# GLB asset budget gate

Verifier · `verifier:glb-asset-budget-gate`

CI gate for GLB files: valid container, zero Khronos validator errors, triangle ceiling and a triangle floor that catches collapsed generations, size and material limits; missing materials is advisory because vertex-coloured models are valid. Exit 0, 1 or 2.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/docs/cookbook/asset-quality-gate.md
- Also called: asset gate, glb budget check

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): graph-locators.json: definition read in nirholas/three.ws at 3c76d2481b49acd7e9072aab8da4246ec7d6ea6e, docs/cookbook/asset-quality-gate.md
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): verifier:glb-asset-budget-gate summary names 'glb'

## Linked from

- [Art director, modeler, reviewer loop for generated 3D assets](../method/art-director-modeler-reviewer-loop-for-generated-3d-assets.md) (`method:art-director-modeler-reviewer-loop-for-generated-3d-assets`) uses this
