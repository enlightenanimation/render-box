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

Scores how well pictures, or a video's frames, match a text prompt (one text, as a one-item list) with PE-Core S16-384 (Apache-2.0), an image-text embedding model, on a GPU machine. candidate lists one video or the pictures in frame order; at most max_frames (default 8) are sampled evenly. Each frame is compared with the prompt, with your negatives (at most 16 texts the picture must not be: other subjects, the wrong style) and with fixed foils (a blank image, random noise, an unrelated photograph, a plain background); the score is the prompt's mean share of that softmax, 0 to 1, so a picture of something else scores near 0. Blockers: some frame; no frame one flat colour; and the typographic probe: a frame nearer to the prompt's words written as text than to what they describe is the caption hack of such models, and fails unless allow_text is true. min_match (default none) makes a low share a failed warning. Writes out/metrics.json with each frame's cosine, share, typographic share and nearest text. A learned similarity is a weak judge: use it as a minor reward term beside measured checks, never alone. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. It writes only reports and metrics, never world source; a report kept in a world belongs to the version it read. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.text_match: writes out/metrics.json

## Linked from

- [render-box-vision-measure](../skill/render-box-vision-measure.md) (`skill:render-box-vision-measure`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [PE-Core S16 384 OpenCLIP model card](https://huggingface.co/timm/PE-Core-S-16-384) · Reviewed 2026-12-12 · measure.text_match compares sampled candidate frames to the prompt, negatives, fixed foils and a typography probe with PE-Core S16 384. The score averages the prompt share of the softmax across frames.
  **Limit** · Unless allow_text is set, a majority favoring the typography probe blocks the result. Changing negatives changes the score. The score has no calibrated probability interpretation.
- [Perception Encoder image and text training paper](https://arxiv.org/abs/2504.13181) · Reviewed 2026-12-12 · measure.text_match uses contrastive image-text embeddings from the PE family to rank descriptions of sampled frames. This explains why competing prompts affect the result.
  **Limit** · Transfer results across model widths, layers and downstream tasks cannot validate a worker-specific threshold or establish factual correctness.
