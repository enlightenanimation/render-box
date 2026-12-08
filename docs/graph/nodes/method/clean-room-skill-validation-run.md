# Validate a skill with a clean-room tester agent

Method · `method:clean-room-skill-validation-run`

Hand one realistic task and one installed skill to an isolated agent that may read nothing else, must execute for real within a budget, and returns a JSON report of calls, assets, guesses, blockers and friction.

- Source: https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/.claude/agents/skill-tester.md
- Also called: clean room skill test, skill application test, skill tester subagent

## When to use

Before merging or publishing an agent skill, or after changing its text.

## Decide

Judge the skill by what a fresh agent can do with only its files; every gap the agent has to guess past is a finding, not something to route around.

## Inputs

The skill folder, one realistic task with a generation budget and named scope, a run directory.

## Method

Install only the skill into a run directory; give the tester a task and forbid reading repo files, browsing or fetching docs; it executes real calls (dry-run pricing where the skill teaches it), never invents tool or parameter names, saves assets under assets/, and ends with a fixed JSON block listing every call in order, assets, guesses (claims not backed by the skill), verbatim blockers and friction. A human reads the prose and posts the JSON on the PR.

## Expected artifact

A run directory with produced assets and a structured report.

## Check

objective_met plus empty blockers; every guess maps to a missing sentence the author then adds; rerun after the fix.

## Failure clue

Tester succeeds by drawing on outside knowledge (guesses list empty but answers came from memory), or invents parameter names and the run looks clean.

## Provenance

https://github.com/scenario-labs/skills/blob/65cdc363ac004173c644c0758265946c1fcdef22/.claude/agents/skill-tester.md ; .agents/skills/skills-validate/SKILL.md ; docs/application-test.md

## Links

- alternative to [Skill with-and-without ablation (SkillEvaluator Tier 3)](../verifier/skill-with-and-without-ablation.md) (`verifier:skill-with-and-without-ablation`): tests whether the skill text alone carries one real task, rather than scoring with versus without the skill
- part of [Scenario GameDev OS skills](../repo/scenario-labs--skills.md) (`repo:scenario-labs/skills`)
