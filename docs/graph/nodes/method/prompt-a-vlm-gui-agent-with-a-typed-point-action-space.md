# Prompt a VLM GUI agent with a typed point action space

Method · `method:prompt-a-vlm-gui-agent-with-a-typed-point-action-space`

Drive a vision-language model as a computer or phone agent by giving task, action history and screenshot, requiring a Thought line then one Action from a fixed list of typed calls with point coordinates, and parsing that into input events.

- Source: https://github.com/bytedance-seed/seed1.5-vl/blob/f952f84bcd8f720f7e75559b4262578217c48489/GUI/gui.ipynb
- First published 2025-05-11 (day; repository created on GitHub) · [source](https://api.github.com/repos/ByteDance-Seed/Seed1.5-VL)
- Also called: computer use prompt, gui agent prompt, vlm action space

## When to use

A VLM must operate a GUI step by step.

## Decide

Fixed action vocabulary (click, double, right, drag, hotkey, type, scroll, wait, finished) with escaped string arguments.

## Inputs

Task text, prior actions, current screenshot.

## Method

Send the system prompt with output format and action space; parse Thought and Action; map point coordinates from model space to screen pixels; execute; append to history; repeat until finished.

## Expected artifact

A sequence of executed GUI actions.

## Check

Parser accepts every model reply; coordinates land on the intended element in a replay.

## Failure clue

Coordinates in the wrong scale or unescaped text breaking the parser.

## Provenance

https://github.com/ByteDance-Seed/Seed1.5-VL GUI/prompt.py; GUI/gui.ipynb

## Links

- part of [Seed1.5-VL](../repo/bytedance-seed--seed1.5-vl.md) (`repo:bytedance-seed/seed1.5-vl`): method:prompt-a-vlm-gui-agent-with-a-typed-point-action-space provenance names 'bytedance seed seed1 5 vl'
