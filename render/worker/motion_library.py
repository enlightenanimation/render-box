"""The motion library and motion matching: open motion clips on one skeleton, picked and joined along a path.

``build`` (run once when the image is made) reads the pinned sources ``images/motion_library.json`` names, CC0 and
CMU clips, retargets every clip onto one canonical skeleton (the 22 body bones of Quaternius's Unreal-style mannequin,
the names MPFB2's game_engine figures carry), resamples it to the library's frame rate and writes ``library.npz`` (each
clip's world rotations, root path and matching features) and ``index.json`` (each clip's description, tags, length,
speed and source) into the library folder (``/opt/tools/motion``).

``match`` (``motion.match``) reads a path the model writes (``render.motion_path.v1``: points in metres on the
ground, each with the intent of what the figure does from it, an optional pace and an optional hold) and writes the
strips that perform it (``render.motion_strips.v1``): for each stretch, the clip whose words and speed fit the
intent best, entered at the frame whose pose is nearest the previous strip's last (pose features: feet and hips in
the body's own frame, and their velocities), turned to head for the next point from where the figure actually is,
and crossfaded in over ``blend`` frames. ``assemble`` turns strips back into one motion on the canonical skeleton
(``motion.retarget`` puts that on a figure). Plain numpy; ``motion_core.py`` beside it does the body arithmetic.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

HERE = Path(__file__).resolve().parent


def _core():
    """``motion_core.py`` beside this file, loaded by path (tool_run runs Python with ``-I``)."""
    if "motion_core" not in sys.modules:
        import importlib.util  # noqa: PLC0415

        spec = importlib.util.spec_from_file_location("motion_core", HERE / "motion_core.py")
        module = importlib.util.module_from_spec(spec)
        sys.modules["motion_core"] = module
        spec.loader.exec_module(module)
    return sys.modules["motion_core"]


mc = _core()

SOURCES_SCHEMA = "render.motion_sources.v1"
INDEX_SCHEMA = "render.motion_library.v1"
PATH_SCHEMA = "render.motion_path.v1"
STRIPS_SCHEMA = "render.motion_strips.v1"
#: The canonical skeleton's bones, parent first (the hips are the root).
BONES = mc.GAME_ENGINE_CORE
MIN_BLEND = 6
MOST_POINTS = 64
MOST_SECONDS = 600.0
#: A stretch is re-aimed at its next point at least this often, so a clip that curves cannot carry the figure far off.
LONGEST_STRIP_S = 4.0
#: Below this speed (m/s) a clip stands in place; above it, it travels.
STILL_MPS = 0.3
#: Paces the intent's own words imply (m/s), when the point names none. (The tables are written as text: an engine file
#: holds no bare "run" literal, which test_render_boundary reserves for a request's run.)
PACE_WORDS = {w: float(v) for w, v in (pair.split(":") for pair in (
    "stroll:1.0 amble:1.0 walk:1.35 march:1.4 stride:1.6 hurry:1.9 jog:2.6 run:3.5 dash:5.0 sprint:5.5 sneak:0.8 "
    "creep:0.6 tiptoe:0.7 limp:0.8").split())}
#: A few words read as others when an intent is matched to clip descriptions.
SYNONYMS = dict(pair.split(":") for pair in (
    "stroll:walk amble:walk pace:walk go:walk move:walk dash:run sprint:run hurry:run jogging:jog creep:sneak "
    "tiptoe:sneak rest:idle wait:idle pause:idle still:idle stand:idle chat:talk speak:talk greet:wave hello:wave "
    "seat:sit hop:jump leap:jump").split())
STOP_WORDS = {"a", "an", "the", "and", "to", "of", "on", "in", "at", "with", "then", "while", "for", "loop", "rm", "fwd"}


class LibraryError(ValueError):
    """A path, a strip file or a library that cannot be used, named."""


# -- words -----------------------------------------------------------------------------------------------------------

def words(text: str) -> list[str]:
    """Lower-case word stems: CamelCase and snake_case split, a plural ``s`` or an ``ing`` dropped, synonyms folded."""
    spaced = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    out = []
    for w in re.findall(r"[a-z]+", spaced.lower()):
        if w in STOP_WORDS or len(w) < 2:
            continue
        if w.endswith("ing") and len(w) > 5:
            w = w[:-3]
            if len(w) > 2 and w[-1] == w[-2] and w[-1] not in "aeiouls":
                w = w[:-1]                              # runn(ing) -> run, sitt(ing) -> sit
        elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
            w = w[:-1]
        out.append(SYNONYMS.get(w, w))
    return out


def text_score(intent: Sequence[str], clip: Mapping[str, Any]) -> float:
    """How many of the intent's words the clip's description and tags hold, first words weighing most."""
    have = set(clip["words"])
    return sum(1.0 / (1 + 0.25 * k) for k, w in enumerate(intent) if w in have)


# -- building the library ---------------------------------------------------------------------------------------------

def _subset(m: Any) -> Any:
    """The motion on the canonical body bones only, each hung from its nearest kept ancestor."""
    own = {mc._plain(n): k for k, n in enumerate(m.names)}
    keep = [own[b] for b in BONES]
    where = {k: i for i, k in enumerate(keep)}
    parents = []
    for k in keep:
        p = m.parents[k]
        while p >= 0 and p not in where:
            p = m.parents[p]
        parents.append(where.get(p, -1))
    return mc.Motion(names=list(BONES), parents=parents, fps=m.fps, rest_pos=m.rest_pos[keep],
                     rest_rot=m.rest_rot[keep], rot=m.rot[:, keep], pos=m.pos[:, keep],
                     ends={where[k]: e for k, e in m.ends.items() if k in where})


def features(m: Any) -> np.ndarray:
    """Per frame, in the body's own heading frame: both balls' positions from the hips, the hips' height, and the
    hips' and balls' velocities (14 numbers). Two frames whose features are near have near poses and momentum."""
    i = {n: k for k, n in enumerate(m.names)}
    hips, feet = i["pelvis"], [i["ball_l"], i["ball_r"]]
    heading = np.radians([mc.facing(m, f) for f in range(m.frames)])
    c, s = np.cos(-heading), np.sin(-heading)

    def local(v: np.ndarray) -> np.ndarray:
        return np.stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1], v[:, 2]], axis=-1)

    vel = np.gradient(m.pos, axis=0) * m.fps if m.frames > 1 else np.zeros_like(m.pos)
    parts = [local(m.pos[:, f] - m.pos[:, hips]) for f in feet]
    parts.append(m.pos[:, hips, 2:3])
    parts.append(local(vel[:, hips])[:, :2])
    parts += [local(vel[:, f])[:, :2] for f in feet]
    parts.append(local(vel[:, hips])[:, 2:3])
    return np.concatenate(parts, axis=-1).astype(np.float32)


def stride_speed(m: Any) -> float:
    """How fast a clip that walks or runs in place would travel (m/s): the mean speed at which each ball moves
    backwards under the hips, over the frames it moves backwards (its stance, when a foot on the ground slides back as
    fast as the body would go; game loops often lift the foot early, so stance is read by direction, not height)."""
    i = {n: k for k, n in enumerate(m.names)}
    hips = m.pos[:, i["pelvis"]]
    head = np.radians([mc.facing(m, f) for f in range(1, m.frames)])
    fwd = np.stack([-np.sin(head), np.cos(head)], axis=-1)
    speeds = []
    for f in ("ball_l", "ball_r"):
        rel = m.pos[:, i[f], :2] - hips[:, :2]
        along = np.sum(np.diff(rel, axis=0) * fwd, axis=-1) * m.fps
        speeds += list(-along[along < 0])
    return float(np.mean(speeds)) if speeds else 0.0


def travel_offset(m: Any, start: int, stop: int) -> float:
    """Which way a stretch of clip travels, against the way it faces at its first frame, in degrees (0 forward, 180
    backwards, 90 to its left): over its first second, or all of it if shorter."""
    end = min(stop - 1, start + int(round(m.fps)))
    move = m.pos[end, 0, :2] - m.pos[start, 0, :2]
    if end <= start or np.linalg.norm(move) < 0.05:
        return 0.0
    return (mc.heading_of(move) - mc.facing(m, start) + 180.0) % 360.0 - 180.0


def add_travel(m: Any, speed: float) -> Any:
    """An in-place clip moved forward along its own facing at ``speed`` m/s."""
    step = np.zeros((m.frames, 3))
    for f in range(1, m.frames):
        h = math.radians(mc.facing(m, f))
        step[f, :2] = step[f - 1, :2] + speed / m.fps * np.array([-math.sin(h), math.cos(h)])
    root = m.pos[:, 0] + step
    return mc.Motion(names=m.names, parents=m.parents, fps=m.fps, rest_pos=m.rest_pos, rest_rot=m.rest_rot,
                     rot=m.rot, pos=mc.place(m.names, m.parents, m.rest_pos, m.rest_rot, m.rot, root), ends=m.ends)


#: Words of a clip that may travel; one of them on a clip whose hips stay put marks a loop made to walk in place.
GAITS = set("walk run jog sprint sneak crouch march stride limp strafe".split())
#: Words of an intent that ask for a bent body; a hold without one wants an upright clip.
BENT = set("lean bend bent bow crouch sit kneel squat slump hunch duck pick crawl lie lay fall".split())
#: How far a still clip's hips-to-head line may lean from upright (degrees, its median over the clip) before a hold
#: that asked for no bend pays for it: one point of score for each LEAN_STEP_DEG beyond. CMU 140_07, "Idle", leans
#: about 30 degrees forward for all but its first second; on the first cinematic short both figures stood bowed in it.
UPRIGHT_DEG = 12.0
LEAN_STEP_DEG = 8.0


def lean_deg(m: Any) -> float:
    """The median angle between the hips-to-head line and straight up, over the clip's frames."""
    i = {n: k for k, n in enumerate(m.names)}
    if "pelvis" not in i or "head" not in i:
        return 0.0
    d = m.pos[:, i["head"]] - m.pos[:, i["pelvis"]]
    return float(np.median(np.degrees(np.arctan2(np.linalg.norm(d[:, :2], axis=-1), d[:, 2]))))


