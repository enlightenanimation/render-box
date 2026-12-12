"""Assemble the animatic's timeline from boards, cards and scratch audio, check its timing, and write the encode script.

    python3 assemble_animatic.py spec.json [--encode]
spec (studio.animatic_in.v1):
    {fps, width, height, runtime_s, words_per_s?: 2.5,
     shots: [{id, scene, board, duration_frames, ending_image?: true, ending_frame?: 0}],  film order, from the cards
     lines: [{id, shot, at_frame, speaker, line, wav | null}],              at_frame counts from the shot's first frame
     silences: [{id, shot, at_frame, frames, floor_dbfs?: [-70, -55]}],    planned drop-outs, from the cards
     music: {wav, mid?, from_score?: true} | null,
     locks: {motif: motif.mid, tempo_map: tempo_map.mid, pitch_to_hue: curves/pitch_to_hue.json}}
A line's length is its take's real length, read from the WAV header, when wav is set; only a line with wav null
gets the placeholder of its words / words_per_s. A line must start at least 6 frames after its shot's cut and end at
least 6 frames before the next one, and must not overlap the line before.
Writes under out/: animatic.otio (OpenTimelineIO JSON), cuts.json (studio.cuts.v1), cues.json (studio.cues.v1, with
silences as {stem: "ambience", type: "silence"}), locks.json (sha256 of each locked file), report.json
(studio.report.v1, kind "animatic") and encode.sh. Without --encode it checks timing only and writes no frames.
With --encode (and no failed blocker) it links one frame per board frame under out/frames/ and runs encode.sh in the
same call (ffmpeg and ffprobe on PATH), which writes out/stems/dialogue.wav, out/stems/music.wav and
out/animatic.mp4 (or .webm where ffmpeg has no libx264) and always removes the frame links, so the call
returns about ten outputs, under sandbox.run's 64. Standard library only. Exit 1 when a timing blocker fails or the
encode fails.
"""
from __future__ import annotations

import hashlib
import json
import os
import shlex
import sys
from pathlib import Path


def rt(value: float, rate: float) -> dict:
    return {"OTIO_SCHEMA": "RationalTime.1", "rate": float(rate), "value": float(value)}


def clip(name: str, target: str, frames: int, fps: float, metadata: dict) -> dict:
    return {"OTIO_SCHEMA": "Clip.2", "name": name, "metadata": metadata, "enabled": True, "effects": [],
            "markers": [], "source_range": {"OTIO_SCHEMA": "TimeRange.1", "start_time": rt(0, fps),
                                            "duration": rt(frames, fps)},
            "media_references": {"DEFAULT_MEDIA": {"OTIO_SCHEMA": "ExternalReference.1", "name": "", "metadata": {},
                                                   "target_url": target, "available_range": None}},
            "active_media_reference_key": "DEFAULT_MEDIA"}


def gap(frames: int, fps: float) -> dict:
    return {"OTIO_SCHEMA": "Gap.1", "name": "", "metadata": {}, "enabled": True, "effects": [], "markers": [],
            "source_range": {"OTIO_SCHEMA": "TimeRange.1", "start_time": rt(0, fps), "duration": rt(frames, fps)}}


def track(name: str, kind: str, children: list[dict]) -> dict:
    return {"OTIO_SCHEMA": "Track.1", "name": name, "kind": kind, "metadata": {}, "enabled": True, "effects": [],
            "markers": [], "source_range": None, "children": children}


def wav_seconds(path: str) -> float:
    """Length of a RIFF WAV from its fmt and data chunks (PCM of any width or float), standard library only."""
    data = Path(path).read_bytes()
    if data[:4] != b"RIFF" or data[8:12] != b"WAVE":
        raise ValueError(f"{path} is not a RIFF WAV")
    pos, rate, align, size = 12, None, None, None
    while pos + 8 <= len(data):
        cid, n = data[pos:pos + 4], int.from_bytes(data[pos + 4:pos + 8], "little")
        if cid == b"fmt ":
            rate = int.from_bytes(data[pos + 12:pos + 16], "little")
            align = int.from_bytes(data[pos + 20:pos + 22], "little")
        elif cid == b"data":
            size = min(n, len(data) - pos - 8)
        pos += 8 + n + (n & 1)
    if not (rate and align and size is not None):
        raise ValueError(f"{path} has no fmt or data chunk")
    return size / align / rate


