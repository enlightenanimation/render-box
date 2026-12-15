# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules


## Common failures and their fixes

- A grid over six parameters.
- Sweeping what the batch cannot vary (expecting rows to differ in mass).
- Averaging away unstable rows.
- An optimum on a bound reported as the best design.
- An optimiser that found a simulator artefact (a design that gains energy from contact).
- Paying the kernel compile on every call for want of the cache.
- No nominal row to compare against.
- Reporting a failure rate from random noise as if it were a search.
- Counting solver blow-ups as design failures, or hiding them.
- "No failures in 1,000 runs" with no statement of coverage.
- Disturbances outside anything the real system meets.
- One counterexample reported 300 times as 300 failures.
- Testing the open-loop model when the person meant the controller.