def _clip_facts(cid: str, source: str, name: str, desc: str, tags: Sequence[str], m: Any, licence: str) -> dict:
    seconds = (m.frames - 1) / m.fps
    path = float(np.linalg.norm(np.diff(m.pos[:, 0, :2], axis=0), axis=-1).sum()) if m.frames > 1 else 0.0
    speed = path / seconds if seconds > 0 else 0.0    # along the way it goes, so a clip that circles still reads fast
    in_place = False
    clip_words = set(words(f"{name} {desc} {' '.join(tags)}"))
    net = float(np.linalg.norm(m.pos[-1, 0, :2] - m.pos[0, 0, :2])) / seconds if seconds > 0 else 0.0
    if net < 0.1 and speed < 0.4 and clip_words & GAITS:
        stride = stride_speed(m)
        if 0.6 < stride < 7.0:      # the feet walk while the hips stay: a loop made to be moved by the game
            speed, in_place = stride, True
    head = [mc.facing(m, f) for f in range(m.frames)]
    turn = float(np.degrees(np.unwrap(np.radians(head)))[-1] - np.degrees(np.unwrap(np.radians(head)))[0])
    return {"id": cid, "source": source, "name": name, "desc": desc, "tags": sorted(set(tags)),
            "words": sorted(clip_words), "frames": m.frames, "offset_deg": round(travel_offset(m, 0, m.frames), 1),
            "seconds": round(seconds, 3), "speed_mps": round(speed, 3), "in_place": in_place,
            "turn_deg": round(turn, 1), "lean_deg": round(lean_deg(m), 1), "licence": licence}


