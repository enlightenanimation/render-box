# Check a greybox prompt against its scene file

Verifier · `verifier:check-greybox-prompt-against-the-scene-file`

Script that reads the prompt and the Blender scene SHOTS table: required sections and order, one shot line per greybox shot with matching times, hard-cut count, speech rate per line, image slot numbering, shot size and placement words, vague adjectives, negative-group coverage.

- Source: https://github.com/7ohnson/VLM-Generation-Harness/blob/2c64ed4ddcbc6f002e3afd15c7c7492ddd0ae0ca/tools/check_prompt.py
- Also called: check_prompt, prompt lint, prompt vs scene check

## Links

- part of [VLM-Generation-Harness](../repo/7ohnson--vlm-generation-harness.md) (`repo:7ohnson/vlm-generation-harness`): verifier:check-greybox-prompt-against-the-scene-file locator names '7ohnson vlm generation harness'
- requires [blender](../tool/blender.md) (`tool:blender`): verifier:check-greybox-prompt-against-the-scene-file summary names 'blender'
- verifies [Order a greybox V2V prompt in fixed sections with falsifiable lines](../method/order-greybox-v2v-prompt-sections-with-falsifiable-lines.md) (`method:order-greybox-v2v-prompt-sections-with-falsifiable-lines`): read in 7ohnson/vlm-generation-harness at 2c64ed4ddcbc: tools/check_prompt.py
