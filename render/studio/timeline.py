"""The cue sheet and the cut list: when each sound should happen and where the picture cuts, in frames.

Every sound in a film is born as a cue (``studio.cues.v1``) with frame in and out times, a stem and a type, so a model
that cannot hear can still check that the right thing sounds at the right moment. Cuts (``studio.cuts.v1``) come
from the edit, written by hand or read from an OpenTimelineIO JSON file. Times are frames at the sheet's ``fps``;
``frames_to_s`` turns them into seconds for measuring.
"""
from __future__ import annotations

import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from .canon import Problem, problem

CUES_SCHEMA = "studio.cues.v1"
CUTS_SCHEMA = "studio.cuts.v1"
STEMS = ("dialogue", "music", "effects", "ambience")
CUE_TYPES = ("dialogue", "music", "effect", "ambience", "silence")
SYNC = ("hard", "soft", "none")
#: The stem each cue type lives on; a silence cue may sit on any stem.
STEM_OF_TYPE = {"dialogue": "dialogue", "music": "music", "effect": "effects", "ambience": "ambience"}


class TimelineError(ValueError):
    """A cue sheet or cut list that breaks its schema; ``problems`` lists every rule it broke."""

    def __init__(self, what: str, problems: list[Problem]) -> None:
        super().__init__(f"{what}: " + "; ".join(f"{p['where']}: {p['message']}" for p in problems))
        self.problems = problems


def frames_to_s(frames: float, fps: float) -> float:
    """Frames at ``fps`` as seconds."""
    return frames / fps


def cue_span_s(cue: Mapping[str, Any], fps: float) -> tuple[float, float]:
    """A cue's ``(in, out)`` in seconds."""
    return frames_to_s(cue["in"], fps), frames_to_s(cue["out"], fps)


def _read(source: str | Path | Mapping[str, Any]) -> Any:
    """A document given inline, or read from a JSON file."""
    return source if isinstance(source, Mapping) else json.loads(Path(source).read_text())


def _whole(value: Any) -> bool:
    """True for an integer that is not a bool and not negative."""
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def _number(value: Any) -> bool:
    """True for an int or float that is not a bool."""
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _fps_problems(doc: Mapping[str, Any]) -> list[Problem]:
    """Problems of a document's ``fps``."""
    return [] if _number(doc.get("fps")) and doc["fps"] > 0 else [problem("fps", "fps is a number above 0", "fps")]


def _cue_problems(cue: Any, where: str) -> list[Problem]:
    """Problems of one cue."""
    if not isinstance(cue, Mapping):
        return [problem("cue", "a cue is an object", where)]
    found: list[Problem] = []
    if not isinstance(cue.get("id"), str) or not cue["id"]:
        found.append(problem("cue", "id is a non-empty string", f"{where}.id"))
    if cue.get("stem") not in STEMS:
        found.append(problem("cue", f"stem is one of {STEMS}", f"{where}.stem"))
    kind = cue.get("type")
    if kind not in CUE_TYPES:
        found.append(problem("cue", f"type is one of {CUE_TYPES}", f"{where}.type"))
    elif kind in STEM_OF_TYPE and cue.get("stem") in STEMS and cue["stem"] != STEM_OF_TYPE[kind]:
        found.append(problem("cue_stem", f"a {kind} cue lives on the {STEM_OF_TYPE[kind]} stem", f"{where}.stem"))
    if not (_whole(cue.get("in")) and _whole(cue.get("out")) and cue["in"] < cue["out"]):
        found.append(problem("cue_span", "in and out are frames with in < out", where))
    if "level_lufs" in cue and not _number(cue["level_lufs"]):
        found.append(problem("cue", "level_lufs is a number", f"{where}.level_lufs"))
    if "sync" in cue and cue["sync"] not in SYNC:
        found.append(problem("cue", f"sync is one of {SYNC}", f"{where}.sync"))
    if "picture_frame" in cue and not (_whole(cue["picture_frame"]) and _whole(cue.get("in"))
                                       and _whole(cue.get("out")) and cue["in"] <= cue["picture_frame"] <= cue["out"]):
        found.append(problem("cue_sync", "picture_frame is a frame inside the cue", f"{where}.picture_frame"))
    floor = cue.get("floor_dbfs")
    if floor is not None and not (isinstance(floor, list) and len(floor) == 2 and all(map(_number, floor))
                                  and floor[0] < floor[1]):
        found.append(problem("cue", "floor_dbfs is [low, high] in dBFS", f"{where}.floor_dbfs"))
    for key in ("line", "speaker", "scene"):
        if key in cue and not isinstance(cue[key], str):
            found.append(problem("cue", f"{key} is a string", f"{where}.{key}"))
    exempt = cue.get("exempt", [])
    if not isinstance(exempt, list) or not all(isinstance(e, Mapping) and isinstance(e.get("check"), str)
                                               and isinstance(e.get("reason"), str) and e["reason"] for e in exempt):
        found.append(problem("cue_exempt", "exempt is a list of {check, reason} with a reason", f"{where}.exempt"))
    return found


