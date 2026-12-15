# Sources: render-box-game-engines-physics

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
image's own manifest and build checks and from `docs/ml-models.md`.

- Godot, https://godotengine.org, MIT: `--headless`, `--import`, `--rendering-driver`, `--write-movie`, `--fixed-fps`, `--quit-after`, as the image's check ran them.
- Xvfb (X.Org), https://www.x.org, MIT and X11 licences: `xvfb-run -a -s "-screen 0 1280x720x24"`.
- Rapier, https://rapier.rs, Apache-2.0: `init`, `World`, `RigidBodyDesc`, `ColliderDesc`, `step`, `translation`, `free`.
- Jolt Physics (JoltPhysics.js), https://github.com/jrouwe/JoltPhysics.js, MIT: the WASM build's `JoltInterface` and `Step`.
- Phaser, https://phaser.io, MIT: stopping the loop and calling `game.step`.
- PixiJS, https://pixijs.com, MIT: `autoStart: false` and `app.render()`.
- KAPLAY, https://kaplayjs.com, MIT: its own animation-frame loop on real time, so capture needs a shim.
- PlayCanvas, https://playcanvas.com, MIT: `autoRender = false`, `update` and `render`.
- Node.js, https://nodejs.org, MIT: the runtime of the bake.
- Blender rigid body world (Bullet), https://docs.blender.org/manual/en/latest/physics/rigid_body/index.html, GPL inside Blender: blender.rigid_drop's simulation and bake to keyframes.
