# Describe garments as type plus geometry phrases for pattern generation

Method · `method:describe-garments-as-type-plus-geometry-phrases-for-pattern-generation`

Ask a vision-language model to describe each outer garment as a type name and a list of geometry-only phrases (length, width, sleeves, collar, hem), never colour or material, returned as JSON per body slot, then map them into sewing-pattern configs.

- Source: https://github.com/biansy000/ChatGarment/blob/798c34ac04319668aaa0e3a3a02d44284fbd70ec/docs/prompts/smplified_image_description.txt
- First published 2025-03-01 (day; repository created on GitHub) · [source](https://api.github.com/repos/biansy000/ChatGarment)
- Also called: chatgarment prompt, garment captioning, sewing pattern from image

## When to use

Turning an image or text request into a parametric sewing pattern.

## Decide

Keep only shape facts the pattern can express; drop colour, texture and the model's body.

## Inputs

Garment image or text, part list, body slot names.

## Method

Prompt for upper, lower or whole-body garments: first a type string, then geometry phrases from a fixed key list. For edits, return only the changed parts as part-to-features JSON. Repair and parse the JSON, build per-slot configs and feed them to the pattern generator.

## Expected artifact

Per-slot garment JSON and the resulting sewing pattern.

## Check

JSON parses; no colour or material words; every slot has a type and features.

## Failure clue

Model mentions fabric or colour, or invents parts not shared by the garment.

## Provenance

biansy000/chatgarment docs/prompts/*.txt, llava/prompts_utils.py

## Links

- part of [ChatGarment](../repo/biansy000--chatgarment.md) (`repo:biansy000/chatgarment`): method:describe-garments-as-type-plus-geometry-phrases-for-pattern-generation provenance names 'biansy000 chatgarment'
- uses [JSON](../format/json.md) (`format:json`): method:describe-garments-as-type-plus-geometry-phrases-for-pattern-generation summary names 'json'
