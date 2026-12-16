"""Local Anticipatory Music Transformer infill for one editable GM part. See amt.md."""
from __future__ import annotations

import argparse
import pickle
from collections import deque
from fractions import Fraction
import hashlib
import json
import os
from pathlib import Path
import random
import re
from statistics import median
import time

MODEL = "stanford-crfm/music-small-800k"
REVISION = "fa800530aa1126dd6b58b38f3bdb8fcec9c9d4f5"
FORMAT = "jthickstun/anticipation@af37397922665a0fb8d474d7988b0f3755a38d45"
FILES = {
    "config.json": (1962, "098c05bfde504e944acab3b88aa86f6d6fe6a4f199adae7c5b03ed25a84d7f29"),
    "pytorch_model.bin": (512433185, "45af5006d529a19af3654c729192c072f3aeb9e7e13e9eaf92c19bfd7c87e4d8"),
}
# Arrival tokens use 10 ms ticks, then duration and instrument * 128 + pitch.
DURATION, NOTE, REST = 10000, 11000, 27512
CONTROL, CONTINUE, INFILL = 27513, 55026, 55027
MAX_EVENTS = 96


def check(ok, why):
    if not ok:
        raise ValueError(why)


def beat(x):
    check(type(x) in (str, int) and re.fullmatch(r"\d{1,9}(/[1-9]\d{0,8})?", str(x)),
          "Beats must be nonnegative integers or rational strings.")
    return Fraction(x)


def plan(region, tempo, start, end):
    """Keep all source events outside the replacement span. Avoid splitting sustained notes."""
    start, end = beat(start), beat(end)
    check(isinstance(region, dict) and region.get("schema") == "studio.midi_region.v1", "Expected one MIDI region.")
    check(isinstance(tempo, dict) and tempo.get("schema") == "studio.tempo_map.v1", "Expected one tempo map.")
    bpm = tempo.get("bpm")
    check(isinstance(bpm, list) and len(bpm) == 1 and isinstance(bpm[0], list) and len(bpm[0]) == 2
          and beat(bpm[0][0]) == 0 and type(bpm[0][1]) is int and 40 <= bpm[0][1] <= 240,
          "Use one constant integer tempo at beat zero, from 40 to 240 bpm.")
    rate = Fraction(6000, bpm[0][1])
    check(isinstance(region.get("id"), str) and re.fullmatch(r"[\w.-]{1,64}", region["id"], re.ASCII),
          "Use a valid region id.")
    length = beat(region.get("length_beats"))
    beat(region.get("start_beat", 0))
    check(start < end <= length and round(length * rate) < DURATION, "Keep the span inside a region under 100 s.")
    first, stop = round(start * rate), round(end * rate)
    check(stop > first, "The span is shorter than one model tick.")
    channel, instrument = region.get("channel", 0), region.get("instrument")
    check(type(channel) is int and 0 <= channel <= 15 and channel != 9 and isinstance(instrument, str)
          and re.fullmatch(r"gm:\d{1,3}", instrument), "Use one pitched General MIDI region.")
    program = region.get("program", int(instrument[3:]))
    check(type(program) is int and 0 <= program <= 127, "Expected a GM program from 0 through 127.")
    source = region.get("notes")
    check(isinstance(source, dict) and len(source) <= 512, "Use at most 512 source notes.")
    prefix, future, saved = [], [], {}
    for name, event in source.items():
        check(re.fullmatch(r"[\w.-]{1,64}", name, re.ASCII) and isinstance(event, dict), "Malformed note.")
        onset, duration = beat(event.get("start")), beat(event.get("dur"))
        pitch, vel = event.get("pitch"), event.get("vel", 96)
        check(type(pitch) is int and 0 <= pitch <= 127 and type(vel) is int and 1 <= vel <= 127
              and duration > 0 and onset + duration <= length, "Invalid source note.")
        check(not any(onset < edge < onset + duration for edge in (start, end)), "A held note crosses a span edge.")
        if start <= onset < end:
            continue
        saved[name] = event
        tick, hold = round(onset * rate), round(duration * rate)
        check(0 < hold < 1000 and (tick < first or tick >= stop), "Context note does not fit the 10 ms grid.")
        (prefix if onset < start else future).append((tick, DURATION + hold, NOTE + program * 128 + pitch))
    check(saved, "Retain at least one context note outside the span.")
    return dict(region=dict(region, notes=saved), prefix=sorted(prefix), future=sorted(future),
                first=first, stop=stop, start=start, end=end, program=program)


