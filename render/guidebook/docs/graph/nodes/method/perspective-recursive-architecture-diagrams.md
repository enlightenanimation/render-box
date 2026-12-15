# Document a codebase as perspective diagrams that recurse into child folders

Method · `method:perspective-recursive-architecture-diagrams`

An agent scans a codebase into top-level perspectives, draws a Mermaid diagram for each, and recurses: an element with internal structure becomes a child folder with its own diagram, so the filesystem holds the nesting.

- Source: https://github.com/oh-my-mermaid/oh-my-mermaid/blob/8ea4fba9bdb8d8e3b90ac92b2246225cfd755a2e/skills/omm-scan/SKILL.md
- First published 2026-03-22 (day; repository created on GitHub) · [source](https://api.github.com/repos/oh-my-mermaid/oh-my-mermaid)
- Also called: architecture diagrams, mermaid scan, omm
- 'architecture diagrams' also names, in rank order: `repo:oh-my-mermaid/oh-my-mermaid`

## When to use

A codebase needs browsable architecture diagrams that stay updatable.

## Decide

Pick perspectives first; recurse only into elements with internal structure.

## Inputs

The repository.

## Method

Choose perspectives; for each, write a diagram whose element ids equal child folder names; recurse into composite elements; write leaf descriptions; re-run to refresh changed parts.

## Expected artifact

A folder tree of Mermaid diagrams with descriptions.

## Check

Every element id resolves to a folder or a leaf; diagrams render.

## Failure clue

Flat diagrams with everything at one level; ids that do not match folders.

## Provenance

https://github.com/oh-my-mermaid/oh-my-mermaid/blob/main/skills/omm-scan/SKILL.md

## Links

- part of [oh-my-mermaid](../repo/oh-my-mermaid--oh-my-mermaid.md) (`repo:oh-my-mermaid/oh-my-mermaid`): method:perspective-recursive-architecture-diagrams trigger names 'architecture diagrams'
