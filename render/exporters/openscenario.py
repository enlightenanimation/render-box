"""OpenSCENARIO text: a package's ``env/roads.json`` as one scenario file (``.xosc``, OpenSCENARIO 1.0) and, when the
package draws its own roads, the OpenDRIVE network it names (``.xodr``, straight pieces along each centre line).
A package that names a map held elsewhere (a CARLA town) gets the scenario alone, pointing at that map. The
scenario places every actor, gives its starting speed and assigns its route; its one story is empty, as the 1.0
schema needs a story, so it carries no manoeuvres, triggers or end conditions, which the package's task and predicate hold in forms OpenSCENARIO does not read."""
from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any
from xml.etree import ElementTree as ET

from . import doc, dump, module_name, named_refusals, parts

WALKERS = {"pedestrian": "pedestrian", "wheelchair": "wheelchair", "animal": "animal"}
CATEGORY = {"car": "car", "truck": "truck", "bus": "bus", "van": "van", "bicycle": "bicycle", "motorbike": "motorbike"}


def _text(root: ET.Element) -> bytes:
    ET.indent(root, space=" ")
    return b'<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(root, encoding="utf-8") + b"\n"


def _n(value: float) -> str:
    return repr(round(float(value), 6))


def _network(name: str, roads: list[dict[str, Any]]) -> bytes:
    root = ET.Element("OpenDRIVE")
    ET.SubElement(root, "header", revMajor="1", revMinor="4", name=name)
    for index, road in enumerate(roads):
        centre = road["centre"]
        pieces = [(a, b, math.hypot(b[0] - a[0], b[1] - a[1])) for a, b in zip(centre, centre[1:])]
        node = ET.SubElement(root, "road", name=road["id"], length=_n(sum(piece[2] for piece in pieces)), id=str(index + 1), junction="-1")
        plan, s = ET.SubElement(node, "planView"), 0.0
        for a, b, length in pieces:
            ET.SubElement(ET.SubElement(plan, "geometry", s=_n(s), x=_n(a[0]), y=_n(a[1]), hdg=_n(math.atan2(b[1] - a[1], b[0] - a[0])),
                                        length=_n(length)), "line")
            s += length
        section = ET.SubElement(ET.SubElement(node, "lanes"), "laneSection", s="0.0")
        for side, count, sign in (("left", road["lanes_opposite"], 1), ("center", 0, 0), ("right", road["lanes"], -1)):
            if side == "center":
                ET.SubElement(ET.SubElement(section, side), "lane", id="0", type="none", level="false")
                continue
            if count:
                group = ET.SubElement(section, side)
                for lane in (range(count, 0, -1) if sign > 0 else range(1, count + 1)):
                    ET.SubElement(ET.SubElement(group, "lane", id=str(sign * lane), type="driving", level="false"),
                                  "width", sOffset="0.0", a=_n(road["lane_width"]), b="0.0", c="0.0", d="0.0")
    return _text(root)


