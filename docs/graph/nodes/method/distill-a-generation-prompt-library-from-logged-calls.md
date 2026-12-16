# Distil a generation prompt library from logged calls

Method · `method:distill-a-generation-prompt-library-from-logged-calls`

Turn thousands of logged generation calls into per-asset-type prompt files and house rules, then run each request through one loop: check, rewrite by template, show call and cost, generate, auto QA, look only where needed.

- Source: https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/any-agent/pixellab-game-art/references/prompt_library.md
- First published 2026-10-14 (day; repository created on GitHub) · [source](https://api.github.com/repos/lexingel/pixellab-game-art)
- Also called: pixellab prompts, prompt improver, prompt library

## When to use

An agent drives a paid generator for many asset types and wording quality varies.

## Decide

Read only the house rules plus the one file for the asset type.

## Inputs

Call log; asset types; cost table.

## Method

1) Group logged prompts by asset type and keep the ones that worked. 2) Write house rules and one template per type. 3) For each request detect the type, check and rewrite with its template. 4) Print the call with parameters and cost, then submit without repeat calls. 5) QA automatically, look only at flagged results, end with a results table.

## Expected artifact

A prompt library split by type and a per-run results table.

## Check

Cost per accepted asset falls across runs.

## Failure clue

Loading the whole library each time, or retrying failed calls blindly.

## Provenance

https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/any-agent/pixellab-game-art/references/prompt_library.md ; https://github.com/lexingel/pixellab-game-art/blob/8b407e9cee6e3c8c7d8e5d89edde74cc18acd23f/any-agent/pixellab-game-art/references/prompt_improver.md

## Links

- part of [pixellab-game-art](../repo/lexingel--pixellab-game-art.md) (`repo:lexingel/pixellab-game-art`): method:distill-a-generation-prompt-library-from-logged-calls provenance names 'lexingel pixellab game art'
