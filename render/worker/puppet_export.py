"""``puppet.export``: a 2D cut-out puppet (``render.puppet_rig.v1``, ``puppet.render``'s rig) and its keyed curves
written as a DragonBones skeleton or a Lottie animation, so a game engine or a web page plays it live.

``tool_run.py`` loads this file beside itself in the graphics interpreter and calls ``export``. ``Refusal`` is a call
that cannot be run as asked; ``Failure`` a rig that gave no result worth using; ``Absent`` is never raised here.

The bone tree is the rig's part tree: a part's bone sits at its pivot, ``at`` minus its parent's pivot from its parent's
bone (on the canvas for a root), its rest ``rot`` and ``scale`` as the bone's. Each part's picture hangs on its bone so
the pivot holds. Curves (``.curves.jsonl`` rows ``{part, ch, f, v}``, channels ``rot``, ``x``, ``y``, ``scale`` and
``sprite``) become keyed timelines, linear between keys as ``puppet.render`` draws them. DragonBones (format 5.5, MIT
runtimes for Pixi, Phaser, Cocos and Unity) writes ``out/skeleton_ske.json`` with the pictures packed into
``out/skeleton_tex.png`` and ``out/skeleton_tex.json``; a ``sprite`` key is a display swap. Lottie (Bodymovin 5.7)
writes ``out/animation.json`` with every picture embedded, one image layer a part parented as the rig is, which
``lottie.render`` and lottie-web play; a ``sprite`` key there is listed in ``out/export.json`` as not carried, because a
Lottie image layer holds one picture. Motion files and face curves drive ``puppet.render`` only: bake them to curves
first.
"""
from __future__ import annotations

import base64
import io
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

OUT = Path("out")
CHANNELS = ("rot", "x", "y", "scale", "sprite")


class Absent(Exception):
    """The image does not hold what the verb needs."""


class Refusal(Exception):
    """A call that cannot be run as asked."""


class Failure(Exception):
    """The rig gave no result worth using."""


