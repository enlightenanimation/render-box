"""``edit.export``: a finished cut as a timeline a person can open and change, with its media beside it.

``timeline`` is a ``render.edit.v1`` document (``worker/edit_export.py`` reads nothing it does not name)::

    {"schema": "render.edit.v1", "name": "launch", "fps": 29.97, "size": [1080, 1920],
     "tracks": [{"name": "V1", "kind": "video", "clips": [{"source": "shot1.mp4", "in_s": 0, "out_s": 2, "at_s": 0}]},
                {"name": "A1", "kind": "audio", "clips": [{"source": "voice.wav", "in_s": 0, "out_s": 6, "at_s": 0, "level_db": -3}]}]}

Video tracks are named bottom first. Times are seconds and must fall on whole frames. ``out/edit.zip`` holds
``edit.otio`` (OpenTimelineIO) or one CMX 3600 ``edit.<track>.edl`` a track, ``media/``, ``captions.srt`` and ``README.txt``;
``out/report.json`` holds what was written, what was not carried, and the read-back.

The call is refused by name before anything is written: ``SOURCE_MISSING``, ``SOURCE_TOO_SHORT``, ``CLIPS_OVERLAP``,
``OFF_FRAME_TIME``. The zip is then opened again and must give the same clips, places and lengths to the frame. The OTIO
file is plain JSON written here; where OpenTimelineIO is installed (the image) it reads the file too, and the report says
whether it did. Python's standard library and ffprobe."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import zipfile
from fractions import Fraction
from pathlib import Path, PurePosixPath
from typing import Any, Mapping, Sequence
from urllib.parse import quote, unquote

SCHEMA = "render.edit.v1"
REPORT = "render.edit_export.v1"
OUT = Path("out")
FORMATS = ("otio", "edl")
#: The frame rates an editor's project offers, as exact fractions.
RATES = {"23.976": Fraction(24000, 1001), "24": Fraction(24), "25": Fraction(25), "29.97": Fraction(30000, 1001),
         "30": Fraction(30), "48": Fraction(48), "50": Fraction(50), "59.94": Fraction(60000, 1001), "60": Fraction(60)}
ON_FRAME = Fraction(1, 20)    # of a frame: a time rounded to the millisecond still counts as on its frame
LENGTH_SLACK = Fraction(1, 10)   # of a frame: how far a container's rounded duration may fall short
STILLS = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".webp")
MAX_CLIPS = 2000
EDL_EVENTS = 999
EDL_START_S = 3600            # an EDL's record times start at one hour, as editors expect
ZIP_DATE = (1980, 1, 1, 0, 0, 0)
CAPTION_CHARS, CAPTION_GAP_S, CAPTION_S = 42, 0.6, 4.0   # a transcript's words are grouped into cues within these
TRACK_NAME = re.compile(r"[A-Za-z0-9_-]{1,16}")


class Absent(Exception):
    """The image lacks a part this op needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """An input that gave no answer worth using."""


# -- reading the timeline ------------------------------------------------------------------------------------------------

def _known(what: str, row: Any, keys: Sequence[str]) -> Mapping[str, Any]:
    if not isinstance(row, dict):
        raise Refusal(f"{what} is an object")
    unknown = sorted(set(row) - set(keys))
    if unknown:
        raise Refusal(f"{what} has {unknown[0]!r}, which is not one of {', '.join(keys)}")
    return row


def _seconds(what: str, value: Any) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value < 86400:
        raise Refusal(f"{what} is a time in seconds from 0, under one day")
    return Fraction(str(value))


def frames(what: str, value: Any, fps: Fraction) -> int:
    """``value`` seconds as a whole number of frames, or ``OFF_FRAME_TIME``."""
    exact = _seconds(what, value) * fps
    near = round(exact)
    if abs(exact - near) > ON_FRAME:
        raise Refusal(f"OFF_FRAME_TIME: {what} {value} s is frame {float(exact):.3f}; the nearest whole frames are "
                      f"{float(int(exact) / fps):.6f} and {float((int(exact) + 1) / fps):.6f} s")
    return near


