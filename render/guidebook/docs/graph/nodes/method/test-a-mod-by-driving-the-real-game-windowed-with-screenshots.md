# Test a mod by driving the real game windowed with screenshots

Method · `method:test-a-mod-by-driving-the-real-game-windowed-with-screenshots`

Launch the game in a fixed-size window, capture the game window with a GPU-safe method, send clicks, keys and relative mouse input, and recover from crashes, so the agent sees its own mod working.

- Source: https://github.com/rehan-remade/universal-modder/blob/a34eae75732d7fd5e7810abde188063e72829525/.agents/skills/game-automation/SKILL.md
- First published 2026-09-30 (day; repository created on GitHub) · [source](https://api.github.com/repos/rehan-remade/universal-modder)
- Also called: drive a game, game automation, mod testing, screenshot game window

## When to use

A mod has been built and must be proven in the actual game.

## Decide

Use windowed mode at a fixed size so coordinates and captures are stable; read screenshots, not assumptions.

## Inputs

Game launch route (store or exe), window size, input script.

## Method

Launch, wait for the window, capture, navigate menus by clicks and typing, hold keys and move the mouse relatively for gameplay, capture again at checkpoints, detect crashes and relaunch.

## Expected artifact

Screenshots at each checkpoint and a log of inputs.

## Check

The modded item or behaviour is visible in the captures.

## Failure clue

Fullscreen exclusive capture returning black; input sent before focus.

## Provenance

rehan-remade/universal-modder .agents/skills/game-automation/SKILL.md

## Links

- part of [universal-modder](../repo/rehan-remade--universal-modder.md) (`repo:rehan-remade/universal-modder`): method:test-a-mod-by-driving-the-real-game-windowed-with-screenshots provenance names 'rehan remade universal modder'
