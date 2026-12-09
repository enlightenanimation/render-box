# Headless render oracle for framing, visibility and exposure

Verifier · `verifier:headless-render-oracle-framing-visibility-exposure`

Per-render invariant report from a headless renderer: subject clearance and clipping, hero visibility with the named occluder, median luminance, black and blown fractions, path-trace convergence and NaNs; a render is not done until it passes.

- Source: https://github.com/wrong-nebula/jolteon/blob/138fa41c225fd549b43886a9e65a6e68919f19fd/SKILL.md
- Also called: blind render check, exposure check, render oracle, strict render check

## Links

- part of [Jolteon](../repo/wrong-nebula--jolteon.md) (`repo:wrong-nebula/jolteon`): verifier:headless-render-oracle-framing-visibility-exposure locator names 'wrong nebula jolteon'
- verifies [PNG](../format/png.md) (`format:png`): read in wrong-nebula/jolteon at 138fa41c225f: crates/jolteon-cpu/tests/core_suite.rs names 'png'
