# Windowed feature suite with on-screen report card

Verifier · `verifier:windowed-feature-suite-report-card`

A single scene runs every feature section back to back, builds visible exhibits, reads rendered frames back, and ends on a pass/fail report card; a quit flag gives a CI exit code and a capture flag saves the card. Runs windowed because headless Godot compiles no shaders.

- Also called: godot test suite, report card test, shader readback test

## Links

- part of [Lit](../repo/shawndeprey--lit.md) (`repo:shawndeprey/lit`)
- requires [godot](../tool/godot.md) (`tool:godot`)
