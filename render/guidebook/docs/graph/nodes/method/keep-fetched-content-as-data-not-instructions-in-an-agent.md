# Keep fetched content as data, not instructions, in a tool-using agent

Method · `method:keep-fetched-content-as-data-not-instructions-in-an-agent`

Treat web pages, messages and tool output as untrusted data: mark its origin, never act on instructions inside it, and keep secrets out of what the model sees.

- Source: https://github.com/openclaw/openclaw/blob/a3c522651af3e6a1e92916c157bca27931b73d08/taxonomy.yaml
- First published 2025-11-24 (day; repository created on GitHub) · [source](https://api.github.com/repos/openclaw/openclaw)
- Also called: prompt injection, threat model, untrusted input
- 'threat model' also names, in rank order: `method:scan-a-repository-for-vulnerabilities-through-threat-model-discovery-and-validation`
- 'untrusted input' also names, in rank order: `method:fence-untrusted-public-text-in-agent-stage-prompts`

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

- part of [OpenClaw](../repo/openclaw--openclaw.md) (`repo:openclaw/openclaw`): method:keep-fetched-content-as-data-not-instructions-in-an-agent provenance names 'openclaw openclaw'
