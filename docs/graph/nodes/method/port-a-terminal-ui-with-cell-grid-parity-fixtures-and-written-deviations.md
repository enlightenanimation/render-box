# Port a terminal UI with cell-grid parity fixtures and written deviations

Method · `method:port-a-terminal-ui-with-cell-grid-parity-fixtures-and-written-deviations`

Rewrite a TUI in another language by replaying the same scripted scenarios through both versions, comparing styled cell grids, and recording every intentional difference as a short deviation note with its reason.

- Source: https://github.com/anomalyco/opencode/blob/a93e3ba50506ca25f701c7630b2a48f16f6d44a3/packages/cli-rs/parity/deviations/M04-mini-prompt.md
- Also called: cell grid snapshot, golden screen, parity port, tui rewrite

## When to use

Replacing an existing interactive UI (e.g. TypeScript TUI to Rust) where users expect identical behaviour.

## Decide

Treat the old implementation as the oracle; allow a difference only when a note names the old behaviour, the new one and why.

## Inputs

Scenario files (size, config, mocked API routes, keystrokes), both implementations.

## Method

Record scenarios with fixed terminal size, theme and mocked server routes. Render each in both implementations to a grid of characters plus style ids. Diff the grids in a parity test. For each accepted difference write a deviation file: old behaviour, new behaviour, reason.

## Expected artifact

Fixture grids per scenario and a deviations folder.

## Check

Parity test passes or the diff matches a listed deviation.

## Failure clue

Untracked differences such as extra resizes or a prompt printed twice after a terminal resize.

## Provenance

anomalyco/opencode packages/cli-rs/parity/{fixtures,deviations}

## Links

- alternative to [Port a model with layer-by-layer parity fixtures](port-a-model-with-layer-by-layer-parity-fixtures.md) (`method:port-a-model-with-layer-by-layer-parity-fixtures`): same parity-fixture idea applied to UI screens instead of model layers
- part of [opencode (source)](../repo/anomalyco--opencode.md) (`repo:anomalyco/opencode`)
