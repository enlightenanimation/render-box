# Drive native GUI apps through snapshot-bound element tokens

Method · `method:drive-native-gui-apps-through-snapshot-bound-element-tokens`

Control a desktop app by taking an accessibility-tree snapshot, acting only through element tokens issued by that snapshot, menu paths or exact windows, and re-snapshotting after each change.

- Source: https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/cua-driver/rust/Skills/cua-driver/SKILL.md
- First published 2025-06-26 (day; repository created on GitHub) · [source](https://api.github.com/repos/QwenLM/qwen-code)
- Also called: accessibility tree, computer use driver, cua, gui automation

## When to use

An agent must operate a macOS, Windows or Linux app that has no API.

## Decide

Prefer accessibility tokens and menu paths over pixel clicks; a token is valid only for its snapshot.

## Inputs

App name, CLI or MCP driver.

## Method

Snapshot the window; pick the element token; act; snapshot again to confirm state; on a stale token, re-snapshot instead of guessing coordinates.

## Expected artifact

A sequence of actions with snapshots as evidence.

## Check

Post-action snapshot shows the expected state.

## Failure clue

Acting with a token from an earlier snapshot clicks the wrong element.

## Provenance

https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/cua-driver/rust/Skills/cua-driver/SKILL.md; https://github.com/QwenLM/qwen-code/blob/529b461041ec48bc8286b53f285b2182f08a1c94/packages/cua-driver/docs/

## Links

- part of [Qwen Code](../repo/qwenlm--qwen-code.md) (`repo:qwenlm/qwen-code`): method:drive-native-gui-apps-through-snapshot-bound-element-tokens provenance names 'qwenlm qwen code'
