# Self-repair a broken site adapter from a captured trace

Method · `method:self-repair-a-broken-site-adapter-from-a-trace`

When a website command fails, collect a trace artifact, patch the adapter against observed page or API behaviour, retry to verify, and only then file the upstream fix.

- Also called: adapter self repair, broken scraper fix, opencli autofix

## When to use

An agent's reusable website command breaks after a site change.

## Decide

Fix from evidence in the trace, not guesses; report upstream only after a verified retry.

## Inputs

Failing command, its trace (DOM, network, errors), the adapter source.

## Method

1) Rerun with tracing to capture the artifact. 2) Read the failure class (selector gone, API shape change, auth). 3) Patch the smallest part of the adapter. 4) Retry the exact command. 5) On success, file an issue with the trace and diff.

## Expected artifact

A patched adapter and an upstream issue.

## Check

The original command succeeds on retry.

## Failure clue

Patching blind without a trace; filing unverified fixes.

## Provenance

jackwener/opencli skills/opencli-autofix/SKILL.md

## Links

- part of [OpenCLI](../repo/jackwener--opencli.md) (`repo:jackwener/opencli`)
