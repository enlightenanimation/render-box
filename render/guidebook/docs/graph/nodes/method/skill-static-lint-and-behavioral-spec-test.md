# Test agent skills with a static lint, a behavioural spec and a fix-retest loop

Method · `method:skill-static-lint-and-behavioral-spec-test`

Check each skill file for required frontmatter, phases, verdict words, ask-before-write language and handoffs; check behaviour against a written spec of assertions; then improve a skill by targeted fixes kept only if the retest score rises.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/skill-test/SKILL.md
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: skill linter, skill-improve, skill-test

## When to use

A library of agent skills grows and regressions in their structure or behaviour go unnoticed.

## Decide

Separate cheap static checks from spec assertions; revert a fix that does not raise the score.

## Inputs

Skill files, per-skill spec files, category rubrics.

## Method

1. Static mode: lint frontmatter, phases, verdict keywords, collaboration language. 2. Spec mode: evaluate each assertion against the skill text. 3. Category mode: score rubric metrics. 4. Improve: change one thing, retest, keep or revert.

## Expected artifact

A pass/fail report per skill and a kept-or-reverted change log.

## Check

Introduce a known defect in a skill: static or spec mode flags it.

## Failure clue

Score rises while behaviour worsens: assertions test wording, not outcomes.

## Provenance

donchitos/claude-code-game-studios .claude/skills/skill-test/, skill-improve/, scripts/skill-lint.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:skill-static-lint-and-behavioral-spec-test provenance names 'donchitos claude code game studios'

## Linked from

- [Test a skill red-green with pressure scenarios on subagents](test-a-skill-red-green-with-pressure-scenarios-on-subagents.md) (`method:test-a-skill-red-green-with-pressure-scenarios-on-subagents`) alternative to this
