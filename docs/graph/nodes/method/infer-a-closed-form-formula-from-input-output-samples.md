# Infer a closed-form formula from input-output samples

Method · `method:infer-a-closed-form-formula-from-input-output-samples`

Give a model a table of input-output samples and a list of allowed operators, ask it to propose one formula that fits all points, check it on a held-out point, and output only the formula string for numeric scoring.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/opencompass/configs/datasets/srbench/srbench_rawprompt_gen.py
- First published 2023-06-15 (day; repository created on GitHub) · [source](https://api.github.com/repos/open-compass/opencompass)
- Also called: SRBench, formula discovery, symbolic regression with an LLM

## When to use

A physical or procedural relation must be written as compact maths from observations (fitting a law to simulation output, recovering a procedural rule).

## Decide

Restrict the operator set up front and ask for a single formula string, so the answer can be evaluated numerically rather than read.

## Inputs

Sample rows of inputs and output, a held-out row, an operator whitelist.

## Method

Prompt with the sample rows and the allowed operations, ask the model to infer the relation covering all rows and considering nonlinear combinations, then to test it on the extra row and adjust, and to return only the formula. Parse the formula, evaluate it on all data, and score fit error and symbolic match to the reference.

## Expected artifact

One formula string and its error on the data.

## Check

Numeric residuals on held-out points; symbolic simplification against the reference law.

## Failure clue

Formula fits the shown points but not the held-out one (overfitting with extra constants); formula uses operators outside the whitelist.

## Provenance

open-compass/opencompass configs/datasets/srbench/srbench_rawprompt_gen.py

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): method:infer-a-closed-form-formula-from-input-output-samples provenance names 'open compass opencompass'
