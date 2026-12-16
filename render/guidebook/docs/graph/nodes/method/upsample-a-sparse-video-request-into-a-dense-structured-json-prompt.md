# Upsample a sparse video request into a dense structured JSON prompt

Method · `method:upsample-a-sparse-video-request-into-a-dense-structured-json-prompt`

Before text- or image-to-video generation, have an LLM expand a short request into a fixed JSON template that fills every field with plausible, consistent detail.

- Source: https://github.com/nirholas/three.ws/blob/3c76d2481b49acd7e9072aab8da4246ec7d6ea6e/workers/model-cosmos/prompting/t2v_i2v_video_prompt.txt
- First published 2026-01-08 (day; repository created on GitHub) · [source](https://api.github.com/repos/nirholas/three.ws)
- Also called: dense caption JSON, prompt upsampling, structured video prompt

## When to use

A video model was trained on dense captions but users write one line.

## Decide

Always fill every key of the template; extract stated parameters first; invent only physically plausible, consistent details.

## Inputs

User request, optional first frame, the JSON template.

## Method

Prompt the LLM with the template and rules; parse and validate the JSON against the template keys; pass the dense description to the video model.

## Expected artifact

A schema-complete JSON scene description.

## Check

JSON validates with every key present; stated parameters preserved verbatim.

## Failure clue

Invented details contradict the request; empty fields.

## Provenance

nirholas/three.ws@3c76d24 workers/model-cosmos/prompting/t2v_i2v_video_prompt.txt

## Links

- part of [three.ws](../repo/nirholas--three.ws.md) (`repo:nirholas/three.ws`): method:upsample-a-sparse-video-request-into-a-dense-structured-json-prompt provenance names 'nirholas three ws'
