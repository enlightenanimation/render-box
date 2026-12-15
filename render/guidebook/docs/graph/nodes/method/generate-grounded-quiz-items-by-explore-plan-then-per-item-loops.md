# Generate grounded quiz items by explore, plan, then per-item loops

Method · `method:generate-grounded-quiz-items-by-explore-plan-then-per-item-loops`

A labelled-reply agent loop explores sources with tools, a planner emits question templates, each question is written in its own tool loop ending in strict JSON, and a single repair call fixes invalid JSON.

- Source: https://github.com/hkuds/deeptutor/blob/2f3eada2f7e756d8ff1efa0045722357b6ecd3a6/deeptutor/agents/question/prompts/en/pipeline.yaml
- First published 2025-12-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/HKUDS/DeepTutor)
- Also called: THINK TOOL FINISH protocol, exam mimic, question pipeline, quiz generation agent

## When to use

Generate N assessment items from a topic or by mimicking an uploaded exam.

## Decide

Every reply starts with one label (THINK, TOOL or FINISH); tool results are summarised once and replace the raw message; shared exploration and plan sit before per-question state.

## Inputs

Topic or exam paper, knowledge base, question count and difficulty.

## Method

Explore loop gathers material; tool summariser compresses each result; plan step returns analysis and templates; one quiz_step loop per question returns FINISH JSON; repair invalid JSON once; follow-up agent answers learner questions about one item.

## Expected artifact

A list of questions with answers and explanations in a fixed schema.

## Check

Schema validation of each FINISH payload; prompt-prefix stability test across questions.

## Failure clue

Questions not grounded in retrieved material; unlabeled replies stalling the loop.

## Provenance

HKUDS/DeepTutor@2f3eada2 deeptutor/agents/question/prompts/en/pipeline.yaml

## Links

- part of [DeepTutor](../repo/hkuds--deeptutor.md) (`repo:hkuds/deeptutor`): method:generate-grounded-quiz-items-by-explore-plan-then-per-item-loops provenance names 'hkuds deeptutor'
