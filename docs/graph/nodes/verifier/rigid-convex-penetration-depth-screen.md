# Rigid convex penetration-depth screen

Verifier · `verifier:rigid-convex-penetration-depth-screen`

Screens simulated rigid-body samples by convex penetration depth between meshes: zero when apart, small solver overlap allowed, visible penetration above a fixed limit fails closed.

- Source: https://github.com/hokindeng/omni-reason/blob/1bd15db51f69e215bd903d4873ffe41cc9b9bf03/pipelines/tasks/tv2v/Task_351/src/pipeline/physics.py
- Also called: interpenetration screen, penetration check, physics dataset check

## Links

- part of [Omni-Reason](../repo/hokindeng--omni-reason.md) (`repo:hokindeng/omni-reason`): verifier:rigid-convex-penetration-depth-screen locator names 'hokindeng omni reason'
- verifies [Build a video reasoning task with a counterfactual reference](../method/build-a-video-reasoning-task-with-a-counterfactual-reference.md) (`method:build-a-video-reasoning-task-with-a-counterfactual-reference`): read in hokindeng/omni-reason at 1bd15db51f69: pipelines/tasks/tv2v/Task_351/tests/test_object_identity.py, pipelines/tasks/tv2v/Task_351/tests/test_penetration_screen.py
