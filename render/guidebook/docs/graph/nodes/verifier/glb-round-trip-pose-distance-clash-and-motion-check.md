# GLB round-trip pose distance, clash and motion check

Verifier · `verifier:glb-round-trip-pose-distance-clash-and-motion-check`

Tests that reload an exported rigged GLB and compare posed vertex positions with the source, detect part-to-part clashes, and verify the exported animation actually moves the intended parts.

- Source: https://github.com/apekshik/anymachine/tree/d7b9bbdba880cad7ea654f561956b08ac1252d23
- Also called: clash check, glb export check, rig validation
- 'rig validation' also names, in rank order: `method:map-each-rig-need-to-a-capability-and-an-observable-test`

## Links

- part of [AnyMachine](../repo/apekshik--anymachine.md) (`repo:apekshik/anymachine`): read in apekshik/anymachine at d7b9bbdba880: backpacks/tests/test_glb_pose_distance.py
- verifies [glTF binary (GLB)](../format/glb.md) (`format:glb`): verifier:glb-round-trip-pose-distance-clash-and-motion-check summary names 'glb'
