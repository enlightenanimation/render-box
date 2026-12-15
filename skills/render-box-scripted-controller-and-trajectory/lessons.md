# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- Tuning gains at the simulation rate and reporting them as the controller.
- A reference that jumps: the "tracking error" is the reference's fault.
- Torque with no limit, motors with no lag: results no hardware can repeat.
- Calling `physics.control` once a simulation step for a long run (thousands of round trips).
- Reading stability from frames instead of `diverged`, `limits` and `penetration`.
- One nominal run reported as robust.
- Sending torques to position actuators, or targets to motors, because step 1 was skipped.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From google-deepmind/mujoco (Apache-2.0).**
- `google-deepmind/mujoco/doc/skills/python/SKILL.md`
- **Does not transfer.** Their C examples.
- checked: 13 Dec 2026 against 2 files of google-deepmind/mujoco held on disk (27595 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From google-deepmind/mujoco (Apache-2.0).**
- `google-deepmind/mujoco/doc/skills/parity/SKILL.md`
- **What it teaches that we lack.** How to tell a real CPU-against-GPU physics difference from chaos. Three levels: (1) one forward pass on identical states, comparing fields in pipeline order; (2) one GPU step from each of T recorded CPU states, so error cannot accumulate; (3) open-loop rollout beside a float32-perturbed CPU shadow rollout: only divergence earlier than the shadow is a fault. Contact dynamics amplify a 1e-7 difference.
- **Mapping.** Judging `physics.batch` (MuJoCo Warp, float32) against `physics.run` (float64) before a sweep is trusted. **Loop position:** verify.
- **Does not transfer.** Needs a float32 CPU build for the strictest comparison; we do not have one.
- checked: 13 Dec 2026 against 1 file of google-deepmind/mujoco held on disk (28499 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From google-deepmind/mujoco (Apache-2.0).**
- `google-deepmind/mujoco/doc/skills/accelerated/SKILL.md`
- **What it teaches that we lack.** Sizing and limits of the GPU backends. GPU backends are float32 with pre-allocated contact buffers: `nconmax` and `njmax` are per world (example `nworld=4096, nconmax=64, njmax=256`); MJX reads `max_geom_pairs` and `max_contact_points` from `<numeric>`. Check the feature table before relying on noslip or a solver.
- **Mapping.** `physics.batch` parameters and its failure messages. **Loop position:** build.
- **Does not transfer.** JAX workflow (`vmap`, `scan`): `physics.batch` hides it.
- checked: 13 Dec 2026 against 1 file of google-deepmind/mujoco held on disk (13186 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From google-deepmind/robotics-antigravity-plugin (Apache-2.0).**
- `google-deepmind/robotics-antigravity-plugin/plugins/robotics/skills/mujoco-playground-rl/SKILL.md`
- **What it teaches that we lack.** Numeric presets by task family, from Google DeepMind's Playground skill. Locomotion and hands at 50 Hz: simulation timestep 0.005 s, control 0.02 s, solver iterations 6, line-search iterations 10, `nconmax` 32 to 48, `njmax` 128 to 192. Tabletop arms at 20 Hz: 0.005 s and 0.05 s, iterations 8, `ccd_iterations` 35. Replace colliding meshes with primitives (stated 4 times faster on MJWarp). Turn `warn_overflow` off in training or throughput collapses.
- **Mapping.** Defaults in the humanoid, quadruped and arm cells; `physics.batch`. **Loop position:** build.
- **Does not transfer.** Training commands; real-robot extras.
- checked: 13 Dec 2026 against 6 files of google-deepmind/robotics-antigravity-plugin held on disk (23656 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From premsuggu/mpc-ilqr-mujoco (MIT).**
- `premsuggu/mpc-ilqr-mujoco/AGENTS.md`
- **What it teaches that we lack.** A fixed regression order for any controller change. After touching the optimiser, verify in order and never skip: (1) standing at real gravity (bounded cost, small drift, height held, controls not frozen); (2) a different static posture; (3) only then walking. A change may not trade standing stability for walking progress.
- **Mapping.** The verify section of the controller skill, and of a predictive controller run in `sandbox.run`: a ladder of cases, each compared with its stored baseline. **Loop position:** verify, compare.
- **Does not transfer.** Their plan-document rules.
- checked: 13 Dec 2026 against 1 file of premsuggu/mpc-ilqr-mujoco held on disk (21734 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From TimSchneider42/franky (MIT).**
- `TimSchneider42/franky/AGENTS.md`
- **What it teaches that we lack.** How a mature arm library keeps scripts safe. Never write a 1 kHz loop in Python: the library tracks at 1 kHz while the script updates targets at its own rate. Motions default to 5 % of the robot's velocity, acceleration and jerk limits (`relative_dynamics_factor = 0.05`) and are raised deliberately. Impedance and torque motions never finish by themselves and need an explicit end.
- **Does not transfer.** Real-robot real-time setup.
- checked: 13 Dec 2026 against 1 file of TimSchneider42/franky held on disk (8904 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From MP-AI-20/mechanical-engineering-skills (MIT).**
- `MP-AI-20/mechanical-engineering-skills/skills/robot-trajectory/SKILL.md`
- **What it teaches that we lack.** Closed-form facts for reference generators. Trapezoid: if Δq ≤ v_max²/a_max the profile is triangular and never reaches v_max. Quintic with zero end velocity and acceleration: peak velocity 1.875 Δq/T at T/2. Seventh degree adds zero jerk at the ends.
- **Mapping.** Checks on a retimed trajectory and in the arm cell: peak velocity of a generated quintic must equal 1.875 Δq/T. **Loop position:** verify.
- **Does not transfer.** The Denavit-Hartenberg section: we read kinematics from the model.
- checked: 13 Dec 2026 against 1 file of MP-AI-20/mechanical-engineering-skills held on disk (6553 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.

**From wimblerobotics/ros2-copilot-skills (Apache-2.0).**
- `wimblerobotics/ros2-copilot-skills/controller-frequency-tuning/SKILL.md`
- **What it teaches that we lack.** Choosing a control rate. The rate must be achievable: a controller that takes 40 ms cannot run above 25 Hz. Typical mobile-base rates: 10 Hz minimum for pursuit, 20 Hz usual, 30 Hz for fast robots, 50 Hz and above only with a cheap law.
- **Mapping.** The controller skill: report compute time per step beside the control period and refuse a rate the controller cannot meet. **Loop position:** define, verify.
- **Does not transfer.** Nav2 parameter files.
- checked: 13 Dec 2026 against 1 file of wimblerobotics/ros2-copilot-skills held on disk (7107 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.
