# X-ray radiograph

Style · `style:thermal-and-x-ray-imaging/x-ray-radiograph`

Inverted grey: dense parts white, air black; slight blue cast (blue minus green +3 to +6); soft edges; a film-edge label. Route: density render (Blender emission by thickness, or a mask) > sandbox.run (invert, blue tint) > measure.grade. Reference: https://en.wikipedia.org/wiki/Radiography

- Source: docs/index/grid-sublooks.jsonl:248
- Also called: skeleton x-ray, xray film

## Links

- part of [Thermal and X-ray imaging](thermal-and-x-ray-imaging.md) (`style:thermal-and-x-ray-imaging`): docs/index/grid-sublooks.jsonl:248
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): style:thermal-and-x-ray-imaging/x-ray-radiograph summary names measure.grade
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): style:thermal-and-x-ray-imaging/x-ray-radiograph summary names sandbox.run