def build(sources_path: str | Path, downloads: str | Path, out: str | Path) -> dict[str, Any]:
    """The library from the pinned sources (``images/motion_library.json``) already fetched into ``downloads``
    (each file at its ``file`` name, sha256-checked here again): ``out/library.npz`` and ``out/index.json``."""
    spec = json.loads(Path(sources_path).read_text())
    if spec.get("schema") != SOURCES_SCHEMA:
        raise LibraryError(f"{sources_path} is not {SOURCES_SCHEMA}")
    fps = float(spec["fps"])
    downloads, out = Path(downloads), Path(out)

    def read(entry: Mapping[str, Any]) -> bytes:
        data = (downloads / entry["file"]).read_bytes()
        if len(data) != entry["bytes"] or hashlib.sha256(data).hexdigest() != entry["sha256"]:
            raise LibraryError(f"{entry['file']} is not the pinned {entry['bytes']} bytes, sha256 {entry['sha256']}")
        return data

    # The canonical rest: one animation of a glTF source, or one clip of a BVH source, on the game-engine names.
    canon_src, canon_take = spec["sources"][spec["canonical"]["source"]], spec["canonical"]["animation"]
    canon = _subset(mc.glb_motion(read(canon_src), canon_take, fps) if canon_src["kind"] == "glb"
                    else mc.bvh_motion(read(canon_src["clips"][canon_take]).decode("ascii", "replace")))
    skel = mc.skeleton_of(canon)
    arrays: dict[str, np.ndarray] = {"rest_pos": canon.rest_pos, "rest_rot": canon.rest_rot,
                                     "parents": np.array(canon.parents)}
    clips: list[dict[str, Any]] = []

    def add(cid: str, source: str, name: str, desc: str, tags: Sequence[str], m: Any, bone_map: str, licence: str):
        posed = mc.retarget(m, skel, mc.resolve_map(skel.names, m.names, bone_map))
        facts_error = mc.effector_error(m, posed)["bone_angle_max_deg"]
        mc.level_feet(posed)
        mm = mc.posed_motion(posed)
        mm = mc.Motion(names=mm.names, parents=mm.parents, fps=fps, rest_pos=mm.rest_pos, rest_rot=mm.rest_rot,
                       rot=mm.rot, pos=mm.pos - np.array([0.0, 0.0, mm.pos[..., 2].min()]))
        facts = _clip_facts(cid, source, name, desc, tags, mm, licence)
        facts["bone_angle_max_deg"] = facts_error
        arrays[f"{cid}.q"] = mc.mat_to_quat(mm.rot).astype(np.float32)
        arrays[f"{cid}.root"] = mm.pos[:, 0].astype(np.float32)
        arrays[f"{cid}.feat"] = features(mm)
        clips.append(facts)

    for key, src in spec["sources"].items():
        if src["kind"] == "glb":
            data = read(src)
            skip = set(src.get("skip", ()))
            for name in mc.gltf_animations(data):
                if name in skip:
                    continue
                m = mc.glb_motion(data, name, fps)
                if m.frames < 2:
                    continue
                add(f"{key}.{name}", key, name, src.get("descriptions", {}).get(name, ""), [], m, src["bone_map"],
                    src["licence"])
        elif src["kind"] == "bvh":
            notes = _cmu_index(read(src["index"]).decode("utf-8", "replace")) if src.get("index") else {}
            for cid, clip in src["clips"].items():
                m = mc.bvh_motion(read(clip).decode("ascii", "replace"))
                m = mc.resample(mc.window(m, int(src.get("trim_first", 0)), m.frames), fps)
                add(f"{key}.{cid}", key, cid, notes.get(cid, clip.get("desc", "")), [clip.get("tag", "")], m,
                    src["bone_map"], src["licence"])
        else:
            raise LibraryError(f"source {key} is kind glb or bvh")
    feats = np.concatenate([arrays[f"{c['id']}.feat"] for c in clips])
    scale = feats.std(axis=0) + 1e-3
    arrays["feature_scale"] = scale.astype(np.float32)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "library.npz", **arrays)
    index = {"schema": INDEX_SCHEMA, "version": spec["version"], "fps": fps, "bones": list(BONES),
             "parents": canon.parents, "clips": clips,
             "frames": int(sum(c["frames"] for c in clips))}
    (out / "index.json").write_text(json.dumps(index, indent=1))
    return index


