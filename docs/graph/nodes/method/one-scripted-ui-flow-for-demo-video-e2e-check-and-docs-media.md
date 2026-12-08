# One scripted UI flow for demo video, e2e check and docs media

Method · `method:one-scripted-ui-flow-for-demo-video-e2e-check-and-docs-media`

Write one Playwright script per UI change that records the PR demo video, runs as the end-to-end check, and captures docs screenshots and clips.

- Also called: PR demo video, demo harness

## When to use

A UI change needs proof in the PR, a regression test and documentation media.

## Decide

Author the flow once with fixtures instead of three separate artefacts.

## Inputs

Running app, fixtures (server, MCP servers, config), flow script.

## Method

Script the flow against fixtures; run in record mode for the video; run headless as the check; export stills for docs.

## Expected artifact

Demo video, passing e2e check, docs images.

## Check

The same script passes headless; video shows each step.

## Failure clue

Demo recorded on mocked state that the check does not cover.

## Provenance

ggml-org/llama.cpp skills/ui-demo/SKILL.md; ui/lib/demo

## Links

- part of [llama.cpp](../repo/ggml-org--llama.cpp.md) (`repo:ggml-org/llama.cpp`)
- uses [Playwright](../tool/playwright.md) (`tool:playwright`)
