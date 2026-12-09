# Windowed feature suite with on-screen report card

Verifier · `verifier:windowed-feature-suite-report-card`

A single scene runs every feature section back to back, builds visible exhibits, reads rendered frames back, and ends on a pass/fail report card; a quit flag gives a CI exit code and a capture flag saves the card. Runs windowed because headless Godot compiles no shaders.

- Source: https://github.com/shawndeprey/lit/blob/c2559e4a1f724e16a7e498e08ddf3cfa76a88d6d/Test/test_suite/README.md
- Also called: godot test suite, report card test, shader readback test

## Links

- part of [Lit](../repo/shawndeprey--lit.md) (`repo:shawndeprey/lit`): read in shawndeprey/lit at c2559e4a1f72: docs/release_cut.md, docs/stress_test_commands.md
- requires [godot](../tool/godot.md) (`tool:godot`): verifier:windowed-feature-suite-report-card summary names 'godot'
