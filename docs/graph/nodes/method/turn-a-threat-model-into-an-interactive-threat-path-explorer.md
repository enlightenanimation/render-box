# Turn a threat model into an interactive threat-path explorer

Method · `method:turn-a-threat-model-into-an-interactive-threat-path-explorer`

Render an existing threat model as a standalone HTML explorer of architecture components and threat paths for application teams and leadership, without performing a new assessment.

- Source: https://github.com/openai/codex-security/blob/7030cf5dd65294c03cc1d7c91dba1e5d52101205/plugins/codex-security/skills/threat-model-visualize/SKILL.md
- First published 2026-07-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/openai/codex-security)
- Also called: attack path visualization, threat model diagram

## When to use

A completed threat model must be shown to non-specialists.

## Decide

Visualize only what the model holds; resolve 'last scan' requests to the stored model.

## Inputs

A persisted threat model.

## Method

Load the model; map components, trust boundaries and paths; build the standalone explorer; smoke-test export.

## Expected artifact

A standalone HTML explorer.

## Check

Export smoke test passes; every path in the model appears.

## Failure clue

Inventing threats during visualization.

## Provenance

openai/codex-security plugins/codex-security/skills/threat-model-visualize/SKILL.md; tests/threat-model-visualize

## Links

- part of [Codex Security](../repo/openai--codex-security.md) (`repo:openai/codex-security`): method:turn-a-threat-model-into-an-interactive-threat-path-explorer provenance names 'openai codex security'
- uses [HTML](../format/html.md) (`format:html`): method:turn-a-threat-model-into-an-interactive-threat-path-explorer summary names 'html'
