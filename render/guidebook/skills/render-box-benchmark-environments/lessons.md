# Lessons

When a produced environment fails one of the five checks, or a verdict in `docs/benchmarks/catalogue.json` proves
wrong once a suite is run, add one line below as a rule, its reason and the check that taught it. Keep only rules
that still hold, and prune the list at each release.

## Rules

- Keep a drawer's or door's open and closed thresholds in `env/objects.json`, not in the success rule: suites keep
  them with the object, and the rule then names only the object and joint (writing LIBERO's drawer task, 13 Dec 2026).
- Name every region as a site in the MJCF: the success rule and the reset distribution then share one name
  (the same task).
- A goal site's position is a model edit, not simulator state: give it its own named column in the frozen episode
  list, or a replayed episode has the wrong goal (writing Meta-World's reach task, 13 Dec 2026).
- A verdict is a reading of the suite's files, not a run: say "written, not run" until one of the five checks has
  a number.
