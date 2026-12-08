# Triage pull requests from deterministically collected, untrusted inputs

Method · `method:triage-pull-requests-from-deterministically-collected-untrusted-inputs`

Scripts gather metadata, diff, duplicate-candidate diffs and safety findings; the model reads them as untrusted data, runs nothing, and returns one JSON object of allowlisted labels.

- Source: https://github.com/docling-project/docling/blob/6967150595bb60d67bbca17c5bce398049c23f1f/.github/ai-triage/triage-prompt.md
- Also called: ai triage, duplicate pr detection, pr triage, untrusted issue text

## When to use

Automating labels, duplicate detection and risk flags on public issues or PRs.

## Decide

Collect deterministically, decide with the model, never let it act; constrain labels to an allowlist.

## Inputs

Context JSON, the diff, candidate diffs, risk findings, classification rules.

## Method

1) Gather inputs with scripts. 2) Prompt the model with the inputs named as untrusted and a fixed task list (duplicates, severity, formats, risk). 3) Allow reading only trusted base-branch files. 4) Require exactly one JSON object from an allowlisted vocabulary. 5) Apply labels outside the model.

## Expected artifact

One JSON classification per issue or PR.

## Check

Output parses and uses only allowlisted values; injected instructions in a PR body change nothing.

## Failure clue

Model following text in the PR body; labels outside the allowlist.

## Provenance

docling-project/docling .github/ai-triage/triage-prompt.md, issue-prompt.md

## Links

- alternative to [Fence untrusted public text in agent stage prompts](fence-untrusted-public-text-in-agent-stage-prompts.md) (`method:fence-untrusted-public-text-in-agent-stage-prompts`): adds deterministic pre-collection, duplicate candidate diffs and a single JSON output schema
- part of [docling](../repo/docling-project--docling.md) (`repo:docling-project/docling`)