def fill(p, draw):
    """Sample one part only. Condition on future notes with five seconds of lookahead."""
    first, stop = p["first"], p["stop"]
    pending = deque(p["future"])
    tokens = [INFILL if pending else CONTINUE]
    notes = p["region"]["notes"].copy()
    busy = {}
    offset = NOTE + 128 * p["program"]
    scale = (p["end"] - p["start"]) / (stop - first)

    def controls(clock):
        while pending and pending[0][0] <= clock + 500:
            tokens.extend(v + CONTROL for v in pending.popleft())

    previous = 0
    for t, d, n in p["prefix"] + [(first, None, None)]:
        while previous + 100 < t:
            controls(previous)
            previous += 100
            tokens.extend((previous, DURATION, REST))
        if d is not None:
            controls(previous)
            tokens.extend((t, d, n))
            previous = t
    controls(first)
    lower = first
    count = 0
    while True:
        check(len(tokens) + 2 <= 1024, "AMT context full. Use a shorter part.")
        tick = draw(tokens, lower, DURATION)
        if tick >= stop:
            break
        check(count < MAX_EVENTS, "AMT reached 96 new notes. Shorten the span.")
        tokens.append(tick)
        dur = draw(tokens, DURATION + 1, DURATION + min(1000, stop - tick + 1))
        tokens.append(dur)
        held = [pitch for pitch, note_end in busy.items() if note_end > tick]
        code = draw(tokens, offset, offset + 128, held)
        tokens.append(code)
        busy[code] = tick + dur - DURATION
        count += 1
        name = f"amt-{first}-{count:03}"
        check(name not in notes, "An AMT note ID already exists outside the selected span.")
        notes[name] = dict(pitch=code - offset, vel=88, start=str(p["start"] + (tick - first) * scale),
                           dur=str((dur - DURATION) * scale))
        controls(tick)
        lower = tick
    check(count, "The model proposed silence. Keep the source or choose another seed.")
    return dict(p["region"], notes=notes)


def verified(stream, name):
    size, sha = FILES[name]
    digest = hashlib.sha256()
    n = 0
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        n += len(block)
        check(n <= size, f"Unexpected size for {name}.")
        digest.update(block)
    check(n == size and digest.hexdigest() == sha, f"Wrong checkpoint file {name}. Check the revision and SHA-256.")
    stream.seek(0)


def state_dict(folder, torch):
    with (folder / "pytorch_model.bin").open("rb") as f:
        verified(f, "pytorch_model.bin")
        state = torch.load(f, map_location="cpu", weights_only=True)
    check(isinstance(state, dict) and "transformer.wte.weight" in state and all(isinstance(k, str) and torch.is_tensor(v) for k, v in state.items()),
          "Expected a flat GPT-2 parameter dictionary.")
    # Historic Transformers versions saved these generated, non-parameter buffers.
    for k in list(state):
        if re.fullmatch(r"transformer\.h\.(?:[0-9]|1[01])\.attn\.(?:masked_bias|bias)", k):
            del state[k]
    if "lm_head.weight" not in state:
        state["lm_head.weight"] = state["transformer.wte.weight"]
    return state


