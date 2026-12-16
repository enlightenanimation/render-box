# Prune tool prompts by probing what the schema already implies

Method · `method:prune-tool-prompts-by-probing-what-the-schema-already-implies`

Ask a panel of models to predict a tool's description from its name, JSON schema and a blank outline; lines they reliably recover are prune candidates, lines no model recovers are load-bearing and stay.

- Source: https://github.com/can1357/oh-my-pi/blob/28d999a1b096beb5f5790340038ef2549b40b13c/.omp/skills/tool-prompt-optimization/SKILL.md
- First published 2025-12-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/can1357/oh-my-pi)
- Also called: schema overlap probe, tool description optimization, tool prompt trimming

## When to use

Tool description prompts are long and you suspect they repeat the parameter schema.

## Decide

Prune only with probe evidence; behaviour that lives in code stays out of the prompt.

## Inputs

tool name, JSON schema, the current description template, a small model panel

## Method

Run the probe with schema and template over several models and samples. Mark each line by how often it is reconstructed. Remove or shorten reliably recovered lines; keep unrecovered ones; move enforceable rules into code. Re-run agent tasks that use the tool to confirm no regression.

## Expected artifact

a trimmed tool prompt with a per-line evidence table

## Check

agent task results unchanged after trimming

## Failure clue

deleting a line every model recovered only because the schema field doc repeats a non-obvious rule

## Provenance

can1357/oh-my-pi@28d999a1b0 .omp/skills/tool-prompt-optimization/SKILL.md

## Links

- part of [oh-my-pi](../repo/can1357--oh-my-pi.md) (`repo:can1357/oh-my-pi`): method:prune-tool-prompts-by-probing-what-the-schema-already-implies provenance names 'can1357 oh my pi'
