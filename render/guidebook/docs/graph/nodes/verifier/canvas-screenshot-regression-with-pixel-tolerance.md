# Canvas screenshot regression with pixel tolerance

Verifier · `verifier:canvas-screenshot-regression-with-pixel-tolerance`

Start the example app, wait for a custom ready event fired after the 3D scene mounts, and compare the WebGL canvas screenshot with a stored baseline allowing at most 20 differing pixels.

- Source: https://github.com/pmndrs/drei/blob/cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823/test/e2e/snapshot.test.ts
- Also called: playwright toHaveScreenshot, visual regression webgl

## Links

- part of [drei](../repo/pmndrs--drei.md) (`repo:pmndrs/drei`): graph-locators.json: definition read in pmndrs/drei at cde4f6aedb2a8a2cc22ea6b6b5209ce4dca3d823, test/e2e/snapshot.test.ts
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in microsoft/playwright at 61be99fb36d6: docs/src/accessibility-testing-java.md names 'playwright'
