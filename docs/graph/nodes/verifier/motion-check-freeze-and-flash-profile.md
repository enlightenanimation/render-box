# Motion check: change-area freeze and flash profile

Verifier · `verifier:motion-check-freeze-and-flash-profile`

Decode the film at native cadence, measure per-frame changed area and mean luma, subtract authored holds and the end card, and flag unintended still runs and brightness jumps; compare to a measured reference on like ranges.

- Also called: flash detection, freeze detection, motion_check.py, still share

## Links

- part of [showreel (revfactory)](../repo/revfactory--showreel.md) (`repo:revfactory/showreel`)
- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
