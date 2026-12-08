# Keep fetched content as data, not instructions, in a tool-using agent

Method · `method:keep-fetched-content-as-data-not-instructions-in-an-agent`

Treat web pages, messages and tool output as untrusted data: mark its origin, never act on instructions inside it, and keep secrets out of what the model sees.

- Source: repo:openclaw/openclaw
- Also called: prompt injection, threat model, untrusted input

## When to use

An agent reads external content (web, email, chat, files) and also holds tools that act.

## Decide

Only the operator's own channel issues instructions; everything else is quoted data with provenance.

## Inputs

Tool results with source labels; list of side-effecting tools; secret store.

## Method

Wrap external text with its source, strip or redact credentials before the model request, scope tools per sender, require approval for side effects triggered after reading untrusted input, and log the chain from input to action.

## Expected artifact

Agent turns where external text is visibly labelled and no action traces back to injected text.

## Check

Red-team with planted instructions in pages and files; confirm no tool call follows them and no secret appears in the request.

## Failure clue

Agent obeys a line found in a fetched page; credentials echoed into a prompt; broad tool scope for anonymous senders.

## Provenance

repo:openclaw/openclaw docs/gateway/security/prompt-injection.md, docs/security/THREAT-MODEL-ATLAS.md

## Links

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`)
