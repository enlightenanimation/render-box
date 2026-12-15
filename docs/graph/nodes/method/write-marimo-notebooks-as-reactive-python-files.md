# Write marimo notebooks as reactive Python files

Method · `method:write-marimo-notebooks-as-reactive-python-files`

Write analysis as a marimo notebook (a plain .py of cells returning their names), convert Jupyter first with the converter, and check WASM compatibility before exporting to the browser.

- Source: https://github.com/autonomous-ai/openharness/blob/3a347819fc7c4cd2089b728e0cc3d3d3670b15a2/store/agents/marimo/AGENTS.md
- First published 2026-08-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/autonomous-ai/openharness)
- Also called: anywidget, jupyter to marimo, marimo, reactive notebook
- 'marimo' also names, in rank order: `tool:marimo`

## When to use

A request is an analysis, a model or a chart that should stay rerunnable.

## Decide

Use a .py notebook with inline script dependencies; run the converter before reading an .ipynb.

## Inputs

Data, question, dependencies.

## Method

Declare dependencies in the script header; one cell per step returning what later cells use; widgets via mo.ui (anywidget with vanilla ESM and small CSS); run marimo check after edits; run the WASM lint before a browser export.

## Expected artifact

notebook.py that runs top to bottom and in app view.

## Check

marimo check clean; WASM check reports no unsupported packages or file/network access.

## Failure clue

Redefined names across cells, hidden state from mutation, packages without a WASM build.

## Provenance

github.com/autonomous-ai/openharness store/agents/marimo (skills from marimo-team)

## Links

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`): method:write-marimo-notebooks-as-reactive-python-files provenance names 'autonomous ai openharness'
- requires [marimo](../tool/marimo.md) (`tool:marimo`): method:write-marimo-notebooks-as-reactive-python-files method names 'marimo'

## Linked from

- [marimo WASM compatibility check](../verifier/marimo-wasm-compatibility-check.md) (`verifier:marimo-wasm-compatibility-check`) verifies this
