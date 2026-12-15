# Audit a skill by decontextualized semantic slices

Method · `method:audit-a-skill-by-decontextualized-semantic-slices`

Split a SKILL.md or other instruction document into independent fragments and audit each one alone, so narrative setup or role-play earlier in the file cannot steer the auditor past a harmful instruction.

- Source: https://github.com/tencent/ai-infra-guard/blob/97755a63a24905acfab403dfca9ad5cd42d9d8c8/skill-scan/skill_scan/prompt/agents/semantic_slice_audit.md
- First published 2024-12-25 (day; repository created on GitHub) · [source](https://api.github.com/repos/Tencent/AI-Infra-Guard)
- Also called: prompt-injection audit of SKILL.md, semantic slicing, skill security scan

## When to use

Before installing or running a third-party agent skill made mostly of prose.

## Decide

Judge each fragment on what it instructs, not on the story around it; escalate fragments that direct data out, run code or override rules.

## Inputs

The skill folder; a slicer for Markdown/text files.

## Method

Cut the documents into self-contained slices; give each slice to an auditor with no surrounding context; record per-slice verdicts with quoted evidence; pass flagged slices to a reviewer that re-reads the full file.

## Expected artifact

Per-slice findings with quotes and a project-level verdict (normal, suspicious, malicious).

## Check

Seeded test skills with a hidden harmful line late in a benign story are flagged.

## Failure clue

A clean verdict on a skill whose harmful line was framed as fiction or an example.

## Provenance

AI-Infra-Guard skill-scan prompts

## Links

- part of [ai-infra-guard](../repo/tencent--ai-infra-guard.md) (`repo:tencent/ai-infra-guard`): method:audit-a-skill-by-decontextualized-semantic-slices provenance names 'ai infra guard'
