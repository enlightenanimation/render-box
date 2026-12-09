# HTML-to-video golden fixtures (PSNR and audio correlation)

Verifier · `verifier:html-to-video-golden-psnr-and-audio-correlation-fixtures`

Each fixture folder holds a composition, a golden compiled HTML and a golden render; a harness re-renders inside a pinned container and fails on PSNR below a threshold, too many bad frames, or low audio correlation and lag.

- Source: https://github.com/heygen-com/hyperframes
- Also called: audio correlation, golden render, minPsnr, producer regression fixtures

## Links

- part of [HyperFrames](../repo/heygen-com--hyperframes.md) (`repo:heygen-com/hyperframes`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- verifies [HTML](../format/html.md) (`format:html`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
