# Arcade vehicle, character and ragdoll recipes

A toy is repeatable and fun, never claimed accurate. Run it in `sandbox.run` (Godot or Rapier) at a fixed step with
scripted inputs, bake it twice and capture it with `web.capture`. Keep the feel numbers in one table the bake reads.

- **Arcade vehicle** (car, kart, boat, drone, wheeled robot): a box body with four raycast suspension springs
  (stiffness for about 0.1 s settle, damping near critical), a grip curve that peaks at a few degrees of slip and
  falls away (a drift), engine force capped by speed, and steering that shrinks with speed. A boat swaps the rays
  for buoyancy points at the hull corners; a drone is thrust along its up axis plus a tilt toward the stick.
  Check the feel against `vehicle.run` on the same path: lap time, lateral acceleration and tracking within about
  10 percent mean the toy is not lying about the body it imitates.
- **Character controller** (humanoid, quadruped, hand or arm as a game avatar): a kinematic capsule moved by
  velocity, ground snapping, coyote time (about 0.1 s), a jump buffer (about 0.1 s), separate rise and fall
  gravity, and slope and step limits. Animate the body over the capsule; physics never drives a game avatar.
- **Ragdoll**: capsules joined by cone-twist joints with real limits, switched on at the hit with the animation's
  last velocities; blend back to animation by driving joint motors to the pose. For an articulated robot or a
  mechanism, the same recipe with motors held to keyframes gives a springy toy arm or hand.
- When real joints matter, leave the toy: `physics.run` steps the MJCF model.
