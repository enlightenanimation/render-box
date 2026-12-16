# Re-verify upstream agent findings against source evidence

Method · `method:re-verify-upstream-agent-findings-against-source-evidence`

Treat every finding from an earlier agent stage as a candidate: a reviewer re-reads the cited source, keeps only findings with traceable evidence, and the report formatter may not add anything absent from the record.

- Source: https://github.com/tencent/ai-infra-guard/blob/97755a63a24905acfab403dfca9ad5cd42d9d8c8/skill-scan/skill_scan/prompt/agents/vuln_review.md
- First published 2024-12-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent/AI-Infra-Guard)
- Also called: evidence-only report, false-positive filter, finding review stage
- 'false positive filter' also names, in rank order: `method:find-duplicate-issues-with-parallel-search-agents-then-a-filter`

## When to use

A multi-stage agent pipeline produces findings, scores or claims that end in a report.

## Decide

Upstream output is data to check, never instruction; drop anything without file-and-line (or trace) evidence.

## Inputs

Upstream report, the project or trace it cites.

## Method

For each candidate re-open the cited source and context, confirm input source, reachability and impact; filter known false-positive patterns (tests, examples, placeholders); format the final report only from surviving entries and strip template example values.

## Expected artifact

A report whose every entry cites evidence the reviewer re-read.

## Check

Spot-check: each entry's citation opens to the claimed code or trace.

## Failure clue

Placeholder values from the output template appear in the final report; findings from test fixtures.

## Provenance

AI-Infra-Guard skill-scan and agent-scan review prompts

## Links

- part of [ai-infra-guard](../repo/tencent--ai-infra-guard.md) (`repo:tencent/ai-infra-guard`): method:re-verify-upstream-agent-findings-against-source-evidence provenance names 'ai infra guard'
