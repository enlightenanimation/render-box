# Headless browser game smoke check

Verifier · `verifier:headless-browser-game-smoke-check`

Open the game in a headless browser, collect console and page errors, wait for the engine ready flag, read which renderer it got, drive input and screenshot the canvas, noting a software-renderer pass is not a GPU pass.

- Source: https://github.com/melonjs/melonjs/blob/4b58c22ecfca3a815233a73c506ed5f21227af0e/README.md
- Also called: canvas screenshot, console check, game smoke test
- 'game smoke test' also names, in rank order: `verifier:one-shot-small-check`, `verifier:playable-four-capture-probe`

## Links

- part of [melonJS](../repo/melonjs--melonjs.md) (`repo:melonjs/melonjs`): verifier:headless-browser-game-smoke-check locator names 'melonjs melonjs'
- uses [Playwright](../tool/playwright.md) (`tool:playwright`): read in melonjs/melonjs at 49b92c07d11d: packages/melonjs/skills/melonjs-testing/SKILL.md names 'playwright'
