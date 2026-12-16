// renderAt(canvas, t): the whole frame from t (seconds) and window.SHOT alone. No clock, no timers, no state
// carried from the previous frame, so any frame can be drawn first, twice, or alone.
(() => {
  const S = window.SHOT;
  // mulberry32: a 32-bit seeded generator. Same seed, same sequence, on every machine.
  const rng = (seed) => () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let x = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  const smooth = (a, b, x) => { const u = Math.min(1, Math.max(0, (x - a) / (b - a))); return u * u * (3 - 2 * u); };
  // Everything random is drawn once, at load, from the seed: positions, phases, sizes.
  const r = rng(S.seed);
  const reeds = Array.from({ length: 38 }, () => ({ x: r() * 2200 - 140, h: 260 + r() * 300, ph: r() * 6.283 }));
  const flies = Array.from({ length: 14 }, () => ({ x: r() * 1920, y: 420 + r() * 300, ph: r() * 6.283, f: 0.2 + r() * 0.3 }));
  const plop = S.cues.find((c) => c.id === "fx_plop");

  window.renderAt = (canvas, t) => {
    const ctx = canvas.getContext("2d");          // the same context object on every call
    const W = S.width, H = S.height, f = Math.round(t * S.fps);
    const push = 1 + 0.06 * smooth(0, 8, t);          // slow push-in over the shot
    const camX = -40 * smooth(0, 8, t);               // lateral drift: layers move by 1/depth
    ctx.setTransform(push, 0, 0, push, (1 - push) * W / 2, (1 - push) * H / 2);
    // far layer, depth 8: sky and hills
    const sky = ctx.createLinearGradient(0, 0, 0, H * 0.6);
    sky.addColorStop(0, "#0b1022"); sky.addColorStop(1, "#1d2a44");
    ctx.fillStyle = sky; ctx.fillRect(-100, -100, W + 200, H + 200);
    ctx.fillStyle = "#151d30";
    ctx.beginPath(); ctx.moveTo(-100, 600);
    for (let x = -100; x <= W + 100; x += 40) ctx.lineTo(x + camX / 8, 560 - 60 * Math.sin(x * 0.004 + 1.3));
    ctx.lineTo(W + 100, 700); ctx.lineTo(-100, 700); ctx.fill();
    // mid layer, depth 3: water with the moon's broken reflection
    ctx.fillStyle = "#0e1628"; ctx.fillRect(-100, 600, W + 200, H);
    for (let i = 0; i < 26; i++) {
      const y = 640 + i * 16, w = 120 - i * 3 + 30 * Math.sin(t * 1.7 + i);
      ctx.fillStyle = `rgba(236,224,180,${0.5 - i * 0.017})`;
      ctx.fillRect(1180 + camX / 3 - w / 2 + 12 * Math.sin(t * 2.1 + i * 0.7), y, w, 3);
    }
    if (plop) {                                       // the ripple starts on the cue's frame, not near it
      const age = t - plop.frame / S.fps;
      if (age >= 0 && age < 3) {
        ctx.strokeStyle = `rgba(200,210,230,${0.6 * (1 - age / 3)})`; ctx.lineWidth = 2;
        ctx.beginPath(); ctx.ellipse(760 + camX / 3, 800, 30 + 160 * age, 8 + 40 * age, 0, 0, 6.283); ctx.stroke();
      }
    }
    // fireflies: paths and blinks are functions of t
    for (const p of flies) {
      const a = Math.max(0, Math.sin(t * 2.4 * p.f * 6.283 + p.ph)) ** 6;
      ctx.fillStyle = `rgba(255,236,150,${a})`;
      ctx.beginPath();
      ctx.arc(p.x + camX / 2 + 30 * Math.sin(t * p.f + p.ph), p.y + 18 * Math.sin(t * p.f * 1.7), 4, 0, 6.283);
      ctx.fill();
    }
    // near layer, depth 1: reeds sway with phase per reed
    ctx.strokeStyle = "#05080f"; ctx.lineWidth = 7;
    for (const k of reeds) {
      const sway = 22 * Math.sin(t * 0.9 + k.ph);
      ctx.beginPath(); ctx.moveTo(k.x + camX, H + 20);
      ctx.quadraticCurveTo(k.x + camX + sway * 0.3, H - k.h / 2, k.x + camX + sway, H - k.h); ctx.stroke();
    }
    // film grain: seeded per frame number, so frame f always gets the same grain
    const g = rng(S.seed * 100003 + f);
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    for (let i = 0; i < 2400; i++) {
      ctx.fillStyle = g() < 0.5 ? "rgba(255,255,255,0.035)" : "rgba(0,0,0,0.05)";
      ctx.fillRect(g() * W, g() * H, 2, 2);
    }
  };
})();
