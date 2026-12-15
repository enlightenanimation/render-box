"""The Blender extensions the image carries for ``blender.preview`` and ``blender.render`` (``params.extensions``).

Each row pins one archive from extensions.blender.org (sequence_loader: its authors' release page) by version, size and SHA-256, with the licence its listing
declares (read 13 Dec 2026; vrm, smear and h_style_rbd_nodes 14 Dec, operators read in their source). All are GPL add-ons (vrm is MIT or GPL; taken as MIT) that run only inside the image's Blender; no engine code imports

them. ``images/render_cpu.sh`` fetches and unpacks each into ``ROOT/<id>`` when the image is made and then proves, in
background Blender, that each registers and that every operator named here exists; ``blender_extensions.py`` enables
the ones a call names before the call's script runs.

Chosen from the listing because a script can drive them with no window: the operators named here were read in each
archive as plain (not modal) operators or as ones with a blocking ``execute``. None has been run on an image yet;
when the image is made, ``blender_rbd_proof.py`` bakes a fractured cube through ``h_style_rbd_nodes`` and measures it.

Plain Python, no Blender: the engine validates a call with ``checked`` before any machine starts, and the image
recipe reads the pins with ``python3 blender_extension_set.py --pins``.
"""
from __future__ import annotations

import sys
from typing import Any, NamedTuple

#: Where the image keeps the set: one folder an extension, named by its id, holding its ``blender_manifest.toml``.
ROOT = "/opt/tools/blext"
#: The most extensions one call enables.
MAX_EXTENSIONS = 8


class Extension(NamedTuple):
    name: str
    version: str
    size: int
    sha256: str
    url: str
    spdx: str
    adds: str
    operators: tuple[str, ...]


