# Summarize a DevTools performance trace before reasoning about it

Method · `method:summarize-a-devtools-performance-trace-before-reasoning-about-it`

Reduce a multi-megabyte Chrome trace to a compact markdown report of long tasks, hot functions and frame timings, then reason over the report instead of the raw JSON.

- Source: https://github.com/tldraw/tldraw/blob/ae0ca9ff4d5e908db3f8d33508e539414f45b45b/pnpm-lock.yaml
- First published 2021-05-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/tldraw/tldraw)
- Also called: chrome trace, devtools performance, trace summary

## When to use

A browser render or interaction is slow and a Performance-panel trace file is available.

## Decide

Never load the raw trace into context; extract aggregates first.

## Inputs

Trace JSON with traceEvents.

## Method

Parse events; group by thread and category; list long tasks, top self-time functions, frame durations and GC; write a short markdown summary; investigate only the top items.

## Expected artifact

A compact report naming the slow parts.

## Check

Totals in the summary match the trace's wall time within rounding.

## Failure clue

Conclusions drawn from a sampled fragment of the raw file.

## Provenance

repo:tldraw/tldraw skills/simplify-trace/SKILL.md

## Links

- part of [tldraw](../repo/tldraw--tldraw.md) (`repo:tldraw/tldraw`): method:summarize-a-devtools-performance-trace-before-reasoning-about-it provenance names 'tldraw tldraw'
