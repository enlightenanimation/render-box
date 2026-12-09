# Cross-engine frame diff with a recorded review

Verifier · `verifier:cross-engine-frame-diff-with-recorded-review`

For each example scene, render with the new engine and the reference engine, hash frames, compute per-frame local max, MAE, RMSE and max differences, and keep a human review verdict tied to the facts' hash.

- Source: https://github.com/academa-labs/manimgx/blob/1fb4dd7327bf5ed7d0c40d022c05cb816455ae1d/AGENTS.md
- Also called: frame comparison, reference engine diff, visual regression
- 'visual regression' also names, in rank order: `verifier:ssim-matched-resolution-screenshot`, `verifier:remotion-web-renderer-cross-browser-fixture-snapshots`, `method:protect-chosen-game-states-with-screenshot-baselines`, `verifier:seeded-deterministic-screenshot-regression`

## Links

- part of [ManimGX](../repo/academa-labs--manimgx.md) (`repo:academa-labs/manimgx`): verifier:cross-engine-frame-diff-with-recorded-review locator names 'academa labs manimgx'
- verifies [Render Manim CE API scenes fast with ManimGX and inspect before export](../method/render-manim-ce-api-scenes-fast-with-manimgx.md) (`method:render-manim-ce-api-scenes-fast-with-manimgx`): verifier:cross-engine-frame-diff-with-recorded-review locator names 'manimgx'
