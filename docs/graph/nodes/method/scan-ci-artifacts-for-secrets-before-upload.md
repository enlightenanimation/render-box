# Scan CI artifacts for secrets before upload

Method · `method:scan-ci-artifacts-for-secrets-before-upload`

A CI job that reads secrets and uploads artifacts must scan those files first, because log masking does not apply to uploaded files.

- Also called: artifact secret scan

## When to use

A pipeline job both uses secrets and uploads logs, traces or renders.

## Decide

Add a scan step before the first upload; fail the job on a hit.

## Inputs

Artifact paths, secret values or patterns.

## Method

Insert a scan step before upload; search files for secret values and patterns; stop the upload if found.

## Expected artifact

Uploaded artifacts with no credentials.

## Check

Plant a fake secret in a test artifact and see the job fail.

## Failure clue

Keys visible in downloaded traces or videos.

## Provenance

comet-ml/opik @a9184e21 .github/AGENTS.md

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`)
