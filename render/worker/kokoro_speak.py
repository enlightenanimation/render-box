"""``audio.speak.cpu``: written lines in a preset voice with Kokoro-82M (Apache-2.0) on CPU.

Run by ``tool_run.py speak_kokoro`` in the Kokoro venv the image adds (``images/render_cpu.sh``), offline, from the
pinned model folder. Reads the call's params as JSON on its first argument and writes ``out/line_NN_take_01.wav``
(24 kHz mono 16-bit: the model's own rate) and ``out/report.json``. English voices only (American ``a*`` and British
``b*`` presets); no voice design, no direction, no cloning.

Words outside misaki's lexicon are spelled out by the ``espeak-ng`` program (GPL-3.0-or-later), run as a separate process
on one word at a time. misaki's own ``espeak`` module would load that library into this process through ``phonemizer``;
``espeak_module`` takes its place before Kokoro is imported, and the image installs neither package.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import types
import wave
from pathlib import Path

#: The preset voices of Kokoro-82M's American (a) and British (b) English, by name.
VOICES = ("af_heart", "af_bella", "af_nicole", "af_sarah", "af_sky", "am_adam", "am_michael", "am_fenrir", "am_puck",
          "bf_emma", "bf_isabella", "bm_george", "bm_lewis", "bm_fable")
RATE = 24000
MOST_LINES = 20
MOST_CHARS = 1000


def fail(code: str, text: str) -> None:
    print(json.dumps({"error": code, "message": text[:500]}), file=sys.stderr)
    sys.exit(3)


#: espeak-ng's phonemes (tied by ``^``) as the ones Kokoro was trained on: the table of misaki 0.9.4 (Apache-2.0).
PHONES = sorted({"ʔˌn\u0329": "ʔn", "ʔn\u0329": "ʔn", "a^ɪ": "I", "a^ʊ": "W", "d^ʒ": "ʤ", "e^ɪ": "A", "e": "A", "t^ʃ": "ʧ",
                 "ɔ^ɪ": "Y", "ə^l": "ᵊl", "ʲo": "jo", "ʲə": "jə", "ʲ": "", "ɚ": "əɹ", "r": "ɹ", "x": "k", "ç": "k",
                 "ɐ": "ə", "ɬ": "l", "\u0303": ""}.items(), key=lambda kv: -len(kv[0]))
PHONES_GB = (("iə", "ɪə"), ("ə^ʊ", "Q"))
PHONES_US = (("o^ʊ", "O"), ("ɜːɹ", "ɜɹ"), ("ɜː", "ɜɹ"), ("ɪə", "iə"), ("ː", ""))


#: One unit of the model's own sound lengths (s): 600 samples at 24 kHz.
SOUND_S = 0.025


def kokoro_phones(ipa: str, british: bool) -> str:
    """espeak-ng's IPA for one word in Kokoro's own phonemes."""
    ps = " ".join(re.sub(r"\([a-z-]+\)", "", ipa).split())          # (fr) and (en) mark a word it reads as another language's
    if british:
        ps = ps.replace("e^ə", "ɛː")                                  # before the table's e, which would take it apart
    for old, new in PHONES:
        ps = ps.replace(old, new)
    ps = re.sub("(\\S)\u0329", "ᵊ\\1", ps).replace("\u0329", "")
    for old, new in PHONES_GB if british else PHONES_US:
        ps = ps.replace(old, new)
    return ps.replace("o", "ɔ").replace("ɾ", "T").replace("ʔ", "t").replace("^", "")


def espeak_module(program: str, spelled: dict[str, str]) -> types.ModuleType:
    """What Kokoro imports as ``misaki.espeak``: the fallback alone, with the word handed to the program on its standard
    input. ``spelled`` collects each word it was asked for."""

    class EspeakFallback:
        def __init__(self, british: bool, version: str | None = None) -> None:
            self.british = british

        def __call__(self, token):
            done = subprocess.run([program, "-q", "--ipa", "--tie=^", "-v", "en-gb" if self.british else "en-us", "--stdin"],
                                  input=token.text + "\n", capture_output=True, text=True, timeout=30)
            ps = kokoro_phones(done.stdout, self.british)
            if done.returncode != 0 or not ps:
                fail("SPEECH_WORD", f"espeak-ng could not spell out {token.text!r}: {done.stderr.strip()[:200]}")
            spelled[token.text] = ps
            return ps, 2

    module = types.ModuleType("misaki.espeak")
    module.EspeakFallback = EspeakFallback
    return module


def lines_of(script: Path) -> list[dict]:
    try:
        doc = json.loads(script.read_text())
    except ValueError as error:
        fail("BAD_REQUEST", f"the script is not JSON: {error}")
    lines = doc.get("lines") if isinstance(doc, dict) else None
    if not isinstance(lines, list) or not 1 <= len(lines) <= MOST_LINES:
        fail("BAD_REQUEST", f"the script is {{lines: [{{text, voice?, speed?}}]}}, 1 to {MOST_LINES} lines")
    for k, line in enumerate(lines):
        if not isinstance(line, dict) or not isinstance(line.get("text"), str) or not 0 < len(line["text"]) <= MOST_CHARS:
            fail("BAD_REQUEST", f"lines[{k}].text is 1 to {MOST_CHARS} characters")
        if line.get("design") or line.get("direction"):
            fail("BAD_REQUEST", f"lines[{k}]: the kokoro engine reads no design or direction; use a preset voice")
        voice = line.get("voice") or "af_heart"
        if voice not in VOICES:
            fail("BAD_REQUEST", f"lines[{k}].voice is one of {', '.join(VOICES)}")
        speed = line.get("speed", 1.0)
        if isinstance(speed, bool) or not isinstance(speed, (int, float)) or not 0.5 <= speed <= 2.0:
            fail("BAD_REQUEST", f"lines[{k}].speed is 0.5 to 2")
    return lines


def main(argv: list[str]) -> int:
    params = json.loads(Path(argv[0]).read_text())
    model = Path(argv[1])
    lines = lines_of(Path(params["script"]))
    if not (model / "kokoro-v1_0.pth").is_file() or not (model / "config.json").is_file():
        fail("NOT_IN_IMAGE", "this engine has no Kokoro-82M model folder")
    program = shutil.which("espeak-ng")
    if program is None:
        fail("NOT_IN_IMAGE", "this engine has no espeak-ng program, which spells out words outside Kokoro's lexicon")
    os.environ.setdefault("HF_HUB_OFFLINE", "1")
    spelled: dict[str, str] = {}
    sys.modules["misaki.espeak"] = espeak_module(program, spelled)
    import numpy as np  # noqa: PLC0415
    from kokoro import KModel, KPipeline  # noqa: PLC0415

    kmodel = KModel(config=str(model / "config.json"), model=str(model / "kokoro-v1_0.pth")).eval()
    pipes: dict[str, object] = {}
    out = Path("out")
    out.mkdir(exist_ok=True)
    report = []
    for n, line in enumerate(lines, 1):
        voice = line.get("voice") or "af_heart"
        lang = voice[0]
        if lang not in pipes:
            pipes[lang] = KPipeline(lang_code=lang, model=kmodel, repo_id="hexgrad/Kokoro-82M")
        pack = str(model / "voices" / f"{voice}.pt")
        parts, words, sounds, past = [], [], [], 0.0
        for r in pipes[lang](line["text"], voice=pack, speed=float(line.get("speed", 1.0))):
            if r.audio is None:
                continue
            parts.append(np.asarray(r.audio, dtype=np.float32))
            words += [{"word": t.text, "start": round(past + t.start_ts, 3), "end": round(past + t.end_ts, 3)}
                      for t in r.tokens or [] if t.start_ts is not None and t.end_ts is not None and t.phonemes]
            if r.pred_dur is not None:            # how long the model held each sound, its start mark first
                held = [float(d) * SOUND_S for d in r.pred_dur]
                at = past + held[0]
                for sound, d in zip((c for c in r.phonemes if c in kmodel.vocab), held[1:]):
                    sounds.append([sound, round(at, 3), round(at + d, 3)])
                    at += d
            past += len(parts[-1]) / RATE
        if not parts:
            fail("SPEECH_EMPTY", f"line {n} gave no audio")
        audio = np.concatenate(parts)
        name = f"line_{n:02d}_take_01.wav"
        with wave.open(str(out / name), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((np.clip(audio, -1.0, 1.0) * 32767).astype("<i2").tobytes())
        # the model's own word times: face.visemes, face.expression's accents and motion.gesture take them as a transcript
        (out / f"line_{n:02d}_take_01.words.json").write_text(json.dumps({"text": line["text"], "words": words, "sounds": sounds},
                                                                         ensure_ascii=False, indent=1))
        report.append({"file": name, "voice": voice, "seconds": round(len(audio) / RATE, 3)})
    (out / "report.json").write_text(json.dumps({"schema": "render.speak_report.v1", "engine": "kokoro",
                                                 "model": "Kokoro-82M (Apache-2.0)", "rate_hz": RATE, "lines": report,
                                                 "outside_lexicon": spelled},
                                                indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
