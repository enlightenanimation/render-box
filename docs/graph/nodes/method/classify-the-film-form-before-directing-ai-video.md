# Decide the work's form before directing an AI video

Method · `method:classify-the-film-form-before-directing-ai-video`

An AI director skill first classifies the piece (drama, short series, animation, documentary, promo, title sequence, music video, game PV, UI motion, creator video, education), asking at most three questions when unclear, then routes to that form's rules, presets and prompt contract.

- Source: https://github.com/tomatoparkdao/omniailab-ai-director
- Also called: AI director skill, film type first, video form routing

## When to use

A user asks for an AI video without saying what kind of piece it is.

## Decide

Form decides structure, length, prompt contract and references; do not start shots before it is fixed.

## Inputs

User brief, any references.

## Method

Classify the form; if ambiguous ask up to three converging questions; load that form's sub-skill (rules, director presets, camera and lighting tables, prompt contract); write image and video prompts in separate passes; check the prompt against the form's contract before generation.

## Expected artifact

A form-specific shot plan and model prompts.

## Check

Prompt follows the form's contract sections in order.

## Failure clue

Generic prompts for a title sequence or PV that ignore the form's timing and typography rules.

## Provenance

https://github.com/tomatoparkdao/omniailab-ai-director SKILL.md ; references/promo/*/SKILL.md

## Links

- part of [OmniAiLab AI Director skill](../repo/tomatoparkdao--omniailab-ai-director.md) (`repo:tomatoparkdao/omniailab-ai-director`)
- uses [Pick the script form from the need type](pick-the-script-form-from-the-need-type.md) (`method:pick-the-script-form-from-the-need-type`)
