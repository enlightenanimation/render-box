# Replay a story checkpoint with its recorded interaction result

Method · `method:replay-a-story-checkpoint-with-its-recorded-interaction-result`

An already recorded choice has a visible effect on the restored story, including a false or zero value.

- Source: docs/methods-pipeline-packaging.md#replay-a-story-checkpoint-with-its-recorded-interaction-result
- First published 2026-12-08 (day; first written in this engine's method pages) · [source](docs/methods-pipeline-packaging.md#replay-a-story-checkpoint-with-its-recorded-interaction-result)

## Decide

Save the result and rechoice policy with the checkpoint. Apply a new default to missing values. Create a separate receipt when the player deliberately chooses again.

## Expected artifact

The missing value takes the default, the recorded zero replays without another prompt, and the intentional rechoice starts its own route. Reopen the original checkpoint and verify its result stays recorded.

## Check

Reopen three copies after adding a nonzero default. One has no saved choice, one records zero, and one deliberately selects another answer after reopening the zero-valued checkpoint.

## Failure clue

The missing value takes the default, the recorded zero replays without another prompt, and the intentional rechoice starts its own route.

## Provenance

[Pinned replay reference](https://github.com/renpy/renpy/blob/7088990571ef6fc2a51b15084bf729528ca025b3/sphinx/source/save_load_rollback.rst#L387) · [Replay terms](https://github.com/renpy/renpy/blob/7088990571ef6fc2a51b15084bf729528ca025b3/sphinx/source/license.rst#L7) (MIT) · [Pinned default reference](https://github.com/klembot/chapbook/blob/5cfd522ae88529b14ad4ec903fd3c4f4ed2a9b9e/src/runtime/state/state.ts#L202) · [Default terms](https://github.com/klembot/chapbook/blob/5cfd522ae88529b14ad4ec903fd3c4f4ed2a9b9e/LICENSE) (MIT).
