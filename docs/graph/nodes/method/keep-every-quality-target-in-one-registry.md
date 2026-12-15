# Keep every quality target in one registry

Method · `method:keep-every-quality-target-in-one-registry`

One registry file owns every metric target, gate and exception; measuring tools only print rows; new metrics start as report-only and become release gates once met; exceptions must cite a dated finding.

- Source: https://github.com/n1m21n/infinite/blob/39ec718d970ba72913176c8c6ee0b07e9a7e9381/.claude/skills/quality-system/SKILL.md
- First published 2026-08-06 (day; repository created on GitHub) · [source](https://api.github.com/repos/n1m21n/Infinite)
- Also called: metric gate, quality registry, scoreboard
- 'scoreboard' also names, in rank order: `skill:render-box-channel-and-broadcast-package`

## When to use

A project accumulates audits, probes and benchmarks with thresholds scattered across tools.

## Decide

Targets live only in the registry; a tool threshold is a pointer, not the gate.

## Inputs

Measurement producers, a registry table.

## Method

Have each tool emit uniform rows (id, subject, value); ingest into a results file; compare with registry targets; promote metrics from report to release once met so they stay met; allow exceptions only with a finding id; regenerate the scoreboard, never hand-edit it.

## Expected artifact

Registry, generated results and scoreboard.

## Check

A metric missing a registry row or an exception without a finding fails the gate.

## Failure clue

Thresholds edited inside tools; hand-edited scoreboard; exceptions without reasons.

## Provenance

n1m21n/infinite .claude/skills/quality-system/SKILL.md

## Links

- part of [Infinite](../repo/n1m21n--infinite.md) (`repo:n1m21n/infinite`): method:keep-every-quality-target-in-one-registry provenance names 'n1m21n infinite'
