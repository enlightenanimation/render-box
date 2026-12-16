# Route requirement prose into proposal, decision, requirement or task contract

Method · `method:route-requirement-prose-into-proposal-decision-requirement-or-task-contract`

Before writing anything from a PRD or issue, classify each piece as a debate, a settled ruling, an obligation or an executable task, file it under its own id scheme, and refuse task contracts that link to no requirement.

- Source: https://github.com/zhanghandong/agent-spec/blob/2483398da89bd392186849bb865aae969667ac0a/skills/agent-spec-intent-compiler/SKILL.md
- First published 2026-03-07 (day; repository created on GitHub) · [source](https://api.github.com/repos/ZhangHanDong/agent-spec)
- Also called: ADR, PRD to spec, intent compiler, requirements intake
- 'adr' also names, in rank order: `method:randomize-a-sim-task-with-event-modes-and-success-driven-adr`

## When to use

Turning raw product prose into work for agents.

## Decide

Ask the person when a requirement is ambiguous instead of inventing one.

## Inputs

PRD or issue text, existing knowledge and requirement corpus.

## Method

Keep raw prose in docs. Route each statement: debate to proposals, settled ruling to decisions, obligation to requirements, executable work to task specs. Every task spec names the requirements it satisfies; a lint flags orphans. Reverse-interview the person on gaps.

## Expected artifact

Requirement and decision files plus linked task contracts.

## Check

Orphan-spec lint passes; each requirement traces to at least one task.

## Failure clue

Small tasks written straight to specs with no requirement link.

## Provenance

zhanghandong/agent-spec skills/agent-spec-intent-compiler/SKILL.md

## Links

- part of [agent-spec](../repo/zhanghandong--agent-spec.md) (`repo:zhanghandong/agent-spec`): method:route-requirement-prose-into-proposal-decision-requirement-or-task-contract provenance names 'zhanghandong agent spec'