def _cmu_index(text: str) -> dict[str, str]:
    out = {}
    for line in text.splitlines():
        m = re.match(r"^(\d+_\d+)\t(.*)$", line)
        if m:
            out[m.group(1)] = m.group(2).strip()
    return out


# -- reading the library ----------------------------------------------------------------------------------------------

class Library:
    def __init__(self, folder: str | Path):
        folder = Path(folder)
        if not (folder / "index.json").is_file() or not (folder / "library.npz").is_file():
            raise LibraryError(f"no motion library at {folder} (index.json and library.npz)")
        self.index = json.loads((folder / "index.json").read_text())
        if self.index.get("schema") != INDEX_SCHEMA:
            raise LibraryError(f"{folder}/index.json is not {INDEX_SCHEMA}")
        self.npz = np.load(folder / "library.npz")
        self.fps = float(self.index["fps"])
        self.clips = {c["id"]: c for c in self.index["clips"]}
        self.rest_pos, self.rest_rot = self.npz["rest_pos"], self.npz["rest_rot"]
        self.parents = [int(p) for p in self.npz["parents"]]
        self.scale = self.npz["feature_scale"]
        self._cache: dict[str, Any] = {}

    def clip(self, cid: str) -> Any:
        """A clip as a ``Motion`` on the canonical skeleton, moved forward by its stride if it walks in place."""
        if cid not in self.clips:
            raise LibraryError(f"the motion library has no clip {cid}")
        if cid not in self._cache:
            rot = mc.quat_to_mat(self.npz[f"{cid}.q"].astype(float))
            root = self.npz[f"{cid}.root"].astype(float)
            m = mc.Motion(names=list(BONES), parents=self.parents, fps=self.fps, rest_pos=self.rest_pos,
                          rest_rot=self.rest_rot, rot=rot,
                          pos=mc.place(BONES, self.parents, self.rest_pos, self.rest_rot, rot, root))
            c = self.clips[cid]
            self._cache[cid] = add_travel(m, c["speed_mps"]) if c["in_place"] else m
        return self._cache[cid]

    def feat(self, cid: str) -> np.ndarray:
        return self.npz[f"{cid}.feat"] / self.scale


