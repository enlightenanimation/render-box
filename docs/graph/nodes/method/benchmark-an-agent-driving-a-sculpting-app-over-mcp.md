# Benchmark an agent driving a sculpting app over MCP

Method · `method:benchmark-an-agent-driving-a-sculpting-app-over-mcp`

Give an agent one fixed sculpt prompt, a tool-call cap and a time cap through a logging proxy, then take the same final views with a second connection and score the saved mesh's detail numerically.

- Source: https://github.com/islandmed/sculptforge/blob/fdc00bd5d5f94af9962cd3e8ee22ea45b32f0357/CHANGELOG.md
- First published 2026-10-21 (day; repository created on GitHub) · [source](https://api.github.com/repos/islandmed/SculptForge)
- Also called: MCP benchmark, agent sculpting eval

## When to use

You need to know whether agents reach fine detail in a 3D tool or stop at blocking out.

## Decide

Hold prompt, caps and final camera views fixed; judge by pictures and by a scale-free geometry metric.

## Inputs

App running offscreen with MCP, fixed prompt, agent CLI, call and minute caps.

## Method

Start the app in live mode; put a proxy between agent and tools that logs every call and result and enforces the cap; run the agent; after it ends, a separate connection captures front, three-quarter and close-up views and saves the mesh; compute detail metrics; build contact sheets; compare runs before and after tool changes.

## Expected artifact

Per-run call logs, three views, final mesh, metric table.

## Check

High-frequency energy and curvature variance rise above a blockout; contact sheets agree.

## Failure clue

Agent spends its cap re-blocking; views taken by the agent itself; metric not scale-free.

## Provenance

repo:islandmed/sculptforge bench/mcp-detail/README.md, bench/mcp-detail/prompt.txt

## Links

- part of [SculptForge](../repo/islandmed--sculptforge.md) (`repo:islandmed/sculptforge`): method:benchmark-an-agent-driving-a-sculpting-app-over-mcp provenance names 'islandmed sculptforge'

## Linked from

- [Agent modeling bench graded by measured geometry](../verifier/agent-modeling-bench-by-measured-geometry.md) (`verifier:agent-modeling-bench-by-measured-geometry`) alternative to this
