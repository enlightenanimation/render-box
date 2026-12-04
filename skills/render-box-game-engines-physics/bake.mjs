// Bake a Rapier ball drop into out/bake.js: one position per fixed step. Run as: node bake.mjs
import * as R3 from "/opt/tools/vendor/rapier/rapier3d.mjs";
import { mkdirSync, writeFileSync } from "node:fs";

await R3.init();
const world = new R3.World({ x: 0, y: -9.81, z: 0 });
world.createCollider(R3.ColliderDesc.cuboid(10, 0.1, 10));
const ball = world.createRigidBody(R3.RigidBodyDesc.dynamic().setTranslation(0, 3, 0));
world.createCollider(R3.ColliderDesc.ball(0.5), ball);
const start = ball.translation();
const steps = [[start.x, start.y, start.z]];
for (let i = 0; i < 120; i++) {
  world.step();
  const p = ball.translation();
  steps.push([p.x, p.y, p.z]);
}
world.free();
mkdirSync("out", { recursive: true });
// why: the page indexes this array by round(t * stepsPerSecond), so no physics runs while drawing
writeFileSync("out/bake.js", "window.BAKE = " + JSON.stringify({ stepsPerSecond: 60, positions: steps }) + ";");
