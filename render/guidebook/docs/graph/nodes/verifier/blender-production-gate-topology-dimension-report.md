# Blender production gate: topology, dimensions and export coverage

Verifier · `verifier:blender-production-gate-topology-dimension-report`

A host-run gate that checks a scene against an authored part spec: manifold topology, wall thickness, feature sizes, bed fit, dimensional tolerances and per-part export roundtrip, writing a JSON report; it does not prove load or real fit.

- Source: https://github.com/jangtrinh/design-os-3d-blender/blob/0805b60822e51cf01a7ad76672dcf973db614c99/tests/production-gate/test_coverage_audit.py
- Also called: 3d print gate, form gate, production-gate.py

## Links

- part of [design-os-3d-blender](../repo/jangtrinh--design-os-3d-blender.md) (`repo:jangtrinh/design-os-3d-blender`): verifier:blender-production-gate-topology-dimension-report locator names 'jangtrinh design os 3d blender'
- uses [blender](../tool/blender.md) (`tool:blender`): verifier:blender-production-gate-topology-dimension-report locator names 'blender'
