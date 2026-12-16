"""ProcTHOR house: a package's ``env/layout.json`` as one house document in the form AI2-THOR's ``CreateHouse``
reads (rooms, walls, doors, windows, objects; y is up there). The house form places assets from AI2-THOR's own
library by id, which a layout does not hold, so each object keeps the ``asset`` the layout names or, failing that,
its category, and the notes list which ones must be given a library id. An opening that lies on no wall of its
room is refused by name."""
from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import doc, dump, named_refusals, parts


def _on(edge: tuple[tuple[float, float], tuple[float, float]], segment: list[tuple[float, float]]) -> tuple[float, float] | None:
    """Where the segment's ends lie along the edge, in metres from its start, or None when it is not on the edge."""
    (ax, ay), (bx, by) = edge
    length = math.hypot(bx - ax, by - ay)
    if length < 1e-9:
        return None
    along = []
    for x, y in segment:
        t = ((x - ax) * (bx - ax) + (y - ay) * (by - ay)) / length
        off = abs((x - ax) * (by - ay) - (y - ay) * (bx - ax)) / length
        if off > 0.02 or t < -0.02 or t > length + 0.02:
            return None
        along.append(round(min(max(t, 0.0), length), 4))
    return min(along), max(along)


@named_refusals("ProcTHOR")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<id>/house.json`` and ``<id>/notes.json``."""
    env = doc(files, "env/env.json")
    plan = parts.layout(files)
    height = plan["wall_height"]
    number = {room["id"]: index + 2 for index, room in enumerate(plan["rooms"])}  # ProcTHOR counts rooms from 2
    rooms, walls, edges = [], [], {}
    for room in plan["rooms"]:
        n, floor = number[room["id"]], room["floor"]
        rooms.append({"id": f"room|{n}", "roomType": room["type"], "children": [], "ceilings": [],
                      "floorMaterial": {"name": "floor"}, "floorPolygon": [{"x": x, "y": 0.0, "z": y} for x, y in floor]})
        for index, start in enumerate(floor):
            end = floor[(index + 1) % len(floor)]
            name = f"wall|{n}|{start[0]:.2f}|{start[1]:.2f}|{end[0]:.2f}|{end[1]:.2f}"
            edges.setdefault(room["id"], []).append((name, (start, end)))
            walls.append({"id": name, "roomId": f"room|{n}", "material": {"name": "wall"}, "polygon": [
                {"x": start[0], "y": 0.0, "z": start[1]}, {"x": end[0], "y": 0.0, "z": end[1]},
                {"x": end[0], "y": height, "z": end[1]}, {"x": start[0], "y": height, "z": start[1]}]})
    doors, windows = [], []
    for opening in plan["openings"]:
        found = []
        for side in opening["rooms"]:
            hit = next(((name, span) for name, edge in edges[side] if (span := _on(edge, opening["segment"])) is not None), None)
            if hit is None:
                raise RenderRefusal("PROCTHOR_OPENING_OFF_WALL", f"the opening {opening['id']} lies on no wall of the room {side}")
            found.append(hit)
        lo, hi = found[0][1]
        kind = opening["type"]
        row: dict[str, Any] = {
            "id": f"{kind}|{number[opening['rooms'][0]]}|{number[opening['rooms'][-1]]}|{len(doors) + len(windows)}",
            "assetId": opening["id"], "room0": f"room|{number[opening['rooms'][0]]}", "room1": f"room|{number[opening['rooms'][-1]]}",
            "wall0": found[0][0], "wall1": found[-1][0],
            "holePolygon": [{"x": lo, "y": opening["sill"], "z": 0.0}, {"x": hi, "y": opening["sill"] + opening["height"], "z": 0.0}],
            "assetPosition": {"x": (lo + hi) / 2, "y": opening["sill"] + opening["height"] / 2, "z": 0.0}}   # in the wall's frame, like the hole
        if kind == "door":
            row.update({"openable": True, "openness": 1.0})
        (doors if kind == "door" else windows).append(row)
    made: dict[str, dict[str, Any]] = {}
    for index, item in enumerate(plan["objects"]):
        x, y, z = item["position"]
        made[item["id"]] = {"id": f"{item['category']}|{number[item['room']]}|{index}", "assetId": item["asset"] or item["category"],
                            "position": {"x": x, "y": z, "z": y}, "rotation": {"x": 0.0, "y": (90.0 - item["yaw_deg"]) % 360.0, "z": 0.0},
                            "kinematic": True, "children": []}
    top = []
    for item in plan["objects"]:
        parent = made.get(item["parent"]) if item["parent"] else None
        (parent["children"] if parent is not None else top).append(made[item["id"]])
    house: dict[str, Any] = {"metadata": {"schema": "1.0.0"}, "rooms": rooms, "walls": walls, "doors": doors, "windows": windows,
                             "objects": top, "proceduralParameters": {"ceilingMaterial": {"name": "ceiling"}, "lights": []}}
    agent = plan["agent"]
    if isinstance(agent, dict) and isinstance(agent.get("position"), list):
        x, y, z = agent["position"]
        house["metadata"]["agent"] = {"position": {"x": x, "y": z, "z": y}, "horizon": 0,
                                      "rotation": {"x": 0, "y": (90.0 - float(agent.get("yaw_deg", 0.0))) % 360.0, "z": 0}, "standing": True}
    root = str(env.get("id"))
    return {f"{root}/house.json": dump(house), f"{root}/notes.json": dump({
        "rooms": len(rooms), "walls": len(walls), "doors": len(doors), "windows": len(windows), "objects": len(plan["objects"]),
        "needs_a_library_asset_id": sorted(item["id"] for item in plan["objects"] if not item["asset"])
                                    + sorted(opening["id"] for opening in plan["openings"]),
        "assumed": ["the package's z-up [x, y, z] is the house's [x, z, y]", "yaw 0 faces +x in the package and the house's rotation.y is 90 minus it",
                    "an opening's hole and asset position are measured along its first wall from that wall's first corner"],
        "room_types_procthor_does_not_know": sorted({room["roomType"] for room in rooms} - {"Kitchen", "LivingRoom", "Bedroom", "Bathroom"}),
        "not_expressed": ["materials: every floor, wall and ceiling carries a placeholder name", "lights", "the task, the reset draws and the success predicate"],
        "unverified": ["no AI2-THOR has built this house", "the fields of proceduralParameters beyond the two written"]})}
