# sound.design

Render Box operation · `op:sound.design`

Designed sounds made by code, with no samples: a .design.json input {sounds: [{id, kind, ...}]}, at most 64.

- Source: ops.py (OPS['sound.design'])
- Status: offered
- State: world_derived
- Operation version 1
- Eligible workers in preference order · cpu
- Also called: sound design, sound.design, synthesize effects, 音效设计

## Guidance

Designed sounds made by code, with no samples: a .design.json input {sounds: [{id, kind, ...}]}, at most 64. kind impact: a modal hit of a material (wood, metal, glass, stone, plastic, cloth, flesh, dirt), with brightness 0 to 1 and pitch_hz to retune it; whoosh: noise in a band that sweeps from low_hz up to high_hz and back, loudest at peak_at; riser: a noise band and a sine sweeping up from low_hz to high_hz, swelling to the end; boom: a sub that falls from high_hz to low_hz over decay_s with a click. Every kind takes length_s and seed (the same seed makes the same bytes; another seed, a variation) and peak_dbfs (default -3). Writes out/design/<id>.wav (24-bit, rate default 48000) and out/metrics.json: each sound is audible, reaches its peak within 0.1 dB and is its length. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 4 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 4 seats, so send many files or variants as one call with items, or as calls started together. State: world derived. Its outputs are built from source a world keeps: rebuild them after the source changes, keep them under derived/ in a world, never merge or hand-edit them. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost.

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row sound.design: writes out/metrics.json

## Linked from

- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [Modeling manner of contact in the synthesis of impact sounds for perceptual research](https://pmc.ncbi.nlm.nih.gov/articles/PMC3155581/) · Reviewed 2026-12-12 · sound.design builds impacts by summing decaying sinusoidal modes and a filtered noise transient. The paper’s plate model gives a reference for comparing resonance frequencies and decay envelopes.
  **Limit** · The material presets and randomized mode parameters are local. The paper does not evaluate these presets or the worker’s whooshes, risers and booms.
