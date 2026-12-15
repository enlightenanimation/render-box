# Harden a UI against extreme content, errors and locales

Method · `method:harden-a-ui-against-extreme-content-errors-and-locales`

Test an interface with very long and empty text, emoji and RTL, huge numbers and lists, network and API failures and long translations, then fix overflow, wrapping, empty and error states.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/.claude/skills/impeccable/reference/harden.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: edge cases ui, empty states, i18n hardening

## When to use

A design works with ideal demo data but must ship to real users.

## Decide

Prefer redesigning the interaction so an error cannot happen; otherwise handle each case explicitly.

## Inputs

The component or page and its data sources.

## Method

Enumerate extreme inputs, error codes and locale cases; render each; fix truncation/clamping/wrapping, add empty, loading and error states, handle RTL and number/date formats; re-render.

## Expected artifact

Hardened UI code with explicit edge states.

## Check

Every enumerated case renders without clipping or broken layout.

## Failure clue

Designs verified only with perfect data.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/harden.md

## Links

- alternative to [Stress a UI with worst-case data behind a toggle](stress-a-ui-with-worst-case-data-behind-a-toggle.md) (`method:stress-a-ui-with-worst-case-data-behind-a-toggle`): checklist of inputs, errors and locales applied in place rather than a toggle
- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:harden-a-ui-against-extreme-content-errors-and-locales provenance names 'pbakaus impeccable'
