# Scan a repository for vulnerabilities through threat model, discovery and validation

Method · `method:scan-a-repository-for-vulnerabilities-through-threat-model-discovery-and-validation`

Phased audit: build or reuse a threat model, discover candidate findings, validate each, trace attack paths source to sink to calibrate severity; diffs review every changed file and follow changed behaviour; deep scans repeat standard passes and merge.

- Source: https://github.com/openai/codex-security/tree/main/plugins/codex-security/skills
- Also called: sast agent, security scan, threat model

## When to use

A repository, path, PR, commit or working tree needs a security review.

## Decide

Whole repo: single-pass scan; changes: diff scan; explicitly exhaustive: repeated passes merged.

## Inputs

Checkout, SECURITY.md policy if present, scope.

## Method

Threat model (assets, trust boundaries, entry points); discovery of candidates; validation with static evidence; attack-path analysis for severity; report sealed findings.

## Expected artifact

A findings report with severities and a persisted threat model.

## Check

Each finding has a validated source-to-sink path; out-of-scope items excluded per policy.

## Failure clue

Unvalidated candidates reported as findings; diff scans drifting into whole-repo audits.

## Provenance

openai/codex-security plugins/codex-security/skills/security-scan, security-diff-scan, deep-security-scan, threat-model, finding-discovery, validation, attack-path-analysis

## Links

- alternative to [Audit security findings against a concrete trust boundary](audit-security-findings-against-a-concrete-trust-boundary.md) (`method:audit-security-findings-against-a-concrete-trust-boundary`): full phased pipeline from threat model to validated, severity-calibrated findings
- part of [Codex Security](../repo/openai--codex-security.md) (`repo:openai/codex-security`)

## Linked from

- [Security agent skill evals](../verifier/security-agent-skill-evals.md) (`verifier:security-agent-skill-evals`) verifies this