def rate_of(value: Any) -> Fraction:
    for name, rate in RATES.items():
        if isinstance(value, (int, float)) and not isinstance(value, bool) and abs(float(rate) - value) < 0.005:
            return rate
    raise Refusal(f"fps is one of {', '.join(RATES)}")


def read_timeline(doc: Any) -> dict[str, Any]:
    """The checked timeline with every time in frames: ``{name, fps, size, tracks: [{name, kind, clips}]}``; clips are
    in order of place and never overlap on one track."""
    doc = _known("the timeline", doc, ("schema", "name", "fps", "size", "tracks"))
    if doc.get("schema") != SCHEMA:
        raise Refusal(f"the timeline's schema is {SCHEMA}")
    fps = rate_of(doc.get("fps"))
    size = doc.get("size")
    if not (isinstance(size, list) and len(size) == 2 and all(type(v) is int and 16 <= v <= 8192 for v in size)):
        raise Refusal("size is [width, height] in pixels")
    name = doc.get("name", "edit")
    if not isinstance(name, str) or not name.strip() or len(name) > 80 or not name.isprintable():
        raise Refusal("name is one line of at most 80 characters")
    if not isinstance(doc.get("tracks"), list) or not doc["tracks"]:
        raise Refusal("tracks is a list of at least one track")
    tracks, count = [], {"video": 0, "audio": 0}
    for row in doc["tracks"]:
        row = _known(f"track {len(tracks) + 1}", row, ("name", "kind", "clips"))
        kind = row.get("kind")
        if kind not in count:
            raise Refusal(f"track {len(tracks) + 1}'s kind is video or audio")
        count[kind] += 1
        label = row.get("name", f"{kind[0].upper()}{count[kind]}")
        if not isinstance(label, str) or not TRACK_NAME.fullmatch(label) or label.lower() in {t["name"].lower() for t in tracks}:
            raise Refusal(f"track {len(tracks) + 1}'s name is its own: 1 to 16 letters, digits, - or _")
        if not isinstance(row.get("clips"), list) or not row["clips"]:
            raise Refusal(f"track {label} has at least one clip")
        clips = []
        for i, clip in enumerate(row["clips"], 1):
            what = f"track {label} clip {i}"
            clip = _known(what, clip, ("source", "in_s", "out_s", "at_s", "level_db", "name"))
            source = clip.get("source")
            if not isinstance(source, str) or not source or source.startswith("/") or "\\" in source or not source.isprintable() \
                    or ".." in PurePosixPath(source).parts or str(PurePosixPath(source)) != source:
                raise Refusal(f"{what}: source is the name of one of the call's inputs")
            level = clip.get("level_db")
            if level is not None and (isinstance(level, bool) or not isinstance(level, (int, float)) or not -96 <= level <= 24):
                raise Refusal(f"{what}: level_db is a number from -96 to 24")
            if level is not None and kind == "video":
                raise Refusal(f"{what}: level_db belongs to an audio clip; a video clip carries its picture alone")
            start, end, at = (frames(f"{what} {key}", clip.get(key), fps) for key in ("in_s", "out_s", "at_s"))
            if end <= start:
                raise Refusal(f"{what}: out_s comes after in_s")
            title = clip.get("name", PurePosixPath(source).name)
            if not isinstance(title, str) or not title.strip() or len(title) > 120 or not title.isprintable():
                raise Refusal(f"{what}: name is one line of at most 120 characters")
            clips.append({"source": source, "in": start, "out": end, "at": at, "level_db": level, "name": title, "row": i})
        clips.sort(key=lambda c: c["at"])
        for a, b in zip(clips, clips[1:]):
            if b["at"] < a["at"] + a["out"] - a["in"]:
                raise Refusal(f"CLIPS_OVERLAP: track {label} clip {b['row']} starts at {float(b['at'] / fps):.3f} s, before clip "
                              f"{a['row']} ends at {float((a['at'] + a['out'] - a['in']) / fps):.3f} s; put one on another track")
        tracks.append({"name": label, "kind": kind, "clips": clips})
    if sum(len(t["clips"]) for t in tracks) > MAX_CLIPS:
        raise Refusal(f"a timeline holds at most {MAX_CLIPS} clips")
    return {"name": name.strip(), "fps": fps, "size": size, "tracks": tracks}


