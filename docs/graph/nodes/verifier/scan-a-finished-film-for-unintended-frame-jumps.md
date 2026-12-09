# Scan a finished film for unintended frame jumps

Verifier · `verifier:scan-a-finished-film-for-unintended-frame-jumps`

Decodes a finished video and lists frame-to-frame jumps in brightness or content so each can be confirmed as an intended cut; dead zones and accidental hard switches are failures.

- Source: https://github.com/guanmo-ai/design-style/blob/61d6892c22f3eed639131fad73399f93760ec148/tests/motion/test_compare_media.py
- Also called: frame jump scan, motion continuity check, smooth.py

## Links

- part of [design-style](../repo/guanmo-ai--design-style.md) (`repo:guanmo-ai/design-style`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
