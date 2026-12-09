# One-shot game small check

Verifier · `verifier:one-shot-small-check`

Five-minute smoke check for an agent-built browser game: boots without errors or blank screen, play screenshot inspected, brief look words mapped to shots, distinct figure outlines, no emoji; rows that cannot run are not assessed.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/skills/prototype/references/one-shot-2c-self-check.md
- Also called: brief words check, game smoke test, self check
- 'game smoke test' also names, in rank order: `verifier:headless-browser-game-smoke-check`, `verifier:playable-four-capture-probe`

## Links

- alternative to [One-prompt playable game check](one-shot-game-prompt.md) (`verifier:one-shot-game-prompt`): scripted boot, screenshot and brief-word rows instead of judging only by playing
- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): verifier:one-shot-small-check locator names 'donchitos claude code game studios'
- verifies [HTML](../format/html.md) (`format:html`): read in donchitos/claude-code-game-studios at abc0de79d6ce: .claude/scripts/one-shot-check.sh names 'html'
- verifies [Build a playable browser game from a one-page brief, then change or grow it](../method/one-shot-browser-game-from-a-brief.md) (`method:one-shot-browser-game-from-a-brief`): verifier:one-shot-small-check locator names 'prototype'
