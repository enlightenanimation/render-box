# Certify that no silent fallback ran in a render

Method · `method:certify-that-no-silent-fallback-ran-in-a-render`

Make an engine's claims checkable: request the GPU features it relies on, ledger every allocation against an enforced budget, time passes with real timestamp queries, record any fallback, and emit a signed certificate describing how each frame was rendered.

- Source: https://github.com/milos-agathon/forge3d/blob/85b620c58c88c483c0e221381b3cce212cc53df5/docs/prompts/fable5-moonshots/14-censor.md
- First published 2025-07-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/milos-agathon/forge3d)
- Also called: allocation budget, gpu capability audit, no silent fallback, render certificate

## When to use

A renderer claims a memory budget, GPU timing or 'no placeholder' output but nothing enforces or records it.

## Decide

Fail or record loudly instead of degrading quietly; keep heavyweight proofs (full matrices, all goldens, signing) for release, focused invariant checks for routine changes.

## Inputs

The engine's device setup, allocation sites, timing code and fallback branches.

## Method

Audit claims against code: find features probed but never requested, budgets that only warn, wrappers bypassed by raw allocations, panics on device init. Negotiate an explicit capability set at device creation; route allocations through one ledger that enforces the budget by default; use live timestamp queries; turn each fallback into a recorded event. Emit a per-render certificate with capability and shader hashes and the fallback list, and test it by forcing a fallback and seeing it recorded.

## Expected artifact

Renders accompanied by a certificate that a third party can check.

## Check

A forced fallback appears in the certificate; exceeding the budget fails instead of warning.

## Failure clue

Certificate says clean while a placeholder path ran, because the branch never reported.

## Provenance

milos-agathon/forge3d docs/prompts/fable5-moonshots/14-censor.md; 14-censor-audit.md; docs/censor-validation-policy.md

## Links

- part of [forge3d](../repo/milos-agathon--forge3d.md) (`repo:milos-agathon/forge3d`): method:certify-that-no-silent-fallback-ran-in-a-render provenance names 'milos agathon forge3d'