# -- the media -----------------------------------------------------------------------------------------------------------

def probe(path: str, ffprobe: str) -> dict[str, Any]:
    """``{video, audio, timecode}``: each kind of stream's length in seconds (None where the file has no such stream)
    and the timecode the file itself starts at, if it carries one."""
    try:
        done = subprocess.run([ffprobe, "-v", "error", "-show_entries", "stream=codec_type,duration:stream_tags=timecode:"
                               "stream_disposition=attached_pic:format=duration:format_tags=timecode", "-of", "json", path],
                              capture_output=True, check=True, timeout=120)
        doc = json.loads(done.stdout)
        whole = doc.get("format") or {}
        out: dict[str, Any] = {"video": None, "audio": None, "timecode": (whole.get("tags") or {}).get("timecode")}
        for stream in doc.get("streams") or []:
            kind = stream.get("codec_type")
            out["timecode"] = out["timecode"] or (stream.get("tags") or {}).get("timecode")
            if kind in ("video", "audio") and out[kind] is None and not (stream.get("disposition") or {}).get("attached_pic"):
                out[kind] = Fraction(str(stream.get("duration") or whole.get("duration") or 0))
        return out
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        raise Failure(f"BAD_INPUT {path} could not be read as media: {str(error)[:200]}") from None


def check_media(edit: Mapping[str, Any], read: Any) -> dict[str, dict[str, Any]]:
    """Every source present, of the kind its track needs and long enough; ``{source: {frames, kinds, still, timecode}}``.
    ``read(path)`` is ``probe``."""
    fps, media = edit["fps"], {}
    for track in edit["tracks"]:
        kind = track["kind"]
        for clip in track["clips"]:
            source, what = clip["source"], f"track {track['name']} clip {clip['row']}"
            if not Path(source).is_file():
                raise Refusal(f"SOURCE_MISSING: {what} names {source}, which is not one of the call's inputs")
            if source not in media:
                still = source.lower().endswith(STILLS)
                seen = {"video": None, "audio": None, "timecode": None} if still else read(source)
                media[source] = {"still": still, "timecode": seen["timecode"], "kinds": set(),
                                 "frames": {k: None if seen[k] is None else int(seen[k] * fps + LENGTH_SLACK) for k in ("video", "audio")}}
            row = media[source]
            row["kinds"].add(kind)
            if row["still"]:
                if kind == "audio":
                    raise Refusal(f"SOURCE_MISSING: {what} needs sound and {source} is a picture")
                continue
            if row["frames"][kind] is None:
                raise Refusal(f"SOURCE_MISSING: {what} needs {'a picture' if kind == 'video' else 'sound'} and {source} has none")
            if clip["out"] > row["frames"][kind]:
                raise Refusal(f"SOURCE_TOO_SHORT: {what} runs to {float(clip['out'] / fps):.3f} s and {source} holds "
                              f"{float(row['frames'][kind] / fps):.3f} s")
    return media


# -- captions ------------------------------------------------------------------------------------------------------------

SRT_TIME = re.compile(r"(\d+):(\d\d):(\d\d)[,.](\d{3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{3})")