EXTENSIONS: dict[str, Extension] = {
    "stepped_animation": Extension("Stepped Animation", "1.0.0", 5812,
        "3434f5c41a2112d1937e49ea64ab908518429bbf182044aa224e19f105f77c9c",
        "https://extensions.blender.org/download/sha256:3434f5c41a2112d1937e49ea64ab908518429bbf182044aa224e19f105f77c9c/add-on-stepped-animation-v1.0.0.zip",
        "GPL-3.0-or-later", "holds on twos, threes or fours from smooth keys",
        ('anim.stepped_bake', 'anim.stepped_restore')),
    "stop_motion_style_animator": Extension("Stop Motion Animator", "0.3.2", 8396,
        "5d3b92342483a6fd1662ecfcd030d556399226e6b650ccdda97938c220049583",
        "https://extensions.blender.org/download/sha256:5d3b92342483a6fd1662ecfcd030d556399226e6b650ccdda97938c220049583/add-on-stop-motion-style-animator-v0.3.2.zip",
        "GPL-3.0-or-later", "stepped and noise curve modifiers for a stop-motion feel",
        ('anim.stop_motion_apply', 'anim.stop_motion_reset')),
    "antlandscape": Extension("A.N.T.Landscape", "0.2.0", 60899,
        "230571bc14c50952f3af99b70fdb365cf0cee503382975dc38149407a5a4c8c0",
        "https://extensions.blender.org/download/sha256:230571bc14c50952f3af99b70fdb365cf0cee503382975dc38149407a5a4c8c0/add-on-antlandscape-v0.2.0.zip",
        "GPL-2.0-or-later", "noise terrain with presets, erosion and a slope map",
        ('mesh.landscape_add', 'mesh.eroder', 'mesh.ant_slope_map')),
    "archimesh": Extension("Archimesh", "1.2.5", 323488,
        "44745a86dd472e296e06cd45c511e002a1105512a73009cb0018c87611d18d87",
        "https://extensions.blender.org/download/sha256:44745a86dd472e296e06cd45c511e002a1105512a73009cb0018c87611d18d87/add-on-archimesh-v1.2.5.zip",
        "GPL-2.0-or-later", "rooms, doors, windows, stairs, roofs and shelves by parameters",
        ('mesh.archimesh_room', 'mesh.archimesh_door', 'mesh.archimesh_window', 'mesh.archimesh_stairs', 'mesh.archimesh_roof', 'mesh.archimesh_kitchen', 'mesh.archimesh_shelves', 'object.archimesh_cut_holes')),
    "cycles_tooner": Extension("CyclesTooner", "1.29.0", 57695,
        "d36a3703ea901b5840a19871b9e5ce1bf48ceac89604cc882b6dd2e08cf73887",
        "https://extensions.blender.org/download/sha256:d36a3703ea901b5840a19871b9e5ce1bf48ceac89604cc882b6dd2e08cf73887/add-on-cycles-tooner-v1.29.0.zip",
        "GPL-3.0-or-later", "Toon BSDF materials for Cycles and a hull outline",
        ('object.to_toon_converter', 'object.add_toon_outline')),
    "freestyle_svg_exporter": Extension("Freestyle SVG Exporter", "1.0.0", 7691,
        "d72191a8ca5847a38e6114d6e66aa07573191ef76b14bea192efe2759921b60b",
        "https://extensions.blender.org/download/sha256:d72191a8ca5847a38e6114d6e66aa07573191ef76b14bea192efe2759921b60b/add-on-freestyle-svg-exporter-v1.0.0.zip",
        "GPL-2.0-or-later", "Freestyle lines written as SVG beside each frame",
        ()),
    "mat_baker": Extension("Mat-Baker", "1.2.0", 40034,
        "7ffec1074ee48f02383c70f5500d8ca9692151959123cf67ca2378508d96fc5e",
        "https://extensions.blender.org/download/sha256:7ffec1074ee48f02383c70f5500d8ca9692151959123cf67ca2378508d96fc5e/add-on-mat-baker-v1.2.0.zip",
        "GPL-3.0-or-later", "a Principled material baked to a PBR texture pack",
        ('mat_baker.export_pack',)),
    "vecbake": Extension("VecBake", "0.4.0", 229008,
        "1fd498a5f61d2eef8f38c5c1263720e2aa5544d83091a5bdfa89bd0dca227b09",
        "https://extensions.blender.org/download/sha256:1fd498a5f61d2eef8f38c5c1263720e2aa5544d83091a5bdfa89bd0dca227b09/add-on-vecbake-v0.4.0.zip",
        "GPL-3.0-or-later", "a 3D view baked to SVG, animated SVG or Lottie",
        ('vecbake.export', 'vecbake.analyze', 'vecbake.audit')),
    "crosshatch": Extension("Crosshatch", "0.1.1", 38179,
        "2dfbe222b32c49b0b6d229f23fe87fe7deb876de1a2bbc07a913ff46686d6d4a",
        "https://extensions.blender.org/download/sha256:2dfbe222b32c49b0b6d229f23fe87fe7deb876de1a2bbc07a913ff46686d6d4a/add-on-crosshatch-v0.1.1.zip",
        "GPL-3.0-or-later", "hatched and engraved images from render passes",
        ('crosshatch.enable_passes', 'crosshatch.set_exr_output', 'crosshatch.hatch_files', 'crosshatch.hatch_render')),
    "curiomesh": Extension("CurioMesh", "1.0.0", 1504965,
        "7ed1c4f4111e3447b6152beb683d434ddd83948a98c0a89971844e3bfec517bc",
        "https://extensions.blender.org/download/sha256:7ed1c4f4111e3447b6152beb683d434ddd83948a98c0a89971844e3bfec517bc/add-on-curiomesh-v1.0.0.zip",
        "GPL-3.0-or-later", "all-quad retopology of a dense mesh, with metrics",
        ('curiomesh.remesh', 'curiomesh.compute_metrics', 'curiomesh.export_game')),
    "blender_magicavoxel": Extension("MagicaVoxel VOX format", "1.6.0", 27187,
        "12f75a437ac820604692717cc9325eb0c201f05af6b0b15031856f2d817dc8ef",
        "https://extensions.blender.org/download/sha256:12f75a437ac820604692717cc9325eb0c201f05af6b0b15031856f2d817dc8ef/add-on-blender-magicavoxel-v1.6.0.zip",
        "GPL-3.0-or-later AND MIT", "MagicaVoxel .vox files as meshes",
        ('import_scene.vox',)),
    "easy_clouds": Extension("Easy Clouds", "2.2.0", 10614,
        "98f8d4ca22c8e8a0ec85e0ad98f0d681fedd8c7f346766a8fb53aa69207eb2fd",
        "https://extensions.blender.org/download/sha256:98f8d4ca22c8e8a0ec85e0ad98f0d681fedd8c7f346766a8fb53aa69207eb2fd/add-on-easy-clouds-v2.2.0.zip",
        "GPL-3.0-or-later", "cloud volumes",
        ('easyclouds.create_cloud', 'easyclouds.create_layer', 'easyclouds.create_sphere')),
    "vrm": Extension("VRM format", "4.10.5", 1649936,
        "5f0dd6a277f33961cc453ca401d36ae99272f6bcd06994e8c375d2b922b44bf1",
        "https://extensions.blender.org/download/sha256:5f0dd6a277f33961cc453ca401d36ae99272f6bcd06994e8c375d2b922b44bf1/add-on-vrm-v4.10.5.zip",
        "MIT", "VRM avatar import and export, with its humanoid bones and expressions",
        ('import_scene.vrm', 'export_scene.vrm')),
    "smear": Extension("SMEAR", "1.1.8", 3313751,
        "eb035521ff506fa339916040c6184b5d09a124125bdfbb942ce2a50ca1b5b1e5",
        "https://extensions.blender.org/download/sha256:eb035521ff506fa339916040c6184b5d09a124125bdfbb942ce2a50ca1b5b1e5/add-on-smear-v1.1.8.zip",
        "GPL-3.0-or-later", "smear frames: elongated in-betweens, multiple in-betweens and motion lines",
        ('scene.bake_deltas_and_trajectories', 'scene.unbake_smear')),
    "h_style_rbd_nodes": Extension("H-Style RBD Nodes", "1.0.2", 91073,
        "c3531dddde2f114a460d7326db49f1ed2b21a366711d75e4995f0ee5f2df0e88",
        "https://extensions.blender.org/download/sha256:c3531dddde2f114a460d7326db49f1ed2b21a366711d75e4995f0ee5f2df0e88/add-on-h-style-rbd-nodes-v1.0.2.zip",
        "GPL-3.0-or-later", "rigid-body destruction: fracture, glue, a Bullet bake, and Alembic, FBX or VAT export",
        ('hrbd.setup', 'hrbd.check_mesh', 'hrbd.bake', 'hrbd.free_bake', 'hrbd.export_alembic', 'hrbd.export_fbx',
         'hrbd.export_vat')),
    # Not on extensions.blender.org: its authors' own release archive (a Blender extension with its manifest at the
    # top, its wheels for meshio, fileseq and rich inside). The repository is MIT; the manifest declares
    # GPL-3.0-or-later. Read 14 Dec 2026.
    "sequence_loader": Extension("Sequence Loader", "0.4.1", 630922,
        "6d166a2047217acfa6a66617126b0150b0f105fd4f234ecfe3094c7d45816275",
        "https://github.com/InteractiveComputerGraphics/blender-sequence-loader/releases/download/v0.4.1/sequence_loader-0.4.1.zip",
        "GPL-3.0-or-later AND MIT", "mesh and particle file sequences (one file a frame: .obj, .ply, .vtk, .vtu, .bgeo "
        "and the other meshio formats) swapped in frame by frame",
        ('sequence.load', 'bseq.set_start_end_frames', 'bseq.refreshall')),
}

