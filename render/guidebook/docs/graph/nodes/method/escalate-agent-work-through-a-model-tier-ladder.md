# Escalate agent work through a model-tier ladder

Method · `method:escalate-agent-work-through-a-model-tier-ladder`

Route repository work to one focused subagent at a time by uncertainty: a cheap read-only explorer, a mid-tier worker, an expert for architecture and hard root causes, a last-resort frontier agent, and a degraded fallback that resumes from the handover file.

- Source: https://github.com/sifuintheshell/effigy/blob/e0eb0c038c6311e8d9b34bc9479d5d144b4edff6/CLAUDE.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/SifuInTheShell/Effigy)
- Also called: agent ladder, explorer worker expert escalation, model tiers, subagent routing

## When to use

A project uses several model tiers and must spend the expensive ones only on unresolved questions.

## Decide

Escalate on evidence of remaining uncertainty, not task size; each tier gets the prior tier's evidence and does not repeat it.

## Inputs

CLAUDE.md, contract and never-do documents, a HANDOVER file.

## Method

1) Explorer (low effort, no write tools) traces code, logs and research. 2) Worker implements routine changes under the project's frozen contracts. 3) Expert takes architecture, GPU/process boundaries, geometry and rigging math. 4) Escalation only after Expert stays uncertain: challenge assumptions, seek the minimum discriminating evidence. 5) Fallback resumes from HANDOVER and git state when top tiers are unavailable. 6) A read-only reviewer checks contracts before commit.

## Expected artifact

Agent definition files with model, effort and max turns per tier.

## Check

Each escalation cites the evidence and attempts of the tier below.

## Failure clue

Every task sent straight to the frontier tier; fallback restarting exploration from scratch.

## Provenance

sifuintheshell/effigy .claude/agents/; CLAUDE.md

## Links

- part of [Effigy](../repo/sifuintheshell--effigy.md) (`repo:sifuintheshell/effigy`): method:escalate-agent-work-through-a-model-tier-ladder provenance names 'sifuintheshell effigy'
