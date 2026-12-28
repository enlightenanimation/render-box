"""``human.build``'s cast file: the small text a model writes to describe one open human figure.

``worker/human_build.py`` runs inside the image's Blender and builds the figure with MPFB2 (GPL-3.0-or-later, the
MakeHuman add-on for Blender) from the MakeHuman CC0 assets; this file only reads and checks what is asked, so it is
standard library only and does not import ``bpy``. The figure always carries the 52 ARKit face shape keys under the
names ``face.from_audio`` writes (``ARKIT52``), so a ``face.json`` or a face-layers track keys straight onto it.

A cast (``render.human_cast.v1``)::

    {"schema": "render.human_cast.v1", "name": "mara",
     "body": {"gender": 0.1, "age": 0.45, "muscle": 0.5, "weight": 0.45, "height": 0.55, "proportions": 0.6,
              "african": 0.2, "asian": 0.6, "caucasian": 0.2},
     "skin": "young_asian_female.mhmat", "hair": "bob01.mhclo", "proxy": null,
     "clothes": ["female_casualsuit01.mhclo", "shoes01.mhclo"], "rig": "game_engine"}

``body`` values run 0..1 (MakeHuman's macros: gender 0 is female and 1 male, age 0.5 is 25 years, 0.5 is the middle
of the rest); a key left out is 0.5, and the three ancestry weights default to a third each. Asset names are the file
names of the MakeHuman system assets pack (skins, eyes, eyebrows, eyelashes, teeth, tongue, hair, proxymeshes,
clothes); ``eyes``, ``eyebrows``, ``eyelashes``, ``teeth`` and ``tongue`` default to the pack's plain ones. ``rig`` is
one of ``RIGS``: ``game_engine`` (MPFB's game skeleton, the default) or the default, toe-less and Mixamo skeletons.
"""
from __future__ import annotations

import re
from typing import Any, Mapping

SCHEMA = "render.human_cast.v1"
FACTS_SCHEMA = "render.human_facts.v1"
#: ``ml_media.ARKIT52``, copied (this file also runs inside Blender): the shape key names a built figure carries.
ARKIT52 = (
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft", "eyeSquintLeft",
    "eyeWideLeft", "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight", "eyeLookOutRight", "eyeLookUpRight",
    "eyeSquintRight", "eyeWideRight", "jawForward", "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel",
    "mouthPucker", "mouthLeft", "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight", "mouthRollLower", "mouthRollUpper",
    "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft", "mouthPressRight", "mouthLowerDownLeft",
    "mouthLowerDownRight", "mouthUpperUpLeft", "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp",
    "browOuterUpLeft", "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut")
#: MakeHuman's macro sliders a cast may set, each 0..1 (0.5 when left out).
MACROS = ("gender", "age", "muscle", "weight", "height", "proportions", "cupsize", "firmness")
ANCESTRY = ("african", "asian", "caucasian")
#: MPFB's built-in skeletons a cast may name; the first is the default.
RIGS = ("game_engine", "default", "default_no_toes", "mixamo")
#: Each asset slot: its folder in the pack, its file kind, and its default (None: left off unless named).
SLOTS = {
    "skin": ("skins", ".mhmat", None),
    "eyes": ("eyes", ".mhclo", "low-poly.mhclo"),
    "eyebrows": ("eyebrows", ".mhclo", "eyebrow001.mhclo"),
    "eyelashes": ("eyelashes", ".mhclo", "eyelashes01.mhclo"),
    "teeth": ("teeth", ".mhclo", "teeth_base.mhclo"),
    "tongue": ("tongue", ".mhclo", "tongue01.mhclo"),
    "hair": ("hair", ".mhclo", None),
    "proxy": ("proxymeshes", ".proxy", None),
}
MOST_CLOTHES = 8
NAME = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
ASSET = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,95}$")
KEYS = frozenset({"schema", "name", "body", "rig", "clothes", *SLOTS})


class CastError(ValueError):
    """A cast that cannot be built, named by its field."""


def _asset(value: Any, field: str, suffix: str) -> str:
    if not isinstance(value, str) or not ASSET.match(value) or ".." in value or not value.endswith(suffix):
        raise CastError(f"{field} is a {suffix} file name from the MakeHuman assets pack, with no folder")
    return value


