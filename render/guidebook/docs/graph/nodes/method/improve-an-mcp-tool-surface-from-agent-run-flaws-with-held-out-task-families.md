# Improve an MCP tool surface from agent-run flaws with held-out task families

Method · `method:improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families`

Run a fixed agent on a suite of modelling tasks, label run flaws, write a schema-checked proposal (friction, evidence, hypothesis, discovery/validation/held-out families, metrics, what to preserve), build a candidate plugin, compare baseline and candidate binaries by identity hash on unseen families, adopt only when the criterion holds.

- Source: https://github.com/jingcheng-chen/rhinomcp/blob/69cf7122d7632ed31655c4ac01765eb930f82acc/experiments/workflow/README.md
- First published 2025-03-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/jingcheng-chen/rhinomcp)
- Also called: agent harness tuning, baseline vs candidate plugin, held-out task families, mcp improvement loop, tool ergonomics experiment

## When to use

An MCP server or tool set for a modelling app (CAD, DCC, engine) should get better for agents in general, not for one model.

## Decide

Keep agent model, task input, evaluator, environment and budget fixed; a change must win on families other than the one that motivated it; held-out feedback never enters the repair loop.

## Inputs

Task suites by family with call budgets and timeouts, a trusted evaluator, released baseline plugin, trace logs.

## Method

Run baseline; count frictions per run; write a proposal valid against the schema; triage (defer when evidence comes from experiment-only gateways); build candidate; run paired baseline/candidate trials with repeats; accept by correctness first then call count; recheck verdicts in a separate process; adopt the exact tested file and confirm the published catalogue equals the candidate.

## Expected artifact

A proposal record, trial results per arm, an adoption record bound to hashes.

## Check

Held-out bank is a hash-chained log; candidate beats baseline on validation and held-out families; published tool catalogue diff equals the tested change.

## Failure clue

A gain on one task family only, tuning against held-out results, comparing binaries without identity hashes.

## Provenance

jingcheng-chen/rhinomcp@69cf7122 docs/AUTONOMOUS_IMPROVEMENT_PLAN.md; experiments/workflow/*.json

## Links

- alternative to [Optimize tool descriptions against a tool-use eval](optimize-tool-descriptions-against-a-tool-use-eval.md) (`method:optimize-tool-descriptions-against-a-tool-use-eval`): changes tools as well as descriptions and requires held-out family transfer with pinned binaries
- part of [RhinoMCP](../repo/jingcheng-chen--rhinomcp.md) (`repo:jingcheng-chen/rhinomcp`): method:improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families provenance names 'jingcheng chen rhinomcp'
- uses [Agent trace friction taxonomy counts](../verifier/agent-trace-friction-taxonomy-counts.md) (`verifier:agent-trace-friction-taxonomy-counts`): read in jingcheng-chen/rhinomcp at 69cf7122d763: experiments/workflow/campaign-validation-suite.json
- uses [CAD task acceptance predicates calibrated on seeded wrong variants](../verifier/cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants.md) (`verifier:cad-task-acceptance-predicates-calibrated-on-seeded-wrong-variants`): read in jingcheng-chen/rhinomcp at 69cf7122d763: experiments/workflow/campaign-validation-suite.json

## Linked from

- [Agent trace friction taxonomy counts](../verifier/agent-trace-friction-taxonomy-counts.md) (`verifier:agent-trace-friction-taxonomy-counts`) verifies this
