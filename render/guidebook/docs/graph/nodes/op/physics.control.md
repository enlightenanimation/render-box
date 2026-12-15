# physics.control

Render Box operation · `op:physics.control`

Drives one MuJoCo model (MJCF .xml, with its meshes as further inputs) step by step with MuJoCo C (Apache-2.0), for a controller, a policy or an agent that acts on what it sees.

- Source: ops.py (OPS['physics.control'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: controller rollout, physics.control, simulate a controller, 控制器仿真

## Guidance

Drives one MuJoCo model (MJCF .xml, with its meshes as further inputs) step by step with MuJoCo C (Apache-2.0), for a controller, a policy or an agent that acts on what it sees. A call may reset (reset true, or keyframe), set qpos and qvel, holds ctrl (one number an actuator) for steps steps (default 1, 0 only observes), and writes out/obs.json: time, qpos, qvel, act, ctrl, sensordata by sensor name, contacts (geoms, distance, normal force), the largest velocity over the steps, MuJoCo's warnings and diverged (an unstable or non-finite state, after which the next call starts from the model's initial state); frames true renders the state after the steps from cameras (the model's own, by name, or free; at most 4) at frame_size into out/frames/ (RGB and depth, as physics.run's verification frames). For many calls, open a session of this op (op_family physics.control): it keeps the model compiled and its state between calls, so each call continues where the last one ended while it names the same model files, and starts again when they change or reset is true. Every answer carries the whole state and names it (from_state, state), so any call can be repeated from it; close the session when done, since it holds a machine. A session that declares limits.memory_gib 4 shares its host. controller joint_pd holds the motors named by arm at joint_target (one joint position each; kp in 1/s^2, kd), with gravity and joint damping cancelled. controller predictive (in-hand manipulation, a dexterous hand turning a held object) is MuJoCo MPC's predictive sampling: every replan steps (5) it rolls samples (16) noisy copies of the plan horizon (25) steps ahead on a copy of the state, noise a share (0.1) of each actuator's range, and keeps the cheapest at moving the object's site end_effector to target and target_quat; it writes ctrl for the actuators in arm (all by default) and reports error_m, error_rad and plan_cost. A controller moves a site instead of you writing ctrl: controller ik_pose (joint position targets by damped least squares, for position actuators; damping), osc_pose (joint torques of a spring at the site with gravity cancelled, for motors; kp, kd) or mocap_weld (moves the mocap body named by mocap, which the model welds to the hand) takes end_effector (a site name) and target ([x, y, z] in metres, world frame) and steers toward it on every step of the call, never more than 0.1 m ahead of the site; arm names the actuators it drives (default all, on hinge or slide joints) and ctrl still sets the others, a gripper say. With target_quat ([w, x, y, z], world frame) ik_pose and osc_pose turn the site to that orientation as well, never more than 0.5 rad ahead, and the answer adds quat and error_rad; without it they control position only. The answer's controller block gives the site's position and error_m, so step until error_m is small. controller base_velocity drives a base that moves on two slide joints and a turning hinge: arm names their three actuators in that order (motors or velocity actuators; kp in 1/s for motors) and base_velocity is [forward m/s, left m/s, turn rad/s] in the base's own frame; the answer gives the velocity reached and its error. A base on wheels is driven by ctrl. mocap with mocap_pose ([x, y, z] or with a quaternion w x y z) places a mocap body, and equality_on and equality_off switch the model's named equality constraints, to attach and release a weld; the answer lists every mocap pose and equality switch, and a reset restores the model's own. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for step-by-step MuJoCo control for an agent. Not for batch sweeps: use physics.batch.

## Choice

- Best for: step-by-step MuJoCo control for an agent
- Not for: batch sweeps
- Instead: `physics.batch`
- Costs: cpu on cpu, start 45.0 s, 1.0 s per call (estimate)
- Limits: at most 4) at frame_size into out/frames/ (RGB and depth, as physics; kp, kd) or mocap_weld (moves the mocap body named by mocap, which the model welds to the hand) takes end_effector (a site name) and target (; With target_quat ([w, x, y, z], world frame) ik_pose and osc_pose turn the site to that orientation as well, never more than 0; wall 900 s
- Evidence (best_for, row): ops.py OPS['physics.control'] guidance
- Evidence (costs, estimate): design estimate: MuJoCo C steps a 2-link arm and a box thousands of steps a second, and one EGL frame of 320 x 240 takes about 0.13 s on a render-cpu-film machi
- Evidence (limits, row): ops.py OPS['physics.control'] params and guidance
- Evidence (instead, row): ops.py OPS['physics.batch'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row physics.control: writes out/obs.json
- uses [mujoco](../tool/mujoco.md) (`tool:mujoco`): ops.py row physics.control: its guidance names mujoco

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-benchmark-task-with-verifier](../skill/render-box-benchmark-task-with-verifier.md) (`skill:render-box-benchmark-task-with-verifier`) uses this
- [render-box-course-lab-and-tutorial](../skill/render-box-course-lab-and-tutorial.md) (`skill:render-box-course-lab-and-tutorial`) uses this
- [render-box-cutout-inpaint](../skill/render-box-cutout-inpaint.md) (`skill:render-box-cutout-inpaint`) uses this
- [render-box-demonstration-generation](../skill/render-box-demonstration-generation.md) (`skill:render-box-demonstration-generation`) uses this
- [render-box-digital-twin](../skill/render-box-digital-twin.md) (`skill:render-box-digital-twin`) uses this
- [render-box-failure-and-stress-test](../skill/render-box-failure-and-stress-test.md) (`skill:render-box-failure-and-stress-test`) uses this
- [render-box-game-engines-physics](../skill/render-box-game-engines-physics.md) (`skill:render-box-game-engines-physics`) uses this
- [render-box-hardware-design-check](../skill/render-box-hardware-design-check.md) (`skill:render-box-hardware-design-check`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-mapping-localisation-and-navigation](../skill/render-box-mapping-localisation-and-navigation.md) (`skill:render-box-mapping-localisation-and-navigation`) uses this
- [render-box-motion-planning-and-inverse-kinematics](../skill/render-box-motion-planning-and-inverse-kinematics.md) (`skill:render-box-motion-planning-and-inverse-kinematics`) uses this
- [render-box-parameter-sweep-and-design-optimisation](../skill/render-box-parameter-sweep-and-design-optimisation.md) (`skill:render-box-parameter-sweep-and-design-optimisation`) uses this
- [render-box-parameter-sweep-robustness-and-design-optimisation](../skill/render-box-parameter-sweep-robustness-and-design-optimisation.md) (`skill:render-box-parameter-sweep-robustness-and-design-optimisation`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-robot-or-mechanism-model](../skill/render-box-robot-or-mechanism-model.md) (`skill:render-box-robot-or-mechanism-model`) uses this
- [render-box-ros-2-and-robot-software-integration](../skill/render-box-ros-2-and-robot-software-integration.md) (`skill:render-box-ros-2-and-robot-software-integration`) uses this
- [render-box-scene-and-task-environment](../skill/render-box-scene-and-task-environment.md) (`skill:render-box-scene-and-task-environment`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sensor-simulation](../skill/render-box-sensor-simulation.md) (`skill:render-box-sensor-simulation`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-single-simulation-study](../skill/render-box-single-simulation-study.md) (`skill:render-box-single-simulation-study`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Boat and underwater vehicle](../system/boat-and-underwater-vehicle.md) (`system:boat-and-underwater-vehicle`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Drone and aerial vehicle](../system/drone-and-aerial-vehicle.md) (`system:drone-and-aerial-vehicle`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Fracture and destruction](../system/fracture-and-destruction.md) (`system:fracture-and-destruction`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this
- [Road vehicle and driving](../system/road-vehicle-and-driving.md) (`system:road-vehicle-and-driving`) uses this
- [Soft and continuum robot](../system/soft-and-continuum-robot.md) (`system:soft-and-continuum-robot`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo controls and forward dynamics](https://mujoco.readthedocs.io/en/stable/programming/simulation.html) · Reviewed 2026-12-12 · physics.control accepts one ctrl value per actuator, held for steps. Zero steps observes state. Check reset, keyframe and input identity when interpreting session continuity.
  **Limit** · The worker refreshes derived data after integration. Position, velocity and sensor observations have different meanings. No per-step control sequence is consumed by a single call.
