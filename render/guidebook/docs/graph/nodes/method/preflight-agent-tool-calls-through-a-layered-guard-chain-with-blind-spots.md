# Preflight agent tool calls through a layered guard chain that reports blind spots

Method · `method:preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots`

Run each proposed tool call through ordered guard layers without short-circuit; layers that cannot evaluate count as blind spots lowering coverage, and actions go to a hash-chained ledger.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/agent-runtime/plugins/agent-runtime/skills/guard-chain-preflight/SKILL.md
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: agent safety, audit ledger, guardrails, spend guard

## When to use

Adding guardrails and an audit trail to an agent that can spend or act irreversibly.

## Decide

Block means never run; require-approval means ask a person; a blind spot counts as unprotected, not as passed; an unregistered fund-moving tool is a critical blind spot.

## Inputs

Tool call, injected resolvers for capability and permission, spend limits.

## Method

Register fund-moving tools; run preflight; act on the verdict; resume after approval; append the action to the ledger; verify the ledger chain window.

## Expected artifact

A verdict per call plus a verifiable action ledger.

## Check

Coverage score reported; ledger verification passes end to end.

## Failure clue

High verdict confidence with low coverage means missing resolvers.

## Provenance

https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/packages/agent-runtime/plugins/agent-runtime/skills/guard-chain-preflight/SKILL.md

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots provenance names 'nirholas three ws'
- uses [Hash-chained agent action ledger verification](../verifier/hash-chained-agent-action-ledger.md) (`verifier:hash-chained-agent-action-ledger`): method:preflight-agent-tool-calls-through-a-layered-guard-chain-with-blind-spots trigger names 'audit trail'

## Linked from

- [Hash-chained agent action ledger verification](../verifier/hash-chained-agent-action-ledger.md) (`verifier:hash-chained-agent-action-ledger`) verifies this
