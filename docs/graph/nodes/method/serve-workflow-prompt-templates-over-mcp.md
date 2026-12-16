# Serve workflow prompt templates over MCP

Method · `method:serve-workflow-prompt-templates-over-mcp`

Offer a few user-selectable MCP prompts that name the ordered steps of a supported workflow and leave all detail to the tools' own schemas.

- Source: https://github.com/st-tech/ppf-contact-solver/blob/810a41b9317b648da608dc812c8fbf0e4848258e/blender_addon/mcp/prompts.py
- First published 2024-11-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/st-tech/ppf-contact-solver)
- Also called: MCP prompts, prompt templates
- 'prompt templates' also names, in rank order: `method:assemble-image-prompts-from-a-fixed-style-anchor-and-slot-file`

## When to use

An MCP server exposes tools for a multi-step workflow (for example a Blender simulation add-on).

## Decide

Keep prompts short: steps in order, no second copy of tool descriptions that could drift.

## Inputs

Workflow steps; tool names; prompt arguments.

## Method

Register each prompt with title, description and typed arguments; render the body from validated arguments; advertise the prompts capability only when prompts exist.

## Expected artifact

A prompt list a client can pick from, each driving the workflow through tools.

## Check

Every advertised prompt renders with its arguments (see the sentinel coverage verifier).

## Failure clue

Prompts restating tool schemas that later change.

## Provenance

st-tech/ppf-contact-solver blender_addon/mcp/prompts.py; docs/blender_addon/gallery_mcp_prompt.md

## Links

- part of [ppf-contact-solver](../repo/st-tech--ppf-contact-solver.md) (`repo:st-tech/ppf-contact-solver`): method:serve-workflow-prompt-templates-over-mcp provenance names 'st tech ppf contact solver'
- uses [blender](../tool/blender.md) (`tool:blender`): method:serve-workflow-prompt-templates-over-mcp trigger names 'blender'

## Linked from

- [Derive MCP prompt coverage from prompts/list](../verifier/derive-mcp-prompt-coverage-from-prompts-list.md) (`verifier:derive-mcp-prompt-coverage-from-prompts-list`) verifies this
