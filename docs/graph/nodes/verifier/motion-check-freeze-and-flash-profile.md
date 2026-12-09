# Motion check: change-area freeze and flash profile

Verifier · `verifier:motion-check-freeze-and-flash-profile`

Decode the film at native cadence, measure per-frame changed area and mean luma, subtract authored holds and the end card, and flag unintended still runs and brightness jumps; compare to a measured reference on like ranges.

- Source: https://github.com/rlaope/oh-my-hermes/blob/e81ff2fc33afcd0282de64d82258d94419424f71/.claude/agent-skills/omh-show-reel/references/render-qa-delivery.md
- Also called: flash detection, freeze detection, motion_check.py, still share

## Links

- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`): read in rlaope/oh-my-hermes at e81ff2fc33af: .claude/agent-skills/omh-show-reel/references/render-qa-delivery.md
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in rlaope/oh-my-hermes at e81ff2fc33af: .claude/agent-skills/omh-show-reel/references/render-qa-delivery.md names 'ffmpeg'