def load_local(folder, device, seed):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["CUBLAS_WORKSPACE_CONFIG"] = ":4096:8"
    with (folder / "config.json").open("rb") as f:
        verified(f, "config.json")
        config = json.load(f)
    import torch
    from transformers import GPT2Config, GPT2LMHeadModel

    check(tuple(int(s) for s in torch.__version__.split("+")[0].split(".")[:2]) >= (2, 6),
          "Use a supported PyTorch release with weights-only loading.")
    check(device == "cpu" or torch.cuda.is_available(), "CUDA device unavailable.")
    torch.use_deterministic_algorithms(True)
    torch.manual_seed(seed)
    cfg = GPT2Config.from_dict(config)
    cfg._attn_implementation = "eager"
    model = GPT2LMHeadModel(cfg)
    model.load_state_dict(state_dict(folder, torch), strict=True)
    model.eval().to(device)
    hardware = torch.cuda.get_device_name(0) if device == "cuda" else "CPU"

    def generate(p):
        rng = random.Random(seed)

        def draw(tokens, low, high, forbidden=()):
            ids = torch.tensor([tokens], dtype=torch.long, device=device)
            # Only the last position needs vocabulary logits.
            hidden = model.transformer(ids, use_cache=False).last_hidden_state[:, -1, :]
            logits = model.lm_head(hidden)[0, low:high].float().cpu()
            for k in forbidden:
                logits[k - low] = -float("inf")
            check(bool(torch.isfinite(logits.max())), "No valid next token.")
            values, indices = logits.sort(descending=True, stable=True)
            cdf = values.softmax(0).cumsum(0)
            keep = int((cdf < 0.95).sum().item())
            threshold = rng.random() * float(cdf[keep])
            return low + int(indices[min(keep, int((cdf <= threshold).sum().item()))])

        with torch.inference_mode():
            return fill(p, draw)

    return generate, hardware, torch.cuda.synchronize if device == "cuda" else (lambda: None)


def sample(generate, plan0, sync, runs):
    check(runs == 0 or 3 <= runs <= 15, "Use zero or 3–15 measured warm calls.")
    result = generate(plan0)
    times = []
    for _ in range(runs):
        sync()
        start = time.perf_counter()
        repeated = generate(plan0)
        sync()
        times.append(time.perf_counter() - start)
        check(repeated == result, "Repeat inference differed. No output written.")
    return result, times


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    for name in ("region", "tempo", "output"):
        ap.add_argument(name, type=Path)
    ap.add_argument("--model-dir", type=Path, required=True)
    ap.add_argument("--start", required=True, help="first beat in the region to replace")
    ap.add_argument("--end", required=True, help="first beat to preserve after the span")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--device", choices=("cpu", "cuda"), default="cpu")
    ap.add_argument("--warm-runs", type=int, default=0)
    a = ap.parse_args()
    try:
        check(not a.output.exists(), "Output already exists.")
        check(0 <= a.seed <= 2**32 - 1, "Expected an unsigned 32-bit seed.")
        check(a.warm_runs == 0 or 3 <= a.warm_runs <= 15, "Use zero or 3–15 measured warm calls.")
        region, tempo = a.region.read_bytes(), a.tempo.read_bytes()
        p = plan(json.loads(region), json.loads(tempo), a.start, a.end)
        generate, hardware, sync = load_local(a.model_dir, a.device, a.seed)
        result, times = sample(generate, p, sync, a.warm_runs)
        output = (json.dumps(result, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
        with a.output.open("xb") as f:
            f.write(output)
        print(json.dumps(dict(model=MODEL, revision=REVISION, token_format=FORMAT, device=hardware, seed=a.seed,
                              start=a.start, end=a.end, region_sha256=hashlib.sha256(region).hexdigest(),
                              tempo_sha256=hashlib.sha256(tempo).hexdigest(), output_sha256=hashlib.sha256(output).hexdigest(),
                              warm_seconds=times, warm_median_s=median(times) if times else None)))
    except (ImportError, RuntimeError, ValueError, OSError, TypeError, KeyError, pickle.UnpicklingError) as e:
        ap.error(str(e))


if __name__ == "__main__":
    main()
