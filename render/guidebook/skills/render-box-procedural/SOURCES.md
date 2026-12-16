# Sources: render-box-procedural

Every sentence and every line of code in this skill was written for it; nothing below was copied.

- ProceduralTerrains (ZyFou), https://github.com/ZyFou/ProceduralTerrains, MIT core (its Blender extension is GPL-3.0-or-later and was not used): terrain as a pure function of world coordinates, seed and parameters; skirts that hide LOD seams; edits as parameter changes, not geometry edits.
- "Hash Functions for GPU Rendering" (Jarzynski and Olano, JCGT 2020), https://jcgt.org/published/0009/03/02/, journal licence CC BY-ND 3.0 (not re-checked): the PCG hash constants and shifts, re-typed from the published algorithm in Python, JavaScript and GLSL; no text or code copied.
- iCity procedural city add-on, https://blendermarket.com/products/icity, proprietary (not installed, not re-hosted): the method of a coarse layout feeding seeded, instanced detail in Geometry Nodes.
- FastNoise2 (Auburn), https://github.com/Auburn/FastNoise2, MIT (from a post, LICENSE not opened): a candidate noise library for the seed world; not installed, so this skill ships its own small reference instead.
- Geometry Nodes cloth seam sewing (JesseMiettinen, a post on X), licence unstated, learn only: procedural generation of constraints from marked edges, as a pattern for seeded scatter feeding a simulation.
- Blender manual, Geometry Nodes, https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html, CC BY-SA 4.0, learn only: node names (Distribute Points on Faces, Instance on Points, Realize Instances) checked against it; no manual text used.
- shinyobjectz/raea Blender skill pack (geometry nodes, environment kits), https://github.com/shinyobjectz/raea, each skill file declares MIT while the repository states no licence, learn only, nothing copied: describe sockets before building, the tree as a spec, zone pairing, scatter densities and kit metrics; every name re-checked against the Blender 5.3 source.
- arjun988/blender-skills (geometry-nodes, procedural-modeling), MIT, learn only: expose only seed, density and scale range.
