# Ask only material blockers in one structured form

Method · `method:ask-only-material-blockers-in-one-structured-form`

Before building, emit a clarification form only when an unresolved fact would change direction, structure or delivery format, and ask the smallest set of questions, as one JSON form block whose answers return as the next message.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/apps/daemon/src/prompts/discovery.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: clarifying questions, discovery form

## When to use

A request may be underspecified at the start of a design or media task.

## Decide

Default to proceeding: use request, history, plugin inputs, memory, skill and design system first; ask only for what still blocks a safe result.

## Inputs

The request, conversation, project metadata, active skill.

## Method

1) List missing facts. 2) Drop any that a safe default or existing context answers. 3) If anything material remains, emit one form block with a top-level questions array. 4) Treat the returned answers as the next user turn and proceed without asking again.

## Expected artifact

Either no form (work proceeds) or one compact question form.

## Check

Count questions per form; a first turn with enough context produces no form.

## Failure clue

A form on every new project; questions about metadata the brief already states.

## Provenance

nexu-io/open-design plugins/_official/atoms/discovery-question-form/SKILL.md and apps/daemon/src/prompts/discovery.ts @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:ask-only-material-blockers-in-one-structured-form provenance names 'nexu io open design'
