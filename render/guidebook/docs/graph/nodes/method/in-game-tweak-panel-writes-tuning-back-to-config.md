# Tune feel in a dev-only panel and write values back to config

Method · `method:in-game-tweak-panel-writes-tuning-back-to-config`

Keep every tuning value in one config with min, max and step; a dev-only panel bound to a key edits them live; saving copies a block that a script writes into the config and a feel log.

- Source: https://github.com/donchitos/claude-code-game-studios/blob/abc0de79d6ceb0b5d7aa693945849b3937afbe6a/.claude/docs/templates/one-shot-lean/tune.js
- First published 2026-02-12 (day; repository created on GitHub) · [source](https://api.github.com/repos/Donchitos/Claude-Code-Game-Studios)
- Also called: feel log, live tuning, tweak panel
- 'tweak panel' also names, in rank order: `method:tweak-a-design-through-live-css-variable-controls`

## When to use

Game feel (speed, jump, spawn rates) needs human tuning without code edits.

## Decide

Ship the panel only in dev builds; the config file is the single source of tuning.

## Inputs

config with value/min/max/step per key.

## Method

1. Read all tuning values from config. 2. Toggle the panel with a key. 3. Person adjusts and saves. 4. Script writes values and a feel-log line. 5. Share builds drop the panel.

## Expected artifact

Updated config and feel-log entries.

## Check

Built share version contains no panel code.

## Failure clue

Values reset on reload: the save block was not applied to config.

## Provenance

donchitos/claude-code-game-studios .claude/docs/templates/one-shot-lean/tune.js, scripts/one-shot-tune.sh

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`): method:in-game-tweak-panel-writes-tuning-back-to-config provenance names 'donchitos claude code game studios'
