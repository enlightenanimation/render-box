# Golden byte-for-byte prompt tests per model style

Verifier · `verifier:golden-prompt-bytes-per-model-style`

Pin generated prompt text to a golden file covering every addressing style and reference count, because a model resolves the exact phrasing it was tuned on and 'close enough' is a regression.

- Source: https://github.com/omnichar/comfyui-omnichar/blob/b4e66ebbfd3392ac7ea39e834fdc7302054cb7b1/tests/test_prompt.py
- Also called: golden prompt test, prompt regression test
- 'prompt regression test' also names, in rank order: `verifier:prompt-contract-tests`

## Links

- part of [ComfyUI Omnichar](../repo/omnichar--comfyui-omnichar.md) (`repo:omnichar/comfyui-omnichar`): graph-locators.json: definition read in omnichar/comfyui-omnichar at b4e66ebbfd3392ac7ea39e834fdc7302054cb7b1, tests/test_prompt.py
