# Deterministic canonical shot capture with frame stats and pixel diff

Verifier · `verifier:deterministic-canonical-shot-capture-with-frame-stats-and-pixel-diff`

Recapture fixed game scenarios deterministically, check frame statistics (mean, contrast, highlights, colour count) against hard and advisory thresholds, and pixel-diff each against its committed baseline; a static guard enforces no assets, no new dependencies and no unseeded randomness.

- Also called: canonical shots, determinism smoke, frame statistics, pixel diff gate

## Links

- part of [The Ninth Vigil](../repo/iamlukethedev--the-ninth-vigil.md) (`repo:iamlukethedev/the-ninth-vigil`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
- requires [three](../tool/three.md) (`tool:three`)
