# Audit a frontend on five scored technical dimensions

Method · `method:audit-a-frontend-on-five-scored-technical-dimensions`

Code-level audit that documents, without fixing, accessibility, performance, theming, responsiveness and anti-patterns, each scored 0-4 with concrete criteria, so other commands can fix them.

- Source: https://github.com/pbakaus/impeccable/blob/5086aca52af224e1a9d90d1155ab919381c6077c/.claude/skills/impeccable/reference/audit.md
- First published 2025-11-16 (day; repository created on GitHub) · [source](https://api.github.com/repos/pbakaus/impeccable)
- Also called: accessibility audit, ui audit, web performance audit

## When to use

A measurable quality report is needed for a web UI (native routes to a platform variant).

## Decide

Audit measurable implementation facts, not taste; route native apps to the native audit.

## Inputs

Source code, the running page, browser devtools/Lighthouse where available.

## Method

Scan each dimension against its checklist (contrast ratios, reduced-motion alternatives, ARIA, keyboard, semantics; bundle and vitals; tokens and dark mode; breakpoints; detector anti-patterns); score 0-4; list issues with location and severity; hand fixes to the matching command.

## Expected artifact

A scored audit report with issues per dimension.

## Check

Each score justified by found evidence; no fixes applied during audit.

## Failure clue

Mixing design opinions into a technical audit.

## Provenance

pbakaus/impeccable .claude/skills/impeccable/reference/audit.md, audit.native.md, optimize.md

## Links

- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`): method:audit-a-frontend-on-five-scored-technical-dimensions provenance names 'pbakaus impeccable'