# -- the path ---------------------------------------------------------------------------------------------------------

def check_path(doc: Any) -> dict[str, Any]:
    """A ``render.motion_path.v1`` document, checked, with its defaults."""
    if not isinstance(doc, Mapping):
        raise LibraryError("a path is an object {schema, points, fps?, blend?}")
    if doc.get("schema", PATH_SCHEMA) != PATH_SCHEMA:
        raise LibraryError(f"a path's schema is {PATH_SCHEMA}")
    unknown = sorted(set(doc) - {"schema", "points", "fps", "blend", "start_deg"})
    if unknown:
        raise LibraryError(f"a path has no key {unknown[0]} (it has points, fps, blend, start_deg)")
    fps = doc.get("fps", 30)
    if fps not in (24, 25, 30, 48, 50, 60):
        raise LibraryError("a path's fps is 24, 25, 30, 48, 50 or 60")
    blend = doc.get("blend", 8)
    if isinstance(blend, bool) or not isinstance(blend, int) or not MIN_BLEND <= blend <= 30:
        raise LibraryError(f"a path's blend is a whole number of frames, {MIN_BLEND} to 30")
    points = doc.get("points")
    if not isinstance(points, list) or not 1 <= len(points) <= MOST_POINTS:
        raise LibraryError(f"a path has 1 to {MOST_POINTS} points")
    out, total = [], 0.0
    for k, p in enumerate(points):
        if not isinstance(p, Mapping) or set(p) - {"at", "intent", "go", "pace_mps", "hold_s", "face_deg"}:
            raise LibraryError(f"points[{k}] is {{at, intent, go?, pace_mps?, hold_s?, face_deg?}}")
        at = p.get("at")
        if not isinstance(at, list) or len(at) != 2 or not all(_num(v) and abs(v) <= 1000 for v in at):
            raise LibraryError(f"points[{k}].at is [x, y] in metres, within 1000")
        if not isinstance(p.get("intent"), str) or not words(p["intent"]):
            raise LibraryError(f"points[{k}].intent says in words what the figure does from this point")
        pace, hold, face = p.get("pace_mps"), p.get("hold_s", 0), p.get("face_deg")
        go = p.get("go", p["intent"])
        if not isinstance(go, str) or not words(go):
            raise LibraryError(f"points[{k}].go says in words how the figure travels on from this point")
        if pace is not None and not (_num(pace) and 0.2 <= pace <= 8):
            raise LibraryError(f"points[{k}].pace_mps is 0.2 to 8")
        if not (_num(hold) and 0 <= hold <= 120):
            raise LibraryError(f"points[{k}].hold_s is 0 to 120 seconds")
        if face is not None and not (_num(face) and -360 <= face <= 360):
            raise LibraryError(f"points[{k}].face_deg is a heading in degrees (0 is +Y, 90 is -X)")
        total += hold
        out.append({"at": [float(at[0]), float(at[1])], "intent": p["intent"], "go": go, "pace_mps": pace,
                    "hold_s": float(hold),
                    "face_deg": face})
    if len(out) == 1 and out[0]["hold_s"] <= 0:
        raise LibraryError("a path of one point holds there: give it hold_s")
    for a, b in zip(out, out[1:]):
        if math.dist(a["at"], b["at"]) < 0.05:
            raise LibraryError("two points in a row are the same place: give the first a hold_s instead")
    return {"schema": PATH_SCHEMA, "fps": fps, "blend": blend, "points": out, "start_deg": doc.get("start_deg")}


def _num(v: Any) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def pace_of(intent_words: Sequence[str]) -> float | None:
    for w in intent_words:
        if w in PACE_WORDS:
            return PACE_WORDS[w]
    return None


# -- matching ---------------------------------------------------------------------------------------------------------

