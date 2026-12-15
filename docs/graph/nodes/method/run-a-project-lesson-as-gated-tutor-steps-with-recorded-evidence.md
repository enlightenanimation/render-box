# Run a project lesson as gated tutor steps that speak only from recorded evidence

Method · `method:run-a-project-lesson-as-gated-tutor-steps-with-recorded-evidence`

Split a project into fixed steps (teach, decide, plan, code, test, repair, recap); each step has its own tutor skill, the platform owns progression and grading, and tutors explain only results the platform recorded.

- Source: https://github.com/thu-maic/openmaic/blob/1e614b3d203abe1058fa049a56866b15d201429c/CHANGELOG.md
- First published 2026-03-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/THU-MAIC/OpenMAIC)
- Also called: ai tutor, coding tutor, pbl tutor, project based learning
- 'ai tutor' also names, in rank order: `repo:hkuds/deeptutor`

## When to use

A learner builds a small project with an AI tutor and the platform runs tests and quizzes.

## Decide

Present decision options neutrally without revealing rubric preferences; the tutor writes the plan and code it owns; a recorded pass, not observed output, moves the learner on.

## Inputs

Project brief, milestones, decision forms, tests and quizzes.

## Method

Open each step in one reply (goal, the few needed concepts, one invitation); save plan or code before the first message of those steps; after a failed test diagnose from recorded feedback and repair within the plan; recap separates current result from earlier drafts and infrastructure failures from learner mistakes; final and milestone reports cite real actions.

## Expected artifact

A completed project with plan, code, recorded test results and a completion report.

## Check

Tutor claims match platform records; no answer leaks before quiz submission; a judge rates the generated project completable in the actual runtime.

## Failure clue

Tutor praises a pass that was never recorded; decisions steered to a hidden answer.

## Provenance

thu-maic/openmaic skills/pbl/*, lib/pbl/v2/prompts/instructor-base-rules.md and evaluator-*.md, examples/pbl

## Links

- part of [OpenMAIC](../repo/thu-maic--openmaic.md) (`repo:thu-maic/openmaic`): method:run-a-project-lesson-as-gated-tutor-steps-with-recorded-evidence provenance names 'thu maic openmaic'

## Linked from

- [Project lesson design and completability judge](../verifier/pbl-project-design-and-completability-judge.md) (`verifier:pbl-project-design-and-completability-judge`) verifies this
