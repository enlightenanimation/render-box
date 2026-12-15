# Sources: render-box-threejs

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- three.js (mrdoob), https://github.com/mrdoob/three.js, MIT: r147 is what the image vendors (`images/render_cpu.sh` pins 0.147.0); the r147-to-r186 renames in the table are from the project's own migration history.
- CloudAI-X/threejs-skills, https://github.com/CloudAI-X/threejs-skills, MIT (LICENSE per README): the idea of a "common mistakes" table pairing outdated and current patterns; its r186 targets are why this skill translates back to r147. Bodies not vendored.
- MengTo/Skills 3D ride skills (scroll-fisheye-dolly-zoom, endless-riding-parallax, ride-particles-and-clouds), https://github.com/MengTo/Skills/tree/main/agent-skills/3d, MIT (LICENSE confirmed on the repo page): numeric camera recipes with measured checks (subject pixel size held during a dolly zoom, a seam test when scrolling back). The formulas here are standard projection maths, re-derived.
- ProceduralTerrains (ZyFou), https://github.com/ZyFou/ProceduralTerrains, MIT core (its Blender extension is GPL-3.0 and was not used): terrain as a pure function of world coordinates and seed, sampled by a grid that moves with the camera.
- Blender camera defaults (36 mm sensor, sensor fit by the larger side), https://docs.blender.org/manual/en/latest/render/cameras.html, CC BY-SA (manual), learn only: the sensor convention matched by `filmGauge = 36`; no manual text used.

## Lane and field notes

Every note is in our own words. A source with no stated licence gave facts only.
- three.quarks (Alchemist0823, MIT; 0.16.0, 29 Mar 2025, first 2019): https://github.com/Alchemist0823/three.quarks
- three-gpu-pathtracer (Garrett Johnson, MIT; 0.0.24, 21 Feb 2026, first 2022): https://github.com/gkjohnson/three-gpu-pathtracer
