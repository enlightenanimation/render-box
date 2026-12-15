# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- A lab that needs a GPU or a 10 GB install: most learners never reach step 1. ("installing ROS 2 is a nightmare" is the hook of one of r/ROS's top posts of the year.).
- An autograder that compares with one stored array: a correct method with another seed fails.
- The timestep in the model and in the learner's control loop disagree; nothing in the lab says so.
- A black-box stack as the first lab (a full navigation stack): learners ask for the from-scratch version.
- No physical check, so a wrong sign passes because the plot "looks right".
- The solution leaks in the starter's git history or in a visible folder.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From arpitg1304/robotics-agent-skills skills/mujoco (Apache-2.0).**
- **What it teaches that we lack.** The debugging content a lab on rigid-body simulation should teach, in the order a student meets it.
- 1. **Tuning order for contact trouble:** fix modelling bugs first (start-up overlap, concave mesh used as a hull, bad inertia, units), then integrator, then time step, then friction cone, then contact stiffness and friction settings.
- 2. **Symptom, cause, fix table** (nine rows): explodes; explodes only at actuator saturation; sinks; hovers; grasp slips; jitters at rest; thin parts tunnel; a mug acts solid; actuator does nothing.
- 3. **Silent reset:** the simulator can reset a diverged state by itself, so a broken run looks merely wrong. A lab autograder must count solver warnings and non-finite state as failure.
- 4. **Determinism test:** two rollouts from the same keyframe and controls must match exactly.
- 5. **Checklist of fifteen items** (angle units, integrator, separate visual and collision shapes, mass ratios under about 1000 to 1, no overlap at the start pose, named access, version pinned).
- **Does not transfer.** GPU back-end notes (no GPU physics op is offered today).
- checked: 13 Dec 2026 against 1 file of arpitg1304/robotics-agent-skills held on disk (20462 characters); its licence was read as Apache-2.0 when pulled; the terms of the note were matched against that text by script.
