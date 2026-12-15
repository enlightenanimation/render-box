# Test prompt wording one layer at a time on a ladder

Method · `method:test-prompt-wording-one-layer-at-a-time-on-a-ladder`

Measure which brief wording helps a model make better 3D media by adding one addendum per rung (generic push, concrete craft cues, shot structure, self-critique) over a fixed base brief, then varying other factors one at a time.

- Source: https://github.com/boxwrench/qwen4-35b-a3b-wrench/blob/62dcedf0194cb81279831c5d74bb7e1b974c61f4/prompts/LADDER.md
- First published 2026-12-04 (day; repository created on GitHub) · [source](https://api.github.com/repos/boxwrench/qwen4-35b-a3b-wrench)
- Also called: craft cues addendum, prompt ablation ladder, self-critique addendum, wording experiment

## When to use

Trying to learn which prompt wording or setting improves a model's generated scenes or films.

## Decide

Keep the rung order: base only, plus generic quality push, plus concrete cues and environment cue, plus shot structure, plus self-critique; never add several at once; a rung is a winner only after a repeated run.

## Inputs

short base briefs per environment and format, short addenda files, a brief builder that stores the exact prompt with each result

## Method

Build each rung with the brief script and save the exact prompt beside the run. Run L0 to L4 in order on the same model and settings. Record wall time, turns, tokens and a by-eye note. After the ladder, vary reasoning effort, scene kit, render budget and temperature one per iteration, and repeat a run unchanged to see noise. Publish failures with the same rows.

## Expected artifact

a results table per rung and factor with stored prompts and stills

## Check

a rung is credited only when the same prompt and setup repeats the difference

## Failure clue

generic superlatives inflating README claims without changing the picture; drawing conclusions from n=1

## Provenance

boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/LADDER.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/LIBRARY.md; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/C1-craft-cues.txt; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/K1-self-critique.txt; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/Q1-quality-push.txt; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/S1-structure.txt; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/U1-unity-craft.txt; boxwrench/qwen4-35b-a3b-wrench@62dcedf019 prompts/addenda/G1-godot-craft.txt

## Links

- part of [qwen4-35b-a3b-wrench](../repo/boxwrench--qwen4-35b-a3b-wrench.md) (`repo:boxwrench/qwen4-35b-a3b-wrench`): method:test-prompt-wording-one-layer-at-a-time-on-a-ladder provenance names 'boxwrench qwen4 35b a3b wrench'
- uses [blender](../tool/blender.md) (`tool:blender`): read in boxwrench/qwen4-35b-a3b-wrench at 62dcedf0194c: ember/prompt-prompt-library.md names 'blender'
- uses [godot](../tool/godot.md) (`tool:godot`): method:test-prompt-wording-one-layer-at-a-time-on-a-ladder provenance names 'godot'
