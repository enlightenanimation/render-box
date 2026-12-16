// The same agent model as Render Box's crowd.run (worker/crowd.py, step and separate), line for line, so a page and
// the server walk one crowd alike. Start from crowd.run's out/start.json (row 0: pos, goal, speed, radius, route,
// leg, reach, dt and the crowd it read); the page's positions after N steps equal crowd.run's within float rounding.
// Plain arrays: pos[i] = [x, y]. No library.
export const LOOKAHEAD_S = 1.0, SEPARATION_PASSES = 4;

export function neighbourPairs(pos, reach) {           // pairs i < j closer than reach (brute force; the server grids)
  const out = [];
  for (let i = 0; i < pos.length; i++)
    for (let j = i + 1; j < pos.length; j++)
      if (Math.hypot(pos[i][0] - pos[j][0], pos[i][1] - pos[j][1]) < reach) out.push([i, j]);
  return out;
}

export function obstaclesAt(crowd, t) {                 // fixed obstacles and every gate closed at time t
  const shut = (crowd.gates || []).filter(([, , , w]) => w.some(([a, b]) => a <= t && t < b)).map(([x, y, r]) => [x, y, r]);
  return [...crowd.obstacles, ...shut];
}

export function separate(pos, radius, reach, obstacles) {   // push overlaps apart, half each, then out of obstacles
  const push = pos.map(() => [0, 0]);
  for (const [i, j] of neighbourPairs(pos, reach)) {
    const dx = pos[j][0] - pos[i][0], dy = pos[j][1] - pos[i][1], dist = Math.hypot(dx, dy);
    const gap = radius[i] + radius[j] - dist;
    if (gap > 0) {
      const k = 0.5 * gap / Math.max(dist, 1e-9);
      push[i][0] -= k * dx; push[i][1] -= k * dy; push[j][0] += k * dx; push[j][1] += k * dy;
    }
  }
  pos.forEach((p, i) => { p[0] += push[i][0]; p[1] += push[i][1]; });
  for (const [cx, cy, r] of obstacles)
    pos.forEach((p, i) => {
      const dx = p[0] - cx, dy = p[1] - cy, dist = Math.hypot(dx, dy);
      if (dist < r + radius[i]) { const k = (r + radius[i]) / Math.max(dist, 1e-9); p[0] = cx + dx * k; p[1] = cy + dy * k; }
    });
}

export function step(state, vel, crowd, dt, reach, t = 0) {   // one step at time t; returns the new velocities
  const { pos, speed, radius, route, leg } = state;
  const n = pos.length;
  let goal = state.goal;
  if (route && route[0].length > 1) {
    for (let i = 0; i < n; i++) {
      const g = route[i][leg[i]];
      if (Math.hypot(g[0] - pos[i][0], g[1] - pos[i][1]) < radius[i] + 0.5 && leg[i] < route[i].length - 1) leg[i] += 1;
    }
    goal = route.map((r, i) => r[leg[i]]);
  }
  const blocks = obstaclesAt(crowd, t);
  const steer = pos.map(() => [0, 0]);
  for (const [i, j] of neighbourPairs(pos, reach)) {
    const dx = pos[i][0] - pos[j][0], dy = pos[i][1] - pos[j][1], gap = Math.hypot(dx, dy);
    const k = (0.6 / Math.max(gap - radius[i] - radius[j], 0.02)) / Math.max(gap, 1e-9);
    steer[i][0] += k * dx; steer[i][1] += k * dy; steer[j][0] -= k * dx; steer[j][1] -= k * dy;
  }
  for (const [cx, cy, r] of blocks)
    for (let i = 0; i < n; i++) {
      const dx = pos[i][0] - cx, dy = pos[i][1] - cy, gap = Math.hypot(dx, dy);
      if (gap < r + radius[i] + speed[i] * LOOKAHEAD_S) {
        const k = (1.0 / Math.max(gap - r - radius[i], 0.02)) / Math.max(gap, 1e-9);
        steer[i][0] += k * dx; steer[i][1] += k * dy;
      }
    }
  const out = [];
  for (let i = 0; i < n; i++) {
    const tx = goal[i][0] - pos[i][0], ty = goal[i][1] - pos[i][1], dist = Math.hypot(tx, ty);
    const k = Math.min(speed[i], dist / Math.max(dt, 1e-9)) / Math.max(dist, 1e-9);
    const v = [0.5 * vel[i][0] + 0.5 * (tx * k + 0.25 * steer[i][0]), 0.5 * vel[i][1] + 0.5 * (ty * k + 0.25 * steer[i][1])];
    const fast = Math.hypot(v[0], v[1]), cap = 1.6 * speed[i];
    if (fast > cap) { v[0] *= cap / fast; v[1] *= cap / fast; }
    pos[i][0] += v[0] * dt; pos[i][1] += v[1] * dt;
    out.push(v);
  }
  for (let p = 0; p < SEPARATION_PASSES; p++) separate(pos, radius, reach, blocks);
  const [x0, y0, x1, y1] = crowd.area;
  pos.forEach((q, i) => {
    q[0] = Math.min(Math.max(q[0], x0 + radius[i]), x1 - radius[i]);
    q[1] = Math.min(Math.max(q[1], y0 + radius[i]), y1 - radius[i]);
  });
  return out;
}
