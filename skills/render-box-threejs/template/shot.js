// Hover rally shot h03: every number the picture depends on. Same contract as render-box-timefunc's shot.js.
window.SHOT = {
  id: "h03", seed: 7, fps: 24, start: 0.0, width: 1920, height: 1080,
  lens_mm: 35,                 // vertical field of view 32.3 degrees with filmGauge 36 at 16:9
  speed: 30,                   // metres a second
  chase: { back: 8, up: 3 },   // camera 8 m behind and 3 m above the craft
  matte: false,                // true for the subject-size pass: subject white on black
  cues: [{ id: "fx_pass", frame: 72 }]
};
