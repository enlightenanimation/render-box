# Question

Does a 5 cm ball dropped from 1 m settle on the floor without sinking in or gaining energy, for 8 slightly different starts?

- Varied: start pose, by `qpos_noise` 0.02 and `seed` 1.
- Fixed: timestep 2 ms, contact `solref` 0.01 0.5, friction 0.8.
- Measured: energy, penetration, speed, every 15 steps (30 ms).
- A failing row is a result: record its seed and row number, then change one model value in a child world.
