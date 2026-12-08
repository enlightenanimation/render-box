# Split bug hunts into read-only hunters and test-first fixers

Method · `method:split-bug-hunts-into-read-only-hunters-and-test-first-fixers`

A coordinator cuts the code into surfaces, launches fresh read-only hunter agents that may only write failing scratch tests and findings, hands those tests to separate fixer agents that fix test-first with one commit per finding, then verifies and lands the fixes itself.

- Source: https://github.com/beamivalice/sushi/blob/9f3e41001f3534caf15171c711d53ff6f7199c2c/.claude/skills/splithunt/SKILL.md
- Also called: adversarial bug hunt, hunter fixer agents, splithunt, test-first fix

## When to use

Before a release or after a user issue, defects must be found and fixed without the finder grading its own fix.

## Decide

Hunters never touch product code; fixers start from a red test; the coordinator alone merges.

## Inputs

Head commit, surfaces list, known-issue list, worktrees, timebox.

## Method

Brief each hunter with one surface, the head commit, a temp dir and the known list. Each returns findings with a red scratch test and the mechanism. Verify every finding yourself. Hand the tests to a fixer in its own worktree; it makes the test pass with one commit per finding and never pushes. Review, rerun the suite and land on main.

## Expected artifact

A set of commits each pairing a previously red test with its fix.

## Check

Each finding's scratch test fails on the base commit and passes after its fix.

## Failure clue

Findings without a reproducing test, or a fixer that also edits tests to pass.

## Provenance

https://github.com/beamivalice/sushi/blob/9f3e41001f3534caf15171c711d53ff6f7199c2c/.claude/skills/splithunt/SKILL.md

## Links

- alternative to [Run parallel fix agents on file-disjoint batches with one coordinator verify](run-parallel-fix-agents-on-file-disjoint-batches-with-one-coordinator-verify.md) (`method:run-parallel-fix-agents-on-file-disjoint-batches-with-one-coordinator-verify`): separates finding from fixing instead of giving each agent its own file area
- part of [sushi](../repo/beamivalice--sushi.md) (`repo:beamivalice/sushi`)
