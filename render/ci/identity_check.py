#!/usr/bin/env python3
"""The identity check: video.face_replace and audio.voice_convert refuse a call without consent, by name, and keep
their promises on inputs that hold no person; audio.clean keeps its own on a pinned public-domain reading.

Consent comes first. Both people operations read a ``render.consent.v1`` record before they do anything
(``worker/consent_record.py``, 14 Dec 2026), so each step first sends a record that says no permission is held, and the
engine must refuse it ``CONSENT_REQUIRED``. The same inputs then run with a true record. They are synthetic: the shot,
its matte and the replacement plate are patterns FFmpeg draws, and the two voices are tones this file computes, so the
record claims nothing about anybody. Never write a granting record for a real person's picture or voice to make this
check pass. What it therefore does not check: finding and tracking a face, and how a converted voice sounds.

audio.clean changes nobody's identity and asks for no consent. Its fixture is a LibriVox volunteer's reading, an
ENGINEERING FIXTURE, NOT APPROVED FOR RELEASE, so no cleaned take is kept. Every media output is downloaded, checked
against its sha256 and measured in memory, and only the numbers, the JSON reports and the sha256 sums are written.

Run it against an engine that is already serving, as the ``identity`` job in doors.yml does:

    python3 ci/identity_check.py --tenants-file <data>/tenants.json --out out

Standard library only, in the style of ``first_render.py``, whose engine client and walk it reuses. The fixture is
fetched over https when the check runs. It is checked against its pinned sha256 and byte count before it is
uploaded, and nothing is used that does not match. ``--fixtures`` names a JSON file that replaces any of the pins
below, ``{name: {url, sha256, bytes}}``. ``--cache`` keeps the downloads between runs.

What must hold, or the check fails:

- **face**: refused ``CONSENT_REQUIRED`` without permission; with a true record, the composite of a drawn plate through
  a drawn matte has ``outside_matte_max_abs_diff`` 0 in the op's report, and 0 again after the lossless FFV1 encode.
- **voice**: refused ``CONSENT_REQUIRED`` without permission; with a true record, the converted take has exactly the
  source's sample count, and its global lag against the source is within 2,000 samples (one 24 fps frame at 48 kHz).
- **clean**: the cleaned take has the input's sample rate, channel count and sample count, read from its own header.

Writes ``<out>/summary.md``, ``<out>/report.json`` (signed links removed), ``<out>/ops.json``, ``<out>/host.json``,
``<out>/files/`` (the JSON outputs only, with ``SHA256SUMS`` of every output, media included) and ``<out>/calls/``
(each call that did not succeed: its receipt and log).
Exit 0 only when every step passed.
"""
from __future__ import annotations

import argparse
import io
import json
import math
import random
import struct
import sys
import time
import urllib.request
import wave
from array import array
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from first_render import RUN, Engine, Fail, Walk, first_key, redact_signed_links, sha256, write_json_receipt, write_lf  # noqa: E402

#: The fetched fixture, in the public domain: ``{name: {url, sha256, bytes, about}}``.
FIXTURES: dict[str, dict[str, Any]] = {
    "clean_take": {
        "url": "https://archive.org/download/art_of_war_librivox/art_of_war_01-02_sun_tzu_64kb.mp3",
        "sha256": "6cb289fa9a13cfc94b18e8a89159da687c60db88c2b6377311f9bc5664d5492f", "bytes": 4055167,
        "about": "a LibriVox reading (public domain) with its own room noise"},
}

