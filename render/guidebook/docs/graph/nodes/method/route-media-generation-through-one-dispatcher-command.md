# Route media generation through one dispatcher command

Method · `method:route-media-generation-through-one-dispatcher-command`

For image, video and audio surfaces the agent never writes bytes itself; it calls one shell command that the host dispatches per surface and model, the host saves the file into the project, and this contract is placed last in the prompt so it overrides softer earlier rules.

- Source: https://github.com/nexu-io/open-design/blob/cfd8c4fa3a1eafcbc229808d1c55dd8de086924b/apps/daemon/src/prompts/media-contract.ts
- First published 2026-04-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/nexu-io/open-design)
- Also called: media contract, od media generate

## When to use

A coding agent with shell access must produce binary media inside a design workspace.

## Decide

Use a single tool-agnostic shell entry point rather than custom tool definitions, so any agent CLI can call it; clamp requests to the chosen model's limits.

## Inputs

Surface (image, video, audio), model id, prompt, aspect, length.

## Method

1) Pin the media contract at the end of the system prompt. 2) The agent composes the prompt and calls the dispatcher with surface and model. 3) The host runs the provider, writes the file into the project and reports the path. 4) The reply stays product-level; operational detail stays in tool output.

## Expected artifact

One media file per call saved in the project folder.

## Check

The file exists, decodes, and matches the requested aspect and duration.

## Failure clue

Agent emits base64 or fake bytes in an artifact tag; it asks for parameters the project metadata already fixes.

## Provenance

nexu-io/open-design apps/daemon/src/prompts/media-contract.ts @cfd8c4fa

## Links

- part of [Open Design](../repo/nexu-io--open-design.md) (`repo:nexu-io/open-design`): method:route-media-generation-through-one-dispatcher-command provenance names 'nexu io open design'
