# Analytic assertions for camera and parallax invariants

Verifier · `verifier:analytic-camera-invariant-assertions`

A tiny node script asserts the closed-form invariants of a camera effect (subject scale held through a dolly zoom, loop velocity continuity, depth-to-pixel ratio, sample radius anchors) before any rendering.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/3d/scroll-fisheye-dolly-zoom/examples/check.mjs
- Also called: check.mjs, dolly zoom invariant, loop continuity check, parallax ratio test

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): verifier:analytic-camera-invariant-assertions locator names 'mengto skills'
- requires [node](../tool/node.md) (`tool:node`): verifier:analytic-camera-invariant-assertions summary names 'node'
- verifies [Endless riding landscape with correct parallax](../method/endless-riding-parallax.md) (`method:endless-riding-parallax`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/endless-riding-parallax/examples/check.mjs
- verifies [Windborne particles and 3D clouds tied to terrain and travel](../method/ride-particles-and-clouds.md) (`method:ride-particles-and-clouds`): read in mengto/skills at 6f5ed48224e2: agent-skills/3d/endless-riding-parallax/examples/check.mjs
- verifies [Scroll-driven fisheye dolly zoom that keeps the subject framed](../method/scroll-fisheye-dolly-zoom.md) (`method:scroll-fisheye-dolly-zoom`): verifier:analytic-camera-invariant-assertions summary names 'dolly zoom'
