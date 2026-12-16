# Measure first-try tool use with a blind agent

Method · `method:measure-first-try-tool-use-with-a-blind-agent`

Give a fresh agent only each tool's name and first sentence, have it write the calls it would type for realistic requests, run them dry, and read the ones that ran as carefully as the failures; teach misses through help text without adding flags.

- Source: https://github.com/kajisho5/ffmpeg-skill/blob/f282621d55f25e8ded02afb369e7b996918b6854/tests/test_contract.py
- First published 2026-09-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/kajisho5/ffmpeg-skill)
- Also called: argparse prefix trap, blind agent calls, first try probe, tool discoverability

## When to use

Agents will call a CLI or MCP tool set without reading its docs.

## Decide

The author cannot write the guesses; a wrong call that exits 0 is the worst outcome.

## Inputs

A brief file of tool names and one-line descriptions; a context-free agent.

## Method

1) Print the brief. 2) A fresh agent invents three requests per tool and writes argv as JSON, seeing nothing else. 3) Run all with dry run; count. 4) Read successful rows against intent: prefix-completed option names, wrong units, defaults doing the work. 5) Sort misses: silent unknown flag, pointed elsewhere, taught, refused. 6) Fix by adding the agent's word to the right option's help or a shared hint. 7) Record each round.

## Expected artifact

Guess file, run report, and help-text changes.

## Check

Next round with a different agent: fewer silent rows and no wrong-but-successful calls.

## Failure clue

Author-written guesses; only counting failures; adding new flags instead of teaching.

## Provenance

https://github.com/kajisho5/ffmpeg-skill/tree/f282621d55f25e8ded02afb369e7b996918b6854/.claude/skills/first-try-probe/SKILL.md ; tests/first_try.py

## Links

- part of [ffmpeg-skill](../repo/kajisho5--ffmpeg-skill.md) (`repo:kajisho5/ffmpeg-skill`): method:measure-first-try-tool-use-with-a-blind-agent provenance names 'kajisho5 ffmpeg skill'
- verifies [Edit media through self-verifying FFmpeg tools in a fixed chain](edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain.md) (`method:edit-media-through-self-verifying-ffmpeg-tools-in-a-fixed-chain`): method:measure-first-try-tool-use-with-a-blind-agent provenance names 'ffmpeg skill'
