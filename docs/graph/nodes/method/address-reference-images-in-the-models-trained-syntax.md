# Address character reference images in each model's own syntax

Method · `method:address-reference-images-in-the-models-trained-syntax`

Generate the text that binds a character to its reference image positions in the form the target model was tuned on (ordinal 'Image N', H3 '<Picture N>', Seedance '@ImageN', or description only for a LoRA), declaring each position once.

- Source: https://github.com/omnichar/comfyui-omnichar (packages/omnichar-sdk/src/omnichar_sdk/prompt.py)
- Also called: multi reference character prompt, picture token prompt, reference image addressing

## When to use

Several reference images of one character go to an image or video model and the model mixes them up or replays them.

## Decide

Pick the style per model family; role lines refer back to positions in prose and never re-declare them; with a LoRA drop positions and keep the description.

## Inputs

Character name, description, ordered roles (face, body, outfit), first position, model family.

## Method

1) Compute positions from the reference allocation so numbers cannot drift. 2) Emit one line declaring the same character in every image in the model's syntax. 3) Optionally add role lines ('Image 2 shows X's outfit') naming roles without descriptive adjectives that would compete with the pictures. 4) Append the voice line if audio is referenced, then the description.

## Expected artifact

A prompt prefix string per model style.

## Check

Byte-for-byte golden tests per style and reference count.

## Failure clue

Repeating a reserved label such as '<Picture N>' inside role lines made H3 replay the references.

## Provenance

https://github.com/omnichar/comfyui-omnichar (packages/omnichar-sdk/src/omnichar_sdk/prompt.py)

## Links

- part of [ComfyUI Omnichar](../repo/omnichar--comfyui-omnichar.md) (`repo:omnichar/comfyui-omnichar`)
- uses [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`)
- uses [Seedance (ByteDance video model)](../model/seedance.md) (`model:seedance`)

## Linked from

- [Golden byte-for-byte prompt tests per model style](../verifier/golden-prompt-bytes-per-model-style.md) (`verifier:golden-prompt-bytes-per-model-style`) verifies this
