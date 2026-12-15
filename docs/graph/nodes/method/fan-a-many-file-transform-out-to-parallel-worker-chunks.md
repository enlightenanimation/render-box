# Fan a many-file transform out to parallel worker chunks

Method · `method:fan-a-many-file-transform-out-to-parallel-worker-chunks`

Discover the target files, split them into chunks, give each chunk to a worker agent with the same instruction, and collect results; for single-turn transforms of many files use an asynchronous half-price batch API instead.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/batch/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: batch agents, batch api, parallel file transform

## When to use

One operation must be applied to many files.

## Decide

Interactive parallel workers when results are needed now or need tools; batch API when one model turn per file suffices and hours of latency are fine.

## Inputs

Operation text, file glob.

## Method

Glob the files; size chunks; spawn workers with the instruction and their chunk; gather per-file results and failures; for batch API, write the request plan, submit, and land results as new files.

## Expected artifact

Transformed files plus a per-file status list.

## Check

Every matched file appears in the status list as done or failed.

## Failure clue

Workers overlap files or a chunk silently drops files.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/batch/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/core/src/skills/bundled/batch-api/SKILL.md

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:fan-a-many-file-transform-out-to-parallel-worker-chunks provenance names 'qwenlm qwen code'
