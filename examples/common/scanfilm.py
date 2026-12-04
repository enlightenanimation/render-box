"""The driver of the photoreal films: scanned models, one Blender script, one mix, one finish, twice.

Standard library only, on ``client.py``. A film's ``build.py`` is one call of ``main``; its ``world/`` holds

- ``timeline.json``: the shots (first and last frame of each), the stills of its contact sheet, and the extra stages a
  film has (``bake``: rigid bodies, or a day of real data in ``data/*.csv``, baked once for picture and sound;
  ``photo``: a frame drawn first and shown in the film);
- ``params.json``: the numbers a reader changes. The tutorial's one edit changes one of them;
- ``film.py`` and what it reads (``shots.py``, ...): the pictures, on the packed models (``kit.blend``);
- ``mix.py``: the sound, on sampled instruments;
- ``assets.json`` and ``samples.json``: every scanned model, texture, sky and recording, by address, size and sha256.
  They are public CC0 files. Nothing is in this repository; the driver fetches them once and checks each one.

The stages, each one engine call (a frame range is one call with many items):

    kit      blender.render   every model and texture in one packed .blend
    bake     sandbox.run      (some films) the rigid bodies, or the day
    photo    blender.render   (some films) the picture the film shows
    frames   blender.render   one item a piece of a shot
    sound    sandbox.run      the mix
    finish   sandbox.run      pieces + mix -> the film, its 720 copy, its sheet

A stage's key is the sha256 of its op, its parameters and the sha256 of every input, so a second version runs only
what its one edit reaches. Which shots read the edited number is declared (``expected.json`` ``v1.shots``) and proved:
one frame of every other shot is drawn with the new number and must be the same bytes.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import math
import re
import time
import urllib.request
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from .client import (Client, Fail, Report, as_input, connect, engine_args, gzip_gate, import_into, item_outputs,
                     key_from, outputs_of, second_engine_fresh, sha256, world_sources)

FILM = Path(__file__).resolve().parent / "film"
OPS = ("blender.render", "sandbox.run", "media.verify")
#: Where a pinned file may come from: both serve CC0 files at addresses that do not change.
HOSTS = {"dl.polyhaven.org", "raw.githubusercontent.com"}
PIECE = 28       # the most frames one item draws
CI_FRAMES = 6    # at --size ci, the frames drawn of each shot (six is the fewest the op joins into one part)
FPS = 24


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def fetch(row: dict[str, Any], folder: Path) -> bytes:
    """One pinned file, from the cache folder or its address; its size and sha256 are checked either way."""
    path = folder / row["sha256"]
    if path.is_file():
        data = path.read_bytes()
        if sha256(data) == row["sha256"]:
            return data
    for attempt in range(5):
        try:
            request = urllib.request.Request(row["url"], headers={"User-Agent": "render-box-tutorial"})
            with urllib.request.urlopen(request, timeout=180) as answer:
                data = answer.read()
            break
        except OSError as error:
            if attempt == 4:
                raise Fail(f"{row['url']}: {error}") from None
            time.sleep(2 ** attempt)
    if sha256(data) != row["sha256"] or len(data) != row["bytes"]:
        raise Fail(f"{row['name']}: {row['url']} answered {len(data)} bytes, sha256 {sha256(data)[:12]}; pinned "
                   f"{row['bytes']} bytes, sha256 {row['sha256'][:12]}")
    path.write_bytes(data)
    return data


class ScanFilm:
    def __init__(self, here: Path, title: str, args: argparse.Namespace) -> None:
        self.title, self.slug, self.args = title, here.name, args
        self.world, self.expected = here / "world", read_json(here / "expected.json")
        self.time = read_json(self.world / "timeline.json")
        self.size = self.expected["sizes"][args.size]
        self.r = Report(Path(args.out), self.slug, args.run, timeout_s=args.timeout, wall_s=args.wall)
        self.cache = Path(args.cache or Path(args.out) / "cache")
        self.a: Client | None = None
        self.made: dict[str, dict[str, Any]] = {}        # stage key -> the call's record
        self.ran: dict[str, list[str]] = {"v0": [], "v1": []}
        self.inputs: dict[str, dict[str, Any]] = {}      # a file of this film, uploaded: name -> input

    # -- the film on paper ----------------------------------------------------------------------------------------
    def shots(self) -> list[tuple[int, int]]:
        return [tuple(s) for s in self.time["shots"]]

    def pieces(self) -> list[tuple[int, int, int]]:
        """(shot, first frame, last frame) of every item: whole shots cut to ``PIECE``, or six frames of each at ci."""
        out = []
        for n, (a, b) in enumerate(self.shots(), 1):
            if self.args.size == "ci":
                first = a + (b - a + 1 - CI_FRAMES) // 2
                out.append((n, first, first + CI_FRAMES - 1))
                continue
            parts = math.ceil((b - a + 1) / PIECE)
            edges = [a + round(k * (b - a + 1) / parts) for k in range(parts + 1)]
            out += [(n, edges[k], edges[k + 1] - 1) for k in range(parts)]
        return out

    def params(self, version: int) -> bytes:
        text = (self.world / "params.json").read_text(encoding="utf-8")
        edit = self.expected["v1"]["edit"]
        if text.count(edit["from"]) != 1:
            raise Fail(f"params.json holds {text.count(edit['from'])} copies of {edit['from']!r}; the edit needs one")
        return (text.replace(edit["from"], edit["to"]) if version else text).encode()

    def check(self) -> str:
        """The timeline is one unbroken run of frames, the edit changes one number, every pin is complete."""
        at = 1
        for a, b in self.shots():
            if a != at or b - a + 1 < CI_FRAMES:
                raise Fail(f"shot {a}-{b} does not follow frame {at - 1}, or is shorter than {CI_FRAMES} frames")
            at = b + 1
        if at - 1 != self.time["frames"] or self.time["fps"] != FPS:
            raise Fail(f"the shots end at frame {at - 1}, the timeline says {self.time['frames']} at {self.time['fps']}")
        one, two = json.loads(self.params(0)), json.loads(self.params(1))
        changed = [k for k in one if one[k] != two[k]]
        if len(changed) != 1:
            raise Fail(f"the edit changes {changed}")
        pins = self.pins("assets.json") + self.pins("samples.json")
        return (f"{len(self.shots())} shots, {self.time['frames']} frames; the edit changes params.json {changed[0]}; "
                f"{len(pins)} pinned files, {sum(p['bytes'] for p in pins) / 1e6:.0f} MB")

    def pins(self, name: str) -> list[dict[str, Any]]:
        rows = read_json(self.world / name)["files"]
        for row in rows:
            parts = urlsplit(row["url"])
            if parts.scheme != "https" or parts.hostname not in HOSTS or not re.fullmatch(r"[0-9a-f]{64}", row["sha256"]):
                raise Fail(f"{name}: {row['name']} is not pinned to {', '.join(sorted(HOSTS))} by sha256")
        return rows

    # -- stages ---------------------------------------------------------------------------------------------------
    def stage(self, version: int, name: str, op: str, params: dict[str, Any], inputs: list[dict[str, Any]],
              items: list[dict[str, Any]] | None = None) -> dict[str, Any]:
        """One call, or the record of the same call made before: same op, parameters and input bytes."""
        assert self.a is not None
        key = hashlib.sha256(json.dumps([op, self.a.ops[op]["version"], params, items, sorted(
            (i["name"], i["sha256"]) for i in inputs)], sort_keys=True).encode()).hexdigest()
        if key not in self.made:
            self.made[key] = self.a.run(op, params, f"{name}-{key[:12]}", inputs=inputs, items=items)
            self.ran[f"v{version}"].append(name)
        return self.made[key]

    def file(self, path: Path | str, data: bytes | None = None, *, name: str | None = None) -> dict[str, Any]:
        """A small file as an input, uploaded once for each different content."""
        assert self.a is not None
        name, data = name or Path(path).name, Path(path).read_bytes() if data is None else data
        key = f"{name}:{sha256(data)}"
        if key not in self.inputs:
            self.inputs[key] = self.a.upload([(name, data)])[0]
        return self.inputs[key]

    def pinned(self, name: str, as_name) -> list[dict[str, Any]]:
        """Every file of a pin list fetched, checked and uploaded."""
        assert self.a is not None
        self.cache.mkdir(parents=True, exist_ok=True)
        rows, have = self.pins(name), []
        with concurrent.futures.ThreadPoolExecutor(8) as pool:
            have = list(pool.map(lambda row: (as_name(row), fetch(row, self.cache)), rows))
        return self.a.upload(have)

    def film_files(self, params: bytes) -> list[dict[str, Any]]:
        mine = [p for p in sorted(self.world.glob("*.py")) if p.name not in ("mix.py", "bake.py")]
        if "lib.py" in (self.world / "film.py").read_text(encoding="utf-8"):
            mine.append(FILM / "lib.py")
        return [*map(self.file, mine), self.file(self.world / "timeline.json"), self.file("params.json", params)]

    def frames(self, version: int, label: str, params: bytes, spans: list[tuple[int, int]], extra: list[dict[str, Any]],
               size: dict[str, int]) -> dict[str, Any]:
        items = [{"frame_start": a, "frame_end": b} for a, b in spans]
        return self.stage(version, label, "blender.render", {
            "script": "film.py", "blend": "kit.blend", "samples": size["samples"], "denoise": True, **items[0],
            "resolution_x": size["width"], "resolution_y": size["height"]},
            [*self.film_files(params), *extra], items)

    def output(self, rec: dict[str, Any], suffix: str) -> dict[str, Any]:
        assert self.a is not None
        return self.a.one(rec, suffix)

    def before_frames(self, version: int, params: bytes) -> list[dict[str, Any]]:
        """What the pictures are drawn from: the packed models, the bake, the photo."""
        kit = self.stage(version, "kit", "blender.render", {
            "script": "kit.py", "samples": 1, "denoise": False, "frame_start": 1, "frame_end": 1, "resolution_x": 64,
            "resolution_y": 36}, [self.file(FILM / "kit.py"), *self.r.have["assets"]])
        extra = [as_input("kit.blend", self.output(kit, "kit.blend"))]
        if "bake" in self.time:
            bake = self.stage(version, "bake", "sandbox.run", {"entry": "bake.sh", "runtime": "bash", "argv": []},
                              [self.file(self.world / "bake.sh"), self.file(self.world / "bake.py"),
                               self.file("params.json", params),
                               *(self.file(p, name=f"data/{p.name}") for p in sorted(self.world.glob("data/*.csv")))])
            extra += [as_input(n, self.output(bake, n)) for n in self.time["bake"]]
        return extra

    def photo(self, version: int, params: bytes, extra: list[dict[str, Any]]) -> list[dict[str, Any]]:
        frame = self.time["photo"]
        rec = self.frames(version, "photo", params, [(frame, frame)], extra, self.size)
        return [as_input("photo.png", self.output(rec, f"frame_{frame:04d}.png"))]

    def make(self, version: int) -> str:
        """One version of the film, and what it took."""
        v0, params = self.params(0), self.params(version)
        touched = set(self.expected["v1"]["shots"])
        extra = self.before_frames(version, params)
        base = self.r.have.setdefault("extra", extra)
        if "photo" in self.time:
            extra = extra + self.photo(version, params, extra)
            base = self.r.have["extra"] = base if version else extra
        # two calls: the shots that read the edited number, and the rest, which version 1 draws from version 0's
        # numbers, so for them it is the same call and nothing is drawn again
        pieces, parts = self.pieces(), {}
        for group in (False, True):
            mine = [(n, a, b) for n, a, b in pieces if (n in touched) == group]
            for at in range(0, len(mine), 64):
                some = mine[at:at + 64]
                rec = self.frames(version, "frames", params if group else v0, [(a, b) for _, a, b in some],
                                  extra if group else base, self.size)
                for (_, a, b), out in zip(some, item_outputs(rec, ".mkv")):
                    if len(out) != 1:
                        raise Fail(f"frames {a}-{b}: {len(out)} parts came back")
                    parts[a] = as_input(f"in/part_{a:04d}_{b:04d}.mkv", out[0])
        bake = [x for x in extra if x["name"].endswith("bake.json")]
        mix = self.stage(version, "sound", "sandbox.run", {"entry": "sound.sh", "runtime": "bash", "argv": []},
                         [self.file(FILM / "sound.sh"), self.file(FILM / "sampler.py"), self.file(self.world / "mix.py"),
                          self.file(self.world / "samples.json"), self.file("params.json", params), *bake,
                          *self.r.have["samples"]])
        n = sum(b - a + 1 for _, a, b in pieces)
        stills = self.time["stills"] if self.args.size != "ci" else [round((k + .5) * n / 12) for k in range(12)]
        done = self.stage(version, "finish", "sandbox.run", {
            "entry": "finish.sh", "runtime": "bash", "argv": [self.slug, str(n), ",".join(map(str, stills))]},
            [self.file(FILM / "finish.sh"), as_input("in/mix.wav", self.output(mix, "mix.wav")),
             *(parts[a] for a in sorted(parts))])
        assert self.a is not None
        film = self.a.one({**done, "outputs": [o for o in outputs_of(done) if re.search(
            rf"/{self.slug}\.(mp4|webm)$", "/" + o["path"])], "items": []}, "")
        kind = film["path"].rsplit(".", 1)[1]
        facts = self.a.verify(as_input(f"film.{kind}", film), f"v{version}-verify", {
            "container": kind, "video_codec": {"mp4": "h264", "webm": "vp9"}[kind], "width": self.size["width"],
            "height": self.size["height"], "fps": FPS, "duration_s": n / FPS, "duration_tolerance_s": 0.05,
            "audio": "required"})
        if not facts.get("passed"):
            raise Fail(f"media.verify: {json.dumps(facts)[:300]}")
        for o in outputs_of(done):
            if o["path"].startswith("out/") or "/out/" in o["path"]:
                self.a.take(o, f"review/v{version}/{Path(o['path']).name}")
        self.r.have[f"v{version}-film"] = film["sha256"]
        ran = {s: self.ran[f"v{version}"].count(s) for s in dict.fromkeys(self.ran[f"v{version}"])}
        self.r.facts[f"v{version}"] = {"ran": ran, "film": film["sha256"], "frames": n}
        return f"{n} frames, {n / FPS:.2f} s, {film['bytes']} bytes; calls made: " + ", ".join(
            f"{s} x{c}" if c > 1 else s for s, c in ran.items())

    # -- what the edit reaches --------------------------------------------------------------------------------------
    def edit(self) -> str:
        detail = self.make(1)
        if self.r.have["v1-film"] == self.r.have["v0-film"]:
            raise Fail("version 1 is the same film")
        want = self.expected["v1"]["ran"]
        if sorted(set(self.ran["v1"])) != sorted(want):
            raise Fail(f"version 1 ran {sorted(set(self.ran['v1']))}, expected {sorted(want)}")
        new = sum(b - a + 1 for a, b in (self.shots()[n - 1] for n in self.expected["v1"]["shots"]))
        return f"{detail}; {new} of {self.time['frames']} frames read the edited number"

    def same(self) -> str:
        """One frame of every shot the edit does not reach, built from both versions' numbers: the same scene. The scenes
        are compared in numbers, to a ten-thousandth, because two machines may round the last digit differently."""
        touched, size = set(self.expected["v1"]["shots"]), {"width": 64, "height": 36, "samples": 1}
        spans = [((a + b) // 2,) * 2 for n, (a, b) in enumerate(self.shots(), 1) if n not in touched]
        if not spans:
            return "the edit reaches every shot"
        got = []
        for version in (0, 1):
            extra = self.before_frames(version, self.params(version))
            if "photo" in self.time:
                extra = extra + [x for x in self.r.have["extra"] if x["name"] == "photo.png"]
            rec = self.frames(version, "probe", self.params(version), spans, extra, size)
            got.append([json.loads(self.a.take(o[0], f"review/scene/v{version}/{Path(o[0]['path']).name}"))
                        for o in item_outputs(rec, ".json") if o])
        differ = []
        for (a, _), x, y in zip(spans, *got):
            far = [k for k in x.keys() | y.keys() if len(x.get(k, ())) != len(y.get(k, ()))
                   or any(abs(p - q) > 1e-4 * max(1.0, abs(p)) for p, q in zip(x[k], y[k]))]
            if far:
                differ.append(f"{a} ({', '.join(sorted(far)[:3])})")
        if differ or len(got[0]) != len(spans):
            raise Fail(f"the scenes of frames {differ} change with the edit, but their shots are not in expected.json v1.shots")
        return f"{len(spans)} shots the edit does not reach build the same scene, object by object, from either version"

    # -- the world, the export, a second engine ---------------------------------------------------------------------
    def land(self) -> str:
        assert self.a is not None
        v0 = world_sources(self.world)
        world = self.a.world_create(v0, f"{self.slug}-build")
        version = self.a.world_change(world, 0, {"params.json": self.params(1)}, f"{self.slug}-build")
        self.a.world_matches(world, version, {**v0, "params.json": self.params(1)})
        raw, ex, members = self.a.export(world)
        gz, manifest, _ = gzip_gate(raw, ex, f"{self.slug}.rwb.gz")
        path = self.r.save(f"review/{self.slug}.rwb.gz", gz)
        self.r.have.update(moved=(path, manifest, raw, ex, world))
        return f"world {world}: versions 0 and {version} read back; {len(gz)} bytes as {self.slug}.rwb.gz ({members} members)"

    def second(self) -> None:
        if not self.args.second_url:
            self.r.record("second-engine", "SKIP", "no --second-url given: the import into a fresh engine did not run")
            return
        key = key_from(self.args.second_tenants_file, self.args.second_key_env, self.args.wait)
        if not key:
            self.r.record("second-engine", "FAIL", "--second-url given without a key")
            return
        b = Client("b", self.args.second_url, key, self.r)
        if self.r.step("second-engine", lambda: second_engine_fresh(b, self.args.wait, ("blender.render",))):
            def move() -> str:
                path, manifest, raw, ex, world = self.r.need("moved")[0]
                return "imported as world " + import_into(b, path, manifest, raw, ex, self.a, world, [0, 1],  # type: ignore[arg-type]
                                                          f"{self.slug}-build")
            self.r.step("second-import", move)

    def run(self) -> int:
        if self.r.step("timeline", self.check) and not self.args.plan_only:
            self.a = connect(self.r, self.args, OPS)
        if self.a is not None:
            def assets() -> str:
                self.r.have["assets"] = self.pinned("assets.json", lambda row: row["name"])
                self.r.have["samples"] = self.pinned("samples.json", lambda row: f"rec/{row['name']}.wav")
                return f"{len(self.r.have['assets'])} models, textures and skies, {len(self.r.have['samples'])} recordings"
            if self.r.step("assets", assets) and self.r.step("version-0", lambda: self.make(0)):
                self.r.step("version-1", self.edit)
                self.r.step("untouched-shots", self.same)
            self.r.step("world", self.land)
            self.second()
        return self.r.finish(self.title, f"{self.slug}.build_report.v2")


def main(here: Path, title: str) -> int:
    ap = argparse.ArgumentParser(description=f"Build {title}, twice: as it is, and after its one edit.")
    engine_args(ap)
    ap.add_argument("--size", choices=tuple(read_json(here / "expected.json")["sizes"]), default="ci",
                    help="ci: six small frames of every shot; film: every frame at 1920x1080")
    ap.add_argument("--cache", help="where fetched models and recordings are kept (default: <out>/cache)")
    ap.add_argument("--plan-only", action="store_true", help="check the timeline, the edit and the pins; no engine")
    return ScanFilm(here, title, ap.parse_args()).run()