def _load(params: Mapping[str, Any]) -> tuple[dict[str, Any], dict[str, dict[str, list]]]:
    try:
        rig = json.loads(Path(str(params["rig"])).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Failure(f"{params['rig']} is not a JSON rig: {error}") from None
    parts = rig.get("parts") or []
    ids = [p.get("id") for p in parts]
    if not parts or len(set(ids)) != len(ids):
        raise Refusal("the rig has parts, each with its own id")
    for p in parts:
        if p.get("parent") is not None and p["parent"] not in ids:
            raise Refusal(f"part {p['id']} names parent {p['parent']}, which is not a part")
    keys: dict[str, dict[str, list]] = {}
    if params.get("curves"):
        for n, line in enumerate(Path(str(params["curves"])).read_text(encoding="utf-8").splitlines(), 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("part") not in ids or row.get("ch") not in CHANNELS:
                raise Refusal(f"curves line {n} names part {row.get('part')} or channel {row.get('ch')}, "
                              f"which the rig lacks (channels: {', '.join(CHANNELS)})")
            keys.setdefault(row["part"], {}).setdefault(row["ch"], []).append((int(row["f"]), row["v"]))
    for chans in keys.values():
        for ch in chans:
            chans[ch].sort()
    return rig, keys


def _ordered(parts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Parents before children."""
    done, out = set(), []
    while len(out) < len(parts):
        moved = False
        for p in parts:
            if p["id"] not in done and (p.get("parent") is None or p["parent"] in done):
                out.append(p)
                done.add(p["id"])
                moved = True
        if not moved:
            raise Refusal("the rig's parents form a loop")
    return out


def _picture(path: str):
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's
    try:
        with Image.open(path) as picture:
            return picture.convert("RGBA")
    except (OSError, ValueError) as error:
        raise Failure(f"{path} is not a picture this image reads: {error}") from None


def _length(keys: dict[str, dict[str, list]], fallback: int) -> int:
    last = [f for chans in keys.values() for ks in chans.values() for f, _ in ks]
    return max([fallback, *[f + 1 for f in last]])


def dragonbones(rig, keys, frames) -> dict[str, Any]:
    from PIL import Image  # noqa: PLC0415 - the gfx interpreter's

    parts = _ordered(rig["parts"])
    by_id = {p["id"]: p for p in parts}
    names = sorted({p["image"] for p in parts} | {s for p in parts for s in (p.get("sprites") or {}).values()})
    pictures = {n: _picture(n) for n in names}
    x = y = shelf = 0
    width = max(256, max(p.width for p in pictures.values()))
    places = {}
    for n in sorted(names, key=lambda n: -pictures[n].height):
        pw, ph = pictures[n].size
        if x + pw > width:
            x, y, shelf = 0, y + shelf + 2, 0
        places[n] = (x, y)
        x, shelf = x + pw + 2, max(shelf, ph)
    atlas = Image.new("RGBA", (width, y + shelf), (0, 0, 0, 0))
    for n, (px, py) in places.items():
        atlas.paste(pictures[n], (px, py))
    atlas.save(OUT / "skeleton_tex.png")
    tex = {"name": "skeleton", "imagePath": "skeleton_tex.png", "width": atlas.width, "height": atlas.height,
           "SubTexture": [{"name": n, "x": places[n][0], "y": places[n][1], "width": pictures[n].width,
                           "height": pictures[n].height} for n in names]}
    (OUT / "skeleton_tex.json").write_text(json.dumps(tex, indent=1) + "\n", encoding="utf-8")
    bones, slots, skin, timelines, slot_tl = [{"name": "root"}], [], [], [], []
    for p in sorted(parts, key=lambda p: p.get("z", 0)):
        displays = [p["image"], *[v for k, v in sorted((p.get("sprites") or {}).items())]]
        sw, sh = pictures[p["image"]].size
        slots.append({"name": p["id"], "parent": p["id"]})
        skin.append({"name": p["id"], "display": [{"name": d, "transform": {"x": sw / 2 - p["pivot"][0],
                                                                           "y": sh / 2 - p["pivot"][1]}}
                                                 for d in dict.fromkeys(displays)]})
    for p in parts:
        parent = by_id.get(p.get("parent"))
        ox, oy = (p["at"][0] - parent["pivot"][0], p["at"][1] - parent["pivot"][1]) if parent else tuple(p["at"])
        rot, scale = float(p.get("rot", 0)), float(p.get("scale", 1))
        bones.append({"name": p["id"], "parent": p.get("parent") or "root",
                      "transform": {"x": ox, "y": oy, "skX": rot, "skY": rot, "scX": scale, "scY": scale}})
        chans = keys.get(p["id"], {})
        tl: dict[str, Any] = {"name": p["id"]}

        def frames_of(ks, make, lead=None):
            out = []
            for i, (f, v) in enumerate(ks):
                nxt = ks[i + 1][0] if i + 1 < len(ks) else frames
                out.append({"duration": max(0, nxt - f), "tweenEasing": 0, **make(v)})
            if ks and ks[0][0] > 0:
                out.insert(0, {"duration": ks[0][0], "tweenEasing": 0, **make(ks[0][1] if lead is None else lead)})
            return out
        if "rot" in chans:
            tl["rotateFrame"] = frames_of(chans["rot"], lambda v: {"rotate": float(v)})
        if "x" in chans or "y" in chans:
            fs = sorted({f for f, _ in chans.get("x", []) + chans.get("y", [])})

            def at(ks, f):
                if not ks:
                    return 0.0
                if f <= ks[0][0]:
                    return float(ks[0][1])
                for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
                    if f0 <= f <= f1:
                        return float(v0) + (float(v1) - float(v0)) * (f - f0) / max(1, f1 - f0)
                return float(ks[-1][1])
            tl["translateFrame"] = frames_of([(f, (at(chans.get("x", []), f), at(chans.get("y", []), f))) for f in fs],
                                             lambda v: {"x": v[0], "y": v[1]})
        if "scale" in chans:
            tl["scaleFrame"] = frames_of(chans["scale"], lambda v: {"x": float(v), "y": float(v)})
        if len(tl) > 1:
            timelines.append(tl)
        if "sprite" in chans:
            order = list(dict.fromkeys([p["image"], *[v for k, v in sorted((p.get("sprites") or {}).items())]]))
            sprites = p.get("sprites") or {}
            slot_tl.append({"name": p["id"], "displayFrame": [
                {"duration": d["duration"], "value": order.index(sprites.get(d["s"], p["image"]))}
                for d in frames_of(chans["sprite"], lambda v: {"s": v}, lead="")]})  # before the first key: the rest picture
    w, h = rig.get("size", [512, 512])
    ske = {"frameRate": int(rig.get("fps", 24)), "name": "skeleton", "version": "5.5", "compatibleVersion": "5.5",
           "armature": [{"type": "Armature", "frameRate": int(rig.get("fps", 24)), "name": "armature",
                         "aabb": {"x": 0, "y": 0, "width": w, "height": h}, "bone": bones, "slot": slots,
                         "skin": [{"slot": skin}],
                         "animation": [{"duration": frames, "playTimes": 0, "name": "animation",
                                        "bone": timelines, "slot": slot_tl}],
                         "defaultActions": [{"gotoAndPlay": "animation"}]}]}
    (OUT / "skeleton_ske.json").write_text(json.dumps(ske, indent=1) + "\n", encoding="utf-8")
    return {"format": "dragonbones", "bones": len(bones) - 1, "keyed_bones": len(timelines), "frames": frames,
            "dropped": []}


def lottie(rig, keys, frames) -> dict[str, Any]:
    parts = rig["parts"]
    index = {p["id"]: i + 1 for i, p in enumerate(parts)}
    assets, layers, dropped = [], [], []
    for p in parts:
        picture = _picture(p["image"])
        buf = io.BytesIO()
        picture.save(buf, "PNG")
        assets.append({"id": f"img_{p['id']}", "w": picture.width, "h": picture.height, "e": 1, "u": "",
                       "p": "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()})
    linear = {"i": {"x": [1], "y": [1]}, "o": {"x": [0], "y": [0]}}

    def prop(rest, ks, combine):
        if not ks:
            return {"a": 0, "k": rest}
        out = [{"t": f, "s": combine(v), **linear} for f, v in ks[:-1]] + [{"t": ks[-1][0], "s": combine(ks[-1][1])}]
        return {"a": 1, "k": out}
    for p in sorted(parts, key=lambda p: -p.get("z", 0)):
        chans = keys.get(p["id"], {})
        rot, scale = float(p.get("rot", 0)), float(p.get("scale", 1)) * 100
        ax, ay = p["at"]
        if "sprite" in chans:
            dropped.append(f"{p['id']}.sprite")
        fs = sorted({f for f, _ in chans.get("x", []) + chans.get("y", [])})
        xs, ys = dict(chans.get("x", [])), dict(chans.get("y", []))
        pos_keys = [(f, (ax + float(xs.get(f, 0)), ay + float(ys.get(f, 0)))) for f in fs]
        layer = {"ddd": 0, "ind": index[p["id"]], "ty": 2, "nm": p["id"], "refId": f"img_{p['id']}", "sr": 1,
                 "ks": {"o": {"a": 0, "k": 100},
                        "r": prop(rot, chans.get("rot", []), lambda v: [rot + float(v)]),
                        "p": prop([ax, ay, 0], pos_keys, lambda v: [v[0], v[1], 0]),
                        "a": {"a": 0, "k": [p["pivot"][0], p["pivot"][1], 0]},
                        "s": prop([scale, scale, 100], chans.get("scale", []),
                                  lambda v: [scale * float(v), scale * float(v), 100])},
                 "ao": 0, "ip": 0, "op": frames, "st": 0, "bm": 0}
        if p.get("parent") is not None:
            layer["parent"] = index[p["parent"]]
        layers.append(layer)
    w, h = rig.get("size", [512, 512])
    doc = {"v": "5.7.4", "fr": int(rig.get("fps", 24)), "ip": 0, "op": frames, "w": int(w), "h": int(h),
           "nm": "puppet", "ddd": 0, "assets": assets, "layers": layers}
    (OUT / "animation.json").write_text(json.dumps(doc) + "\n", encoding="utf-8")
    return {"format": "lottie", "layers": len(layers), "frames": frames, "dropped": dropped}


def export(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    rig, keys = _load(params)
    frames = _length(keys, int(params.get("frames") or 1))
    OUT.mkdir(exist_ok=True)
    fmt = str(params.get("format") or "dragonbones")
    facts = (lottie if fmt == "lottie" else dragonbones)(rig, keys, frames)
    (OUT / "export.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return {k: facts[k] for k in ("format", "frames")}
