# Sanitize Mermaid source before calling a diagram renderer

Method · `method:sanitize-mermaid-source-before-calling-a-diagram-renderer`

Decide whether a diagram tool fits the request, pick the diagram type, then strip constructs the renderer drops or rejects (emoji, escaped newlines, HTML, reserved ids, notes, gantt styling) before generation.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/plugins/figma/skills/figma-generate-diagram/SKILL.md
- First published 2025-04-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/anomalyco/opencode)
- Also called: flowchart, generate diagram, sequence diagram
- 'flowchart' also names, in rank order: `skill:render-box-infographic-and-diagram`
- 'sequence diagram' also names, in rank order: `op:mermaid.render`

## When to use

A user asks for a flowchart, sequence, ERD, state, gantt or timeline diagram.

## Decide

Use Mermaid generation only for supported types; when the user needs annotations Mermaid cannot carry, generate the base and add notes afterwards.

## Inputs

The request, source facts for nodes and edges.

## Method

Check the type is supported. Write camelCase ids without reserved words, quote labels with special characters, use no emoji, HTML or literal newline escapes. Leave out sequence notes and gantt classes that the renderer strips; add them as a second editing pass. Reuse the same file when iterating.

## Expected artifact

A rendered, editable diagram faithful to the input facts.

## Check

The tool accepts the source and every intended node and edge appears.

## Failure clue

Missing notes or colours after render, broken edge routing from underscores in ids.

## Provenance

anomalyco/opencode packages/plugins/figma/skills/figma-generate-diagram

## Links

- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`): method:sanitize-mermaid-source-before-calling-a-diagram-renderer provenance names 'anomalyco opencode'
