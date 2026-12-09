# Impeccable design anti-pattern detector

Verifier · `verifier:impeccable-design-anti-pattern-detector`

Rule engine over HTML/CSS/framework sources and live pages that flags generated-UI tells (purple-gradient palettes, all-caps body, zero-offset glow shadows, clipped overflow, broken images, poor contrast); runs after each UI edit as a hook and as a full pass at stop.

- Source: https://github.com/pbakaus/impeccable/tree/main/tests/fixtures
- Also called: ai slop lint, design hook, impeccable detect

## Links

- alternative to [Sloplint design floor gates](sloplint-design-floor-gates.md) (`verifier:sloplint-design-floor-gates`): rule detector with 480 HTML fixtures, framework fixtures and SARIF output, wired as an edit hook
- part of [impeccable](../repo/pbakaus--impeccable.md) (`repo:pbakaus/impeccable`)
- verifies [HTML](../format/html.md) (`format:html`)
- verifies [Design a frontend by visitor mode, then build to a craft floor](../method/design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor.md) (`method:design-a-frontend-by-visitor-mode-then-build-to-a-craft-floor`)
