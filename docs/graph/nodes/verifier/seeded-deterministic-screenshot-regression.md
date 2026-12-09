# Seeded deterministic screenshot regression

Verifier · `verifier:seeded-deterministic-screenshot-regression`

Visual regression test whose assertion is the screenshot: seed data through a helper service so pixels are deterministic, mask volatile regions, name each shot uniquely, regenerate baselines deliberately.

- Source: https://github.com/comet-ml/opik/blob/a9184e21cbfda8bf3e0e3f9a0bdc1c8c6fa979b6/.agents/skills/writing-visual-tests/SKILL.md
- Also called: screenshot test, visual regression
- 'visual regression' also names, in rank order: `verifier:ssim-matched-resolution-screenshot`, `verifier:remotion-web-renderer-cross-browser-fixture-snapshots`, `method:protect-chosen-game-states-with-screenshot-baselines`, `verifier:cross-engine-frame-diff-with-recorded-review`

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`): read in comet-ml/opik at a9184e21cbfd: tests_end_to_end/visual-tests/tests/configuration.spec.ts, tests_end_to_end/visual-tests/tests/empty-states.spec.ts, tests_end_to_end/visual-tests/tests/trace-sidebar.spec.ts and 1 more
- verifies [PNG](../format/png.md) (`format:png`): read in comet-ml/opik at a9184e21cbfd: tests_end_to_end/visual-tests/tests/trace-sidebar.spec.ts names 'png'
