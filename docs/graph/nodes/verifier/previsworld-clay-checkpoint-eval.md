# PrevisWorld clay checkpoint evaluation

Verifier · `verifier:previsworld-clay-checkpoint-eval`

Scores a Blender clay previs against its task checklist: a VLM judges timestamped contact sheets per 8 s window (4 fps, 7 s stride), conflicting or unverifiable items get a denser recheck; only complete runs emit a scalar reward.

- Source: https://github.com/PrevisWorld/PrevisWorld/tree/af2eab3a96323b21496e72285002ad608291afa0/clay
- Also called: T2C I2C V2C judge, clay eval, previs checkpoint reward, windowed checklist judge

## Links

- part of [PrevisWorld](../repo/previsworld--previsworld.md) (`repo:previsworld/previsworld`)
- uses [blender](../tool/blender.md) (`tool:blender`)
- uses [Vision-language model judge](vlm-judge.md) (`verifier:vlm-judge`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
