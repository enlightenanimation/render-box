// Hover rally, three.js r147 (the image's vendor/three.min.js, global THREE) on the timefunc page contract:
// renderAt(canvas, t) builds nothing new per frame and reads no clock. Needs noise.js (render-box-procedural)
// and shot.js loaded first. shot.js adds: lens_mm, speed, chase: {back, up}.
(() => {
  const S = window.SHOT, N = window.Noise;
  let gl = null;                               // built once, on the first call, from the seed
  const CELL = 1.0, NX = 120, NZ = 220;        // terrain grid: 1 m cells, 120 m wide, 220 m deep
  const height = (x, z) => 14 * (N.fbm(x * 0.012, z * 0.012, S.seed) - 0.5);   // metres, pure in (x, z, seed)
  const track = (z) => 18 * Math.sin(z * 0.011);                              // the racing line's x at z

  function build(canvas) {
    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1);
    renderer.setSize(S.width, S.height, false);
    renderer.outputEncoding = THREE.sRGBEncoding;           // the r147 name; r152 renamed it
    renderer.physicallyCorrectLights = true;
    THREE.ColorManagement.legacyMode = false;
    const scene = new THREE.Scene();
    scene.background = new THREE.Color("#c9b79a");
    scene.fog = new THREE.FogExp2("#c9b79a", 0.012);          // haze sells depth: 3 bands read as near, mid, far
    scene.add(new THREE.HemisphereLight("#e8dcc4", "#5a4632", 1.2));
    const sun = new THREE.DirectionalLight("#fff1d6", 3.0);
    sun.position.set(-40, 60, 30);
    scene.add(sun);
    const geo = new THREE.PlaneGeometry(NX * CELL, NZ * CELL, NX, NZ);
    geo.rotateX(-Math.PI / 2);
    const ground = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: "#b08a5a", roughness: 0.95, flatShading: true }));
    scene.add(ground);
    const craft = new THREE.Group();
    craft.add(new THREE.Mesh(new THREE.BoxGeometry(1.6, 0.5, 3.8), new THREE.MeshStandardMaterial({ color: "#2f5d7c", metalness: 0.3, roughness: 0.4 })));
    const shadow = new THREE.Mesh(new THREE.CircleGeometry(1.6, 24), new THREE.MeshBasicMaterial({ color: "#000", transparent: true, opacity: 0.35 }));
    shadow.rotation.x = -Math.PI / 2;
    scene.add(craft, shadow);
    const camera = new THREE.PerspectiveCamera(30, S.width / S.height, 0.1, 600);
    camera.filmGauge = 36;                                     // the same 36 mm sensor as Blender's default
    camera.setFocalLength(S.lens_mm);
    if (S.matte) {                                             // matte pass: subject white, all else black
      scene.background = new THREE.Color("#000"); scene.fog = null; shadow.visible = false;
      ground.material = new THREE.MeshBasicMaterial({ color: "#000" });
      craft.children.forEach((m) => { m.material = new THREE.MeshBasicMaterial({ color: "#fff" }); });
    }
    // Revision assertion: on any three.js but r147 every frame is flat magenta, which frames.py op flag fails.
    const wrong = THREE.REVISION !== "147";
    gl = { renderer, scene, ground, craft, shadow, camera, wrong, base: geo.attributes.position.array.slice() };
  }

  window.renderAt = (canvas, t) => {
    if (!gl) build(canvas);
    const { renderer, scene, ground, craft, shadow, camera, wrong, base } = gl;
    if (wrong) { renderer.setClearColor(0xff00ff, 1); renderer.clear(); return; }
    const z = -S.speed * t;                                    // the craft's world z (three looks down -z)
    // Scrolling heightfield: snap the grid to whole cells so vertices sample fixed world points (no swimming).
    const snap = Math.round(z / CELL) * CELL;
    ground.position.set(0, 0, snap - NZ * CELL * 0.35);
    const pos = ground.geometry.attributes.position;
    for (let i = 0; i < pos.count; i++) {
      const wx = base[3 * i], wz = base[3 * i + 2] + ground.position.z;
      pos.setY(i, height(wx, wz));
    }
    pos.needsUpdate = true;
    ground.geometry.computeVertexNormals();
    const cx = track(z), cy = height(cx, z) + 1.2 + 0.15 * Math.sin(t * 9.0);   // hover bob at 1.4 Hz
    craft.position.set(cx, cy, z);
    const dx = track(z - 1) - cx;                              // heading from the track's slope
    craft.rotation.set(0, -Math.atan(dx), -0.8 * dx);          // yaw into the bend, bank with it
    shadow.position.set(cx, height(cx, z) + 0.05, z);
    camera.position.set(track(z + S.chase.back) * 0.8, cy + S.chase.up, z + S.chase.back);
    camera.lookAt(cx, cy + 0.6, z - 6);
    renderer.render(scene, camera);
  };
})();
