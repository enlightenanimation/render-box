# Split a web game into pure rules, a page loop and a check hook

Method · `method:web-game-scaffold-with-pure-rules-and-state-hook`

Lay out a Vite/TypeScript game so rules are plain functions tested in Node, the page owns screen, input and sound, and a small hook exposes game state for Playwright to drive a single-file build opened from disk.

- Also called: game state hook, single file build, web game scaffold

## When to use

A prototype grows into a maintained browser game that agents keep editing.

## Decide

Keep rules free of DOM so unit tests run without a browser; test the shipped single-file build, not a dev server.

## Inputs

Starter (canvas, Phaser, PixiJS or three.js), data/config.json with value/min/max/step per tuning value.

## Method

1. Copy the scaffold without overwriting files. 2. Put rules in src/game/rules.ts with Vitest tests. 3. Expose state and actions in src/hook.ts. 4. Build dist-single/index.html. 5. Run a Playwright boot test that drives the hook from the file URL.

## Expected artifact

A project with unit tests, an integration boot test and a single-file build.

## Check

npm test passes and the boot test reaches gameplay through the hook.

## Failure clue

Boot test needs a port: it targets the dev server instead of the built file.

## Provenance

donchitos/claude-code-game-studios .claude/engines/web/

## Links

- part of [Claude Code Game Studios](../repo/donchitos--claude-code-game-studios.md) (`repo:donchitos/claude-code-game-studios`)
- uses [phaser](../tool/phaser.md) (`tool:phaser`)
- uses [pixi.js](../tool/pixi-js.md) (`tool:pixi-js`)
- uses [three](../tool/three.md) (`tool:three`)

## Linked from

- [Ship one deterministic rule kernel for browser play and headless RL](ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl.md) (`method:ship-one-deterministic-rule-kernel-for-browser-play-and-headless-rl`) alternative to this
