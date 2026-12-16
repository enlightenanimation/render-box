# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Licences are as each source
states them; "unstated" means only facts were taken and nothing may be re-hosted.

- **Awesome-3D-Coding**, https://github.com/Halley-Lab/Awesome-3D-Coding, MIT (the list; linked projects vary), read at
  06a080a32206ff846ff736c35171c54aaeab4764: the evaluation pair for LLM-written 3D programs this skill uses, execution
  rate, Chamfer distance and multi-view render similarity, and the CAD-as-code engines (Blender Python, CadQuery,
  OpenSCAD, three.js).
- **build123d**, https://build123d.readthedocs.io/, Apache-2.0: the CAD language `cad.build` runs.
- **trimesh**, https://trimesh.org/, MIT: reading the meshes (OBJ, STL, PLY, GLB, OFF).
- **SciPy**, https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.cKDTree.html, BSD-3-Clause: the
  KD-tree behind the nearest distances.
- **Pillow**, https://pillow.readthedocs.io/, MIT-CMU (HPND): filling the triangles into silhouettes.
- **Blender**, https://docs.blender.org/api/current/bpy.ops.wm.html, GPL-2.0-or-later as a separate program: the OBJ
  exporter a bpy program ends with.

The defaults (0.9 mean IoU, 1 per cent of the diagonal, 256-pixel views, 20,000 samples, F-score at 1 per cent) are
this project's starting values, not published figures: calibrate them on your own references.