def sha(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def result(cid: str, kind: str, problems: list[str], value: object, limit: object, where: list[dict]) -> dict:
    return {"id": cid, "kind": kind, "status": "fail" if problems else "pass", "value": value, "limit": limit,
            "where": where, "tool": "assemble_animatic", **({"reason": "; ".join(problems)} if problems else {})}


def main(argv: list[str]) -> int:
    encode = "--encode" in argv
    argv = [a for a in argv if a != "--encode"]
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__)
        return 2
    spec = json.loads(Path(argv[0]).read_text())
    fps, wps = float(spec["fps"]), float(spec.get("words_per_s", 2.5))
    out = Path("out")
    out.mkdir(parents=True, exist_ok=True)

    start, frame = {}, 0
    for shot in spec["shots"]:
        start[shot["id"]] = frame
        frame += int(shot["duration_frames"])
    total = frame
    where = lambda f0, f1, cue: {"t0": round(f0 / fps, 3), "t1": round(f1 / fps, 3), "cue": cue}  # noqa: E731

    cues, lines_track, cursor, checks, fits = [], [], 0, [], []
    for line in sorted(spec.get("lines", []), key=lambda x: start[x["shot"]] + x["at_frame"]):
        shot = next(s for s in spec["shots"] if s["id"] == line["shot"])
        f0 = start[line["shot"]] + int(line["at_frame"])
        seconds = wav_seconds(line["wav"]) if line.get("wav") else len(line["line"].split()) / wps
        length = max(1, round(seconds * fps))
        f1 = f0 + length
        end_of_shot = start[line["shot"]] + int(shot["duration_frames"])
        if int(line["at_frame"]) < 6:
            fits.append(f"{line['id']}: starts {line['at_frame']} frames after its shot's cut (at least 6)")
        if f0 < cursor or f1 + 6 > end_of_shot:
            fits.append(f"{line['id']}: frames {f0}-{f1} overlap the previous line or end within 6 frames of the cut "
                        f"at {end_of_shot}")
        cues.append({"id": line["id"], "stem": "dialogue", "type": "dialogue", "in": f0, "out": f1,
                     "scene": shot["scene"], "sync": "soft", "line": line["line"], "speaker": line["speaker"]})
        lines_track += ([gap(f0 - cursor, fps)] if f0 > cursor else []) + [
            clip(line["id"], line.get("wav") or "silence", length, fps, {"speaker": line["speaker"]})]
        cursor = max(cursor, f1)
    silent = []
    for quiet in spec.get("silences", []):
        shot = next(s for s in spec["shots"] if s["id"] == quiet["shot"])
        f0 = start[quiet["shot"]] + int(quiet["at_frame"])
        f1 = f0 + int(quiet["frames"])
        end_of_shot = start[shot["id"]] + int(shot["duration_frames"])
        if int(quiet["at_frame"]) < 0 or int(quiet["frames"]) < 1 or f1 > end_of_shot:
            silent.append(f"{quiet['id']}: silence frames {f0}-{f1} fall outside shot {shot['id']}")
        cues.append({"id": quiet["id"], "stem": "ambience", "type": "silence", "in": f0, "out": f1,
                     "scene": shot["scene"], "floor_dbfs": quiet.get("floor_dbfs", [-70, -55])})
    fits += silent
    music = spec.get("music")
    if music:
        cues.append({"id": "temp_score", "stem": "music", "type": "music", "in": 0, "out": total, "sync": "none"})

    timeline = {"OTIO_SCHEMA": "Timeline.1", "name": "animatic", "metadata": {"fps": fps}, "global_start_time": None,
                "tracks": {"OTIO_SCHEMA": "Stack.1", "name": "tracks", "metadata": {}, "enabled": True,
                           "effects": [], "markers": [], "source_range": None, "children": [
                               track("boards", "Video", [clip(s["id"], s["board"], int(s["duration_frames"]), fps,
                                                              {"scene": s["scene"]}) for s in spec["shots"]]),
                               track("dialogue", "Audio", lines_track),
                               track("music", "Audio", [clip("temp_score", music["wav"], total, fps, {})] if music else [])]}}
    (out / "animatic.otio").write_text(json.dumps(timeline, indent=1))
    cuts = {"schema": "studio.cuts.v1", "fps": fps, "frames": total,
            "cuts": [{"frame": start[s["id"]], "scene": s["scene"]} for s in spec["shots"][1:]]}
    (out / "cuts.json").write_text(json.dumps(cuts, indent=1))
    (out / "cues.json").write_text(json.dumps({"schema": "studio.cues.v1", "fps": fps,
                                               "music_from_score": bool(music and music.get("from_score", True)),
                                               "cues": cues}, indent=1))
    locks = {name: {"path": path, "sha256": sha(path)} for name, path in spec.get("locks", {}).items()}
    (out / "locks.json").write_text(json.dumps({"schema": "studio.animatic_locks.v1", "locks": locks}, indent=1))

    want = round(float(spec["runtime_s"]) * fps)
    off = total / want - 1
    checks.append(result("animatic.duration", "blocker",
                         [f"{total} frames against {want} ({off:+.2%})"] if abs(off) > 0.02 else [],
                         {"frames": total, "brief_frames": want, "off": round(off, 4)}, 0.02, []))
    endings = [s for s in spec["shots"] if s.get("ending_image")]
    at = {s["id"]: start[s["id"]] + int(s.get("ending_frame", 0)) for s in endings}
    late = [i for i, f in at.items() if f < 0.9 * total]
    checks.append(result("animatic.ending", "blocker",
                         ["no shot carries ending_image"] if not endings
                         else [f"{i}: the ending image lands at {at[i] / total:.1%}" for i in late],
                         {i: round(f / total, 4) for i, f in at.items()}, 0.9,
                         [where(start[s["id"]], start[s["id"]] + int(s["duration_frames"]), s["id"]) for s in endings]))
    checks.append(result("animatic.line_fit", "blocker", fits, len(fits),
                         "6 frames after the cut, 6 frames before the next, no overlap; silences inside their shot",
                         [where(c["in"], c["out"], c["id"]) for c in cues if c["type"] in ("dialogue", "silence")]))
    short = [s["id"] for s in spec["shots"] if int(s["duration_frames"]) < fps]
    checks.append(result("animatic.short_shot", "warning", [f"{i} is under 1 s" for i in short], short, fps,
                         [where(start[i], start[i] + int(next(s for s in spec["shots"] if s["id"] == i)
                                                         ["duration_frames"]), i) for i in short]))
    failed = [c["id"] for c in checks if c["kind"] == "blocker" and c["status"] == "fail"]
    report = {"schema": "studio.report.v1", "kind": "animatic",
              "inputs": {argv[0]: sha(argv[0]), **{s["board"]: sha(s["board"]) for s in spec["shots"]},
                         **{x["wav"]: sha(x["wav"]) for x in spec.get("lines", []) if x.get("wav")}},
              "code_digest": sha(__file__), "thresholds": {"duration": 0.02, "ending": 0.9, "words_per_s": wps},
              "thresholds_sha256": hashlib.sha256(json.dumps({"duration": 0.02, "ending": 0.9, "words_per_s": wps},
                                                             sort_keys=True).encode()).hexdigest(),
              "checks": checks, "blockers_failed": failed,
              "warnings_raised": [{"id": c["id"]} for c in checks if c["kind"] == "warning" and c["status"] == "fail"],
              "verdict": "fail" if failed else "pass"}
    (out / "report.json").write_text(json.dumps(report, indent=1))
    (out / "encode.sh").write_text(encode_script(spec, cues, total, fps))
    for c in checks:
        print(f"{c['id']:<20} {c['status']:<5} {c.get('reason', '')}")
    if failed:
        return 1
    if not encode:
        return 0
    frames, n = out / "frames", 0
    frames.mkdir(exist_ok=True)
    try:
        for shot in spec["shots"]:
            for _ in range(int(shot["duration_frames"])):
                n += 1
                os.symlink(os.path.relpath(Path(shot["board"]).resolve(), frames.resolve()), frames / f"f{n:05d}.png")
        import subprocess
        return subprocess.run(["bash", str(out / "encode.sh")], check=False).returncode
    finally:
        if frames.exists():
            for link in frames.iterdir():
                link.unlink()
            frames.rmdir()


