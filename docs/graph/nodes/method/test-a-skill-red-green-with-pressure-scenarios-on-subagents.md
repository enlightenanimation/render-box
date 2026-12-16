# Test a skill red-green with pressure scenarios on subagents

Method · `method:test-a-skill-red-green-with-pressure-scenarios-on-subagents`

Write a skill like a test-first change: run a pressure scenario on a subagent without the skill and record how it fails and rationalises, write the smallest skill that answers those failures, re-run until it complies, then close new loopholes.

- Source: https://github.com/zai-org/zcode/blob/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/writing-skills/examples/CLAUDE_MD_TESTING.md
- First published 2026-09-20 (day; repository created on GitHub) · [source](https://api.github.com/repos/zai-org/ZCode)
- Also called: TDD for skills, baseline without skill, skill pressure test, writing skills

## When to use

Creating or editing a reusable agent skill.

## Decide

Write a skill only for a non-obvious, reusable technique; project conventions go in the instruction file instead.

## Inputs

A realistic scenario that tempts the agent to skip the technique; a fresh subagent.

## Method

1) Run the scenario without the skill (red) and copy the exact rationalisations. 2) Write a minimal skill that addresses those violations. 3) Run again with the skill (green). 4) Look for new rationalisations, add counters, re-run. 5) Keep the description about when to use it, not a summary of the steps.

## Expected artifact

A SKILL.md with a recorded baseline failure and a passing run.

## Check

Same scenario fails without the skill and passes with it, on a fresh subagent.

## Failure clue

Skill written before any baseline; description summarises the workflow so agents skip the body; passes only on the author's own context.

## Provenance

https://github.com/zai-org/ZCode/tree/82a618d43999f50b22115cfba5d602ec2c6b9e8b/apps/zcode-cli/packages/superpowers-plugin/skills/writing-skills/SKILL.md

## Links

- alternative to [Test agent skills with a static lint, a behavioural spec and a fix-retest loop](skill-static-lint-and-behavioral-spec-test.md) (`method:skill-static-lint-and-behavioral-spec-test`): behavioural baseline-then-skill runs instead of static lint of the file
- part of [superpowers (obra)](../repo/obra--superpowers.md) (`repo:obra/superpowers`): method:test-a-skill-red-green-with-pressure-scenarios-on-subagents provenance names 'superpowers'
- part of [ZCode](../repo/zai-org--zcode.md) (`repo:zai-org/zcode`): method:test-a-skill-red-green-with-pressure-scenarios-on-subagents provenance names 'zai org zcode'