def read_srt(text: str) -> list[tuple[int, int, str]]:
    """Every cue as ``(start ms, end ms, text)``."""
    cues = []
    for block in re.split(r"\n[ \t]*\n", text.lstrip("\ufeff").replace("\r\n", "\n").strip()):
        lines = block.split("\n")
        at = next((i for i, line in enumerate(lines[:2]) if SRT_TIME.search(line)), None)
        if at is None:
            raise Refusal(f"captions: {lines[0][:60]!r} is not an SRT cue")
        n = [int(v) for v in SRT_TIME.search(lines[at]).groups()]
        start, end = (((n[k] * 60 + n[k + 1]) * 60 + n[k + 2]) * 1000 + n[k + 3] for k in (0, 4))
        if end <= start:
            raise Refusal(f"captions: the cue at {lines[at][:40]} ends before it starts")
        if words := "\n".join(lines[at + 1:]).strip():     # a cue that says nothing is left out
            cues.append((start, end, words))
    return cues


def cues_of_words(words: Any) -> list[tuple[int, int, str]]:
    """``audio.transcribe``'s words as cues of one line: a new cue at a pause, after a sentence, or when full."""
    cues: list[list[Any]] = []
    for word in words if isinstance(words, list) else [None]:
        try:
            text, start, end = str(word["word"]).strip(), float(word["start"]), float(word["end"])
        except (TypeError, KeyError, ValueError):
            raise Refusal("captions: the transcript has no words with start and end (audio.transcribe writes them)") from None
        if not text:
            continue
        last = cues[-1] if cues else None
        if last is None or start - last[1] > CAPTION_GAP_S or end - last[0] > CAPTION_S or len(last[2]) + 1 + len(text) > CAPTION_CHARS \
                or last[2][-1] in ".?!。？！":
            cues.append([start, end, text])
        else:
            last[1], last[2] = end, f"{last[2]} {text}"
    return [(round(a * 1000), max(round(b * 1000), round(a * 1000) + 1), t) for a, b, t in cues]


def srt_text(cues: Sequence[tuple[int, int, str]]) -> str:
    def stamp(ms: int) -> str:
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"
    return "\n".join(f"{i}\n{stamp(a)} --> {stamp(b)}\n{t}\n" for i, (a, b, t) in enumerate(cues, 1))


def read_captions(path: str) -> list[tuple[int, int, str]]:
    try:
        text = Path(path).read_text(encoding="utf-8")
        if path.lower().endswith(".srt"):
            return read_srt(text) if text.strip() else []
        doc = json.loads(text)
    except (OSError, ValueError) as error:
        raise Failure(f"BAD_INPUT {path}: {str(error)[:200]}") from None
    return cues_of_words(doc.get("words") if isinstance(doc, dict) else None)


# -- OpenTimelineIO --------------------------------------------------------------------------------------------------------

def media_path(source: str) -> str:
    return f"media/{source}"


def otio_text(edit: Mapping[str, Any], media: Mapping[str, Mapping[str, Any]]) -> str:
    """The cut in OpenTimelineIO's own JSON. Gaps fill the empty places; a clip's level is kept in its metadata, since
    the format has no field for it."""
    rate = float(edit["fps"])

    def time(value: int) -> dict[str, Any]:
        return {"OTIO_SCHEMA": "RationalTime.1", "rate": rate, "value": float(value)}

    def span(start: int, length: int) -> dict[str, Any]:
        return {"OTIO_SCHEMA": "TimeRange.1", "start_time": time(start), "duration": time(length)}

    def item(schema: str, name: str, source_range: Any, **more: Any) -> dict[str, Any]:
        return {"OTIO_SCHEMA": schema, "metadata": {}, "name": name, "source_range": source_range, "effects": [],
                "markers": [], "enabled": True, **more}

    tracks = []
    for track in edit["tracks"]:
        children, at = [], 0
        for clip in track["clips"]:
            if clip["at"] > at:
                children.append(item("Gap.1", "", span(0, clip["at"] - at)))
            length = clip["out"] - clip["in"]
            row = media[clip["source"]]
            held = clip["out"] if row["still"] else row["frames"][track["kind"]]
            reference = {"OTIO_SCHEMA": "ExternalReference.1", "metadata": {}, "name": clip["name"], "available_range": span(0, held),
                         "available_image_bounds": None, "target_url": quote(media_path(clip["source"]))}
            children.append(item("Clip.2", clip["name"], span(clip["in"], length),
                                 metadata={} if clip["level_db"] is None else {"render_edit": {"level_db": clip["level_db"]}},
                                 media_references={"DEFAULT_MEDIA": reference}, active_media_reference_key="DEFAULT_MEDIA"))
            at = clip["at"] + length
        tracks.append(item("Track.1", track["name"], None, children=children, kind=track["kind"].capitalize()))
    doc = {"OTIO_SCHEMA": "Timeline.1", "metadata": {"render_edit": {"size": edit["size"], "fps": str(edit["fps"])}},
           "name": edit["name"], "global_start_time": None, "tracks": item("Stack.1", "tracks", None, children=tracks)}
    return json.dumps(doc, indent=1, ensure_ascii=False) + "\n"


