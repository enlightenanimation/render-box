# measure.text_match

Render Box operation · `op:measure.text_match`

Scores how well pictures, or a video's frames, match a text prompt (one text, as a one-item list) with PE-Core S16-384 (Apache-2.0), an image-text embedding model, on a GPU machine.

- Source: ops.py (OPS['measure.text_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: match a prompt, measure.text_match, text image similarity, 图文相似度

## Guidance

Scores how well pictures, or a video's frames, match a text prompt (one text, as a one-item list) with PE-Core S16-384 (Apache-2.0), an image-text embedding model, on a GPU machine. candidate lists one video or the pictures in frame order; at most max_frames (default 8) are sampled evenly. Each frame is compared with the prompt, with your negatives (at most 16 texts the picture must not be: other subjects, the wrong style) and with fixed foils (a blank image, random noise, an unrelated photograph, a plain background); the score is the prompt's mean share of that softmax, 0 to 1, so a picture of something else scores near 0. Blockers: some frame; no frame one flat colour; and the typographic probe: a frame nearer to the prompt's words written as text than to what they describe is the caption hack of such models, and fails unless allow_text is true. min_match (default none) makes a low share a failed warning. Writes out/metrics.json with each frame's cosine, share, typographic share and nearest text. A learned similarity is a weak judge: use it as a minor reward term beside measured checks, never alone. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for pictures or frames against a text prompt. Not for pixel likeness to a reference: use measure.visual.

## Choice

- Best for: pictures or frames against a text prompt
- Not for: pixel likeness to a reference
- Instead: `measure.visual`
- Costs: cpu on g4, l4, start 45.0 s, 8 s per call (estimate), 2.0 GiB VRAM
- Limits: at most max_frames (default 8) are sampled evenly; Each frame is compared with the prompt, with your negatives (at most 16 texts the picture must not be; each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a ; wall 900 s
- Model: PE-Core S16-384
- Evidence (best_for, row): ops.py OPS['measure.text_match'] guidance
- Evidence (costs, estimate): design estimate: PE-Core S16-384 (0.35 GB) loaded on a GPU machine, then 8 frames and a few texts encoded
- Evidence (limits, row): ops.py OPS['measure.text_match'] params and guidance
- Evidence (instead, row): ops.py OPS['measure.visual'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.text_match: writes out/metrics.json

## Linked from

- [render-box-explainer](../skill/render-box-explainer.md) (`skill:render-box-explainer`) uses this
- [render-box-key-art-poster-and-cover-still](../skill/render-box-key-art-poster-and-cover-still.md) (`skill:render-box-key-art-poster-and-cover-still`) uses this
- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this
- [render-pipeline-led-wall-virtual-production](../skill/render-pipeline-led-wall-virtual-production.md) (`skill:render-pipeline-led-wall-virtual-production`) uses this
- [render-studio-animation](../skill/render-studio-animation.md) (`skill:render-studio-animation`) uses this
- [Analog film and archive](../style/analog-film-and-archive.md) (`style:analog-film-and-archive`) uses this
- [Art deco](../style/art-deco.md) (`style:art-deco`) uses this
- [Bauhaus geometric](../style/bauhaus-geometric.md) (`style:bauhaus-geometric`) uses this
- [Universal lower-case type](../style/bauhaus-geometric--universal-lowercase.md) (`style:bauhaus-geometric/universal-lowercase`) uses this
- [Brutalist web](../style/brutalist-web.md) (`style:brutalist-web`) uses this
- [Anti-design poster](../style/brutalist-web--anti-design-poster.md) (`style:brutalist-web/anti-design-poster`) uses this
- [Raw HTML document](../style/brutalist-web--raw-html-document.md) (`style:brutalist-web/raw-html-document`) uses this
- [Constructivist poster](../style/constructivist-poster.md) (`style:constructivist-poster`) uses this
- [Diagonal type stack](../style/constructivist-poster--diagonal-type-stack.md) (`style:constructivist-poster/diagonal-type-stack`) uses this
- [Hand-drawn sketch and doodle](../style/hand-drawn-sketch-and-doodle.md) (`style:hand-drawn-sketch-and-doodle`) uses this
- [Hand-painted 3D](../style/hand-painted-3d.md) (`style:hand-painted-3d`) uses this
- [Illuminated manuscript and gold leaf](../style/illuminated-manuscript-and-gold-leaf.md) (`style:illuminated-manuscript-and-gold-leaf`) uses this
- [Kinetic typography](../style/kinetic-typography.md) (`style:kinetic-typography`) uses this
- [Limited palette and noir](../style/limited-palette-and-noir.md) (`style:limited-palette-and-noir`) uses this
- [Memphis design](../style/memphis-design.md) (`style:memphis-design`) uses this
- [Mid-century modern](../style/mid-century-modern.md) (`style:mid-century-modern`) uses this
- [Op art optical](../style/op-art-optical.md) (`style:op-art-optical`) uses this
- [Painted, watercolour and matte](../style/painted-watercolour-and-matte.md) (`style:painted-watercolour-and-matte`) uses this
- [Swiss grid typography](../style/swiss-international-grid.md) (`style:swiss-international-grid`) uses this
- [Ukiyo-e and Japanese woodblock](../style/ukiyo-e-and-japanese-woodblock.md) (`style:ukiyo-e-and-japanese-woodblock`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PE-Core S16 384 OpenCLIP model card](https://huggingface.co/timm/PE-Core-S-16-384) · Reviewed 2026-12-12 · measure.text_match compares sampled candidate frames to the prompt, negatives, fixed foils and a typography probe with PE-Core S16 384. The score averages the prompt share of the softmax across frames.
  **Limit** · Unless allow_text is set, a majority favoring the typography probe blocks the result. Changing negatives changes the score. The score has no calibrated probability interpretation.
- [Perception Encoder image and text training paper](https://arxiv.org/abs/2504.13181) · Reviewed 2026-12-12 · measure.text_match uses contrastive image-text embeddings from the PE family to rank descriptions of sampled frames. This explains why competing prompts affect the result.
  **Limit** · Transfer results across model widths, layers and downstream tasks cannot validate a worker-specific threshold or establish factual correctness.
