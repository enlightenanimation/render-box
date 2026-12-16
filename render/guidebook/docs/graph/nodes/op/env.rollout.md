# env.rollout

Render Box operation · `op:env.rollout`

Runs a policy in the loop of one robot environment package (render.robot_env.v1, checked first with render env lint) and scores it.

- Source: ops.py (OPS['env.rollout'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: env.rollout, 策略环境回放

## Guidance

Runs a policy in the loop of one robot environment package (render.robot_env.v1, checked first with render env lint) and scores it. package is a .zip of the folder that holds env/ and hidden/. policy is your own policy.py, which defines act(obs) and returns the action (obs is a dict of arrays by the keys of observe.json; an optional reset() is called before each episode), an actions.npz whose actions array [episode, step, action] is replayed open loop, or a policy.json of the policy contract ({kind: mlp, linear or pd_targets, obs: [observation keys in order], act_dim, hidden, activation: tanh, obs_norm: {mean, std} or null, act_scale}) with its weights.npz as weights (W0, b0, W1, b1, ..., each W [in, out]; the action is tanh of the last layer times act_scale; pd_targets holds targets [row, action] and an optional hz, and no weights). Episodes are rows of the package's frozen list hidden/episodes.npz (episodes, default every row) or count new resets drawn from seed; up to 256 a call. Each episode runs to success (when eval.json says end_on_success), to the horizon, or until the state diverges. out/metrics.json gives success_rate with its Wilson 95% interval, mean_return, mean_steps and diverged, and keeps two verdicts apart: no_divergence (no episode diverged) and success_pass (success_rate at least min_success_rate, default 0.5); pass needs both. randomize is a .json of what changes by episode, drawn from its own seed: scale ranges [lo, hi] for body_mass, geom_friction, dof_damping, dof_frictionloss, dof_armature and actuator_gain (one draw an episode, the whole model scaled from its own values), action_delay_steps [lo, hi] (whole control steps the action arrives late), action_lag_s [lo, hi] (the time constant of a first-order actuator lag on the action), and action_noise and observation_noise (standard deviations; the policy sees the noisy observation and the recording keeps the true one). Then rollouts.npz also holds randomized [episode, parameter], report.json names the parameters, recorded actions are the ones that reached the actuators, and metrics.json's randomization gives each parameter's success rate in the lower and the upper half of its draws; out/rollouts.npz holds success, returns, steps and diverged by episode, and with record states also states [episode, step, nq + nv], actions, rewards and observations [episode, step + 1, numbers] (the keys side by side, row 0 the reset), NaN after an episode ends; out/report.json carries the versions and output_hash. Episodes run one after another, so the same call gives the same output_hash on one machine. The runtime drives joint_position, joint_velocity and torque controllers directly, and with ik_pose, osc_pose or mocap_weld the action is a step of the end effector [dx, dy, dz] then the gripper, by position only. Prove a package before you publish it: a policy that returns zeros should score 0 and the scripted expert 1. With poses true it also writes out/poses.json: for each episode, at its reset, the world pose [x, y, z, qw, qx, qy, qz] of every named body and site and of robot_base, for writers of episode files. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. Best for running and scoring a policy in an environment package. Not for training the policy: use policy.train.

## Choice

- Best for: running and scoring a policy in an environment package
- Not for: training the policy
- Instead: `policy.train`
- Costs: cpu on cpu, start 45.0 s, 5.0 s per call (estimate)
- Limits: up to 256 a call; each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a ; wall 3600 s
- Evidence (best_for, row): ops.py OPS['env.rollout'] guidance
- Evidence (costs, estimate): design estimate, not a live call: MuJoCo C steps a tabletop arm scene thousands of steps a second on one core, an episode is a few thousand steps plus the polic
- Evidence (limits, row): ops.py OPS['env.rollout'] params and guidance
- Evidence (instead, row): ops.py OPS['policy.train'] guidance
- Empty for want of evidence: model, costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row env.rollout: writes out/metrics.json

## Linked from

- [render-box-benchmark-environments](../skill/render-box-benchmark-environments.md) (`skill:render-box-benchmark-environments`) uses this
- [render-box-imitation-learning-and-small-vision-language-action-policies](../skill/render-box-imitation-learning-and-small-vision-language-action-policies.md) (`skill:render-box-imitation-learning-and-small-vision-language-action-policies`) uses this
- [render-box-imitation-learning-from-demonstrations](../skill/render-box-imitation-learning-from-demonstrations.md) (`skill:render-box-imitation-learning-from-demonstrations`) uses this
- [render-box-policy-or-controller-evaluation](../skill/render-box-policy-or-controller-evaluation.md) (`skill:render-box-policy-or-controller-evaluation`) uses this
- [render-box-reinforcement-learning-policy](../skill/render-box-reinforcement-learning-policy.md) (`skill:render-box-reinforcement-learning-policy`) uses this
- [render-box-robotics-export](../skill/render-box-robotics-export.md) (`skill:render-box-robotics-export`) uses this
- [render-box-scripted-controller-and-trajectory](../skill/render-box-scripted-controller-and-trajectory.md) (`skill:render-box-scripted-controller-and-trajectory`) uses this
- [render-box-sim-to-real-preparation](../skill/render-box-sim-to-real-preparation.md) (`skill:render-box-sim-to-real-preparation`) uses this
- [render-box-teleoperation-and-demonstration-data](../skill/render-box-teleoperation-and-demonstration-data.md) (`skill:render-box-teleoperation-and-demonstration-data`) uses this
- [Articulated objects and furniture](../system/articulated-objects-and-furniture.md) (`system:articulated-objects-and-furniture`) uses this
- [Bimanual and mobile manipulator](../system/bimanual-and-mobile-manipulator.md) (`system:bimanual-and-mobile-manipulator`) uses this
- [Cloth, rope and thin shells](../system/cloth-rope-and-thin-shells.md) (`system:cloth-rope-and-thin-shells`) uses this
- [Crowds, traffic and agents](../system/crowds-traffic-and-agents.md) (`system:crowds-traffic-and-agents`) uses this
- [Custom mechanism, actuator and home-built robot](../system/custom-mechanism-actuator-and-home-built-robot.md) (`system:custom-mechanism-actuator-and-home-built-robot`) uses this
- [Dexterous hand](../system/dexterous-hand.md) (`system:dexterous-hand`) uses this
- [Drone and aerial vehicle](../system/drone-and-aerial-vehicle.md) (`system:drone-and-aerial-vehicle`) uses this
- [Factory cell, conveyor and warehouse](../system/factory-cell-conveyor-and-warehouse.md) (`system:factory-cell-conveyor-and-warehouse`) uses this
- [Fixed-base arm and gripper](../system/fixed-base-arm-and-gripper.md) (`system:fixed-base-arm-and-gripper`) uses this
- [Human body and biomechanics](../system/human-body-and-biomechanics.md) (`system:human-body-and-biomechanics`) uses this
- [Humanoid](../system/humanoid.md) (`system:humanoid`) uses this
- [Quadruped and legged robot](../system/quadruped-and-legged-robot.md) (`system:quadruped-and-legged-robot`) uses this
- [Rigid bodies and contact](../system/rigid-bodies-and-contact.md) (`system:rigid-bodies-and-contact`) uses this
- [Road vehicle and driving](../system/road-vehicle-and-driving.md) (`system:road-vehicle-and-driving`) uses this
- [Soft bodies, elastic solids and soft robots](../system/soft-bodies-elastic-solids-and-soft-robots.md) (`system:soft-bodies-elastic-solids-and-soft-robots`) uses this
- [Wheeled and tracked robot](../system/wheeled-and-tracked-robot.md) (`system:wheeled-and-tracked-robot`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [MuJoCo documentation: simulation](https://mujoco.readthedocs.io/en/stable/computation/index.html) · Reviewed 2026-12-13 · env.rollout steps a package's scene with mj_step, a whole number of simulation steps a control step, and reads success from the state each step.
  **Limit** · Render Box's rollout is its own loop over MuJoCo C, one episode after another on CPU; it is not robomimic's or Gymnasium's vector runner, and a task-space controller is refused.
- [MuJoCo documentation: modeling](https://mujoco.readthedocs.io/en/stable/modeling.html) · Reviewed 2026-12-14 · env.rollout's randomize scales body mass and inertia, geom friction, joint damping, frictionloss and armature, and actuator gain and bias terms, the model parameters this chapter defines.
  **Limit** · The scales act on the compiled model's own arrays, one draw an episode for the whole model; the action delay and the first-order lag are applied to the action in Render Box's loop, not as MuJoCo actuator dynamics.
