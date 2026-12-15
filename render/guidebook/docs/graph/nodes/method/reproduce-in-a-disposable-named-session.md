# Reproduce in a disposable named session

Method · `method:reproduce-in-a-disposable-named-session`

Reproduce a bug in a terminal agent runtime inside a uniquely named throwaway session driven from the parent through the CLI/API, reading every id from command output and closing only what you created.

- Source: https://github.com/herdrdev/herdr/blob/fc0f99a5c54e40e60270c4f91c20ebaef03bb924/AGENTS.md
- First published 2026-03-27 (day; repository created on GitHub) · [source](https://api.github.com/repos/herdrdev/herdr)
- Also called: isolated reproduction, throwaway repro

## When to use

A bug needs a real server, panes or agents but must not touch the user's main session.

## Decide

Never use the default session, broad kills or constructed ids; scratch files go to a temp area.

## Inputs

The runtime's CLI, a unique session name.

## Method

Create the session and an outer pane; drive it via CLI; read ids from outputs; record the reproduction; clean up only the created pane and session.

## Expected artifact

A recorded reproduction and an untouched main session.

## Check

List sessions after cleanup; only the original remain.

## Failure clue

pkill or guessed PIDs kill the user's session.

## Provenance

https://github.com/herdrdev/herdr .agents/skills/herdr-throwaway-repro/SKILL.md

## Links

- part of [Herdr](../repo/herdrdev--herdr.md) (`repo:herdrdev/herdr`): method:reproduce-in-a-disposable-named-session provenance names 'herdrdev herdr'
