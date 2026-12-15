# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- Fitting friction, damping and inertia together from one motion: they trade off; values wander.
- A motion that never excites the parameter: the fit returns the prior and looks converged.
- A value on its bound reported as a result.
- Fitting through too large a timestep: passes on the fit, fails `dt_half_m`.
- Ignoring delay: 10 to 20 ms of lag is read as extra damping.
- Differentiating noisy positions twice for acceleration: filter first, or fit in positions.
- Mass and friction confused in a slide: fit mass from statics first.
- Units: grams, millimetres and degrees in a file MuJoCo reads as kilograms, metres and radians.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From raw.githubusercontent.com/google-deepmind/mujoco/main/python/mujoco/sysid/README.md (Apache-2.0).**
- **Teaches:** the official toolbox behind a later version of `physics.fit` (not built): several recorded sequences fitted at once, controls replayed from the log, residual on sensors as well as positions, inertia parameterised so it stays physical, gains and delay as parameters, confidence intervals, a saved report. Names read in source: `optimize`, `build_residual_fn`, `ModelSequences`, `TimeSeries.from_control_names`, `body_inertia_param`, `apply_pdgain`, `calculate_intervals`, `save_results`, `default_report`. **
- checked: 13 Dec 2026 against 2 files of google-deepmind/mujoco held on disk (27595 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From thanhndv212/figaroh-plus/skills/figaroh-setup-optimal and figaroh-setup-calibration (Apache-2.0).**
- **Teaches:** design the exciting trajectory before recording (conditioning of the regressor is the objective) and do kinematic calibration before dynamics. Heads only.
- checked: 13 Dec 2026 against 2 files of thanhndv212/figaroh-plus held on disk (20007 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.
