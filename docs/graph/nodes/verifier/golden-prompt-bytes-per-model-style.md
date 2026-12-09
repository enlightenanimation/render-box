# Golden byte-for-byte prompt tests per model style

Verifier · `verifier:golden-prompt-bytes-per-model-style`

Pin generated prompt text to a golden file covering every addressing style and reference count, because a model resolves the exact phrasing it was tuned on and 'close enough' is a regression.

- Source: https://github.com/omnichar/comfyui-omnichar/blob/main/tests/test_prompt.py
- Also called: golden prompt test, prompt regression test

## Links

- verifies [Address character reference images in each model's own syntax](../method/address-reference-images-in-the-models-trained-syntax.md) (`method:address-reference-images-in-the-models-trained-syntax`)
