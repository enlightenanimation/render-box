# Lessons

- Choose the tiling scheme first; 16 tiles from four neighbours or 47 for eight (Red Blob Games autotile article).
- Draw only the parts that differ and generate the set; fix the parts and rebuild, never the generated tiles (Tilepipe).
- Corners that do not line up are the common autotile fault; think in quarter tiles (RPG Maker autotile tutorial).
- The engine's bitmask must match the drawn case, and a test map must hit every case (Godot tilemap docs).
- Filtering left on at import draws borders between tiles; grid snap must equal the tile size (Godot tilemap docs).
- Choose the canvas size first and keep a limited palette (Adafruit pixel art fundamentals).
- Proof, 14 Dec 2026: a 16 px walk drawn to the canvas edge failed `sprite.flipbook`'s cell-bleed check; an 18 px
  canvas with a 1 px clear border passed. Keep the border in the spec (ours).
- Draw outlines at the internal pixel resolution, so one kernel step is one final pixel, then upscale sharp; outlines
  drawn at screen size come out uneven (open isometric pixel pipeline).
- When 3D is rendered to sprites, hold the reference match: box centre drift at most 12 px at 1024 px and box size
  drift at most 3 % (open reference validator skill).
