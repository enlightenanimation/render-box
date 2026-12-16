# Lessons

When a procedure's merge clashes for a reason this page did not warn about, add one line below as a rule, its reason
and the merge answer that taught it. Keep only rules that still hold, and prune the list at each release.

## Rules

- Write the assembly on trunk before branching: a recipe that names every part, and a stub file at each part's path.
  Parts that only replace their own stub merge with no clash; parts that each add their path to the recipe touch the
  same lines of `sources` and clash as `diff3`.
- A file every member writes (`verdict.json`, a shared notes file) clashes on the second merge: delete it on the
  member branches after the group closes, before merging.
