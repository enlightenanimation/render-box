# Convert provider API docs into an importable adapter config with an LLM

Method · `method:convert-provider-api-docs-into-an-importable-adapter-config-with-an-llm`

A fixed prompt makes an LLM read a third-party image API's documentation and emit a JSON adapter (submit, image-to-image, async poll endpoints, status values, result paths, allowed parameter values) that the app imports, leaving the key blank for the user.

- Source: https://github.com/CookSleep/gpt_image_playground/blob/a7eada80dfbc9381b725265a290396e19f682195/docs/custom-provider-llm-prompt.md
- First published 2026-04-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/CookSleep/gpt_image_playground)
- Also called: api doc to config, custom provider prompt, llm adapter generation

## When to use

An app must support many image-generation APIs without hand-writing an adapter for each.

## Decide

Ask for the full documentation first; prefer a built-in provider when the API matches one.

## Inputs

Provider documentation text or link.

## Method

The prompt fixes the role, a workflow (get docs, read them, extract endpoints, async task query, status values, result image path, parameter enums, base URL and default model rules) and the exact output schema. The model outputs only the JSON; secrets are never filled.

## Expected artifact

An importable custom-provider JSON.

## Check

Import the JSON and run one generation; the poller reaches the documented success status and finds the image.

## Failure clue

Wrong base-URL suffix handling makes every request miss the path.

## Provenance

https://github.com/CookSleep/gpt_image_playground/blob/a7eada80dfbc9381b725265a290396e19f682195/docs/custom-provider-llm-prompt.md

## Links

- part of [gpt_image_playground](../repo/cooksleep--gpt_image_playground.md) (`repo:cooksleep/gpt_image_playground`): method:convert-provider-api-docs-into-an-importable-adapter-config-with-an-llm provenance names 'cooksleep gpt image playground'
- uses [JSON](../format/json.md) (`format:json`): method:convert-provider-api-docs-into-an-importable-adapter-config-with-an-llm summary names 'json'
