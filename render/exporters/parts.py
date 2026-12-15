"""Two optional package parts and their readers. ``env/layout.json`` (``render.layout.v1``) is a building's plan:
rooms as floor polygons, openings on their walls, objects placed in rooms. ``env/roads.json`` (``render.roads.v1``)
is a road network with its actors: roads as centre lines with lanes, or the name of a map another simulator holds,
and actors placed by world pose or by road, lane and distance. Lengths are metres, z is up, yaw 0 faces +x and
turns towards +y. A document that is not of the form is refused by name."""
from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from ..protocol import RenderRefusal
from . import doc

LAYOUT, ROADS = "env/layout.json", "env/roads.json"


def _points(value: Any, least: int, where: str, code: str) -> list[tuple[float, float]]:
    if not isinstance(value, list) or len(value) < least or not all(
            isinstance(point, list) and len(point) == 2 and all(isinstance(n, (int, float)) for n in point) for point in value):
        raise RenderRefusal(code, f"{where} is a list of at least {least} [x, y] points")
    return [(float(x), float(y)) for x, y in value]


def layout(files: Mapping[str, bytes]) -> dict[str, Any]:
    """The checked layout: ``rooms`` (id, type, floor), ``openings`` (id, type, rooms, segment, height, sill),
    ``objects`` (id, category, room, position, yaw_deg, optional asset and parent), ``wall_height``."""
    part = doc(files, LAYOUT)
    if not isinstance(part, dict) or part.get("kind") != "render.layout.v1" or not isinstance(part.get("rooms"), list) or not part["rooms"]:
        raise RenderRefusal("LAYOUT_PART", f"{LAYOUT} is a render.layout.v1 with at least one room")
    rooms: dict[str, Any] = {}
    for index, room in enumerate(part["rooms"]):
        where = f"{LAYOUT} rooms[{index}]"
        if not isinstance(room.get("id"), str) or room["id"] in rooms:
            raise RenderRefusal("LAYOUT_PART", f"{where} needs an id no other room has")
        rooms[room["id"]] = {"id": room["id"], "type": str(room.get("type", "Room")), "floor": _points(room.get("floor"), 3, where + ".floor", "LAYOUT_PART")}
    openings = []
    for index, opening in enumerate(part.get("openings", [])):
        where = f"{LAYOUT} openings[{index}]"
        sides = opening.get("rooms")
        if opening.get("type") not in ("door", "window") or not isinstance(sides, list) or not 1 <= len(sides) <= 2 or any(s not in rooms for s in sides):
            raise RenderRefusal("LAYOUT_PART", f"{where} is a door or a window on one or two of the rooms")
        openings.append({"id": str(opening.get("id", f"opening{index}")), "type": opening["type"], "rooms": list(sides),
                         "segment": _points(opening.get("segment"), 2, where + ".segment", "LAYOUT_PART")[:2],
                         "height": float(opening.get("height", 2.0)), "sill": float(opening.get("sill", 0.0))})
    objects = []
    for index, item in enumerate(part.get("objects", [])):
        where = f"{LAYOUT} objects[{index}]"
        position = item.get("position")
        if item.get("room") not in rooms or not isinstance(position, list) or len(position) != 3:
            raise RenderRefusal("LAYOUT_PART", f"{where} names one of the rooms and a position [x, y, z]")
        objects.append({"id": str(item.get("id", f"object{index}")), "category": str(item.get("category", "Object")), "room": item["room"],
                        "position": [float(n) for n in position], "yaw_deg": float(item.get("yaw_deg", 0.0)),
                        "asset": item.get("asset"), "parent": item.get("parent")})
    return {"rooms": list(rooms.values()), "openings": openings, "objects": objects,
            "wall_height": float(part.get("wall_height", 2.7)), "agent": part.get("agent")}


def roads(files: Mapping[str, bytes]) -> dict[str, Any]:
    """The checked road network: ``map`` (a named map held elsewhere) or ``roads`` (id, centre, lanes,
    lanes_opposite, lane_width), and ``actors`` (id, type, ego, then ``position`` [x, y, yaw_deg] or road, lane
    and s; speed; route as [x, y] or [x, y, z] waypoints)."""
    part = doc(files, ROADS)
    if not isinstance(part, dict) or part.get("kind") != "render.roads.v1":
        raise RenderRefusal("ROADS_PART", f"{ROADS} is a render.roads.v1")
    held: dict[str, Any] = {}
    for index, road in enumerate(part.get("roads", [])):
        where = f"{ROADS} roads[{index}]"
        lanes = road.get("lanes", 1)
        if not isinstance(road.get("id"), str) or road["id"] in held or not isinstance(lanes, int) or lanes < 1:
            raise RenderRefusal("ROADS_PART", f"{where} needs its own id and a whole number of lanes")
        held[road["id"]] = {"id": road["id"], "centre": _points(road.get("centre"), 2, where + ".centre", "ROADS_PART"), "lanes": lanes,
                            "lanes_opposite": int(road.get("lanes_opposite", 0)), "lane_width": float(road.get("lane_width", 3.5))}
    if bool(held) == bool(part.get("map")):
        raise RenderRefusal("ROADS_PART", f"{ROADS} holds either roads or the name of a map, not both and not neither")
    actors = []
    for index, actor in enumerate(part.get("actors", [])):
        where = f"{ROADS} actors[{index}]"
        on_road = (actor.get("road") in held and isinstance(actor.get("lane"), int) and not isinstance(actor.get("lane"), bool)
                   and -held[actor["road"]]["lanes_opposite"] <= actor["lane"] < held[actor["road"]]["lanes"])
        pose = actor.get("position")
        if not on_road and not (isinstance(pose, list) and len(pose) == 3):
            raise RenderRefusal("ROADS_PART", f"{where} stands at position [x, y, yaw_deg] or on a lane of one of the roads: lanes count from 0 beside the centre line, "
                                              "and -1, -2 are the lanes of the opposite direction")
        route = actor.get("route", [])
        if not isinstance(route, list) or not all(isinstance(p, list) and len(p) in (2, 3) for p in route):
            raise RenderRefusal("ROADS_PART", f"{where}.route is a list of [x, y] or [x, y, z] waypoints")
        actors.append({"id": str(actor.get("id", f"actor{index}")), "type": str(actor.get("type", "car")), "ego": bool(actor.get("ego")),
                       "position": [float(n) for n in pose] if not on_road else None,
                       "road": actor.get("road") if on_road else None, "lane": actor.get("lane") if on_road else None,
                       "s": float(actor.get("s", 0.0)), "speed": float(actor.get("speed", 0.0)),
                       "route": [[float(n) for n in point] for point in route]})
    if sum(actor["ego"] for actor in actors) != 1:
        raise RenderRefusal("ROADS_PART", f"{ROADS} names exactly one ego actor")
    return {"map": part.get("map"), "roads": list(held.values()), "actors": actors}
