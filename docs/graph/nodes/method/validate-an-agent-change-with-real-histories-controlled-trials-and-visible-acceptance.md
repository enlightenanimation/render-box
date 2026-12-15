# Validate an agent change with real histories, controlled trials and visible acceptance

Method · `method:validate-an-agent-change-with-real-histories-controlled-trials-and-visible-acceptance`

Treat an agent as a product: record the baseline checkout and config, read real session histories, state one behavioural hypothesis, run controlled LLM trials and in-engine tests against baseline and change in separate worktrees, and judge by what a user can see.

- Source: https://github.com/ippclub/dora-ssr/blob/203225a71f1627b59ee3c35c3b25e04d78a5e1e3/skills/dora-agent-development-validation/SKILL.md
- First published 2016-12-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/IppClub/Dora-SSR)
- Also called: agent a/b, agent development validation, coding agent iteration, controlled llm trial

## When to use

Changing an agent loop, tools, memory or prompts.

## Decide

A summary saying passed is not proof; distinguish prompt guidance from enforced runtime behaviour; never get a baseline by destroying user work.

## Inputs

Checkout, agent config, model config, real .agent histories.

## Method

Record baseline; trace the owner code; write one testable claim; run deterministic tests then repeated live sessions for baseline and candidate; play the produced game; compare evidence; keep or revert.

## Expected artifact

A comparison report with traces, test results and screenshots.

## Check

The claim holds in live sessions and the visible result is accepted.

## Failure clue

Declaring success from the agent own summary.

## Provenance

IppClub/Dora-SSR@203225a7 skills/dora-agent-development-validation/SKILL.md

## Links

- part of [Dora SSR](../repo/ippclub--dora-ssr.md) (`repo:ippclub/dora-ssr`): method:validate-an-agent-change-with-real-histories-controlled-trials-and-visible-acceptance provenance names 'ippclub dora ssr'
