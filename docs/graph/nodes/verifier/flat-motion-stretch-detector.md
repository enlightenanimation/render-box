# Flat motion stretch detector

Verifier · `verifier:flat-motion-stretch-detector`

Mean absolute difference of consecutive frames on a small grey copy; flags stretches over 1 s where the picture barely changes and lists cut-like jumps.

- Also called: dead air in picture, frozen frame detection, motioncheck

## Links

- alternative to [measure.motion](../op/measure.motion.md) (`op:measure.motion`): a 30-line ffmpeg+numpy script with a fixed flatness threshold per second
- part of [lemo-opuscar](../repo/lemomo-ai--lemo-opuscar.md) (`repo:lemomo-ai/lemo-opuscar`)
- verifies [MP4](../format/mp4.md) (`format:mp4`)
