# Run parallel fix agents on file-disjoint batches with one coordinator verify

Method · `method:run-parallel-fix-agents-on-file-disjoint-batches-with-one-coordinator-verify`

A coordinator groups findings into lots that own disjoint files, launches each batch's agents in one message with an explicit file list and a no-build/no-test/no-commit rule, keeps new batches away from files still owned, then builds and tests once after all lots land.

- Source: https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/subagent-batches/SKILL.md
- Also called: deephunt, file ownership lots, multi-agent fix sweep, parallel agents, subagent batches

## When to use

Many independent fixes (a review report, an audit, a migration) must land quickly without agents colliding.

## Decide

Draw lot boundaries by file set, not by severity; agents edit only; the coordinator alone compiles and tests.

## Inputs

A prioritised finding list agreed with the user, the repository, worktrees.

## Method

Read the reports yourself and get scope agreement before launching. Split into lots whose file lists never overlap; deferred scopes get comment-only lots. Each agent prompt names the report sections, its owned files, tells it to re-read the current code before editing because findings drift, and forbids builds, tests and commits. Launch a batch's agents in parallel; run batches as sequential rounds and free a file only when its owner finishes. After all lots land, run focused checks with limited jobs and widen only where changed owners require. In the PR-per-area variant each area worker opens a verified PR that an independent adversarial reviewer must pass before merge.

## Expected artifact

One coherent set of edits (or one PR per area) and a single verification run.

## Check

Build and focused tests pass once at the end; no file was edited by two agents.

## Failure clue

Agents compiling the same workspace at once, or two lots touching one file, produce conflicts and wasted runs.

## Provenance

https://github.com/LunCoSim/lunco-sim/blob/640896eb14dd3d3fa05a08bbbdb142a4c45cd1c7/skills/subagent-batches/SKILL.md; https://github.com/beamivalice/sushi/blob/9f3e41001f3534caf15171c711d53ff6f7199c2c/.claude/skills/deephunt/SKILL.md

## Links

- alternative to [Approve style frames, then split chapters to subagents with seam checks](approve-style-frames-then-split-chapters-to-subagents-with-seam-checks.md) (`method:approve-style-frames-then-split-chapters-to-subagents-with-seam-checks`): same disjoint-ownership split, applied to code fixes instead of film chapters
- part of [sushi](../repo/beamivalice--sushi.md) (`repo:beamivalice/sushi`)
- part of [LunCoSim](../repo/luncosim--lunco-sim.md) (`repo:luncosim/lunco-sim`)

## Linked from

- [Split bug hunts into read-only hunters and test-first fixers](split-bug-hunts-into-read-only-hunters-and-test-first-fixers.md) (`method:split-bug-hunts-into-read-only-hunters-and-test-first-fixers`) alternative to this