Placed = tuple[str, str, str, int, int, int]     # track, kind, media path, in, out, at


def placed(edit: Mapping[str, Any]) -> list[Placed]:
    """What the files must say: every clip in order."""
    return [(t["name"], t["kind"], media_path(c["source"]), c["in"], c["out"], c["at"]) for t in edit["tracks"] for c in t["clips"]]


def otio_placed(text: str, fps: Fraction) -> list[Placed]:
    """The clips of an OTIO file, read from its JSON alone."""
    def count(time: Mapping[str, Any]) -> int:
        if time["rate"] != float(fps) or time["value"] != int(time["value"]):
            raise ValueError(f"a time of {time['value']} at {time['rate']}")
        return int(time["value"])

    out = []
    for track in json.loads(text)["tracks"]["children"]:
        at = 0
        for child in track["children"]:
            start, length = count(child["source_range"]["start_time"]), count(child["source_range"]["duration"])
            if child["OTIO_SCHEMA"] == "Clip.2":
                url = child["media_references"][child["active_media_reference_key"]]["target_url"]
                out.append((track["name"], track["kind"].lower(), unquote(url), start, start + length, at))
            at += length
    return out


def library_placed(text: str, fps: Fraction) -> tuple[list[Placed], str] | None:
    """The same reading by OpenTimelineIO itself and its version; None where it is not installed."""
    try:
        import opentimelineio as otio
    except ImportError:
        return None
    timeline = otio.adapters.read_from_string(text, "otio_json")
    out = []
    for track in timeline.tracks:
        for child in track:
            if isinstance(child, otio.schema.Clip):
                own, place = child.source_range, child.range_in_parent()
                out.append((track.name, track.kind.lower(), unquote(child.media_reference.target_url),
                            *(round(t.value_rescaled_to(float(fps))) for t in
                              (own.start_time, own.end_time_exclusive(), place.start_time))))
    return out, otio.__version__


# -- CMX 3600 ------------------------------------------------------------------------------------------------------------

def timecode(frame: int, fps: Fraction) -> str:
    """Non-drop timecode: it counts frames, so at 29.97 it runs slower than the clock."""
    base = round(fps)
    s = frame // base
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}:{frame % base:02d}"


def frame_of(code: str, fps: Fraction) -> int:
    h, m, s, f = (int(v) for v in code.split(":"))
    return ((h * 60 + m) * 60 + s) * round(fps) + f


def edl_text(edit: Mapping[str, Any], track: Mapping[str, Any]) -> str:
    """One track as a CMX 3600 list of straight cuts."""
    fps, zero = edit["fps"], EDL_START_S * round(edit["fps"])
    lines = [f"TITLE: {edit['name'][:60]} {track['name']}", "FCM: NON-DROP FRAME", ""]
    for i, c in enumerate(track["clips"], 1):
        at = zero + c["at"]
        codes = " ".join(timecode(v, fps) for v in (c["in"], c["out"], at, at + c["out"] - c["in"]))
        lines += [f"{i:03d}  AX       {track['kind'][0].upper()}     C        {codes}",
                  f"* FROM CLIP NAME: {PurePosixPath(c['source']).name}", f"* SOURCE FILE: {media_path(c['source'])}", ""]
    return "\n".join(lines)


