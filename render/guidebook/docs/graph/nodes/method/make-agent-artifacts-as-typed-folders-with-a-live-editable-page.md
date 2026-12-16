# Make agent output as typed folders that open as a live, editable, commentable page

Method · `method:make-agent-artifacts-as-typed-folders-with-a-live-editable-page`

Each artifact (deck, canvas, board, dashboard, doc, sheet, film) is a folder with a type skill; the agent writes the type's files, a local page renders and edits them, and comments return to the agent.

- Source: https://github.com/openartifactsai/open-artifacts/blob/a6638c831954477a2369928c6a0b3deabf1e0084/skills/open-artifacts/SKILL.md
- First published 2026-11-17 (day; repository created on GitHub) · [source](https://api.github.com/repos/openartifactsai/open-artifacts)
- Also called: artifact types, editable agent output, local-first artifacts, open artifacts

## When to use

An agent should produce something people keep refining together rather than a one-off file.

## Decide

Pick the artifact type by what people will do with it; never write outside the type's content folder or into server-owned folders.

## Inputs

The request, the type's SKILL.md and only the reference file for the current step.

## Method

1) Choose the type. 2) Create the folder through the tool or CLI. 3) Write content in the type's format (one HTML file per slide or artboard, JSON documents for boards and dashboards, block tree for docs). 4) Open the local page. 5) Read comments and requests back and revise the same files.

## Expected artifact

A typed artifact folder and a live page.

## Check

Page renders every written file within a second; edits made in the page appear in the files.

## Failure clue

Files written outside the content folder never show; reading every reference up front wastes context.

## Provenance

openartifactsai/open-artifacts (repo jimliu/baoyu-design) skills/open-artifacts/SKILL.md, artifact-types/*/SKILL.md

## Links

- part of [baoyu-design](../repo/jimliu--baoyu-design.md) (`repo:jimliu/baoyu-design`): method:make-agent-artifacts-as-typed-folders-with-a-live-editable-page provenance names 'jimliu baoyu design'
