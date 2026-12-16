# Run an autonomous QA campaign with a resumable evidence ledger

Method · `method:run-an-autonomous-qa-campaign-with-a-resumable-evidence-ledger`

Hunt defects across independent subsystem lanes, count only verified root-cause fixes, and keep a numbered ledger and report so the campaign resumes where it stopped.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/.agents/skills/auto-qa/SKILL.md
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: auto QA, bug campaign, repair sweep

## When to use

A large agent-built product needs sustained bug finding and repair, longer than one session.

## Decide

Count broken invariants fixed and verified, not PRs or passing tests; prefer a root-cause repair in the owning module over a guard.

## Inputs

Target count, lane list, scenario suite, repository head.

## Method

Set the target; split work into lanes with workers; treat each finding as a hypothesis until reproduced; repair at the owner and its siblings; prove fail-before and pass-after on the actual head; record each landing in a numbered ledger with evidence; update the report in place when the target changes.

## Expected artifact

Evidence report and ledger of verified fixes with links to proofs.

## Check

Each ledger row links a reproduction that failed before and passes after on the merged commit.

## Failure clue

Symptom guards, counts of unmerged patches, restarting the ledger after a target change.

## Provenance

repo:openclaw/openclaw .agents/skills/auto-qa/SKILL.md, .agents/skills/openclaw-repair-sweep/SKILL.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:run-an-autonomous-qa-campaign-with-a-resumable-evidence-ledger provenance names 'openclaw openclaw'

## Linked from

- [Maturity scorecard from QA evidence](../verifier/maturity-scorecard-from-qa-evidence.md) (`verifier:maturity-scorecard-from-qa-evidence`) verifies this
- [YAML QA scenarios run against a live agent](../verifier/yaml-qa-scenarios-run-against-a-live-agent.md) (`verifier:yaml-qa-scenarios-run-against-a-live-agent`) verifies this
