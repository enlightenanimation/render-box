# Advance a task list only on independent verification

Method · `method:advance-a-task-list-only-on-independent-verification`

Let a worker agent take one task at a time and move on only after a separate verifier, with its own tools, confirms the result.

- Also called: reject stubs, verifier gate per task

## When to use

A long list of agent tasks where a false "done" would compound.

## Decide

The worker never marks its own task done; a verifier with fresh context does.

## Inputs

Task list; the worker's diff and outputs; runnable tests or renders.

## Method

Worker attempts task; verifier builds, runs tests or renders, reads the diff for stubs and placeholders; on reject, the reasons go back to the worker; on accept, next task.

## Expected artifact

Per-task verdict log with the verifier's evidence.

## Check

Each accepted task has a passing run recorded by the verifier, not the worker.

## Failure clue

Tasks accepted with TODOs, mocked outputs or no run recorded.

## Provenance

repo:lovekeshanand/excudra; post:2120391068688511055

## Links

- cites [excudra](../repo/lovekeshanand--excudra.md) (`repo:lovekeshanand/excudra`)

## Linked from

- [Keep agent session memory on disk for resumption](keep-agent-session-memory-on-disk-for-resumption.md) (`method:keep-agent-session-memory-on-disk-for-resumption`) alternative to this
- [Refuse off-role work with a role-mismatch gate per subagent role](refuse-off-role-work-with-a-role-mismatch-gate-per-subagent-role.md) (`method:refuse-off-role-work-with-a-role-mismatch-gate-per-subagent-role`) uses this
- [Run each plan task through implementer, spec-review and quality-review subagents](run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents.md) (`method:run-each-plan-task-through-implementer-spec-review-and-quality-review-subagents`) uses this
