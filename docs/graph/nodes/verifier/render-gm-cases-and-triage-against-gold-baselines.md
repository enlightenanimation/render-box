# Render GM cases and triage against Gold baselines

Verifier · `verifier:render-gm-cases-and-triage-against-gold-baselines`

Skia's gate: every registered drawing case (GM) is rendered on each backend and configuration, hashed and uploaded to Gold, where new digests are triaged positive or negative against stored baselines.

- Also called: dm, golden image test, image diff triage, skia gold

## Links

- alternative to [measure.visual](../op/measure.visual.md) (`op:measure.visual`): hash-and-triage baselines per backend instead of a similarity score
- part of [Skia](../repo/google--skia.md) (`repo:google/skia`)
- verifies [PNG](../format/png.md) (`format:png`)
