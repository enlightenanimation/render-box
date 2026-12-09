# Sources: render-box-materials

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
op's own code (`worker/material.py`, `worker/pb_material.py`) and its table.

- Physically Based, https://physicallybased.info and github.com/AntonPalmqvist/physically-based-api at
  bed520ab9800de4fc9800304f6557f85ce788e69, CC0-1.0: the measured values in `images/pb_materials.json`.
- hypbr, github.com/wrong-nebula/hypbr, MIT (method only, map dig-47): exact-periodic noise so every map tiles, and a
  material named by spec card; hypbr itself is not installed.
- Blender, https://www.blender.org, GPL-3.0-or-later: the Principled BSDF's inputs (Specular Tint as the metals' F82
  tint) that `pb_material.py` sets.
