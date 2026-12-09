# Still2Rig motion QA contract

Verifier · `verifier:still2rig-motion-qa-contract`

Seven required captures (neutral, blink, mouth, lip sync, hair physics, idle, drag inertia) with pixel-change minimums, MAE maxima, eye and mouth residuals and a seam budget, plus a negative fixture that shifts the mouth and must fail.

- Source: https://github.com/shinshin86/still2rig-psd/blob/86bad72d2cc40e80c17af20720d6a3d55fd53ce0/configs/motion-qa-contract.json
- Also called: motion qa contract, negative fixture, rig motion thresholds

## Links

- part of [Still2Rig PSD](../repo/shinshin86--still2rig-psd.md) (`repo:shinshin86/still2rig-psd`): verifier:still2rig-motion-qa-contract locator names 'shinshin86 still2rig psd'
- verifies [Convert a still character image into a layered PSD by a layer contract](../method/convert-a-still-character-image-into-a-layered-psd-by-layer-contract.md) (`method:convert-a-still-character-image-into-a-layered-psd-by-layer-contract`): read in shinshin86/still2rig-psd at 86bad72d2cc4: configs/default.json, configs/expression-presets.json, configs/expressions.json and 2 more
