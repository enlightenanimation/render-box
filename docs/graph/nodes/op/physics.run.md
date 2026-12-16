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

Steps one MuJoCo model (MJCF .xml) from a few start states on CPU with MuJoCo C (Apache-2.0): a single world, or up to 256 rows, one a thread, count x steps at most 20,000,000. Rows, steps, stride, measures and outputs are physics.batch's, in float64; it needs no GPU, no kernel cache and no determinism switch (each row steps alone, so the same call gives the same bits). A row whose contacts or constraints fill MuJoCo's arena fails the call PHYSICS_OVERFLOW. Use it to try a model before a sweep, and physics.batch for many rows. State: world derived. Rebuild after a source change. Keep results outside source-only projects. Never merge or hand-edit a derived result. Best for stepping one MuJoCo model on CPU, up to 256 rows. Not for thousands of rows: use physics.batch.

## Choice

- Best for: stepping one MuJoCo model on CPU, up to 256 rows
- Not for: thousands of rows
- Instead: `physics.batch`
- Costs: cpu on cpu, start 45.0 s, 10.0 s per call (estimate)
- Limits: a single world, or up to 256 rows, one a thread, count x steps at most 20,000,000; wall 1800 s
- Evidence (best_for, row): ops.py OPS['physics.run'] guidance
- Evidence (costs, estimate): design estimate: MuJoCo C steps a humanoid at tens of thousands of steps a second a core, one row a thread on 16 vCPU
- Evidence (limits, row): ops.py OPS['physics.run'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.batch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.run: writes out/measures.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.run: its guidance names mujoco

## Linked from

- [Record MuJoCo rollouts as qpos for a live browser simulator](../method/record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator.md) (`method:record-mujoco-rollouts-as-qpos-for-a-live-browser-simulator`) alternative to this
- [Gazebo Sim](../repo/gazebosim--gz-sim.md) (`repo:gazebosim/gz-sim`) alternative to this
- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-blender](../skill/render-box-blender.md) (`skill:render-box-blender`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-engineering-report-with-plots](../skill/render-box-engineering-report-with-plots.md) (`skill:render-box-engineering-report-with-plots`) uses this
- [render-box-explainer-film-of-a-simulation](../skill/render-box-explainer-film-of-a-simulation.md) (`skill:render-box-explainer-film-of-a-simulation`) uses this
- [render-box-failure-and-stress-test](../skill/render-box-failure-and-stress-test.md) (`skill:render-box-failure-and-stress-test`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-game-or-toy-physics-prototype](../skill/render-box-game-or-toy-physics-prototype.md) (`skill:render-box-game-or-toy-physics-prototype`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-interactive-simulation-demo](../skill/render-box-interactive-simulation-demo.md) (`skill:render-box-interactive-simulation-demo`) uses this
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-physics-experiment-explainer](../skill/render-box-physics-experiment-explainer.md) (`skill:render-box-physics-experiment-explainer`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-real-to-sim-reconstruction](../skill/render-box-real-to-sim-reconstruction.md) (`skill:render-box-real-to-sim-reconstruction`) uses this
- [render-box-real-to-sim-reconstruction-and-scene-capture](../skill/render-box-real-to-sim-reconstruction-and-scene-capture.md) (`skill:render-box-real-to-sim-reconstruction-and-scene-capture`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-sim-ready-asset-preparation](../skill/render-box-sim-ready-asset-preparation.md) (`skill:render-box-sim-ready-asset-preparation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-simulation-study](../skill/render-box-simulation-study.md) (`skill:render-box-simulation-study`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-box-solver-or-simulator-written-from-scratch](../skill/render-box-solver-or-simulator-written-from-scratch.md) (`skill:render-box-solver-or-simulator-written-from-scratch`) uses this
- [render-box-synthetic-dataset-with-labels](../skill/render-box-synthetic-dataset-with-labels.md) (`skill:render-box-synthetic-dataset-with-labels`) uses this
- [render-box-system-identification-and-parameter-fitting](../skill/render-box-system-identification-and-parameter-fitting.md) (`skill:render-box-system-identification-and-parameter-fitting`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [render-box-validation-against-experiment-or-theory](../skill/render-box-validation-against-experiment-or-theory.md) (`skill:render-box-validation-against-experiment-or-theory`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Abstract 3D motion design](../style/abstract-3d-motion-design.md) (`style:abstract-3d-motion-design`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Boat and underwater vehicle](../system/boat-and-underwater-vehicle.md) (`system:boat-and-underwater-vehicle`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Drone and aerial vehicle](../system/drone-and-aerial-vehicle.md) (`system:drone-and-aerial-vehicle`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Granular material and powders](../system/granular-material-and-powders.md) (`system:granular-material-and-powders`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this
- [Soft and continuum robot](../system/soft-and-continuum-robot.md) (`system:soft-and-continuum-robot`) uses this
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`) uses this
- [Structures under load](../system/structures-under-load.md) (`system:structures-under-load`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo computation guide](https://mujoco.readthedocs.io/en/stable/computation/index.html) · Reviewed 2026-12-12 · For physics.run, read the integrator and timestep from the MuJoCo model. Account for sample stride when comparing free motion with an analytic solution.
  **Limit** · Control passive forces and stop before contact. Collision response, friction and restitution require separate evidence.
- [MuJoCo Python bindings and native simulation steps](https://mujoco.readthedocs.io/en/stable/python.html) · Reviewed 2026-12-12 · physics.run uses MuJoCo C on CPU with separate state per row. Compare the same model, rows, steps and stride, including sample zero.
  **Limit** · A row holds its actuator input. A successful CPU run alone cannot validate GPU capacity or cross-engine numerical identity.
