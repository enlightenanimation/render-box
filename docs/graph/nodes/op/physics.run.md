# physics.run

Render Box operation · `op:physics.run`

Steps one MuJoCo model (MJCF .xml) from a few start states on CPU with MuJoCo C (Apache-2.0): a single world, or up to 256 rows, one a thread, count x steps at most 20,000,000.

- Source: ops.py (OPS['physics.run'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: physics simulation, physics.run, simulate dynamics, 动力学仿真
- 'physics simulation' also names, in rank order: `tool:mujoco`

## Guidance

Steps one MuJoCo model (MJCF .xml) from a few start states on CPU with MuJoCo C (Apache-2.0): a single world, or up to 256 rows, one a thread, count x steps at most 20,000,000. Rows, steps, stride, measures and outputs are physics.batch's, in float64; it needs no GPU, no kernel cache and no determinism switch (each row steps alone, so the same call gives the same bits). A row whose contacts or constraints fill MuJoCo's arena fails the call PHYSICS_OVERFLOW. Use it to try a model before a sweep, and physics.batch for many rows. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.run: writes out/measures.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.run: its guidance names mujoco

## Linked from

- [Record MuJoCo rollouts as qpos for a live browser simulator](../method/record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator.md) (`method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator`) alternative to this
- [Gazebo Sim](../repo/gazebosim--gz-sim.md) (`repo:gazebosim/gz-sim`) alternative to this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo computation guide](https://mujoco.readthedocs.io/en/stable/computation/index.html) · Reviewed 2026-12-12 · For physics.run, read the integrator and timestep from the MuJoCo model. Account for sample stride when comparing free motion with an analytic solution.
  **Limit** · Control passive forces and stop before contact. Collision response, friction and restitution require separate evidence.
- [MuJoCo Python bindings and native simulation steps](https://mujoco.readthedocs.io/en/stable/python.html) · Reviewed 2026-12-12 · physics.run uses MuJoCo C on CPU with separate state per row. Compare the same model, rows, steps and stride, including sample zero.
  **Limit** · A row holds its actuator input. A successful CPU run alone cannot validate GPU capacity or cross-engine numerical identity.
