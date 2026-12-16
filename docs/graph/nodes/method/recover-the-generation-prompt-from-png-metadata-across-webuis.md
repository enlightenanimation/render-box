# Recover the generation prompt from PNG metadata across WebUIs

Method · `method:recover-the-generation-prompt-from-png-metadata-across-webuis`

Read the prompt an image was made with from its PNG text chunks, knowing each WebUI's key (A1111/Forge 'parameters', ComfyUI 'prompt' and 'workflow' graphs, InvokeAI metadata, NovelAI description or comment), and reuse its words as defaults.

- Source: https://github.com/deepratna-awale/emotica/blob/1fd633c500eaa5aafa78fbc0b3c7c9f4fd4546f5/emotica_core/live2d/prompt_data.py
- First published 2023-12-29 (day; repository created on GitHub) · [source](https://api.github.com/repos/deepratna-awale/Emotica)
- Also called: a1111 parameters chunk, comfyui workflow in png, png prompt metadata

## When to use

A pipeline receives a generated image and needs its original prompt or settings (to keep an outfit, re-run a seed, audit provenance).

## Decide

Prefer structured graphs (ComfyUI) over infotext; fall back across known keys and treat absence as unknown, not empty.

## Inputs

A PNG produced by a Stable Diffusion front end.

## Method

Read PNG text chunks. Check keys in a fixed order per tool family; parse A1111-style infotext into prompt and settings; walk a ComfyUI API graph to the text-encode nodes; read InvokeAI and NovelAI fields. Extract the words needed (e.g. clothing terms) and use them only when the user gave none.

## Expected artifact

Recovered prompt text and settings, or an explicit 'not present'.

## Check

Round-trip: generate with a known prompt in each WebUI and confirm the reader returns it.

## Failure clue

Stripped metadata (re-saved image) read as an empty prompt and silently overriding user input.

## Provenance

deepratna-awale/emotica emotica_core/live2d/prompt_data.py

## Links

- part of [Emotica](../repo/deepratna-awale--emotica.md) (`repo:deepratna-awale/emotica`): method:recover-the-generation-prompt-from-png-metadata-across-webuis provenance names 'deepratna awale emotica'
- uses [PNG](../format/png.md) (`format:png`): method:recover-the-generation-prompt-from-png-metadata-across-webuis summary names 'png'