def _unit(value: Any, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0.0 <= float(value) <= 1.0:
        raise CastError(f"{field} is a number from 0 to 1")
    return float(value)


def validate(doc: Any) -> dict[str, Any]:
    """The cast, checked and with its defaults filled in; ``CastError`` names the first field that is wrong."""
    if not isinstance(doc, Mapping):
        raise CastError("the cast is a JSON object")
    if doc.get("schema") != SCHEMA:
        raise CastError(f"schema is {SCHEMA}")
    unknown = sorted(set(doc) - KEYS)
    if unknown:
        raise CastError(f"the cast has no field {unknown[0]} (fields: {', '.join(sorted(KEYS))})")
    name = doc.get("name", "human")
    if not isinstance(name, str) or not NAME.match(name):
        raise CastError("name is 1 to 48 lower-case letters, digits, _ or -, starting with a letter or digit")
    body = doc.get("body", {})
    if not isinstance(body, Mapping):
        raise CastError("body is an object of MakeHuman macro values")
    extra = sorted(set(body) - set(MACROS) - set(ANCESTRY))
    if extra:
        raise CastError(f"body has no value {extra[0]} (values: {', '.join(MACROS + ANCESTRY)})")
    macros = {key: _unit(body.get(key, 0.5), f"body.{key}") for key in MACROS}
    ancestry = {key: _unit(body[key], f"body.{key}") for key in ANCESTRY if key in body}
    if ancestry:
        if len(ancestry) != len(ANCESTRY) or sum(ancestry.values()) <= 0:
            raise CastError("body names all three of african, asian and caucasian, or none, and they do not sum to 0")
        total = sum(ancestry.values())
        ancestry = {key: value / total for key, value in ancestry.items()}
    else:
        ancestry = {key: 1.0 / len(ANCESTRY) for key in ANCESTRY}
    rig = doc.get("rig", RIGS[0])
    if rig not in RIGS:
        raise CastError(f"rig is one of {', '.join(RIGS)}")
    assets: dict[str, str | None] = {}
    for slot, (_folder, suffix, default) in SLOTS.items():
        value = doc.get(slot, default)
        if slot == "skin" and value is None:
            raise CastError("skin names a .mhmat skin from the pack's skins")
        assets[slot] = None if value is None else _asset(value, slot, suffix)
    clothes = doc.get("clothes", [])
    if not isinstance(clothes, list) or len(clothes) > MOST_CLOTHES:
        raise CastError(f"clothes is a list of at most {MOST_CLOTHES} .mhclo file names")
    clothes = [_asset(item, f"clothes[{k}]", ".mhclo") for k, item in enumerate(clothes)]
    if len(set(clothes)) != len(clothes):
        raise CastError("clothes names each piece once")
    return {"schema": SCHEMA, "name": name, "body": macros, "ancestry": ancestry, "rig": rig, **assets,
            "clothes": clothes}


#: The pack's brows and lids move less than a person's: its inner brow rises 5 mm, a person's 8 to 10, so no worry or surprise
#: could be seen. How much farther each goes here.
LIVELY = {"browInnerUp": 1.7, "browOuterUpLeft": 1.3, "browOuterUpRight": 1.3, "eyeWideLeft": 1.25, "eyeWideRight": 1.25}
#: And its brows slope down to the nose at rest, which reads as stern: the resting face takes this much of the pack's own rise.
CALM_BROWS = 0.8
#: Shapes hair must not follow: a fringe that rises with the brows hides them.
NOT_HAIR = ("brow", "noseSneer", "eye", "cheek")


def lively_face(blocks, hair=False):
    """The face shapes of one mesh ({name: points}, ``Basis`` among them) with brows that can be seen and a calm face at rest.
    Every block carries the new rest, so that each shape still means the same movement."""
    basis = blocks["Basis"]
    moves = {n: (0.0 if hair and n.startswith(NOT_HAIR) else LIVELY.get(n, 1.0)) for n in ARKIT52 if n in blocks}
    rest = CALM_BROWS * (blocks["browInnerUp"] - basis) if "browInnerUp" in blocks and not hair else 0.0 * basis
    return {n: basis + moves.get(n, 1.0) * (co - basis) + rest for n, co in blocks.items()}


def face_facts(present: Any) -> dict[str, Any]:
    """Which of the 52 ARKit shape keys a built body carries, from the names on its mesh."""
    names = set(present)
    return {"arkit_present": sum(1 for key in ARKIT52 if key in names),
            "arkit_missing": [key for key in ARKIT52 if key not in names]}
