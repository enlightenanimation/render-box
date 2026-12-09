# Build an autorater from trajectory-grounded criteria

Method · `method:build-an-autorater-from-trajectory-grounded-criteria`

Turn a folder of good and bad agent trajectories into approved criteria, the simplest metric per criterion (code before judge), then align the metrics to human Agree/Disagree labels with a held-back set.

- Source: https://github.com/google/skills/blob/a7d165b0d1c11f0de1ed7cbc95443c586d40367c/skills/cloud/agent-platform-autorater-customization/SKILL.md
- Also called: autorater, custom eval metric, judge alignment, llm judge rubric

## When to use

You need a grader for an agent or render pipeline whose built-in metrics do not match what people care about.

## Decide

Prefer a code check when an exact rule exists; one yes/no LLM rubric for a uniform judgement; weighted rubrics or a generated checklist only when cases differ.

## Inputs

Trajectories that went wrong plus some good ones; any human notes or old verdicts; optional reference answers.

## Method

Read the trajectories and propose only criteria you can point to in the data, each with a count of affected cases and one quoted example. Agree data and spend before any call (cases x metrics x samples). Build each metric in the cheapest form that grades it; keep rubric weights in parser code so the judge scores each rubric alone. Grade, show a review page, then optionally hold back ~20% of cases, collect Agree/Disagree labels, revise rubric wording, weights and thresholds per round, and stop when agreement stops rising above judge noise. Grade the held-back cases once at the end.

## Expected artifact

criteria.md, one metric definition file per metric, labels, and a report of agreement on labelled and held-back cases.

## Check

Agreement per metric and per rubric versus human labels, compared with re-grading noise; held-back agreement close to labelled agreement.

## Failure clue

Held-back cases break after revisions (overfit to labels), or a criterion cannot be graded because evidence was trimmed from the trajectory.

## Provenance

google/skills skills/cloud/agent-platform-autorater-customization/SKILL.md

## Links

- alternative to [Validate a judge metric against labelled examples](validate-a-judge-metric-against-labelled-examples.md) (`method:validate-a-judge-metric-against-labelled-examples`): adds criteria-from-data step, metric-form ladder and held-back overfit check
- part of [Google agent skills](../repo/google--skills.md) (`repo:google/skills`)

## Linked from

- [Map each failing agent eval metric to its fix](map-each-failing-agent-eval-metric-to-its-fix.md) (`method:map-each-failing-agent-eval-metric-to-its-fix`) uses this
