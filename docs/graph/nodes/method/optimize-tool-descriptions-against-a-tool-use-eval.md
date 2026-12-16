# Optimize tool descriptions against a tool-use eval

Method · `method:optimize-tool-descriptions-against-a-tool-use-eval`

Treat each MCP tool description as an editable prompt segment and optimise it against a dataset of questions whose answers need the tool.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/sdks/opik_optimizer/scripts/optimizer_algorithms/metaprompt_context7_remote_mcp_example.py
- First published 2023-05-10 (day; repository created on GitHub) · [source](https://api.github.com/repos/comet-ml/opik)
- Also called: MCP tool description optimisation, tool prompt tuning

## When to use

An agent picks or calls tools badly although the tools work.

## Decide

Edit the tool descriptions, not only the system prompt.

## Inputs

Tool manifest, allowed tools, dataset with expected answers, similarity metric.

## Method

Segment the prompt into system, messages and per-tool descriptions; expose descriptions to the optimiser; run the agent with the tools; score answers; keep description edits that raise the score.

## Expected artifact

Rewritten tool descriptions with measured gain.

## Check

Score on held-out questions; tool call logs show correct tool choice.

## Failure clue

Descriptions that overfit to dataset wording; schema drift between description and real tool.

## Provenance

comet-ml/opik @a9184e21 sdks/opik_optimizer/scripts/optimizer_algorithms/metaprompt_context7_remote_mcp_example.py; utils/prompt_segments.py

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): method:optimize-tool-descriptions-against-a-tool-use-eval provenance names 'comet ml opik'
- uses [Optimize an agent system prompt against an eval set](optimize-an-agent-system-prompt-against-an-eval-set.md) (`method:optimize-an-agent-system-prompt-against-an-eval-set`): read in comet-ml/opik at a9184e21cbfd: sdks/opik_optimizer/scripts/optimizer_algorithms/metaprompt_context7_remote_mcp_example.py names 'prompt optimization'

## Linked from

- [Improve an MCP tool surface from agent-run flaws with held-out task families](improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families.md) (`method:improve-an-mcp-tool-surface-from-agent-run-flaws-with-held-out-task-families`) alternative to this
