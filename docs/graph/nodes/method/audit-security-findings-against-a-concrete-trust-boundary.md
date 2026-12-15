# Audit security findings against a concrete trust boundary

Method · `method:audit-security-findings-against-a-concrete-trust-boundary`

Source-first security review in which a candidate counts only when it names an affected principal, resource and outcome across a real trust boundary, with safe reproduction and the smallest fix.

- Source: https://github.com/cloudflare/security-audit-skill/blob/c1c8a8c1471069fb0e188eeaff69b8e8db6564a8/skills/security-audit/SKILL.md
- First published 2026-06-18 (day; repository created on GitHub) · [source](https://api.github.com/repos/cloudflare/security-audit-skill)
- Also called: security audit skill, trust boundary review, vulnerability triage
- 'security audit skill' also names, in rank order: `repo:cloudflare/security-audit-skill`

## When to use

Security questions or a requested codebase audit.

## Decide

Guidance mode by default; run the full phased audit only when explicitly asked; separate priority from certainty.

## Inputs

Source tree, deployment context, prior runs.

## Method

Plan scope and budget; map boundaries; hunt candidates with bounded local evidence; require boundary and result for each; reproduce safely; rank by priority and certainty separately; recommend the smallest source fix; write the report artifacts in full mode.

## Expected artifact

Findings with evidence, reproduction and fix.

## Check

Each finding names principal, resource and security outcome; reproduction runs without harming real systems.

## Failure clue

Theoretical issues with no affected principal reported as findings.

## Provenance

skills/security-audit/SKILL.md, cloudflare/security-audit-skill@c1c8a8c1

## Links

- part of [security-audit-skill](../repo/cloudflare--security-audit-skill.md) (`repo:cloudflare/security-audit-skill`): method:audit-security-findings-against-a-concrete-trust-boundary provenance names 'cloudflare security audit skill'

## Linked from

- [Scan a repository for vulnerabilities through threat model, discovery and validation](scan-a-repository-for-vulnerabilities-through-threat-model-discovery-and-validation.md) (`method:scan-a-repository-for-vulnerabilities-through-threat-model-discovery-and-validation`) alternative to this
