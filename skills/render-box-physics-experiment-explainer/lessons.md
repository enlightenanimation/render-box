# Lessons

These rules come from published practice and from reading the tools; the take named last was run through the judge. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Measure the quantity from the simulation trace before drawing anything. Otherwise: a pretty film of a wrong result.
- Use the finite-amplitude correction for a pendulum above 10 degrees. Otherwise: the small-angle period is off by more than 1 percent and the check fails for a true simulation. Source: https://en.wikipedia.org/wiki/Pendulum_(mechanics)
- Draw the apparatus from the trace; never keyframe it by hand. Otherwise: the drawing and the numbers disagree.
- Judge change against the frame half a period after frame 1, not the last frame. Otherwise: a periodic take fails because its last frame returns near its first; the first take measured 0.043 first-to-last and 0.019 at half a period, so the limit is min_changed 0.01 for a small apparatus.
- Use a symplectic or small enough time step and report energy drift. Otherwise: energy grows and the demo shows a law broken. Source: https://mujoco.readthedocs.io/en/stable/computation/index.html
- Frame the whole apparatus, pivot to the bob's full swing, before any style pass. Otherwise: a Cycles pendulum whose bob was parented without aiming the camera sat mostly off the top edge, covered 0.2 % of the frame and read 0.005 changed (cross cells 14 and 32, 14 Dec 2026).
