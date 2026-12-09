# Sandbox forbidden paths stay closed

Verifier · `verifier:sandbox-forbidden-paths-stay-closed`

Browser test suite that attempts each escape from a sandboxed model-written view (fetch, navigation, eval, parent access) and passes only if every one is blocked.

- Also called: CSP test, sandbox escape test

## Links

- part of [Opik](../repo/comet-ml--opik.md) (`repo:comet-ml/opik`)
- uses [Playwright](../tool/playwright.md) (`tool:playwright`)
- verifies [Render model-written HTML views in a contained sandbox](../method/render-model-written-html-views-in-a-contained-sandbox.md) (`method:render-model-written-html-views-in-a-contained-sandbox`)

## Linked from

- [Render model-written HTML views in a contained sandbox](../method/render-model-written-html-views-in-a-contained-sandbox.md) (`method:render-model-written-html-views-in-a-contained-sandbox`) requires this
