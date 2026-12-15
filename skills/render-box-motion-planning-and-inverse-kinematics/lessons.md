# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- One IK seed, a local minimum, and a report that the pose is unreachable.
- Orientation error ignored because position looked right.
- Planning with visual meshes instead of collision shapes: slow and wrong.
- Checking collisions only at waypoints; the arm passes through a table edge between them.
- A path with no timing sent to position servos: the first step is a jump.
- The allowed-collision list left empty, so the gripper can never touch what it grasps.
- An optimiser stuck in a narrow gap with no sampled fallback.
- A plan never played in physics.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From kevinzakka/mink (Apache-2.0).**
- `kevinzakka/mink/README.md`
- **What it teaches that we lack.** The vocabulary of the IK library already in the image. Three things: tasks (objectives such as a frame pose), limits (inequalities such as joint ranges) and constraints (equalities that must hold, such as a planted foot). Each step solves a quadratic program for a velocity, integrated over a short step. Examples cover an arm, a bimanual pour with a relative task, a quadruped reach and a humanoid.
- **Mapping.** The request an inverse-kinematics step run in `sandbox.run` takes: tasks, limits, constraints, with those names. **Loop position:** define, build.
- **Does not transfer.** Teleoperation examples.
- checked: 13 Dec 2026 against 6 files of kevinzakka/mink held on disk (9164 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From wimblerobotics/ros2-copilot-skills (Apache-2.0).**
- `wimblerobotics/ros2-copilot-skills/smac-planner-hybrid-a-star/SKILL.md`
- **What it teaches that we lack.** Real parameter names and defaults for car-like planning. Search over (x, y, heading bin) with Dubins or Reeds-Shepp primitives and an analytic expansion to the goal. Defaults: `angle_quantization_bins` 72 (5 degrees), `minimum_turning_radius` 0.40 m, `max_planning_time` 5.0 s, `max_iterations` 1,000,000. For a differential drive use 0.1 to 0.4 m, never 0.
- **Mapping.** Planar path planning for wheeled and road vehicles, run in `sandbox.run`. **Loop position:** build.
- **Does not transfer.** Nav2 plugin wiring.
- checked: 13 Dec 2026 against 1 file of wimblerobotics/ros2-copilot-skills held on disk (7356 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From graph-robots/open-robot-skills (Apache-2.0).**
- `graph-robots/open-robot-skills/tools/curobo/SKILL.md`
- **What it teaches that we lack.** Lessons from wrapping a planner. State the tool frame and its offset (their Panda tool sits 0.1029 m along the hand axis). A collision buffer of −0.01 m shrinks the robot spheres by 1 cm to cut false IK failures against dense meshes. The wrapper broke across the library's v0.7 and v0.8 interfaces.
- **Mapping.** Inverse kinematics and path planning run in `sandbox.run`: tool frame explicit, clearance margin a named parameter, library version written beside the result. **Loop position:** build.
- checked: 13 Dec 2026 against 1 file of graph-robots/open-robot-skills held on disk (4990 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From arpitg1304/robotics-agent-skills (Apache-2.0).**
- `arpitg1304/robotics-agent-skills/skills/robotics-testing/SKILL.md`
- **What it teaches that we lack.** Known-value tests for kinematics. Forward kinematics of a Panda at zero joints gives the hand near (0.088, 0, 1.033) m within 0.01; a pose-to-joints-to-pose round trip closes within 1e-4; quaternion identity and inverse products hold to 1e-10.
- **Mapping.** First tests for an inverse-kinematics step. **Loop position:** verify.
- **Does not transfer.** ROS node tests.
- checked: 13 Dec 2026 against 1 file of arpitg1304/robotics-agent-skills held on disk (18737 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From ozkannceylan/mujoco-robotics-lab (Apache-2.0).**
- `ozkannceylan/mujoco-robotics-lab/AGENTS.md`
- **What it teaches that we lack.** An order for worked examples. Two-link arm (kinematics, Jacobian, IK, PD) → six-axis arm with Pinocchio → dynamics and force control (gravity compensation, impedance) → planning (collision checks, RRT*, TOPP-RA) → grasping. Rule: if Pinocchio computes a quantity, do not recompute it in MuJoCo.
- **Mapping.** The example ladder in both task skills. **Loop position:** define.
- **Does not transfer.** Their plan and to-do file layout.
- checked: 13 Dec 2026 against 1 file of ozkannceylan/mujoco-robotics-lab held on disk (12896 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.
