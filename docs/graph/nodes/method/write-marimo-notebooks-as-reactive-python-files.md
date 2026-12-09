# Write marimo notebooks as reactive Python files

Method · `method:write-marimo-notebooks-as-reactive-python-files`

Write analysis as a marimo notebook (a plain .py of cells returning their names), convert Jupyter first with the converter, and check WASM compatibility before exporting to the browser.

- Also called: anywidget, jupyter to marimo, marimo, reactive notebook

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

- part of [openharness](../repo/autonomous-ai--openharness.md) (`repo:autonomous-ai/openharness`)
- requires [marimo](../tool/marimo.md) (`tool:marimo`)

## Linked from

- [marimo WASM compatibility check](../verifier/marimo-wasm-compatibility-check.md) (`verifier:marimo-wasm-compatibility-check`) verifies this