#: The synthetic shot: a moving test pattern, a white box as its matte and another pattern, with alpha, as the plate.
FACE_FRAMES = 24
PATTERNS = ("target.webm", "matte.webm", "plate.webm")
#: ``sandbox.run`` draws them with the image's FFmpeg: ``ffmpeg.run`` names no VP9 encoder, and the plate must be VP9.
DRAW = b"""set -eu
draw() { ffmpeg -nostdin -y -v error -f lavfi -i "$1" -c:v libvpx-vp9 -pix_fmt "$2" -auto-alt-ref 0 -b:v 0 -crf "$3" "out/$4"; }
draw "testsrc2=duration=1:size=320x240:rate=24" yuv420p 20 target.webm
draw "color=black:s=320x240:r=24:d=1,drawbox=x=100:y=60:w=120:h=120:color=white:t=fill" yuv420p 10 matte.webm
draw "testsrc2=duration=1:size=320x240:rate=24,hue=h=90,format=yuva420p" yuva420p 20 plate.webm
"""
#: What each operation's record must grant, and the input params it is bound to by sha256 (``worker/consent_record.py``).
FACE_ROLES = ("face_rights", "target_rights", "non_deceptive")
VOICE_ROLES = ("voice_owner", "performance_rights", "non_deceptive")
#: How far the converted take may sit from the source: one frame at 24 fps, at 48 kHz.
MAX_LAG_SAMPLES = 2000
USER_AGENT = "render-identity-check/1 (Python urllib)"


def consent_record(roles: tuple[str, ...], inputs: dict[str, dict[str, Any]], *, held: bool) -> bytes:
    """The ``render.consent.v1`` record for ``inputs`` (``{param: upload}``). ``held`` True is for synthetic inputs only:
    it grants every role, truthfully, since nobody is shown or heard. False grants nothing and says why."""
    document = ("synthetic test inputs: patterns drawn by FFmpeg and computed tones; nobody is shown or heard" if held else
                "none: this record says that no permission is held, so the engine must refuse it")
    return json.dumps({"schema": "render.consent.v1", "project": "render-box identity check (synthetic)",
                       "document": document, **dict.fromkeys(("disclosure", *roles), held),
                       "inputs": {param: item["sha256"] for param, item in inputs.items()}}, sort_keys=True).encode()


