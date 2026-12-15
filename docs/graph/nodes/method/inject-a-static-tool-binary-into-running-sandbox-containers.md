# Inject a static tool binary into running sandbox containers

Method · `method:inject-a-static-tool-binary-into-running-sandbox-containers`

Ship agent tools without custom images: copy a self-contained executable into any running container and talk to it over a JSON-RPC channel, with a long-lived server process only for stateful tools.

- Source: https://github.com/ukgovernmentbeis/inspect_ai/blob/e7427351624c8cbdb093c01301649e9919a17323/CHANGELOG.md
- First published 2023-11-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/UKGovernmentBEIS/inspect_ai)
- Also called: container tools, executable injection, sandbox tools

## When to use

Agent tools (browser, editor, bash session) must work in arbitrary user-provided containers.

## Decide

Stateless tools run per call; stateful ones keep a server inside the container.

## Inputs

Built static binaries per architecture; the container exec interface.

## Method

Detect container architecture; copy the matching binary; invoke with JSON-RPC requests; for stateful tools start or reuse an in-container server.

## Expected artifact

Tool calls that work in any container image.

## Check

Release builds per architecture; tests across sandbox types.

## Failure clue

Binary built against a libc the container lacks.

## Provenance

ukgovernmentbeis/inspect_ai src/inspect_sandbox_tools/AGENTS.md

## Links

- part of [Inspect](../repo/ukgovernmentbeis--inspect_ai.md) (`repo:ukgovernmentbeis/inspect_ai`): method:inject-a-static-tool-binary-into-running-sandbox-containers provenance names 'ukgovernmentbeis inspect ai'
