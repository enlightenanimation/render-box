# Canvas screenshot regression with pixel tolerance

Verifier · `verifier:canvas-screenshot-regression-with-pixel-tolerance`

Start the example app, wait for a custom ready event fired after the 3D scene mounts, and compare the WebGL canvas screenshot with a stored baseline allowing at most 20 differing pixels.

- Source: repo:pmndrs/drei test/e2e/snapshot.test.ts
- Also called: playwright toHaveScreenshot, visual regression webgl

## Links

- uses [Playwright](../tool/playwright.md) (`tool:playwright`)
- verifies [PNG](../format/png.md) (`format:png`)
