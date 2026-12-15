"""PDDL for a symbolic package: a world that is a graph of objects, states and relations (``env/graph.json``,
VirtualHome's form; ``robot_env.is_symbolic``) with a goal of ``edge`` and ``state`` atoms becomes ``domain.pddl`` and ``problem.pddl``, the
form symbolic household benchmarks and classical planners read. Object states and relations become predicates;
properties (CAN_OPEN, GRABBABLE) become static facts; the action vocabulary of ``env/task.json`` selects the action
schemas. A verb this module has no schema for is listed in ``notes.json`` and left out of the domain."""
from __future__ import annotations

import re
from collections.abc import Mapping
from typing import Any

from .. import robot_env
from ..protocol import RenderRefusal
from . import doc, dump, named_refusals

#: One schema a verb: parameters, precondition, effect. ``agent`` is the single agent of the problem.
ACTIONS = {
    "walk": ("(?o - item)", "(and)", "(and (near agent ?o) (forall (?x - item) (when (not (= ?x ?o)) (not (near agent ?x)))))"),
    "open": ("(?o - item)", "(and (near agent ?o) (can-open ?o) (state-closed ?o))", "(and (state-open ?o) (not (state-closed ?o)))"),
    "close": ("(?o - item)", "(and (near agent ?o) (can-open ?o) (state-open ?o))", "(and (state-closed ?o) (not (state-open ?o)))"),
    "grab": ("(?o - item)", "(and (near agent ?o) (grabbable ?o) (hand-empty agent))",
             "(and (holds agent ?o) (not (hand-empty agent)) (forall (?x - item) (and (not (on ?o ?x)) (not (inside ?o ?x)))))"),
    "putback": ("(?o - item ?s - item)", "(and (holds agent ?o) (near agent ?s) (surfaces ?s))",
                "(and (on ?o ?s) (hand-empty agent) (not (holds agent ?o)))"),
    "putin": ("(?o - item ?c - item)", "(and (holds agent ?o) (near agent ?c) (containers ?c) (state-open ?c))",
              "(and (inside ?o ?c) (hand-empty agent) (not (holds agent ?o)))"),
    "switchon": ("(?o - item)", "(and (near agent ?o) (has-switch ?o) (state-off ?o))", "(and (state-on ?o) (not (state-off ?o)))"),
    "switchoff": ("(?o - item)", "(and (near agent ?o) (has-switch ?o) (state-on ?o))", "(and (state-off ?o) (not (state-on ?o)))"),
}
#: Predicates the schemas use whether or not the graph mentions them.
BASE = {"near": 2, "holds": 2, "hand-empty": 1}


def _word(text: Any) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def _goal_atoms(goal: Any) -> list[Any]:
    node = goal.get("success") if isinstance(goal, Mapping) else None
    if isinstance(node, Mapping) and ("or" in node or "not" in node):
        raise RenderRefusal("PDDL_GOAL_UNREADABLE", "the goal must be a conjunction of edge and state atoms")
    try:
        atoms = robot_env.symbolic_atoms(node)
    except ValueError as error:
        raise RenderRefusal("PDDL_GOAL_UNREADABLE", f"hidden/success.json {error}") from None
    return atoms


@named_refusals("PDDL")
def export(files: Mapping[str, bytes]) -> dict[str, bytes]:
    graph = doc(files, "env/graph.json")
    task = doc(files, "env/task.json")
    goal = doc(files, "hidden/success.json")
    env = doc(files, "env/env.json")
    nodes = {node["id"]: node for node in graph.get("nodes", [])}
    if not nodes:
        raise RenderRefusal("EXPORT_PACKAGE_INCOMPLETE", "env/graph.json has no nodes")
    names = {key: f"{_word(node['class_name'])}-{key}" for key, node in nodes.items()}

    def obj(key: Any) -> str:
        if key not in names:
            raise RenderRefusal("PDDL_UNKNOWN_OBJECT", f"no node {key!r} in env/graph.json")
        return names[key]

    predicates = dict(BASE)
    init = ["(hand-empty agent)"]
    for key, node in sorted(nodes.items()):
        for state in node.get("states", []):
            predicates[f"state-{_word(state)}"] = 1
            init.append(f"(state-{_word(state)} {names[key]})")
        for prop in node.get("properties", []):
            name = "has-switch" if _word(prop) == "has-switch" else _word(prop)
            predicates[name] = 1
            init.append(f"({name} {names[key]})")
    for edge in graph.get("edges", []):
        relation = _word(edge["relation_type"])
        predicates[relation] = 2
        init.append(f"({relation} {obj(edge['from_id'])} {obj(edge['to_id'])})")
    goals = []
    for atom in _goal_atoms(goal):
        if atom["atom"] == "edge":
            predicates[_word(atom["relation"])] = 2
            goals.append(f"({_word(atom['relation'])} {obj(atom['a'])} {obj(atom['b'])})")
        else:
            predicates[f"state-{_word(atom['state'])}"] = 1
            goals.append(f"(state-{_word(atom['state'])} {obj(atom['a'])})")
    verbs = [str(verb) for verb in task.get("action_vocabulary", [])]
    known = [verb for verb in verbs if _word(verb).replace("-", "") in ACTIONS]
    for verb in known:
        for name in re.findall(r"\((state-[a-z-]+|can-open|grabbable|surfaces|containers|has-switch) ", " ".join(ACTIONS[_word(verb).replace("-", "")])):
            predicates.setdefault(name, 1)
        for name in re.findall(r"\((on|inside) ", " ".join(ACTIONS[_word(verb).replace("-", "")])):
            predicates.setdefault(name, 2)
    domain_name = _word(env.get("id") or "render-box-household")
    lines = [f"(define (domain {domain_name})", " (:requirements :strips :typing :equality :negative-preconditions :conditional-effects)",
             " (:types item agent - object)", " (:constants agent - agent)", " (:predicates"]  # the schemas name the agent
    for name, arity in sorted(predicates.items()):
        params = {1: "?a - object", 2: "?a - object ?b - object"}[arity]
        lines.append(f"  ({name} {params})")
    lines.append(" )")
    for verb in known:
        params, pre, effect = ACTIONS[_word(verb).replace("-", "")]
        lines += [f" (:action {_word(verb)}", f"  :parameters {params}", f"  :precondition {pre}", f"  :effect {effect})"]
    lines.append(")")
    problem = [f"(define (problem {domain_name}-problem)", f" (:domain {domain_name})", " (:objects",
               "  " + " ".join(names[key] for key in sorted(names)) + " - item)",
               " (:init", *[f"  {fact}" for fact in init], " )", " (:goal (and", *[f"  {fact}" for fact in goals], " ))", ")"]
    notes = {"instructions": task.get("instructions", []), "objects": {str(key): names[key] for key in sorted(names)},
             "verbs_without_a_schema": [verb for verb in verbs if verb not in known],
             "unverified": "action schemas are this exporter's reading of the verbs, not a benchmark's own domain file"}
    return {"domain.pddl": ("\n".join(lines) + "\n").encode(), "problem.pddl": ("\n".join(problem) + "\n").encode(),
            "notes.json": dump(notes)}