def synthetic_voice(pitch_hz: float, seed: int, seconds: float = 8.0, rate: int = 48000) -> bytes:
    """A 16-bit mono WAV of a harmonic tone in syllable-like bursts with pauses between them: a loudness that rises and
    falls unevenly, so a lag against it can be measured, and no person's voice."""
    draw, total = random.Random(seed), int(seconds * rate)
    samples = array("h", bytes(2 * total))
    at = int(0.1 * rate)
    while at < total:
        length = int(draw.uniform(0.12, 0.34) * rate)
        level, step = draw.uniform(0.35, 1.0), 2 * math.pi * pitch_hz * draw.uniform(0.92, 1.08) / rate
        for k in range(min(length, total - at)):
            tone = sum(math.sin(step * n * k) / n for n in (1, 2, 3, 4))
            samples[at + k] = int(9000 * level * math.sin(math.pi * k / length) ** 2 * tone)
        at += length + int(draw.choice((0.03, 0.06, 0.25)) * rate)
    if sys.byteorder == "big":
        samples.byteswap()
    stream = io.BytesIO()
    with wave.open(stream, "wb") as out:
        out.setnchannels(1)
        out.setsampwidth(2)
        out.setframerate(rate)
        out.writeframes(samples.tobytes())
    return stream.getvalue()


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

    def refused(self, op: str, inputs: dict[str, dict[str, Any]], roles: tuple[str, ...], params: dict[str, Any],
                extra: list[dict[str, Any]], tag: str) -> None:
        """The call with a record that grants nothing must be refused ``CONSENT_REQUIRED``, as it is sent or as it ends."""
        record = self.upload("no_consent.json", consent_record(roles, inputs, held=False))
        body = {"schema": "render.call.v2", "op": op, "op_version": self.ops[op]["version"],
                "idempotency_key": f"identity-{RUN}-{tag}", "inputs": [*inputs.values(), *extra, record],
                "params": {**params, "consent": "no_consent.json"}, "limits": {"wall_s": 300}}
        status, rec = self.e.json("POST", "/render/calls", body)
        deadline = time.time() + 900
        while status < 300 and rec.get("state") in ("queued", "running") and time.time() < deadline:
            rec = self.e.json("POST", f"/render/calls/{rec['call_id']}/wait?seconds=45")[1]
        said = json.dumps(rec if status >= 300 else rec.get("error"))
        if (status < 300 and rec.get("state") != "failed") or "CONSENT_REQUIRED" not in said:
            raise Fail(f"{op} without permission was not refused CONSENT_REQUIRED: {status} {rec.get('state')} {said[:300]}")

    def face(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            op = "video.face_replace"
            why = self.usable(op)
            if why:
                raise Fail(why)
            made = self.call("sandbox.run", [self.upload("draw.sh", DRAW)], {"runtime": "bash", "entry": "draw.sh"}, "draw")
            drawn = {name: self.upload(name, self.fetch(made, name)[1]) for name in PATTERNS}
            bound = {"video": drawn["target.webm"], "replacement": drawn["plate.webm"]}
            params = {"video": "target.webm", "replacement": "plate.webm", "edited_matte": "matte.webm", "lossless": True}
            self.refused(op, bound, FACE_ROLES, params, [drawn["matte.webm"]], "face-refused")
            consent = self.upload("consent.json", consent_record(FACE_ROLES, bound, held=True))
            rec = self.long_call(op, [*drawn.values(), consent], {**params, "consent": "consent.json"}, "face", 900)
            report = json.loads(self.fetch(rec, "report.json")[1])
            outside = report.get("outside_matte_max_abs_diff")
            after = (report.get("lossless") or {}).get("outside_matte_max_abs_diff_after_ffv1")
            if outside != 0 or after != 0:
                raise Fail(f"pixels outside the matte changed: {outside} in memory, {after} after FFV1")
            if report.get("replaced_frames") != FACE_FRAMES or not report.get("matte_pixels_touched"):
                raise Fail(f"{report.get('replaced_frames')} of {FACE_FRAMES} frames were replaced, "
                           f"{report.get('matte_pixels_touched')} matte pixels touched")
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
            return (f"refused CONSENT_REQUIRED without permission; synthetic plate: {report['replaced_frames']} frames, "
                    f"outside the matte 0 (0 after FFV1), {report.get('codec')} composite of {len(body)} bytes",
                    {"composite": {"bytes": len(body), "sha256": sha256(body)}})
        self.run("face", go)

    def voice(self) -> None:
        def go() -> tuple[str, dict[str, Any]]:
            op = "audio.voice_convert"
            why = self.usable(op)
            if why:
                raise Fail(why)
            take_in = synthetic_voice(140, 1)
            facts = wav_facts(take_in)
            bound = {"source": self.upload("source.wav", take_in),
                     "target": self.upload("target.wav", synthetic_voice(220, 2))}
            params = {"source": "source.wav", "target": "target.wav"}
            self.refused(op, bound, VOICE_ROLES, params, [], "voice-refused")
            consent = self.upload("consent.json", consent_record(VOICE_ROLES, bound, held=True))
            rec = self.long_call(op, [*bound.values(), consent], {**params, "consent": "consent.json"}, "voice", 900)
            name, take = self.fetch(rec, "converted.wav")
            got = wav_facts(take)
            timing = json.loads(self.fetch(rec, "timing.json")[1])
            lag = timing.get("global_lag_samples")
            if got["samples"] != facts["samples"]:
                raise Fail(f"the converted take has {got['samples']} samples, the source {facts['samples']}")
            if not isinstance(lag, int) or abs(lag) > MAX_LAG_SAMPLES:
                raise Fail(f"the converted take lags the source by {lag} samples (at most {MAX_LAG_SAMPLES})")
            return (f"refused CONSENT_REQUIRED without permission; synthetic voices: {got['samples']} samples at "
                    f"{got['rate']} Hz, the source's count; global lag {lag} samples",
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
        lines += ["", "The face and voice steps run on drawn patterns and computed tones; nobody is shown or heard. The fetched "
                  "fixture (public domain, checked by sha256) is an engineering fixture, not approved for release, so no "
                  "cleaned take is kept here, only numbers and sha256 sums.", ""]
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
