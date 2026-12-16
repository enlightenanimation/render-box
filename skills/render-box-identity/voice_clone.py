"""Consent-bound reference voice transfer and independent readback on a self-hosted Render Box."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import wave

sys.path.insert(0, str(Path(__file__).resolve().parent))
from identity_common import as_input, check_consent, consent_template, engine_record, make_client, upload_checked  # noqa: E402

ROLES = ("voice_owner", "performer", "others")
OPS = ("audio.voice_convert", "audio.speaker_match")
RATES = (8000, 11025, 16000, 22050, 24000, 32000, 44100, 48000, 88200, 96000)


def inspect_wav(path: Path, role: str) -> tuple[int, int]:
    if path.suffix.lower() != ".wav":
        raise ValueError("Use uncompressed PCM WAV inputs.")
    with wave.open(str(path), "rb") as wav:
        rate, frames = wav.getframerate(), wav.getnframes()
        # The independent speaker reader needs at least one second.
        if rate not in RATES or wav.getnchannels() not in (1, 2) or wav.getsampwidth() not in (2, 3, 4):
            raise ValueError("Use a common sample rate, mono or stereo, and 16, 24 or 32 bit PCM.")
        if role == "source" and not rate <= frames <= rate * 300:
            raise ValueError("Use a source of 1 to 300 seconds for conversion and speaker review.")
        if role == "target" and frames < 3 * rate:
            raise ValueError("Use at least 3 seconds of clean reference speech, ideally 10 or more.")
        wav.setpos(frames - 1)
        if len(wav.readframes(1)) != wav.getsampwidth() * wav.getnchannels():
            raise ValueError("Truncated WAV data.")
        return rate, frames


def clone(api, files: dict, hashes: dict, opts: dict, source_format: tuple[int, int], record=None) -> dict:
    """``record`` is (the checked local consent file, the project): the engine's own record is made from it and sent
    with the conversion, which the engine refuses without it."""
    api.require(OPS)
    slots = upload_checked(api, files, hashes)
    params = {role: slot["name"] for role, slot in slots.items()}
    ok = [engine_record(api, record[0], record[1], OPS[0], "convert", **slots)] if record else []
    converted = api.run(OPS[0], {**params, **opts, **({"consent": ok[0]["name"]} if ok else {})}, "convert",
                        inputs=[*slots.values(), *ok])
    take = api.one(converted, "out/converted.wav")
    report = json.loads(api.take(api.one(converted, "out/report.json"), "review/conversion.json"))
    length = report["length"]
    if (report["op"] != OPS[0] or any(report["inputs"][k]["sha256"] != sha for k, sha in hashes.items())
            or take["sha256"] != report["outputs"]["out/converted.wav"]["sha256"]
            or length["equal_to_source"] is not True
            or (length["rate"], length["take_samples_written"]) != source_format):
        raise ValueError("Conversion report disagrees with approved inputs, take digest or source sample count.")
    timing = json.loads(api.take(api.one(converted, "out/timing.json"), "review/timing.json"))
    reference = slots["target"]
    subject = as_input("converted.wav", take)
    checked = api.run(OPS[1], {"subject": subject["name"], "reference": reference["name"]},
                      "speaker", inputs=[subject, reference])
    score = json.loads(api.take(api.one(checked, "out/report.json"), "review/speaker.json"))
    if score["op"] != OPS[1] or timing["rate"] != source_format[0]:
        raise ValueError("Unexpected review report.")
    warnings = []
    if timing["within_frame"] is not True:
        warnings.append("Global lag exceeds one frame at 24 fps.")
    if not score["windows"]:
        warnings.append("No usable speaker windows.")
    cosines = [score["whole_cosine"], *(row["cosine"] for row in score["windows"])]
    if (score["same_speaker_from"] != 0.25
            or not all(type(value) in (int, float) and -1 <= value <= 1 for value in cosines)):
        raise ValueError("Invalid speaker similarity.")
    if min(cosines) < score["same_speaker_from"]:
        warnings.append("Speaker similarity falls below the reference threshold.")
    # Do not download the engine's separate source_se or target_se voice embeddings.
    api.take(take, "review/altered.wav")
    return {"take": "review/altered.wav", "sha256": take["sha256"], "altered": True,
            "global_lag_samples": timing["global_lag_samples"], "whole_cosine": score["whole_cosine"],
            "warnings": warnings, "status": "hold" if warnings else "review", "review_required": True,
            "disclosure": "Listen for wording, timing and identity. Label as altered. No watermark was added."}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="performed words and timing, PCM WAV")
    parser.add_argument("--target", required=True, type=Path, help="cleared voice reference, PCM WAV")
    parser.add_argument("--project", required=True)
    parser.add_argument("--tau", type=float, default=0.3)
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--consent", type=Path, help="local JSON record matching the dry run")
    parser.add_argument("--execute", action="store_true", help="send audio to the selected engine")
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--key-env", default="RENDER_KEY")
    parser.add_argument("--out", type=Path, default=Path("out/voice-review"), help="fresh private output folder")
    args = parser.parse_args(argv)
    if not (0 <= args.tau <= 1 and 0 <= args.seed < 2 ** 31):
        raise ValueError("Use tau in [0, 1] and an unsigned 31-bit seed.")
    files = {"source": args.source, "target": args.target}
    source_format = inspect_wav(args.source, "source")
    inspect_wav(args.target, "target")
    opts = {"seed": args.seed, "tau": args.tau}
    scope = {"workflow": "voice_clone", **opts}
    if not args.execute:
        print(json.dumps(consent_template(files, ROLES, args.project, scope=scope), indent=2))
        return 0
    hashes = check_consent(args.consent, files, ROLES, args.project, scope=scope)
    api = make_client(args.url, args.key_env, args.out, "voice-clone")
    result = clone(api, files, hashes, opts, source_format, record=(args.consent, args.project))
    api.r.save("review/voice.json", json.dumps(result, indent=2, allow_nan=False).encode())
    print(result["disclosure"], "See review/voice.json.")
    return 2 if result["warnings"] else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, wave.Error) as exc:
        raise SystemExit(str(exc)) from None
    except Exception as exc:
        # Library errors may contain input paths or signed links.
        raise SystemExit(f"Voice workflow stopped ({type(exc).__name__}). Review local receipts.") from None
