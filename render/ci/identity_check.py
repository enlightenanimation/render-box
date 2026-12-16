#!/usr/bin/env python3
"""The identity check: video.face_replace, audio.voice_convert and audio.clean on pinned public-domain fixtures, each
output's promise checked from the bytes it returned.

The fixtures are ENGINEERING FIXTURES, NOT APPROVED FOR RELEASE. They show and voice real people (two NASA
astronauts, the Mona Lisa's sitter, LibriVox volunteer readers). Public domain is a copyright status, not the consent
of the people shown or heard, which the render-box-identity skill requires before any face or voice is replaced. So
this check never keeps or uploads a replaced face, a converted voice or a cleaned take: each media output is
downloaded, checked against its sha256 and measured in memory, and only the numbers, the JSON reports and the
sha256 sums are written. The donor's thumbnail url is UNVERIFIED: it was written by hand from the Commons file page
(only the bytes and sha256 were recorded when the plate was measured). If it is wrong, the face step fails closed at
the fetch, naming the fixture; ``--fixtures`` can supply the right url with the same pin.

Run it against an engine that is already serving, as the ``identity`` job in doors.yml does:

    python3 ci/identity_check.py --tenants-file <data>/tenants.json --out out

Standard library only, in the style of ``first_render.py``, whose engine client and walk it reuses. The fixtures are
fetched over https when the check runs. Each is checked against its pinned sha256 and byte count before it is
uploaded, and nothing is used that does not match. ``--fixtures`` names a JSON file that replaces any of the pins
below, ``{name: {url, sha256, bytes}}``. ``--cache`` keeps the downloads between runs.

What must hold, or the check fails:

- **face**: ``outside_matte_max_abs_diff`` is 0 in the op's report, and 0 again after the lossless FFV1 encode; the
  tracker made no track after the first frame and the faces never swapped order (zero identity switches).
- **voice**: the converted take has exactly the source's sample count, and its global lag against the source is
  within 2,000 samples (one 24 fps frame at 48 kHz).
- **clean**: the cleaned take has the input's sample rate, channel count and sample count, read from its own header.

Writes ``<out>/summary.md``, ``<out>/report.json`` (signed links removed), ``<out>/ops.json``, ``<out>/host.json``,
``<out>/files/`` (the JSON outputs only, with ``SHA256SUMS`` of every output, media included) and ``<out>/calls/``
(each call that did not succeed: its receipt and log).
Exit 0 only when every step passed.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from first_render import RUN, Engine, Fail, Walk, first_key, redact_signed_links, sha256, write_json_receipt, write_lf  # noqa: E402

#: The fixtures, all in the public domain: ``{name: {url, sha256, bytes, about}}``.
FIXTURES: dict[str, dict[str, Any]] = {
    "face_target": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/a/ae/"
               "Astronauts_Koch_and_Meir_React_to_International_Space_Station_Mission_Updates.webm",
        "sha256": "8700ba74038893ded1a225c48d2d0b2e3615e5acde8cf5e9e1bc4b02c1fcf6a2", "bytes": 20343444,
        "about": "a NASA two-shot interview, 1920x1080 (public domain, US government work)"},
    "face_donor": {
        "url": "https://upload.wikimedia.org/wikipedia/commons/thumb/e/ec/"
               "Mona_Lisa%2C_by_Leonardo_da_Vinci%2C_from_C2RMF_retouched.jpg/"
               "960px-Mona_Lisa%2C_by_Leonardo_da_Vinci%2C_from_C2RMF_retouched.jpg",
        "sha256": "5f223c31ba0a477eb7cbe5e5f959d822cbfc46081b19b96498cbd5601d9ac81d", "bytes": 517340,
        "about": "the Mona Lisa at 960 px wide (public domain), a still donor plate"},
    "voice_source": {
        "url": "https://archive.org/download/spc160_1610_librivox/spc160_crossofsnow_wt_64kb.mp3",
        "sha256": "9283fef309dddf173cfd54501f8eb877e3192aaab9cc7d2a384ab76eae4ef967", "bytes": 696320,
        "about": "a LibriVox reading (public domain), the performance to convert"},
    "voice_target": {
        "url": "https://archive.org/download/spc160_1610_librivox/spc160_anticipation_ss_64kb.mp3",
        "sha256": "a04118ff0eb8cd4e6f6caf5a55a9abc0f48e9eaae8bf760b7eec4d67a67463ca", "bytes": 465408,
        "about": "another LibriVox reader (public domain), the reference voice"},
    "clean_take": {
        "url": "https://archive.org/download/art_of_war_librivox/art_of_war_01-02_sun_tzu_64kb.mp3",
        "sha256": "6cb289fa9a13cfc94b18e8a89159da687c60db88c2b6377311f9bc5664d5492f", "bytes": 4055167,
        "about": "a LibriVox reading (public domain) with its own room noise"},
}

#: The window of the face fixture the op measured: 8 s from 16 s, both faces on every frame.
FACE_WINDOW = {"start": 16.0, "max_frames": 192}
#: How far the converted take may sit from the source: one frame at 24 fps, at 48 kHz.
MAX_LAG_SAMPLES = 2000
USER_AGENT = "render-identity-check/1 (Python urllib)"


def fetch_fixture(name: str, pin: dict[str, Any], cache: Path) -> bytes:
    """The fixture's bytes, from the cache when they match the pin, else downloaded and checked."""
    cache.mkdir(parents=True, exist_ok=True)
    kept = cache / pin["sha256"]
    if kept.is_file():
        data = kept.read_bytes()
        if sha256(data) == pin["sha256"]:
            return data
    if not str(pin["url"]).startswith("https://"):
        raise Fail(f"fixture {name} is not an https url")
    request = urllib.request.Request(pin["url"], headers={"User-Agent": USER_AGENT})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=300) as response:
                data = response.read()
            break
        except OSError as error:
            if attempt == 2:
                raise Fail(f"fixture {name} could not be fetched: {type(error).__name__}") from None
            time.sleep(5 * (attempt + 1))
    if len(data) != int(pin["bytes"]) or sha256(data) != pin["sha256"]:
        raise Fail(f"fixture {name} is {len(data)} bytes with sha256 {sha256(data)[:16]}, not the pinned "
                   f"{pin['bytes']} bytes {pin['sha256'][:16]}")
    kept.write_bytes(data)
    return data


