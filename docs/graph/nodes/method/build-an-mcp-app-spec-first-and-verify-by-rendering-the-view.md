# Build an MCP app spec first and verify by rendering the view

Method · `method:build-an-mcp-app-spec-first-and-verify-by-rendering-the-view`

For a chat-hosted app (MCP tools plus a React view in an iframe), keep a SPEC.md of requirements, design for two users at once (the person and the model reading the view state), and finish only after calling the changed tools and rendering each changed view.

- Source: https://github.com/alpic-ai/skybridge
- Also called: apps sdk, chatgpt app, mcp app, skybridge

## When to use

Building or changing a ChatGPT/Claude MCP app with UI views.

## Decide

No spec: discover and write one first. With a spec: design the change, update the spec, then implement.

## Inputs

Tool handlers, view components, host runtime (MCP Apps or window.openai).

## Method

Write or read SPEC.md; design tools and views; implement data fetch, state and model context; run the dev server; call each changed tool; render and click through each changed view in devtools; add evals that check a real model reaches the right tools from natural prompts.

## Expected artifact

Working tools and views plus an updated spec and evals.

## Check

Tool-reach evals pass; views render in the devtools browser.

## Failure clue

Ending by asking the user to open devtools; view state the model cannot see.

## Provenance

alpic-ai/skybridge skills/chatgpt-app-builder/SKILL.md, examples/evals

## Links

- alternative to [Serve an interactive UI view from an MCP tool](serve-an-interactive-ui-view-from-an-mcp-tool.md) (`method:serve-an-interactive-ui-view-from-an-mcp-tool`): adds spec-first flow and tool-reach evals
- part of [Skybridge](../repo/alpic-ai--skybridge.md) (`repo:alpic-ai/skybridge`)

## Linked from

- [MCP app tool-reach evals](../verifier/mcp-app-tool-reach-evals.md) (`verifier:mcp-app-tool-reach-evals`) verifies this
