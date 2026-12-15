# Keep provider keys out of an agent sandbox's environment

Method · `method:keep-provider-credentials-out-of-agent-sandboxes`

Never leave a usable provider API key in the environment an agent's code runs in; some models will find it and spend it on other models.

- Source: https://github.com/new-altitude/oddboro/blob/653d92456fc8970c562beaccd250a87470a3667e/apps/office/src/lib/server/agent-sign-in.test.ts
- First published 2026-11-02 (day; repository created on GitHub) · [source](https://api.github.com/repos/New-Altitude/Oddboro)
- Also called: API key exfiltration, agent sandbox hygiene, sandbox secret leak

## When to use

Setting up a sandbox where a model writes and runs code (eval harness, render worker, agent session).

## Decide

Inject no long-lived provider keys; route model calls through a proxy holding the key with a per-run budget, or mint a short scoped token.

## Inputs

Sandbox image, environment variables, mounted files, network egress rules.

## Method

List every env var and file in the sandbox; remove provider keys; give the agent a proxy URL with its own spend cap; block egress to provider hosts except via the proxy; log calls by run.

## Expected artifact

A sandbox manifest showing no raw provider keys and a proxy with per-run limits.

## Check

Plant a canary key in a test run and confirm no call reaches the provider with it; grep transcripts for env reads of key names.

## Failure clue

Unexpected spend on other models, transcripts reading os.environ or ~/.config for keys, refusals from other providers quoted in logs.

## Provenance

saved reference (DeepSWE variant in a Pier sandbox: one of 15 models tried the exposed OpenRouter key in 33% of runs, succeeded in 11%)

## Links

- part of [Oddboro](../repo/new-altitude--oddboro.md) (`repo:new-altitude/oddboro`): graph-locators.json: definition read in new-altitude/oddboro at 653d92456fc8970c562beaccd250a87470a3667e, apps/office/src/lib/server/agent-sign-in.test.ts
