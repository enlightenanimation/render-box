# Gate tutoring progress on an engine-graded mastery check

Method · `method:gate-tutoring-progress-on-an-engine-graded-mastery-check`

A tutoring loop walks objectives behind a hard gate that only the engine grade opens; the model may not declare mastery, and the only ways past a stuck gate are explicit defer or question repair.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/capabilities/mastery/prompts/en/mastery_loop.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: hard mastery gate, mastery learning loop, tutor agent

## When to use

An agent teaches a sequence of objectives and must not move on early.

## Decide

The gate result comes from a grading tool, never the model impression; posing a question ends the turn.

## Inputs

Outline of objectives, source pages, assessment records.

## Method

Prepare each lesson from sources with one targeted retry for missing evidence; explain; quiz; grade with the tool; advance only on mastered true; quote earlier answers from records; address objections with evidence first.

## Expected artifact

A persisted mastery path with graded assessments per objective.

## Check

Objective marked mastered only after the grading tool reports it.

## Failure clue

The tutor announcing a last question before the gate cleared.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/capabilities/mastery/prompts/en/mastery_loop.yaml

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:gate-tutoring-progress-on-an-engine-graded-mastery-check provenance names 'hkuds deeptutor'
