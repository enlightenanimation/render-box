# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Fixed dt with an accumulator; the player's determinism check will fail otherwise. Otherwise: stepping physics by the frame's elapsed time.
- Seeded generator inside the state; the player drives clock and randomness. Otherwise: calling Math.random or Date in the model.
- Vendor them: only file:, data: and blob: requests load in the player. Otherwise: loading libraries from a CDN.
- Software WebGL is all the player has: ship a typed-array CPU path. Otherwise: webGPU-only solvers. Source: https://www.reddit.com/r/threejs/comments/1wtrmrj/
- Script a sweep of every control to both ends and assert finite state. Otherwise: slider ranges that break the solver. Source: https://www.youtube.com/watch?v=XmzBREkK8kY
- Use the same model file (MuJoCo WebAssembly) or state that the page is simplified. Otherwise: a browser solver presented as the verified engine.

## Common failures and their fixes

- Step tied to frame time: different results on every machine, and the determinism check fails.
- Explicit Euler: energy grows, orbits spiral, springs explode at the slider's top end.
- Controls without units or with ranges that break the solver.
- The view interpolates or smooths and shows states the solver never had.
- `Math.random` or `Date.now` used directly (the player drives the clock and the random source).
- Libraries loaded from a CDN: the player loads only local files.
- WebGPU-only code: the test player has software WebGL.
- A demo that plays itself: the reader has nothing to do.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From google-deepmind/mujoco/wasm (Apache-2.0; folder not re-pulled today).**
- **Teaches what we lack:** the worker's engine running in the page, so a demo and its offline run agree.
- Load the compiled module, write the model file into its in-memory file system, make model and data, call the step function on a fixed timestep.
- Expose `window.__game` with `step`, `sendAction`, `getState`, `actions` so `interactive.play` can drive it.
- Compare a short trajectory from the page with `physics.run` on the same model as the acceptance test.
- **Agent loop:** build page, `interactive.play` for determinism and assertions, `web.capture` for the preview film.
- **Does not transfer:** remote loading; the page may load only local files, so the module is bundled.
- checked: 13 Dec 2026: this folder's text is not held on disk, so the note stays unverified until it is read again.
