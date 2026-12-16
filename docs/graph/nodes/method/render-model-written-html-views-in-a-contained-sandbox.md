# Render model-written HTML views in a contained sandbox

Method · `method:render-model-written-html-views-in-a-contained-sandbox`

Let a model write a view as HTML/CSS/script against a versioned contract, render it in a sandboxed iframe with no network or eval, and feed data and theme by messages.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/genui/AGENTS.md
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: generative UI, model-written widget, sandboxed iframe view

## When to use

A product shows dashboards or panels authored by a model at run time.

## Decide

Contain the view instead of validating its HTML; version the contract so stored views never migrate.

## Inputs

Authoring prompt per area, output JSON shape, repair prompt, token set, allowed libraries.

## Method

Ask the model for {html, inputs, libraries, engine_version}; host refuses unknown versions or libraries; render with sandbox allow-scripts and CSP blocking network and eval; post data and theme; cap size and height; on failure send the repair prompt.

## Expected artifact

A stored view that renders identically later under its engine version.

## Check

Browser tests try every forbidden path (network, navigation, eval) and expect it closed.

## Failure clue

Loosening CSP to make one view work; host re-fetching inputs every render.

## Provenance

comet-ml/opik @a9184e21 sdks/genui/AGENTS.md; .agents/skills/genui/SKILL.md

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:render-model-written-html-views-in-a-contained-sandbox provenance names 'comet ml opik'
- uses [HTML](../format/html.md) (`format:html`): method:render-model-written-html-views-in-a-contained-sandbox summary names 'html'

## Linked from

- [Sandbox forbidden paths stay closed](../verifier/sandbox-forbidden-paths-stay-closed.md) (`verifier:sandbox-forbidden-paths-stay-closed`) verifies this
