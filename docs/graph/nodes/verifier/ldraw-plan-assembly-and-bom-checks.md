# LDraw plan assembly and BOM checks

Verifier · `verifier:ldraw-plan-assembly-and-bom-checks`

Build-time checks on a brick plan: schema, unresolved references, body overlap, duplicates, floating groups, exposed side studs, obstructed glass, Technic port rules, plus a parts-list comparison between the plan builder and the LeoCAD renderer.

- Source: https://github.com/anteloc/ldraw-nova/blob/4070dfeab438a75719a9777b49be52a38c654f2b/docs/agent/cards/checks.md
- Also called: assembly.floating_group, bom comparison, ldraw validation

## Links

- part of [ldraw-nova](../repo/anteloc--ldraw-nova.md) (`repo:anteloc/ldraw-nova`): verifier:ldraw-plan-assembly-and-bom-checks locator names 'anteloc ldraw nova'
- verifies [LDraw](../format/ldraw.md) (`format:ldraw`): verifier:ldraw-plan-assembly-and-bom-checks locator names 'ldraw'
- verifies [Build LEGO models as LDraw from checked JSON placement plans](../method/build-lego-models-as-ldraw-from-checked-json-placement-plans.md) (`method:build-lego-models-as-ldraw-from-checked-json-placement-plans`): read in anteloc/ldraw-nova at 4070dfeab438: tests/conftest.py, tests/test_aircraft_atlas.py, tests/test_appearance.py and 7 more
