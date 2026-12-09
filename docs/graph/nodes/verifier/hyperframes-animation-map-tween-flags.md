# Animation map of registered GSAP tweens

Verifier · `verifier:hyperframes-animation-map-tween-flags`

Reads every registered GSAP timeline, samples each tween's element bounding box at several points, and flags off-frame, overlapping, zero-motion or too-fast tweens in one JSON map an agent can read instead of watching video.

- Also called: animation-map, tween audit

## Links

- part of [Herk Edit Kit (hyperframes-student-kit)](../repo/nateherkai--hyperframes-student-kit.md) (`repo:nateherkai/hyperframes-student-kit`)
- uses [GSAP](../tool/gsap.md) (`tool:gsap`)
- verifies [HTML](../format/html.md) (`format:html`)
