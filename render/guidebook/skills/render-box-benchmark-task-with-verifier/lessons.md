# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- The verifier scores the simulator: an instance explodes or interpenetrates, so every submission fails.
- A success flag that is true at reset (object spawned inside the goal).
- Too few episodes: a 5-point gain reported from 50 trials.
- A visible file leaks the answer (a practice scene that equals a hidden one).
- A time in the metric, so the machine's speed sets the score.
- A dense reward used as the score: it ranks shaping, not success.
- Instances that differ only by seed when the physics is deterministic: they are one instance.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From ManfredCh/Lyapunov mujoco-audit, mujoco-parity, mujoco-playground-rl (Apache-2.0).**
- **What it teaches that we lack.** Three checks a benchmark task should run on itself before it scores anyone.
- 1. **Asset battery.** Every prop passes a static MJCF check and then a fixed set of ten dynamic scenes (collision cover, cavities, hinges, friction, resistance to penetration). The output is one JSON of statuses and one contact sheet. Shape-dependent results are read with judgement: a ball is not expected to stack.
- 2. **Back-end parity.** Freeze the asset hash, seed, step, control vector and start state; run the pair; compare observation error, safety peaks and completion; keep the first divergent frame with both readings.
- 3. **Policy evaluation with a null arm.** Train first with 2 worlds and 1 update to prove the entry point. Evaluate by checking the model and weight hashes, then running zero action and the policy as a pair in a fresh CPU simulation, keeping each verdict, end reason and replay.
- **Mapping.** Battery = `physics.run` scenes with `physics.measure` (penetration, energy, limits) after `mesh.collision`; parity = two `physics.run` calls and `measure.replay`; null arm = the "0 on empty" verifier rule extended to policies, run in `sandbox.run`. **Loop position:** after the scene check, before hidden instances are branched.
- checked: 13 Dec 2026 against 3 files of ManfredCh/Lyapunov held on disk (1822 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From openrobokit/roboskills tools/mujoco (MIT).**
- **What it teaches that we lack.** A rollout that leaves one diagnostics file a verifier can trust: frames, physical seconds, maximum penetration in metres, warnings, per-frame contact pairs with normal force in newtons, and SHA-256 of the scene and of the state. Controls outside an actuator's range are refused, never clipped; an existing output folder is refused.
- **Mapping.** `physics.control` plus `physics.measure`; add the two hashes and the refuse-out-of-range rule to the task's oracle run, so a submission cannot pass by saturating actuators. **Loop position:** oracle and verifier steps.
- checked: 13 Dec 2026 against 1 file of openrobokit/roboskills held on disk (4068 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.
