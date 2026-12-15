# Bind benchmark claims to hashed row evidence

Method · `method:bind-benchmark-claims-to-hashed-row-evidence`

Benchmark outputs are create-only; a headline number changes only with committed row-level evidence, a regenerated raw report, an updated SHA256SUMS and updated method text; exact model and source revisions are preserved.

- Source: https://github.com/TheoLeeCJ/SemIf-OpenJev/blob/23cf1f39fc9534fe81437200959b6dfc7106e45a/AGENTS.md
- First published 2026-09-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/TheoLeeCJ/SemIf-OpenJev)
- Also called: checksummed results, evidence bound claims, reproducible benchmark

## When to use

Publishing model or method benchmark results that others will rerun.

## Decide

No overwriting outputs; one GPU per scorer process; only redistributable inputs fetched by script.

## Inputs

Benchmark scripts, metric contract, raw rows, model revisions.

## Method

Write each run to a new path; regenerate raw reports from rows; update the checksum file; verify published numbers with a script; record source and model revisions.

## Expected artifact

results/raw with SHA256SUMS and a summary tied to rows.

## Check

sha256sum -c on raw results and a verify-published script pass.

## Failure clue

Summary numbers with no rows behind them; reruns that silently overwrite.

## Provenance

https://github.com/TheoLeeCJ/SemIf-OpenJev (AGENTS.md)

## Links

- part of [openjev](../repo/theoleecj--openjev.md) (`repo:theoleecj/openjev`): method:bind-benchmark-claims-to-hashed-row-evidence provenance names 'openjev'

## Linked from

- [Semantic-if decision benchmark](../verifier/semantic-if-decision-benchmark.md) (`verifier:semantic-if-decision-benchmark`) verifies this
