# render-box-generators

Render Box skill · `skill:render-box-generators`

Call outside generation models (MiniMax H3 video in first/last-frame or reference mode, Gemini Omni video, Gemini and MiniMax speech, image models with reference images) through their documented inputs, with prompt skeletons, a provenance record for every output, a spend ledger under the brief's cost cap, and measured checks before anything is accepted. Load it before any paid generation call, or before using a generated shot, take or frame.

- Source: skills/render-box-generators/SKILL.md

## Links

- uses [ffmpeg.run](../op/ffmpeg.run.md) (`op:ffmpeg.run`): skills/render-box-generators/SKILL.md:71 names ffmpeg.run
- uses [media.probe](../op/media.probe.md) (`op:media.probe`): skills/render-box-generators/SKILL.md:51 names media.probe
- uses [media.transcode](../op/media.transcode.md) (`op:media.transcode`): skills/render-box-generators/SKILL.md:52 names media.transcode
- uses [hyperframes](../tool/hyperframes.md) (`tool:hyperframes`): skills/render-box-generators/SKILL.md:25 names HyperFrames
- uses [opencolorio](../tool/opencolorio.md) (`tool:opencolorio`): skills/render-box-generators/SKILL.md:104 names OCIO
- uses [thorvg-python](../tool/thorvg-python.md) (`tool:thorvg-python`): skills/render-box-generators/SKILL.md:25 names ThorVG
- uses [tone](../tool/tone.md) (`tool:tone`): skills/render-box-generators/prompt-skeletons.md:18 names tone

## Linked from

- [MiniMax H3](../model/minimax-h3.md) (`model:minimax-h3`) part of this