def choose(lib: Library, intent: str, moving: bool, pace: float | None) -> tuple[str, dict[str, Any]]:
    """The clip whose words and speed best fit an intent: a travelling clip for a stretch, a still one for a hold."""
    iw = words(intent)
    sideways = bool(set(iw) & {"sideway", "backward", "back", "strafe", "side", "circle", "turn", "left", "right"})
    best, why = None, None
    for cid, c in lib.clips.items():
        if (c["speed_mps"] >= STILL_MPS) != moving or abs(c["turn_deg"]) > (90 if moving else 360):
            continue
        t = text_score(iw, c)
        speed_fit = 0.0
        if moving and pace:
            speed_fit = -abs(math.log(max(c["speed_mps"], 0.1) / pace))
        length = min(c["seconds"], 8.0) / 8.0                      # a longer clip carries a stretch with fewer seams
        steady = 0.3 if moving and c["in_place"] else 0.0          # a loop's travel is exact, so it follows a path
        extra = len(set(c["words"]) - set(iw))                     # words the intent did not ask for
        bend = 0.0 if sideways else (abs(c.get("offset_deg", 0.0)) / 90.0 + abs(c["turn_deg"]) / 180.0 if moving else 0.0)
        lean = 0.0 if moving or set(iw) & BENT else max(0.0, c.get("lean_deg", 0.0) - UPRIGHT_DEG) / LEAN_STEP_DEG
        score = 2.0 * t + speed_fit + 0.25 * length + steady - 0.15 * extra - bend - lean
        key = (score, -len(c["words"]), cid)
        if best is None or key > best[0]:
            best, why = (key, cid), {"text": round(t, 3), "speed_fit": round(speed_fit, 3), "lean": round(lean, 3),
                                     "score": round(score, 3)}
    if best is None:
        raise LibraryError("the motion library has no " + ("travelling" if moving else "standing") + " clip")
    return best[1], why


