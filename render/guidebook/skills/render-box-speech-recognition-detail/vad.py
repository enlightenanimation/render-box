"""Speech spans of a 16 kHz mono WAV with Silero VAD, printed as JSON seconds. Usage: vad.py take16k.wav"""
import json
import sys

import soundfile as sf
import torch
from silero_vad import get_speech_timestamps, load_silero_vad

samples, rate = sf.read(sys.argv[1], dtype="float32")
# why: the model reads 16 kHz mono only, so refuse anything else instead of returning spans for the wrong clock
if rate != 16000 or samples.ndim != 1:
    sys.exit(f"need 16 kHz mono, got {rate} Hz with shape {samples.shape}")
spans = get_speech_timestamps(torch.from_numpy(samples), load_silero_vad(), sampling_rate=rate, return_seconds=True)
print(json.dumps([{"start": s["start"], "end": s["end"]} for s in spans]))
