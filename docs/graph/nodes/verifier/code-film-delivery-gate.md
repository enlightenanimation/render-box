# Code-made film delivery gate

Verifier · `verifier:code-film-delivery-gate`

Final checks before handing over a code-made film: contact sheets, 0.2 s action strips, loudness about -14 LUFS, no black or NaN frames, every voice line transcribes back, subtitles in sync and off key action, sound table present, no studio sign-off text.

- Also called: delivery checklist, ebur128 blackdetect whisper

## Links

- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`)
- uses [audio.line_check](../op/audio.line_check.md) (`op:audio.line_check`)
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`)
- verifies [Write the treatment before opening the style's demo](../method/direct-a-code-made-film-treatment-before-the-demo.md) (`method:direct-a-code-made-film-treatment-before-the-demo`)