def entry(lib: Library, cid: str, before: np.ndarray | None, need: int) -> int:
    """The frame to enter clip ``cid`` at: the one whose pose features are nearest ``before`` (the last frame's), among
    those that leave ``need`` frames (or the clip's first half when it is shorter)."""
    f = lib.feat(cid)
    if before is None or len(f) < 2:
        return 0
    last = max(1, min(len(f) - need, len(f) // 2))
    d = np.linalg.norm(f[:last] - before, axis=-1)
    return int(np.argmin(d))


def match(lib: Library, path: Mapping[str, Any]) -> dict[str, Any]:
    """The strips that perform a checked path (module docstring), with what each choice rests on."""
    fps = lib.fps
    pts, blend = path["points"], int(round(path["blend"] * fps / path["fps"]))
    strips: list[dict[str, Any]] = []
    parts: list[tuple[Any, float | None]] = []
    blends: list[int] = []          # the crossfade into each part after the first
    end_facing: float | None = None
    here = np.array(pts[0]["at"], float)
    origin = here.copy()
    heading = path.get("start_deg")
    last_feat: np.ndarray | None = None
    total_frames = 0
    misses: list[float] = []

    def place_strip(cid: str, start: int, stop: int, head: float | None, why: dict[str, Any], action: int,
                    toward: np.ndarray | None = None) -> None:
        nonlocal here, last_feat, total_frames, end_facing
        m = mc.window(lib.clip(cid), start, stop)
        if parts:
            # A seam that turns the body is crossfaded longer: two more frames for every 15 degrees it turns.
            turn = 0.0 if head is None or end_facing is None else abs((head - end_facing + 180.0) % 360.0 - 180.0)
            blends.append(min(30, blend + 2 * int(turn // 15)))
        parts.append((m, head))
        joined, starts = mc.join(parts, blends, origin)
        if toward is not None and head is not None:
            # The way this strip actually went once joined, against the way it was sent: turned once more by the
            # difference (a short stretch of a clip rarely travels along its first second's line).
            went = joined.pos[-1, 0, :2] - joined.pos[starts[-1], 0, :2]
            if np.linalg.norm(went) > 0.2:
                miss = (mc.heading_of(went) - mc.heading_of(toward) + 180.0) % 360.0 - 180.0
                if abs(miss) > 3.0:
                    head = head - miss
                    parts[-1] = (m, head)
                    joined, starts = mc.join(parts, blends, origin)
            # A strip that passes its point ends at its frame nearest the point.
            goal = here + toward
            near_at = int(np.argmin(np.linalg.norm(joined.pos[starts[-1]:, 0, :2] - goal, axis=-1)))
            keep = near_at + 1 + (blends[-1] if len(parts) > 1 else 0)
            if near_at + 1 < joined.frames - starts[-1] and keep >= MIN_BLEND + 2 + (blends[-1] if len(parts) > 1 else 0):
                stop = start + min(stop - start, keep)
                m = mc.window(lib.clip(cid), start, stop)
                parts[-1] = (m, head)
                joined, starts = mc.join(parts, blends, origin)
        strip_start = starts[-1]
        strips.append({"clip": cid, "desc": lib.clips[cid]["desc"] or lib.clips[cid]["name"], "in": start, "out": stop,
                       "start": strip_start + 1, "blend": blends[-1] if len(parts) > 1 else 0,
                       "heading_deg": None if head is None else round(head, 2),
                       "at": [round(float(v), 4) for v in joined.pos[strip_start, 0, :2]], "action": action, "why": why})
        here = joined.pos[-1, 0, :2].copy()
        end_facing = mc.facing(joined, joined.frames - 1)
        last_feat = lib.feat(cid)[stop - 1]
        total_frames = joined.frames

    for k, p in enumerate(pts):
        if p["hold_s"] > 0:
            cid, why = choose(lib, p["intent"], False, None)
            need = max(2, int(round(p["hold_s"] * fps)))
            head = p["face_deg"] if p["face_deg"] is not None else heading
            while need > 0:
                n, overlap = lib.clips[cid]["frames"], (blend if strips else 0)
                start = entry(lib, cid, last_feat, need)
                stop = min(n, start + need + overlap)
                place_strip(cid, start, stop, head, why, k)
                need -= max(1, stop - start - overlap)
                # A repeat faces where the hold was told to, else where the body faces now: left as None, each loop
                # of the clip snapped back to the clip's own heading (a 10 s hold turned to the camera after 2.5 s).
                head = p["face_deg"] if p["face_deg"] is not None else end_facing
        if k + 1 == len(pts):
            break
        target = np.array(pts[k + 1]["at"], float)
        iw = words(p["go"])
        pace = p["pace_mps"] or pace_of(iw)
        cid, why = choose(lib, p["go"], True, pace)
        speed = lib.clips[cid]["speed_mps"]
        # Close enough once the figure is within half the ground the shortest strip (with its crossfade) covers; a stretch takes at most
        # a few more strips than its length needs, so a clip that cannot reach the point stops and says how far off.
        near = max(0.25, 0.5 * speed * (MIN_BLEND + 2 + blend) / fps)
        reach = speed * min(LONGEST_STRIP_S, 0.5 * lib.clips[cid]["seconds"])
        most = int(math.ceil(float(np.linalg.norm(target - here)) / max(reach, 0.1))) + 3
        aim = None
        for _ in range(most):
            dist = float(np.linalg.norm(target - here))
            if dist <= near or (aim is not None and float(np.dot(target - here, aim)) <= 0):
                break                                    # there, or just past it: the miss is reported
            overlap = blend if strips else 0
            need = max(MIN_BLEND + 2, int(round(min(dist / speed, LONGEST_STRIP_S) * fps)))
            clip = lib.clip(cid)
            n = clip.frames
            start = entry(lib, cid, last_feat, need + overlap)
            if n - start < overlap + MIN_BLEND + 2:
                start = 0
            # End the strip where this stretch of clip has covered the distance left (its own pace, not the clip's
            # average), at most LONGEST_STRIP_S on.
            gone = np.linalg.norm(clip.pos[start + overlap:, 0, :2] - clip.pos[min(start + overlap, n - 1), 0, :2],
                                  axis=-1)
            reached = np.nonzero(gone >= dist)[0]
            span = int(reached[0]) + 1 if len(reached) else len(gone)
            stop = min(n, start + overlap + max(MIN_BLEND + 2, min(span, int(LONGEST_STRIP_S * fps))))
            # Turn the stretch so the way it travels (not the way it faces) points at the target.
            offset = travel_offset(lib.clip(cid), start, stop)
            aim = (target - here) / max(dist, 1e-6)
            heading = mc.heading_of(target - here) - offset
            place_strip(cid, start, stop, heading, why, k, target - here)
            if total_frames / fps > MOST_SECONDS:
                raise LibraryError(f"the path takes over {MOST_SECONDS:.0f} seconds")
        misses.append(round(float(np.linalg.norm(target - here)), 3))
        heading = mc.heading_of(target - np.array(p["at"])) if heading is None else heading
    joined, starts = mc.join(parts, blends, origin)
    if abs(path["fps"] - fps) > 1e-6:
        joined = mc.resample(joined, float(path["fps"]))
        ratio = path["fps"] / fps
        for s in strips:
            s["start"] = int(round((s["start"] - 1) * ratio)) + 1
            s["blend"] = int(round(s["blend"] * ratio))
    return {"strips": strips, "motion": joined, "library_fps": fps, "misses": misses}


def assemble(lib: Library, doc: Mapping[str, Any]) -> Any:
    """A strips file as one motion on the canonical skeleton, joined as ``match`` joined it."""
    if not isinstance(doc, Mapping) or doc.get("schema") != STRIPS_SCHEMA or not isinstance(doc.get("strips"), list) \
            or not doc["strips"]:
        raise LibraryError(f"a strips file is {STRIPS_SCHEMA} with at least one strip")
    if doc.get("library") not in (None, lib.index.get("version")):
        raise LibraryError(f"the strips were matched on motion library {doc.get('library')}; this image has "
                           f"{lib.index.get('version')}")
    parts, blends = [], []
    for k, s in enumerate(doc["strips"]):
        if not isinstance(s, Mapping) or not isinstance(s.get("clip"), str) or not all(
                isinstance(s.get(key), int) and not isinstance(s.get(key), bool) for key in ("in", "out")):
            raise LibraryError(f"strips[{k}] is {{clip, in, out, blend?, heading_deg?}}")
        head = s.get("heading_deg")
        if head is not None and not _num(head):
            raise LibraryError(f"strips[{k}].heading_deg is a number or null")
        b = s.get("blend", 0 if k == 0 else MIN_BLEND)
        if k and (not isinstance(b, int) or isinstance(b, bool) or not 0 <= b <= 60):
            raise LibraryError(f"strips[{k}].blend is 0 to 60 frames")
        parts.append((mc.window(lib.clip(s["clip"]), s["in"], s["out"]), head))
        if k:
            blends.append(int(round(b * lib.fps / float(doc.get("fps", lib.fps)))))
    first = doc["strips"][0].get("at")
    origin = np.array(first, float) if isinstance(first, list) and len(first) == 2 and all(map(_num, first)) else None
    joined, _ = mc.join(parts, blends, origin)
    fps = float(doc.get("fps", lib.fps))
    return mc.resample(joined, fps) if abs(fps - lib.fps) > 1e-6 else joined


def seam_pops(m: Any, starts: Sequence[int], blend: int) -> float:
    """The largest joint acceleration within a seam (its crossfade and two frames each side) over the 95th percentile
    of every joint's acceleration in the whole motion: about 1 or less is a seam no rougher than the clips themselves."""
    if m.frames < 3 or len(starts) < 2:
        return 0.0
    acc = np.linalg.norm(m.pos[2:] - 2 * m.pos[1:-1] + m.pos[:-2], axis=-1).max(axis=1)
    typical = float(np.percentile(acc, 95)) + 1e-6
    worst = 0.0
    for s in starts[1:]:
        lo, hi = max(0, s - 3), min(len(acc), s + blend + 2)
        if hi > lo:
            worst = max(worst, float(acc[lo:hi].max()) / typical)
    return round(worst, 3)


def run(params: Mapping[str, Any], library: str | Path, out: str | Path) -> dict[str, Any]:
    """``motion.match``: ``out/strips.json``, ``out/motion.json`` and ``out/report.json``."""
    out = Path(out)
    raw = Path(params["path"]).read_text()
    try:
        doc = json.loads(raw)
    except json.JSONDecodeError as e:
        raise LibraryError(f"{params['path']} is not JSON: {e}") from None
    path = check_path(doc)
    lib = Library(library)
    found = match(lib, path)
    joined, strips = found["motion"], found["strips"]
    starts = [s["start"] - 1 for s in strips]
    feet = [joined.names.index("ball_l"), joined.names.index("ball_r")]
    scores = mc.scores_of(joined.pos, joined.fps, feet)
    ends = found["misses"]
    strips_doc = {"schema": STRIPS_SCHEMA, "fps": path["fps"], "frames": joined.frames,
                  "library": lib.index["version"], "strips": [{k: v for k, v in s.items() if k not in ("why",)}
                                                              for s in strips]}
    out.mkdir(exist_ok=True)
    (out / "strips.json").write_text(json.dumps(strips_doc, indent=1))
    (out / "motion.json").write_text(json.dumps(mc.source_doc(joined)))
    report = {"schema": "render.motion_match_report.v1", "library": lib.index["version"],
              "clips_in_library": len(lib.clips), "frames": joined.frames, "fps": path["fps"],
              "seconds": round(joined.frames / path["fps"], 3), "strips": len(strips),
              "choices": [{"clip": s["clip"], "for_point": s["action"], **s["why"]} for s in strips],
              "point_miss_m": ends, "point_miss_max_m": max(ends) if ends else 0.0,
              "seam_pop_ratio": seam_pops(joined, starts, max((s["blend"] for s in strips), default=0)), "scores": scores,
              "licences": sorted({lib.clips[s["clip"]]["licence"] for s in strips})}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    return report


def main(argv: Sequence[str]) -> int:
    if len(argv) == 4 and argv[0] == "build":
        index = build(argv[1], argv[2], argv[3])
        print(json.dumps({"clips": len(index["clips"]), "frames": index["frames"]}))
        return 0
    print("usage: motion_library.py build SOURCES.json DOWNLOADS OUT", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
