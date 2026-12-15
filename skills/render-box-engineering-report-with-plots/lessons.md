# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Common failures and their fixes

- Pretty contours, no convergence study: the most repeated complaint in r/fea's top posts of the year.
- A number in the text that no longer matches the run after a re-run.
- A stress read at a singular corner or a point load and reported as the peak.
- Residuals shown as proof of convergence while the monitored quantity still drifts.
- Units missing or mixed (mm with Pa).
- A colour map that hides the result, or a scale clipped to look safe.
- Validation against a case the model was tuned on.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From microsoft/discovery phy-openfoam (MIT).**
- **What it teaches that we lack.** The writer of a simulation report never decides whether the result is accepted.
- 1. Before any run, write the case and a scientific contract (what will be measured and what counts as passing), then freeze both.
- 2. Run the solver in a sandbox. A deterministic gate reads the evidence and returns one of four verdicts: accept, reject, inconclusive, correct and rerun.
- 3. The report may say "accepted" only when the gate said so on a live run.
- 4. All new inputs, logs, analyses, exports and the report sit in one results folder with a manifest that records the source revision and run identifiers; a status question about an old run creates nothing.
- **Does not transfer.** Their runtime is a separate command-line program and container, not read. OpenFOAM is GPL: a separate program only, and Render Box has no CFD operation today.
- checked: 13 Dec 2026 against 1 file of microsoft/discovery held on disk (22516 characters); its licence was read as MIT when pulled; the terms of the note were matched against that text by script.
