# Turn a folder into a queryable knowledge graph with extracted and inferred edges

Method · `method:turn-a-folder-into-a-queryable-knowledge-graph-with-extracted-and-inferred-edges`

Parse code deterministically with tree-sitter and docs with a model, tag every edge as extracted from source or inferred, cluster communities, and serve the graph over MCP so agents query it before reading raw files and update it after edits.

- Source: https://github.com/graphify-labs/graphify/blob/10e7522ede1b4ddd1421bdc6c710988dfe9bc35a/CHANGELOG.md
- First published 2026-04-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/Graphify-Labs/graphify)
- Also called: code graph, graphify, graphrag, repo knowledge graph
- 'graphify' also names, in rank order: `repo:graphify-labs/graphify`

## When to use

Agents need a map of a large codebase or document folder.

## Decide

Trust extracted edges as evidence; treat inferred edges as hints.

## Inputs

A folder or repository of code, docs, configs and media.

## Method

Run AST extraction for code (no model cost) and a model pass for prose, using one node-id rule. Merge, deduplicate and tag edges. Run community detection. Export interactive HTML, JSON and a plain report. Serve over MCP. Agents ask callers, paths and areas from the graph, fall back to files only when missing, and run an incremental update after changing code.

## Expected artifact

graph.json, an HTML view and a report.

## Check

Incremental update after an edit keeps node ids stable; queries cite source files.

## Failure clue

Same file landing under two ids because prompt and code disagree on the id rule.

## Provenance

graphify-labs/graphify graphify/skill.md, AGENTS.md, GEMINI.md, docs/how-it-works.md

## Links

- part of [graphify](../repo/graphify-labs--graphify.md) (`repo:graphify-labs/graphify`): method:turn-a-folder-into-a-queryable-knowledge-graph-with-extracted-and-inferred-edges provenance names 'graphify labs graphify'
- uses [HTML](../format/html.md) (`format:html`): method:turn-a-folder-into-a-queryable-knowledge-graph-with-extracted-and-inferred-edges method names 'html'
- uses [JSON](../format/json.md) (`format:json`): method:turn-a-folder-into-a-queryable-knowledge-graph-with-extracted-and-inferred-edges method names 'json'

## Linked from

- [Prompt-stated rule must match the code that enforces it](../verifier/prompt-stated-rule-must-match-the-code-that-enforces-it.md) (`verifier:prompt-stated-rule-must-match-the-code-that-enforces-it`) verifies this
