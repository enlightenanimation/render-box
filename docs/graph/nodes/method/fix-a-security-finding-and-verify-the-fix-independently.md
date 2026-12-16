# Fix a security finding and verify the fix independently

Method · `method:fix-a-security-finding-and-verify-the-fix-independently`

Only on explicit request, patch a validated vulnerability, then verify in a separate step that the patch removes the source-to-sink path, and assess the patch's runtime impact, regression risk and merge eligibility.

- Source: https://github.com/openai/codex-security/blob/7030cf5dd65294c03cc1d7c91dba1e5d52101205/plugins/codex-security/skills/fix-finding/SKILL.md
- First published 2026-07-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/openai/codex-security)
- Also called: patch risk, security fix, verify fix

## When to use

A validated or plausible vulnerability must be fixed and the fix trusted.

## Decide

Keep fixing and verifying as separate acts; judge the immutable patch artifact, not a moving branch.

## Inputs

Validated finding, checkout, tests.

## Method

Write the minimal fix; run tests; verify the original attack path is closed; assess affected runtime paths, contracts, tests and recoverability of the patch.

## Expected artifact

Patch plus a verification note and a risk assessment.

## Check

Original exploit path no longer reachable; tests pass; risk report cites affected paths.

## Failure clue

Fixing ordinary bugs under a security label; verifying with the same reasoning that wrote the fix.

## Provenance

openai/codex-security plugins/codex-security/skills/fix-finding, verify-fix, assess-patch-risk

## Links

- part of [Codex Security](../repo/openai--codex-security.md) (`repo:openai/codex-security`): method:fix-a-security-finding-and-verify-the-fix-independently provenance names 'openai codex security'