@named_refusals("OpenSCENARIO")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """``{path: bytes}`` of ``<name>/<name>.xosc``, ``<name>/<name>.xodr`` when the package draws its roads, and notes."""
    env = doc(files, "env/env.json")
    net = parts.roads(files)
    name = module_name(env.get("id"))
    ids = {road["id"]: str(index + 1) for index, road in enumerate(net["roads"])}
    root = ET.Element("OpenSCENARIO")
    ET.SubElement(root, "FileHeader", revMajor="1", revMinor="0", date="1970-01-01T00:00:00", description=str(env.get("id")), author="render.robot_env.v1 package")
    ET.SubElement(root, "ParameterDeclarations")
    ET.SubElement(root, "CatalogLocations")
    ET.SubElement(ET.SubElement(root, "RoadNetwork"), "LogicFile", filepath=str(net["map"]) if net["map"] else f"{name}.xodr")
    entities = ET.SubElement(root, "Entities")
    board = ET.SubElement(root, "Storyboard")
    actions = ET.SubElement(ET.SubElement(board, "Init"), "Actions")
    for actor in net["actors"]:
        who = "hero" if actor["ego"] else actor["id"]
        if actor["type"] in WALKERS:   # a Pedestrian is its own entity: a box and properties, no axles
            walker = ET.SubElement(ET.SubElement(entities, "ScenarioObject", name=who), "Pedestrian", name=actor["type"], model=actor["type"],
                                   mass="80.0", pedestrianCategory=WALKERS[actor["type"]])
            ET.SubElement(walker, "ParameterDeclarations")
            box = ET.SubElement(walker, "BoundingBox")
            ET.SubElement(box, "Center", x="0.0", y="0.0", z="0.9")
            ET.SubElement(box, "Dimensions", width="0.5", length="0.5", height="1.8")
            ET.SubElement(walker, "Properties")
        else:
            vehicle = ET.SubElement(ET.SubElement(entities, "ScenarioObject", name=who), "Vehicle", name=actor["type"],
                                    vehicleCategory=CATEGORY.get(actor["type"], "car"))
            ET.SubElement(vehicle, "ParameterDeclarations")
            ET.SubElement(vehicle, "Performance", maxSpeed="69.444", maxAcceleration="200", maxDeceleration="10.0")
            box = ET.SubElement(vehicle, "BoundingBox")
            ET.SubElement(box, "Center", x="1.5", y="0.0", z="0.9")
            ET.SubElement(box, "Dimensions", width="2.1", length="4.5", height="1.8")
            axles = ET.SubElement(vehicle, "Axles")
            ET.SubElement(axles, "FrontAxle", maxSteering="0.5", wheelDiameter="0.6", trackWidth="1.8", positionX="3.1", positionZ="0.3")
            ET.SubElement(axles, "RearAxle", maxSteering="0.0", wheelDiameter="0.6", trackWidth="1.8", positionX="0.0", positionZ="0.3")
            ET.SubElement(ET.SubElement(vehicle, "Properties"), "Property", name="type", value="ego_vehicle" if actor["ego"] else "simulation")
        private = ET.SubElement(actions, "Private", entityRef=who)
        place = ET.SubElement(ET.SubElement(ET.SubElement(ET.SubElement(private, "PrivateAction"), "TeleportAction"), "Position"),
                              "LanePosition" if actor["road"] else "WorldPosition")
        if actor["road"]:
            place.attrib.update(roadId=ids[actor["road"]], laneId=str(-(actor["lane"] + 1) if actor["lane"] >= 0 else -actor["lane"]), offset="0.0", s=_n(actor["s"]))
        else:
            x, y, yaw = actor["position"]
            place.attrib.update(x=_n(x), y=_n(y), z="0.0", h=_n(math.radians(yaw)))
        speed = ET.SubElement(ET.SubElement(ET.SubElement(private, "PrivateAction"), "LongitudinalAction"), "SpeedAction")
        ET.SubElement(speed, "SpeedActionDynamics", dynamicsShape="step", value="0.0", dynamicsDimension="time")
        ET.SubElement(ET.SubElement(speed, "SpeedActionTarget"), "AbsoluteTargetSpeed", value=_n(actor["speed"]))
        if actor["route"]:
            route = ET.SubElement(ET.SubElement(ET.SubElement(ET.SubElement(private, "PrivateAction"), "RoutingAction"), "AssignRouteAction"),
                                  "Route", name=f"{who}_route", closed="false")
            if len(actor["route"]) == 1:   # a Route holds two waypoints or more: the first is where the actor starts
                ET.SubElement(ET.SubElement(ET.SubElement(route, "Waypoint", routeStrategy="shortest"), "Position"), place.tag, dict(place.attrib))
            for point in actor["route"]:
                ET.SubElement(ET.SubElement(ET.SubElement(route, "Waypoint", routeStrategy="shortest"), "Position"), "WorldPosition",
                              x=_n(point[0]), y=_n(point[1]), z=_n(point[2] if len(point) == 3 else 0.0))
    act = ET.SubElement(ET.SubElement(board, "Story", name="story"), "Act", name="act")  # the 1.0 schema needs one story, here empty
    ET.SubElement(ET.SubElement(act, "ManeuverGroup", maximumExecutionCount="1", name="group"), "Actors", selectTriggeringEntities="false")
    ET.SubElement(act, "StartTrigger")
    ET.SubElement(board, "StopTrigger")
    out = {f"{name}/{name}.xosc": _text(root)}
    if net["roads"]:
        out[f"{name}/{name}.xodr"] = _network(name, net["roads"])
    out[f"{name}/notes.json"] = dump({
        "actors": len(net["actors"]), "roads": len(net["roads"]), "road_ids": ids, "map": net["map"],
        "assumed": ["lane 0 is the lane beside the centre line, OpenDRIVE lane -1; lane -1 is the first lane of the opposite direction, OpenDRIVE lane 1",
                    "every vehicle has one passenger-car box and axle set; a pedestrian, wheelchair or animal is a Pedestrian of 80 kg",
                    "a route of one waypoint starts at the actor's own start, because a Route holds two or more",
                    "a named map is loaded by the simulator that holds it: the file path is that name"],
        "not_expressed": ["manoeuvres, triggers and end conditions", "weather and time of day", "the reset draws and the success predicate",
                          "curved pieces: a centre line is written as straight pieces between its points",
                          "junctions: roads that cross are not joined, so no route passes from one to the other"],
        "checked_against": "the OpenSCENARIO 1.0 and OpenDRIVE 1.4 schemas, read as text: element names, required attributes and counts",
        "unverified": ["no OpenSCENARIO player (esmini, CARLA's scenario runner) has read these files"]})
    return out
