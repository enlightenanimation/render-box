# Make a local engine agent-callable through a JSON-first CLI with a health gate

Method · `method:route-an-agent-cli-through-json-stdout-progress-stderr-and-a-health-gate`

Expose a local engine to agents through a CLI: health checked first, final JSON on stdout, progress on stderr, structured failures, no silent fallback, run ids for resumption.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/apps/forge-desktop/tools/forge-cli/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent cli, image to 3d cli, json output
- 'agent cli' also names, in rank order: `repo:hkuds/cli-anything`

## When to use

An agent must drive a locally running generation app (image-to-3D, renders) from a terminal.

## Decide

Use the canonical workflow-run commands; compact single-line JSON when another agent parses it.

## Inputs

A running local app and its automation contract.

## Method

Check health; inspect models; start or resume a workflow run; poll; export; parse stdout only.

## Expected artifact

Exported asset plus a JSON result with run id for resumption.

## Check

Unavailable app returns a structured error, not a hang.

## Failure clue

Mixed progress text in stdout breaks parsers.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/apps/forge-desktop/tools/forge-cli/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:route-an-agent-cli-through-json-stdout-progress-stderr-and-a-health-gate provenance names 'nirholas three ws'
