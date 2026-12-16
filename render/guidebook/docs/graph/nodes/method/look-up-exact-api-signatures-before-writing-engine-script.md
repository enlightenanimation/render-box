# Look up exact API signatures before writing engine script

Method · `method:look-up-exact-api-signatures-before-writing-engine-script`

Before an agent writes code for a host application API (RhinoScript, a game engine, a library), it searches the bundled docs for the function, reads the exact signature, types and an example, and only then executes; guessed names are treated as the main failure.

- Source: https://github.com/huggingface/ml-intern/blob/919ecbbd6bfdbb2e7e523d3eaacb921dd1a168ba/agent/prompts/system_prompt_v3.yaml
- First published 2025-10-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/huggingface/ml-intern)
- Also called: api lookup before code, docs first, no hallucinated functions, rhinoscript workflow

## When to use

An agent must script an application whose API it may misremember.

## Decide

Use only functions found in the docs tool; match parameter order and types; handle None returns.

## Inputs

Goal, docs search tools for the API.

## Method

Search docs by goal or keyword; read the signature, parameter and return types and example; write code with those exact calls (points as lists, ids as strings in Rhino); execute; on error re-read the doc instead of guessing.

## Expected artifact

A script that runs on the first or second try.

## Check

The script executes without unknown-name or type errors.

## Failure clue

Invented function names, swapped argument order, browser APIs in an engine runtime.

## Provenance

jingcheng-chen/rhinomcp@69cf7122 server/src/rhinomcp/prompts/assert_general_strategy.py; IppClub/Dora-SSR@203225a7 Assets/Doc/skills/dora-engine-coding/SKILL.md

## Links

- part of [ml-intern](../repo/huggingface--ml-intern.md) (`repo:huggingface/ml-intern`): read in huggingface/ml-intern at 919ecbbd6bfd: agent/prompts/system_prompt_v3.yaml
- part of [Dora SSR](../repo/ippclub--dora-ssr.md) (`repo:ippclub/dora-ssr`): method:look-up-exact-api-signatures-before-writing-engine-script provenance names 'ippclub dora ssr'
- part of [RhinoMCP](../repo/jingcheng-chen--rhinomcp.md) (`repo:jingcheng-chen/rhinomcp`): method:look-up-exact-api-signatures-before-writing-engine-script provenance names 'jingcheng chen rhinomcp'
