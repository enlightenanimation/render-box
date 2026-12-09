# Asset delivery QA: rebuild, export fidelity, destination behaviour

Verifier · `verifier:kiln-asset-delivery-qa`

Treat source build, image review, GLB export and working-in-game as separate evidence; rebuild editable packages in an independent workspace and compare hashes; test the consumer.

- Source: https://github.com/instruktlabs/kiln/blob/e94c2dd861fe2474af0132783e0580b7bd0105e9/skills/kiln-qa-asset/SKILL.md
- Licence: MIT
- Also called: asset qa, export fidelity
- 'asset qa' also names, in rank order: `method:gate-every-blender-asset-with-numbers-then-pictures`

## Links

- part of [kiln](../repo/instruktlabs--kiln.md) (`repo:instruktlabs/kiln`): verifier:kiln-asset-delivery-qa locator names 'instruktlabs kiln'
- requires [MIT](../licence/mit.md) (`licence:mit`): licence field: MIT
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): verifier:kiln-asset-delivery-qa summary names 'glb'
- verifies [Refine a procedural asset by bounded reads and exact anchor edits](../method/refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits.md) (`method:refine-a-procedural-asset-by-bounded-reads-and-exact-anchor-edits`): read in instruktlabs/kiln at e94c2dd861fe: render-service/test/asset-camera.test.mjs, render-service/test/beauty-camera.test.mjs, render-service/test/bind-policy.test.mjs and 7 more