def validate_cues(doc: Any) -> list[Problem]:
    """Problems of a ``studio.cues.v1`` cue sheet (empty when it is sound)."""
    if not isinstance(doc, Mapping):
        return [problem("cues", "a cue sheet is an object", "")]
    found = [] if doc.get("schema") == CUES_SCHEMA else [problem("schema", f"schema is {CUES_SCHEMA}", "schema")]
    found += _fps_problems(doc)
    if not isinstance(doc.get("music_from_score", False), bool):
        found.append(problem("cues", "music_from_score is true or false", "music_from_score"))
    cues = doc.get("cues")
    if not isinstance(cues, list):
        return [*found, problem("cues", "cues is a list", "cues")]
    for i, cue in enumerate(cues):
        found += _cue_problems(cue, f"cues[{i}]")
    ids = [c.get("id") for c in cues if isinstance(c, Mapping)]
    if len(ids) != len(set(ids)):
        found.append(problem("cue_id", "cue ids are unique", "cues"))
    return found


def validate_cuts(doc: Any) -> list[Problem]:
    """Problems of a ``studio.cuts.v1`` cut list: cuts strictly increasing inside the film."""
    if not isinstance(doc, Mapping):
        return [problem("cuts", "a cut list is an object", "")]
    found = [] if doc.get("schema") == CUTS_SCHEMA else [problem("schema", f"schema is {CUTS_SCHEMA}", "schema")]
    found += _fps_problems(doc)
    if not _whole(doc.get("frames")) or doc["frames"] == 0:
        found.append(problem("cuts", "frames is the film's length in frames", "frames"))
    cuts = doc.get("cuts")
    if not isinstance(cuts, list):
        return [*found, problem("cuts", "cuts is a list", "cuts")]
    last, end = 0, doc["frames"] if _whole(doc.get("frames")) else float("inf")
    for i, cut in enumerate(cuts):
        where = f"cuts[{i}]"
        if not isinstance(cut, Mapping) or not _whole(cut.get("frame")):
            found.append(problem("cut", "a cut is {frame, hard_audio?, scene?}", where))
            continue
        if not last < cut["frame"] < end:
            found.append(problem("cut_order", "cuts increase and fall inside the film", f"{where}.frame"))
        if not isinstance(cut.get("hard_audio", False), bool):
            found.append(problem("cut", "hard_audio is true or false", f"{where}.hard_audio"))
        last = cut["frame"]
    return found


def load_cues(source: str | Path | Mapping[str, Any]) -> dict[str, Any]:
    """A cue sheet from a JSON file or inline document, refused with every problem when it breaks the schema."""
    doc = _read(source)
    found = validate_cues(doc)
    if found:
        raise TimelineError("cue sheet", found)
    return dict(doc)


def load_cuts(source: str | Path | Mapping[str, Any]) -> dict[str, Any]:
    """A cut list from a JSON file or inline document. A file holding OpenTimelineIO JSON (``OTIO_SCHEMA``) is read
    through ``cuts_from_otio`` at the ``fps`` its own clips use."""
    doc = _read(source)
    if isinstance(doc, Mapping) and "OTIO_SCHEMA" in doc:
        doc = cuts_from_otio(doc, _otio_rate(doc))
    found = validate_cuts(doc)
    if found:
        raise TimelineError("cut list", found)
    return dict(doc)


# -- OpenTimelineIO --------------------------------------------------------------------------------------------------

def _video_track(otio: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    """The items of the first video track: the main picture of the edit."""
    stack = otio.get("tracks") or {}
    for track in stack.get("children") or []:
        if str(track.get("kind", "Video")).lower() == "video":
            return list(track.get("children") or [])
    raise TimelineError("OTIO timeline", [problem("otio", "the timeline has no video track", "tracks")])


def _item_range(item: Mapping[str, Any]) -> Mapping[str, Any] | None:
    """An item's used range: its ``source_range``, else its media's ``available_range``."""
    return item.get("source_range") or (item.get("media_reference") or {}).get("available_range")


def _otio_rate(otio: Mapping[str, Any]) -> float:
    """The frame rate of the first timed item in the video track (24 when none says)."""
    for item in _video_track(otio):
        span = _item_range(item)
        if span:
            return float(span["duration"]["rate"])
    return 24.0


def cuts_from_otio(otio: Mapping[str, Any], fps: float) -> dict[str, Any]:
    """A ``studio.cuts.v1`` cut list from OpenTimelineIO JSON: a cut at every boundary between items (clips and
    gaps) of the first video track, each duration converted to frames at ``fps``.

    Transitions overlap their neighbours rather than taking time on the track, so they add no length; the boundary
    under a dissolve is still listed as a cut. A clip's ``metadata.scene`` is kept on the cut that starts it."""
    frames, cuts = 0, []
    for item in _video_track(otio):
        if str(item.get("OTIO_SCHEMA", "")).startswith("Transition"):
            continue
        span = _item_range(item)
        if not span:
            raise TimelineError("OTIO timeline", [problem("otio", "every clip and gap has a range", "tracks")])
        length = round(float(span["duration"]["value"]) / float(span["duration"]["rate"]) * fps)
        if frames > 0 and length > 0:
            cut: dict[str, Any] = {"frame": frames}
            scene = (item.get("metadata") or {}).get("scene")
            if isinstance(scene, str):
                cut["scene"] = scene
            cuts.append(cut)
        frames += length
    return {"schema": CUTS_SCHEMA, "fps": fps, "frames": frames, "cuts": cuts}
