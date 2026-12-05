# Files for the footage tutorials

The scripts, prompts and calls behind three tutorials in `docs/`: each film was made by exactly these files.

| Folder | Used by |
| --- | --- |
| `roof-set/` | the dusk rooftop with a chair and a 1.7 m jointed stand-in, shared by all three |
| `person/` | how the invented woman was made: the written descriptions given to the image model |
| `previs-to-footage/` | `docs/previs-to-footage.md` |
| `talking-to-camera/` | `docs/talking-to-camera.md` |
| `performance/` | `docs/performance-footage.md` |

Files named `*.bpy.py` import Blender's `bpy`, so they are GPL-3.0-or-later and live in
[render-box-blender](https://github.com/enlightenanimation/render-box-blender). `python3 render/blender_files.py
examples` puts them here, each checked by its SHA-256.

These are not example films: they have no `build.py`, and the tutorials' own pages say how to send each call.
