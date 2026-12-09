# Video codec round-trip approval against source frames

Verifier · `verifier:video-codec-round-trip-approval-against-source-frames`

Decode a delivery video and compare every frame to the numbered source PNGs that fed the encode, flagging palette-pair confusions, lost accent colours and flicker, with a side-by-side at the earliest damaged frame.

- Also called: codec damage, delivery qc, encode check, palette preservation, round trip video

## Links

- part of [shapeshift-labs-ink-studio](../repo/siliconjungle--shapeshift-labs-ink-studio.md) (`repo:siliconjungle/shapeshift-labs-ink-studio`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