#: Extensions the image compiles from a pinned source archive because their project publishes no free build of it:
#: ``url``, ``size`` and ``sha256`` name the source tarball, and ``images/render_cpu.sh`` builds each into
#: ``ROOT/<id>`` after the downloaded set. ``flip_fluids_addon``: FLIP Fluids 1.8.9 from its GitHub tag (the add-on's
#: Python is GPL-3.0-or-later and its C++ simulation engine MIT, read 14 Dec 2026; the paid edition's royalty-free
#: presets and Mixbox are not in the source and are not built). Built from the tag it names itself "1.8.9 Demo Release"
#: in its tagline; the source holds no mesh watermark code (the watermark the README lists belongs to the separately
#: built demo zip), which the image's volume proof would also catch as stray surface. Its engine compiles for Linux x64
#: only, so only the GPU-tools image on amd64 carries it.
BUILT: dict[str, Extension] = {
    "flip_fluids_addon": Extension("FLIP Fluids", "1.8.9", 28077027,
        "7919d8aa2856a5f3c27bc927bb649e57d068c7448bfcfdda9cbe9caeaa5b5205",
        "https://github.com/rlguy/Blender-FLIP-Fluids/archive/refs/tags/v1.8.9.tar.gz",
        "GPL-3.0-or-later AND MIT", "FLIP liquid simulation with whitewater (foam, bubbles, spray), baked to a mesh "
        "cache",
        ('flip_fluid_operators.flip_fluid_add', 'flip_fluid_operators.bake_fluid_simulation_cmd')),
}
#: Every id a call may name: the downloaded set and the built one.
ALL: dict[str, Extension] = {**EXTENSIONS, **BUILT}


class ExtensionError(ValueError):
    """A call's ``extensions`` the set cannot serve."""


def checked(value: Any) -> list[str]:
    """``params.extensions`` as a list of ids from the set, none twice; ``ExtensionError`` names the first fault."""
    if value in (None, []):
        return []
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ExtensionError("params.extensions is a list of extension ids")
    if len(value) > MAX_EXTENSIONS or len(set(value)) != len(value):
        raise ExtensionError(f"params.extensions lists at most {MAX_EXTENSIONS} different extension ids")
    for item in value:
        if item not in ALL:
            raise ExtensionError(f"params.extensions names {item!r}, which the image does not carry: it is one of "
                                 f"{', '.join(sorted(ALL))}")
    return list(value)


def pins() -> str:
    """One line an extension for the image recipe: id, version, size, sha256, licence and URL, tab separated."""
    return "".join("\t".join((key, e.version, str(e.size), e.sha256, e.spdx, e.url)) + "\n"
                   for key, e in sorted(EXTENSIONS.items()))


def built_pins() -> str:
    """The same line for each extension the image compiles: id, version, size, sha256, licence and source URL."""
    return "".join("\t".join((key, e.version, str(e.size), e.sha256, e.spdx, e.url)) + "\n"
                   for key, e in sorted(BUILT.items()))


if __name__ == "__main__":
    if sys.argv[1:] not in (["--pins"], ["--built"]):
        raise SystemExit("usage: blender_extension_set.py --pins|--built")
    sys.stdout.write(pins() if sys.argv[1] == "--pins" else built_pins())