def encode_script(spec: dict, cues: list[dict], total: int, fps: float) -> str:
    """Bash for the encode sandbox: 48 kHz stereo stems (dialogue, music) and the picture with a temp mix."""
    q, seconds = shlex.quote, total / fps
    inputs, chains, labels = [], [], []
    for i, cue in enumerate(c for c in cues if c["stem"] == "dialogue"):
        wav = next(x.get("wav") for x in spec["lines"] if x["id"] == cue["id"])
        dur = (cue["out"] - cue["in"]) / fps
        inputs.append(f"-i {q(wav)}" if wav else f"-f lavfi -t {dur:.3f} -i anullsrc=r=48000:cl=stereo")
        ms = round(cue["in"] / fps * 1000)
        chains.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={ms}|{ms}[d{i}]")
        labels.append(f"[d{i}]")
    lines = ["#!/usr/bin/env bash", "# Made by assemble_animatic.py; run with every board and wav as inputs.",
             "set -euo pipefail", "trap 'rm -rf out/frames' EXIT", "mkdir -p out/stems", f"DUR={seconds:.3f}"]
    if labels:
        graph = ";".join(chains) + f";{''.join(labels)}amix=inputs={len(labels)}:normalize=0,apad,atrim=end={seconds:.3f}[d]"
        lines.append(f"ffmpeg -v error -y {' '.join(inputs)} -filter_complex {q(graph)} -map '[d]' "
                     "-ar 48000 -c:a pcm_s24le out/stems/dialogue.wav")
    else:
        lines.append(f"ffmpeg -v error -y -f lavfi -t {seconds:.3f} -i anullsrc=r=48000:cl=stereo "
                     "-c:a pcm_s24le out/stems/dialogue.wav")
    music = spec.get("music")
    if music:
        lines.append(f"ffmpeg -v error -y -i {q(music['wav'])} -af 'aresample=48000,aformat=channel_layouts=stereo,"
                     f"apad,atrim=end={seconds:.3f}' -c:a pcm_s24le out/stems/music.wav")
    else:
        lines.append(f"ffmpeg -v error -y -f lavfi -t {seconds:.3f} -i anullsrc=r=48000:cl=stereo "
                     "-c:a pcm_s24le out/stems/music.wav")
    size = f"{int(spec['width'])}:{int(spec['height'])}"
    lines += [
        "if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q libx264; then",
        "  VC='-c:v libx264 -crf 20 -pix_fmt yuv420p'; AC='-c:a aac -b:a 192k'; EXT=mp4",
        "else",
        "  VC='-c:v libvpx-vp9 -crf 32 -b:v 0 -pix_fmt yuv420p'; AC='-c:a libopus -b:a 160k'; EXT=webm",
        "fi",
        f"ffmpeg -v error -y -framerate {fps:g} -i out/frames/f%05d.png -i out/stems/dialogue.wav "
        "-i out/stems/music.wav -filter_complex "
        f"\"[0:v]scale={size}:force_original_aspect_ratio=decrease,pad={size}:(ow-iw)/2:(oh-ih)/2,setsar=1[v];"
        "[2:a]volume=-12dB[m];[1:a][m]amix=inputs=2:normalize=0[a]\" "
        "-map '[v]' -map '[a]' $VC $AC -t \"$DUR\" \"out/animatic.$EXT\"",
        f"test \"$(ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames -of csv=p=0 "
        f"out/animatic.$EXT)\" = {total} || {{ echo 'frame count is not {total}' >&2; exit 1; }}",
    ]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
