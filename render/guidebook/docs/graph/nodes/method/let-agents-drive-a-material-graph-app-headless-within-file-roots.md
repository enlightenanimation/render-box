# Let agents drive a material-graph app headless within declared file roots

Method · `method:let-agents-drive-a-material-graph-app-headless-within-file-roots`

Expose the same engine commands over MCP, JSON lines and an authenticated control channel; a headless MCP session may read and write files only below declared read and write roots.

- Source: https://github.com/storytold/materialcraft/blob/66d9cd293a48d1f2e02976df55de6033f8507298/docs/control-protocol.md
- First published 2026-11-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/storytold/materialcraft)
- Also called: MaterialCraft MCP, agent file roots, control protocol, headless material graph

## When to use

An agent must build or edit procedural material graphs and export maps without a person at the GUI.

## Decide

One command set for every transport; headless sessions get explicit read/write roots; GUI control only when the user turns it on.

## Inputs

The CLI, roots for reading and writing, an auth token for the socket channel.

## Method

Start the CLI as an MCP server in headless mode with read and write roots, or attach to the open window when the preference allows it. For the socket channel authenticate within a time limit with a token or challenge handshake before any other request. Save generated graphs and reopen them; compare images within a small error and typed values exactly.

## Expected artifact

Exported material maps and a saved graph file produced by agent commands.

## Check

Round trip: reopen the saved graph and compare images below 1e-5 error and values equal.

## Failure clue

Writes refused outside the roots; unauthenticated requests get no answer.

## Provenance

storytold/materialcraft docs/control-protocol.md and docs/file-format-parity.md @66d9cd2

## Links

- part of [MaterialCraft](../repo/storytold--materialcraft.md) (`repo:storytold/materialcraft`): method:let-agents-drive-a-material-graph-app-headless-within-file-roots provenance names 'storytold materialcraft'
- verifies [Substance designer package (.sbs)](../format/sbs.md) (`format:sbs`): read in storytold/materialcraft at 66d9cd293a48: AGENTS.md names 'sbs'
