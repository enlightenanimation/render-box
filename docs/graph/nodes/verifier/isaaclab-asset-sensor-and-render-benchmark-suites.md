# Isaac Lab asset, sensor and render benchmark suites

Verifier · `verifier:isaaclab-asset-sensor-and-render-benchmark-suites`

Standard benchmark entrypoints per backend for articulations, rigid objects, contact, IMU, ray casting and rendering, with CPU/GPU recorders and early-stop smoke tests.

- Source: https://github.com/isaac-sim/IsaacLab/blob/be13d848242455cd209316a9018a2d5e485bced7/README.md
- Also called: physics throughput, render benchmark, simulation benchmark
- 'render benchmark' also names, in rank order: `verifier:render-engine-wall-time-benchmark-on-shared-scenes`, `verifier:vork-render-benchmarks-against-eevee-remotion-and-2d-engines`

## Links

- part of [Isaac Lab](../repo/isaac-sim--isaaclab.md) (`repo:isaac-sim/isaaclab`): verifier:isaaclab-asset-sensor-and-render-benchmark-suites locator names 'isaac sim isaaclab'
- verifies [Newton](../tool/newton-physics.md) (`tool:newton-physics`): read in isaac-sim/isaaclab at b993844a3eaf: scripts/benchmarks/benchmark_hydra_resolve.py names 'newton'
- verifies [NVIDIA PhysX](../tool/physx.md) (`tool:physx`): read in isaac-sim/isaaclab at b993844a3eaf: scripts/benchmarks/benchmark_load_robot.py names 'physx'
