# Explore code by AST outline before reading files

Method · `method:explore-code-by-ast-outline-before-reading-files`

Index a codebase with tree-sitter, read file outlines and symbol signatures first, and unfold only the bodies needed, instead of reading whole files.

- Source: https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/smart-explore/SKILL.md
- First published 2025-08-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/thedotmack/claude-mem)
- Also called: ast code search, smart explore, tree-sitter outline

## When to use

An agent must understand structure in a large codebase on a token budget.

## Decide

Map first, fetch on demand: outline, then unfold specific symbols.

## Inputs

Repository; tree-sitter grammars.

## Method

1) Search symbols across the index. 2) Outline the candidate files (names, signatures, line ranges). 3) Unfold only the functions that answer the question. 4) Fall back to full reads only for files you will edit.

## Expected artifact

An answer or edit plan citing symbols with line ranges.

## Check

Compare tokens read against full-file reads for the same question.

## Failure clue

Editing a file from its outline alone and missing surrounding state.

## Provenance

https://github.com/thedotmack/claude-mem/blob/0714da95abbb43b5158215275f6e5583562152e8/plugin/skills/smart-explore/SKILL.md

## Links

- part of [claude-mem](../repo/thedotmack--claude-mem.md) (`repo:thedotmack/claude-mem`): method:explore-code-by-ast-outline-before-reading-files provenance names 'thedotmack claude mem'
