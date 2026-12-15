# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- Calling a 3D scan a twin: no parameters, no logs, no rule.
- Overwriting parameters: the history is the product.
- Re-fitting on every log: the fit follows noise, and a sensor fault becomes "physics".
- Clocks: command and state logged on different clocks give a fake delay.
- Fitting on the same logs used to judge the twin.
- A twin for policy evaluation that looks right but was never correlated with real outcomes.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From robosimstudio examples/live/AGENTS.md (Apache-2.0).**
- The twin keeps its own folder, one scene file, recorded takes beside the reference clip and a report that names every departure from the real thing: the record shape for a twin replay operation (not built). See the reconstruction port for the finish definition.
- checked: 13 Dec 2026 against 6 files of robosimstudio/robosimstudio held on disk (50146 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.

**From i2rt-robotics/i2rt align-urdf-mjcf (MIT).**
- **Teaches:** one description is the source of truth (the URDF unless told otherwise) and the other is aligned to it, preserving kinematics and inertials: the "model in step" rule for a twin with two description files. Head only.
- checked: 13 Dec 2026 against 3 files of i2rt-robotics/i2rt held on disk (69768 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.
