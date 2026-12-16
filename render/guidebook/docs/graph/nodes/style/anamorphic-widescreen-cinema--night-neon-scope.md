# Night neon scope

Style · `style:anamorphic-widescreen-cinema/night-neon-scope`

Low key (luma mean 10 to 20), blue flares from every lamp at 2 to 4 px height, oval bokeh of street lights across 20 to 40 % of the frame. Route: blender.render (emission lamps, depth of field with aperture ratio 2) > sandbox.run (flare streaks) > measure.grade. Reference: https://docs.blender.org/manual/en/latest/render/cameras.html

- Source: docs/index/grid-sublooks.jsonl:237
- Also called: anamorphic night, streak flares at night

## Links

- part of [Anamorphic widescreen cinema](anamorphic-widescreen-cinema.md) (`style:anamorphic-widescreen-cinema`): docs/index/grid-sublooks.jsonl:237
- uses [blender.render](../op/blender.render.md) (`op:blender.render`): style:anamorphic-widescreen-cinema/night-neon-scope summary names blender.render
- uses [measure.grade](../op/measure.grade.md) (`op:measure.grade`): style:anamorphic-widescreen-cinema/night-neon-scope summary names measure.grade
- uses [sandbox.run](../op/sandbox.run.md) (`op:sandbox.run`): style:anamorphic-widescreen-cinema/night-neon-scope summary names sandbox.run