EDL_EVENT = re.compile(r"\d{3}  AX       ([VA])     C        (\S+) (\S+) (\S+) (\S+)")


def edl_placed(text: str, name: str, fps: Fraction) -> list[Placed]:
    out, zero = [], EDL_START_S * round(fps)
    for block in text.split("\n\n")[1:]:
        lines = block.strip().split("\n")
        event = EDL_EVENT.fullmatch(lines[0])
        if not event:
            raise ValueError(f"{lines[0]!r} is not an event")
        a, b, at, end = (frame_of(code, fps) for code in event.groups()[1:])
        if end - at != b - a:
            raise ValueError(f"{lines[0]!r} changes speed")
        out.append((name, {"V": "video", "A": "audio"}[event[1]], lines[2].removeprefix("* SOURCE FILE: "), a, b, at - zero))
    return out


# -- the package ---------------------------------------------------------------------------------------------------------

def not_carried(edit: Mapping[str, Any], media: Mapping[str, Mapping[str, Any]], kind: str, captions: bool) -> list[dict[str, str]]:
    """What a person must set by hand, one row an item."""
    out = [{"item": "project", "why": f"set the project to {edit['size'][0]} x {edit['size'][1]} at {float(edit['fps']):.3f} frames a second "
                                        "before importing: the timeline file does not set them for every editor"}]
    for track in edit["tracks"]:
        for clip in track["clips"]:
            if clip["level_db"] is not None:
                out.append({"item": f"track {track['name']} clip {clip['row']} level",
                            "why": f"{clip['level_db']:g} dB " + ("is written only in the clip's metadata, which no editor is known to read"
                                                                 if kind == "otio" else "has no place in an EDL") + "; set it by hand"})
    if captions:
        out.append({"item": "captions", "why": "captions.srt is beside the timeline, not in it: import it as a subtitle track; its look is yours to set"})
    for source, row in sorted(media.items()):
        if row["timecode"] and row["timecode"] not in ("00:00:00:00", "00:00:00;00"):
            out.append({"item": f"{source} timecode", "why": f"the file starts at {row['timecode']} and the timeline counts from 0: an "
                                                              "editor that reads the file's timecode may place its clips wrongly"})
    if kind == "edl":
        out.append({"item": "tracks", "why": "an EDL holds one track: import each edit.<track>.edl and stack them, the first video track at the bottom"})
    return out


def readme(edit: Mapping[str, Any], names: Sequence[str], missing: Sequence[Mapping[str, str]]) -> str:
    return "\n".join([
        f"{edit['name']}: an editable cut", "",
        f"Keep this folder together: {', '.join(names)} point to media/ by relative path.", "",
        "Editable: which clips are used, their order, their in and out points, their places and their tracks. A video clip "
        "carries its picture; its sound is a clip on an audio track.",
        "Fixed in the picture: page animation, masks, grades, transitions, speed changes and burnt-in text arrive as they were rendered.", "",
        "To do by hand:", *(f"- {row['item']}: {row['why']}" for row in missing), "",
        "Not yet opened in an editor by us. The files were read back and match the cut to the frame.", ""])


