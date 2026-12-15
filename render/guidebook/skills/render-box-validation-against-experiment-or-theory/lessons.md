# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- Tuning a parameter until the case passes, then calling it validated.
- One resolution only: agreement by luck of the step size.
- Comparing at a singular point (a cavity corner, a point load): compare away from it.
- Tolerance chosen after seeing the result.
- Mixing verification and validation: a solver can be right about the wrong equations.
- A benchmark number copied from memory or a forum instead of the paper.
- Reporting per cent error of a quantity near zero.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From HeshamFS/materials-simulation-skills/skills/verification-validation/benchmark-and-mms-planner/SKILL.md (Apache-2.0).**
- **Teaches:** choose the method by question: manufactured solution when code correctness is in doubt; canonical benchmark when the physical model is in doubt; grid and time refinement whenever a result backs a claim; uncertainty propagation when inputs were calibrated or measured. Acceptance heuristic: observed order at least the formal order less 10% (high risk) or 20%, never below 1.0; the source calls this a screening rule, not a bound. Keep discretisation error and model error apart in the report. **Maps to:** `physics.batch` over resolutions, `sandbox.run` for the order fit. **
- checked: 13 Dec 2026 against 1 file of HeshamFS/materials-simulation-skills held on disk (11678 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From HeshamFS convergence-study and simulation-validator (Apache-2.0).**
- **Teaches:** three resolutions, observed order, extrapolated value; and checks in three stages (before, during, after the run). Heads only. The NASA grid-convergence tutorial (public domain) is the reference for the index; its 1.25 safety factor for three grids was seen in the fetched page.
- checked: 13 Dec 2026 against 2 files of HeshamFS/materials-simulation-skills held on disk (29117 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.
