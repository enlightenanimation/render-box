# Add animated liquid-metal WebGL borders with metal-fx

Method · `method:liquid-metal-border`

Wrap exactly one real host element with the metal-fx React component for metallic active, selected, hover or focus borders, keeping semantics, a static CSS fallback border, and separate light/dark testing.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/liquid-metal-border/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: liquid metal border, metal-fx

## When to use

Buttons, chips, tabs or cards need a premium metallic border state.

## Decide

Decoration never carries essential state; use the project's theme state over auto when there is a manual toggle.

## Inputs

React 18+, metal-fx, host component.

## Method

Install; wrap one semantic host; choose preset; wire to state; keep CSS border/focus fallback; test both themes (reflections only in dark).

## Expected artifact

Components with liquid-metal borders.

## Check

State readable with WebGL off; both themes checked.

## Failure clue

Wrapping fragments or multiple hosts; theme mismatch.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/web-design/liquid-metal-border/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:liquid-metal-border provenance names 'mengto skills'