def read_back(path: Path, edit: Mapping[str, Any], media: Sequence[str], cues: Sequence[tuple[int, int, str]] | None) -> dict[str, Any]:
    """Open the finished zip and compare it with the cut; a difference is a ``Failure``, never a report."""
    want, fps, library = placed(edit), edit["fps"], None
    try:
        with zipfile.ZipFile(path) as bundle:
            if bundle.testzip() is not None:
                raise ValueError(f"{bundle.testzip()} is damaged")
            names = set(bundle.namelist())
            if "edit.otio" in names:
                text = bundle.read("edit.otio").decode("utf-8")
                got = otio_placed(text, fps)
                library = library_placed(text, fps)
                if library and library[0] != want:
                    raise ValueError("OpenTimelineIO reads other clips than the cut's")
            else:
                got = [row for t in edit["tracks"] for row in edl_placed(bundle.read(f"edit.{t['name']}.edl").decode("utf-8"), t["name"], fps)]
            if got != want:
                raise ValueError(f"{next((g for g, w in zip(got, want) if g != w), f'{len(got)} clips')} is not what the cut says")
            for source in media:
                if bundle.getinfo(media_path(source)).file_size != Path(source).stat().st_size:
                    raise ValueError(f"{source} has another size")
            if {row[2] for row in got} - names:
                raise ValueError("a clip points outside the zip")
            if cues is not None and (read_srt(bundle.read("captions.srt").decode("utf-8")) if cues else []) != list(cues):
                raise ValueError("captions.srt gives other cues")
    except (ValueError, KeyError, zipfile.BadZipFile) as error:
        raise Failure(f"the export does not read back as the cut: {str(error)[:300]}") from None
    return {"clips": len(want), "equal": True, "opentimelineio": library[1] if library else None}


def export(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """One call in the current folder: ``out/edit.zip`` and ``out/report.json``; returns the call's notes."""
    if not tools.get("ffprobe"):
        raise Absent("this engine has no ffprobe")
    kind = params.get("format") or "otio"
    try:
        doc = json.loads(Path(str(params["timeline"])).read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Refusal(f"the timeline is not readable JSON: {str(error)[:200]}") from None
    edit = read_timeline(doc)
    if kind == "edl":
        long = next((t["name"] for t in edit["tracks"] if len(t["clips"]) > EDL_EVENTS), None)
        if long:
            raise Refusal(f"track {long} has over {EDL_EVENTS} clips, more than an EDL numbers: use otio")
    media = check_media(edit, lambda path: probe(path, tools["ffprobe"]))
    cues = read_captions(str(params["captions"])) if params.get("captions") else None
    missing = not_carried(edit, media, kind, cues is not None)
    files = {"edit.otio": otio_text(edit, media)} if kind == "otio" else {f"edit.{t['name']}.edl": edl_text(edit, t) for t in edit["tracks"]}
    names = list(files)
    if cues is not None:
        files["captions.srt"] = srt_text(cues)
    files["README.txt"] = readme(edit, names, missing)
    OUT.mkdir(exist_ok=True)
    path = OUT / "edit.zip"
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as bundle:
        for name, text in files.items():
            bundle.writestr(zipfile.ZipInfo(name, ZIP_DATE), text.encode("utf-8"))
        for source in sorted(media):     # media is already compressed: stored, copied in blocks, never held in memory
            with open(source, "rb") as src, bundle.open(zipfile.ZipInfo(media_path(source), ZIP_DATE), "w", force_zip64=True) as dst:
                shutil.copyfileobj(src, dst, 1 << 20)
    fps = edit["fps"]
    length = max(c["at"] + c["out"] - c["in"] for t in edit["tracks"] for c in t["clips"])
    report = {
        "schema": REPORT, "op": "edit.export", "format": kind, "name": edit["name"], "fps": round(float(fps), 6), "size": edit["size"],
        "duration_s": round(float(length / fps), 6), "duration_frames": length, "files": [*files, *(media_path(s) for s in sorted(media))],
        "tracks": [{"name": t["name"], "kind": t["kind"], "clips": [
            {"source": c["source"], "name": c["name"], "in_frame": c["in"], "out_frame": c["out"], "at_frame": c["at"],
             "still": media[c["source"]]["still"]} for c in t["clips"]]} for t in edit["tracks"]],
        "captions": None if cues is None else {"cues": len(cues), "after_the_end": sum(1 for c in cues if c[1] > length / fps * 1000 + 1)},
        "not_carried": missing, "read_back": read_back(path, edit, sorted(media), cues),
        "opened_in_an_editor": False}
    (OUT / "report.json").write_text(json.dumps(report, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"clips": report["read_back"]["clips"], "tracks": len(edit["tracks"]), "duration_s": report["duration_s"],
            "not_carried": len(missing), "opentimelineio": report["read_back"]["opentimelineio"]}
