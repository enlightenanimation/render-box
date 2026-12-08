# Generated clip QA: A/V drift, lip sync and temporal strip

Verifier · `verifier:generated-clip-qa-av-drift-lipsync-and-temporal-strip`

Per-clip gates for generated video: A/V length match, speech onset, face motion floor, lip-sync lag (detector self-tested on a known shift), transcript word hits, loudness, and a 1 fps strip read in order for temporal defects.

- Source: https://github.com/ffroliva/gflow-cli/tree/main/plugins/gflow/skills/video-production
- Also called: av sync drift, clip_qa, lip sync check, temporal artifact review

## Links

- part of [gflow-cli](../repo/ffroliva--gflow-cli.md) (`repo:ffroliva/gflow-cli`)
- requires [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- requires [whisper](../tool/whisper.md) (`tool:whisper`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
- verifies [Produce a multi-clip generated film with a locked cast and gated clips](../method/produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips.md) (`method:produce-a-multi-clip-generated-film-with-locked-cast-and-gated-clips`)