def wav_facts(data: bytes) -> dict[str, int]:
    """``{rate, channels, bits, samples}`` from a WAV's header and data size (PCM, float or extensible)."""
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise Fail("the output is not a WAV file")
    pos, fmt, size = 12, None, None
    while pos + 8 <= len(data):
        tag, length = data[pos:pos + 4], struct.unpack("<I", data[pos + 4:pos + 8])[0]
        if tag == b"fmt ":
            fmt = struct.unpack("<HHIIHH", data[pos + 8:pos + 24])
        elif tag == b"data":
            size = min(length, len(data) - pos - 8)
            break
        pos += 8 + length + (length & 1)
    if fmt is None or size is None or fmt[4] == 0:
        raise Fail("the WAV has no fmt or data chunk")
    return {"rate": fmt[2], "channels": fmt[1], "bits": fmt[5], "samples": size // fmt[4]}


class IdentityWalk(Walk):
    def __init__(self, engine: Engine, out: Path, fixtures: dict[str, dict[str, Any]], cache: Path) -> None:
        super().__init__(engine, out, {"face", "voice", "clean"}, None, False)
        self.fixtures, self.cache = fixtures, cache

    def take(self, output: dict[str, Any]) -> tuple[str, bytes]:
        """``Walk.take`` without keeping media: the bytes are checked against the record's sha256 and returned, and
        only a JSON output is written under ``files/``; every output is listed in ``SHA256SUMS``."""
        status, body = self.e.raw("GET", output["url"], key="")
        if status != 200:
            raise Fail(f"downloading {output['path']} answered {status}")
        if sha256(body) != output["sha256"]:
            raise Fail(f"{output['path']}: the downloaded bytes' sha256 differs from the call record's")
        name = f"{len(self.files):02d}-{Path(output['path']).name}"
        if name.endswith(".json"):
            (self.out / "files").mkdir(parents=True, exist_ok=True)
            (self.out / "files" / name).write_bytes(body)
        self.files[name] = output["sha256"]
        return name, body

    def input(self, key: str, name: str) -> dict[str, Any]:
        return self.upload(name, fetch_fixture(key, self.fixtures[key], self.cache))

    def long_call(self, op: str, inputs: list[dict[str, Any]], params: dict[str, Any], tag: str, wall_s: int) -> dict[str, Any]:
        """``Walk.call`` with a wall of its own: these ops run minutes on a small runner."""
        why = self.usable(op)
        if why:
            raise Fail(why)
        body = {"schema": "render.call.v2", "op": op, "op_version": self.ops[op]["version"],
                "idempotency_key": f"identity-{RUN}-{tag}", "inputs": inputs, "params": params,
                "limits": {"wall_s": wall_s}}
        status, rec = self.e.json("POST", "/render/calls", body)
        if status >= 300 or "call_id" not in rec:
            raise Fail(f"{op} was refused ({status}): {json.dumps(rec)[:300]}")
        deadline = time.time() + wall_s + 600
        while rec.get("state") in ("queued", "running") and time.time() < deadline:
            rec = self.e.json("POST", f"/render/calls/{rec['call_id']}/wait?seconds=45")[1]
        if rec.get("state") != "succeeded":
            raise Fail(f"{op} ended {rec.get('state')}: {json.dumps(rec.get('error'))}{self.keep_failed(tag, rec)}")
        return rec

    def as_wav(self, key: str, name: str, tag: str, start: float, seconds: float, depth: str) -> tuple[dict[str, Any], dict[str, int]]:
        """The fixture made a 48 kHz mono WAV by ``audio.process``, uploaded under ``name``, with its header's facts."""
        source = self.input(key, Path(name).stem + ".mp3")
        rec = self.call("audio.process", [source], {"audio": source["name"], "format": "wav", "sample_rate": 48000,
                                                     "channels": 1, "bit_depth": depth, "start": start,
                                                     "duration": seconds}, tag)
        _, body = self.fetch(rec, ".wav")
        return self.upload(name, body), wav_facts(body)

    def face(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            video, donor = self.input("face_target", "target.webm"), self.input("face_donor", "donor.jpg")
            rec = self.long_call("video.face_replace", [video, donor],
                                 {"video": "target.webm", "donor": "donor.jpg", **FACE_WINDOW, "lossless": True},
                                 "face", 3600)
            report = json.loads(self.fetch(rec, "report.json")[1])
            outside = report.get("outside_matte_max_abs_diff")
            after = (report.get("lossless") or {}).get("outside_matte_max_abs_diff_after_ffv1")
            tracking = report.get("tracking") or {}
            switches = (tracking.get("created_after_start"), tracking.get("order_swaps"))
            if outside != 0 or after != 0:
                raise Fail(f"pixels outside the matte changed: {outside} in memory, {after} after FFV1")
            if switches != (0, 0):
                raise Fail(f"identity switches: {switches[0]} tracks created after the first frame, {switches[1]} order swaps")
            if report.get("replaced_frames") != FACE_WINDOW["max_frames"]:
                raise Fail(f"{report.get('replaced_frames')} of {FACE_WINDOW['max_frames']} frames were replaced")
            # The delivery composite, in the container the report's codec names (the FFV1 one is checked by the op
            # itself); checked against its sha256 and its size, never kept.
            want = {"h264": ".mp4", "vp9": ".webm"}.get(str(report.get("codec")))
            composite = [o for o in rec["outputs"] if Path(o["path"]).stem == "composite" and not o["path"].endswith(".mkv")]
            if not want or [Path(o["path"]).suffix for o in composite] != [want]:
                raise Fail(f"the call returned composite {[o['path'] for o in composite]} for codec "
                           f"{report.get('codec')!r}; one composite{want or ''} was expected")
            name, body = self.take(composite[0])
            if not body:
                raise Fail(f"{composite[0]['path']} is empty")
            return (f"{report['replaced_frames']} frames, outside the matte 0 (0 after FFV1), 0 identity switches, "
                    f"{report.get('codec')} composite of {len(body)} bytes",
                    {"composite": {"bytes": len(body), "sha256": sha256(body)}})
        self.run("face", go)

    def voice(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            source, facts = self.as_wav("voice_source", "source.wav", "voice-source", 0, 45, "24")
            target, _ = self.as_wav("voice_target", "target.wav", "voice-target", 0, 48, "24")
            rec = self.long_call("audio.voice_convert", [source, target], {"source": "source.wav", "target": "target.wav"},
                                 "voice", 900)
            name, take = self.fetch(rec, "converted.wav")
            got = wav_facts(take)
            timing = json.loads(self.fetch(rec, "timing.json")[1])
            lag = timing.get("global_lag_samples")
            if got["samples"] != facts["samples"]:
                raise Fail(f"the converted take has {got['samples']} samples, the source {facts['samples']}")
            if not isinstance(lag, int) or abs(lag) > MAX_LAG_SAMPLES:
                raise Fail(f"the converted take lags the source by {lag} samples (at most {MAX_LAG_SAMPLES})")
            return (f"{got['samples']} samples at {got['rate']} Hz, the source's count; global lag {lag} samples",
                    {"bytes": len(take), "sha256": sha256(take)})
        self.run("voice", go)

    def clean(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            take, facts = self.as_wav("clean_take", "take.wav", "clean-take", 60, 30, "16")
            rec = self.long_call("audio.clean", [take], {"audio": "take.wav"}, "clean", 1800)
            name, body = self.fetch(rec, "cleaned.wav")
            got = wav_facts(body)
            keep = ("rate", "channels", "samples")
            if [got[k] for k in keep] != [facts[k] for k in keep]:
                raise Fail(f"cleaned {[got[k] for k in keep]}, input {[facts[k] for k in keep]} (rate, channels, samples)")
            report = json.loads(self.fetch(rec, "report.json")[1])
            return (f"{got['samples']} samples, {got['rate']} Hz, {got['channels']} channel, as the input; method "
                    f"{(report.get('options') or {}).get('method', 'deepfilternet3')}",
                    {"bytes": len(body), "sha256": sha256(body)})
        self.run("clean", go)

    def finish(self) -> int:
        self.out.mkdir(parents=True, exist_ok=True)
        verdicts = [s["result"] for s in self.steps]
        ok = "FAIL" not in verdicts and "SKIP" not in verdicts and "PASS" in verdicts
        write_json_receipt(self.out / "report.json", {"ok": ok, "steps": self.steps, "host": self.host,
                                                      "fixtures": self.fixtures})
        (self.out / "files").mkdir(exist_ok=True)
        write_lf(self.out / "files" / "SHA256SUMS", "".join(f"{h}  {n}\n" for n, h in sorted(self.files.items())))
        lines = ["## Identity check", "", f"Result: **{'PASS' if ok else 'FAIL'}**", "",
                 "| Step | Result | What was checked |", "| --- | --- | --- |"]
        for s in self.steps:
            lines.append(f"| {s['step']} | {s['result']} | {str(s['detail']).replace('|', '/').replace(chr(10), ' ')} |")
        lines += ["", "Fixtures (public domain, fetched by https and checked by sha256). They are engineering fixtures, "
                  "not approved for release: public domain is not the consent of the people shown or heard, so no "
                  "replaced face, converted voice or cleaned take is kept here, only numbers and sha256 sums.", ""]
        lines += [f"- {k}: {v.get('about', '')} ({v['bytes']} bytes, sha256 {v['sha256'][:16]})" for k, v in self.fixtures.items()]
        write_lf(self.out / "summary.md", redact_signed_links("\n".join(lines) + "\n"))
        print("RESULT " + ("PASS" if ok else "FAIL"), flush=True)
        return 0 if ok else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--url", default="http://127.0.0.1:8080")
    ap.add_argument("--tenants-file", required=True, help="the engine's tenants.json; its first key is used and never printed")
    ap.add_argument("--out", default="out")
    ap.add_argument("--cache", default=None, help="a folder that keeps the fixtures between runs (default <out>/../fixtures)")
    ap.add_argument("--fixtures", default=None, help="a JSON file of {name: {url, sha256, bytes}} that replaces pins")
    ap.add_argument("--wait", type=int, default=120, help="seconds /health may take")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fixtures = {k: dict(v) for k, v in FIXTURES.items()}
    if args.fixtures:
        for key, pin in json.loads(Path(args.fixtures).read_text()).items():
            if key not in fixtures or not {"url", "sha256", "bytes"} <= set(pin):
                raise SystemExit(f"--fixtures: {key} is not a fixture or lacks url, sha256 and bytes")
            fixtures[key].update(pin)
    cache = Path(args.cache) if args.cache else out.resolve().parent / "fixtures"
    anon = Engine(args.url)
    walk = IdentityWalk(anon, out, fixtures, cache)
    walk.health(args.wait)
    anon.key = first_key(Path(args.tenants_file), args.wait)
    walk.listing()
    walk.face()
    walk.voice()
    walk.clean()
    return walk.finish()


if __name__ == "__main__":
    sys.exit(main())
