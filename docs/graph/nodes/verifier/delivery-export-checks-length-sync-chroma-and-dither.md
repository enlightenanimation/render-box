# Delivery export checks: length, sync, chroma siting and dither

Verifier · `verifier:delivery-export-checks-length-sync-chroma-and-dither`

Export tests that measure the delivered file: audio/video length match, clip sync and audio onset, colour bars through the encoder, chroma siting per subsampling, dither that leaves on-grid values unchanged and removes banding on a shallow ramp, damaged sources.

- Source: https://github.com/iterative-computer/powermove/blob/4c7377b659cadc9714f53b977c3a0462cb612615/docs/engine/delivery.md
- Also called: av sync test, banding test, chroma siting test, export qa, prores h264 delivery

## Links

- part of [Powermove](../repo/iterative-computer--powermove.md) (`repo:iterative-computer/powermove`)
- verifies [mov](../format/mov.md) (`format:mov`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
