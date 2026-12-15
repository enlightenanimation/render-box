# SDFormat (Simulation Description Format)

Format · `format:sdformat`

XML format describing robot simulation worlds and models: links, joints, sensors, plugins, lights and physics; used by Gazebo. Not a signed distance field.

- Source: http://sdformat.org
- Also called: .sdf, Gazebo world file, sdf world
- 'sdf' also names, in rank order: `style:shader-and-generative`, `repo:fogleman/sdf`

## Links

- uses [Gazebo Sim](../repo/gazebosim--gz-sim.md) (`repo:gazebosim/gz-sim`): format:sdformat summary names 'robot simulation'

## Linked from

- [Author and validate robot description files before simulator handoff](../method/author-and-validate-robot-description-files-before-simulator-handoff.md) (`method:author-and-validate-robot-description-files-before-simulator-handoff`) implements this
- [Generate procedural SDFormat model datasets with Blender Geometry Nodes](../method/generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes.md) (`method:generate-procedural-sdformat-model-datasets-with-blender-geometry-nodes`) uses this
- [Gazebo headless step-and-assert integration test](../verifier/gz-sim-headless-step-and-assert-integration-test.md) (`verifier:gz-sim-headless-step-and-assert-integration-test`) verifies this
