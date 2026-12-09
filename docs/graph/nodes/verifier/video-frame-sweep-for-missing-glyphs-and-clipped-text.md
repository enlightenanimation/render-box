# Video frame sweep for missing glyphs and clipped text

Verifier · `verifier:video-frame-sweep-for-missing-glyphs-and-clipped-text`

Render a frame every quarter second plus each scene's first and last frame and report missing images, fonts or glyphs, text cut by the canvas edge, invalid shapes and broken transforms with time and scene.

- Source: https://github.com/dmtrkovalenko/fframes/blob/7be934292534c0e4c0e9deb44a2467dc935643d2/fframes/src/renderer/cli.rs
- Also called: fframes inspect, frame sweep, render lint

## Links

- part of [fframes](../repo/dmtrkovalenko--fframes.md) (`repo:dmtrkovalenko/fframes`): read in dmtrkovalenko/fframes at 7be934292534: e2e/tests/render_smoke.rs, e2e/tests/tests.rs
- verifies [MP4](../format/mp4.md) (`format:mp4`): read in dmtrkovalenko/fframes at 7be934292534: e2e/tests/render_smoke.rs names 'mp4'
- verifies [SVG](../format/svg.md) (`format:svg`): read in dmtrkovalenko/fframes at 7be934292534: e2e/tests/render_smoke.rs names 'svg'
