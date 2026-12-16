"""The CARLA Leaderboard's driving score, computed from a list of recorded traffic events for one route.
It follows leaderboard/utils/statistics_manager.py (compute_route_statistics): the simulation that makes
the events needs CARLA and is not part of Render Box. Written, not run.

events.json: {"route_completed": 0..100,
              "events": [{"type": "collisions_vehicle"} | {"type": "min_speed_infractions", "percentage": 60}
                         | {"type": "outside_route_lanes", "percentage": 3.5} | ...]}"""
import json
import sys

PENALTY = {"collisions_pedestrian": 1.0, "collisions_vehicle": 0.7, "collisions_layout": 0.6, "red_light": 0.4,
           "stop_infraction": 0.25, "scenario_timeouts": 0.4, "yield_emergency_vehicle_infractions": 0.4,
           "min_speed_infractions": 0.4}


def driving_score(record):
    route, penalty, infraction_value = float(record.get("route_completed", 0.0)), 1.0, 0.0
    for e in record.get("events", []):
        kind = e["type"]
        if kind == "outside_route_lanes":
            penalty *= 1 - e["percentage"] / 100
        elif kind == "min_speed_infractions":
            infraction_value += PENALTY[kind] * (1 - e["percentage"] / 100)
        elif kind in PENALTY:
            infraction_value += PENALTY[kind]         # unverified: that the values add before the division below
    penalty *= 1 / (1 + infraction_value)
    return {"score_route": round(route, 3), "score_penalty": round(penalty, 3),
            "score_composed": round(max(route * penalty, 0.0), 3)}


if __name__ == "__main__":
    out = driving_score(json.load(open(sys.argv[1])))
    json.dump({"reward": out["score_composed"] / 100, **out}, sys.stdout)
