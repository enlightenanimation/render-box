# GenEval

Verifier · `verifier:geneval`

Object-focused text-to-image benchmark: prompts tagged single object, two objects, counting, colours, position and colour attribution, scored by detecting the requested objects and attributes in the generated image.

- Source: https://github.com/showlab/Show-o/blob/45a5a2de01d1ebd10cd5864d29310a76476cdf23/show-o2/prompts/geneval_meta_data.jsonl
- Also called: GenEval, compositional T2I benchmark, compositional text-to-image eval, object count colour position benchmark

## Links

- alternative to [CLIP score](clip-score.md) (`verifier:clip-score`): GenEval checks counts, colours and positions by detection; CLIP score only measures overall text-image similarity
- part of [Show-o / Show-o2](../repo/showlab--show-o.md) (`repo:showlab/show-o`): verifier:geneval locator names 'showlab show o'
- verifies [PNG](../format/png.md) (`format:png`): read in bytedance-seed/bagel at a2fa77dd8cae: eval/gen/gedit/gen_images_gedit.py names 'png'
