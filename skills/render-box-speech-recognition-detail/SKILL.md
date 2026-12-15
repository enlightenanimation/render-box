---
name: render-box-speech-recognition-detail
description: Go deeper than render-box-speech on Render Box with sandbox.run - find where speech starts and stops (Silero VAD), get a second transcript from Parakeet through onnx-asr, and compare how close two recordings are as voices (SpeechBrain ECAPA embeddings). Load it when a person needs speech cuts by voice activity, a non-whisper transcript, or a speaker-closeness number, after render-box-speech.
---

# Speech recognition in detail on Render Box

Read `render-box` first, then `render-box-speech`: it owns the take, the script line and the gate, and its `audio.transcribe`
call (whisper.cpp small, word times) stays the first transcript. This skill adds three instruments. You cannot hear,
so each answer is a number or a list of times, never "it sounds like". A line that fails is redone as a take, never
patched with a caption or text on a frame (frames are film, not slides). It stayed a separate skill because folding
it into `render-box-speech` would take that skill past 150 lines.

No op of its own. The three run in `sandbox.run` with a `bash` entry, on the open and the hosted image, in
`/opt/tools/ml/bin/python`, from the image's second tool group, which `docs/ml-models.md` says was built in CI (28 November 2026) with each tool's check passing; the commands below were not run as written. Probe first: `ls /opt/tools/models/parakeet-tdt-0.6b-v3 /opt/tools/models/spkrec-ecapa-voxceleb`.
Set `HOME=/work/home HF_HUB_OFFLINE=1`: nothing downloads at run time.

## Where the tools are

| Tool | Where | Does |
| --- | --- | --- |
| whisper.cpp server, ggml-small | behind `audio.transcribe` and its warm session | the transcript with word times; use the op, not the binaries |
| onnx-asr 0.12.0 with parakeet-tdt-0.6b-v3-int8 | `/opt/tools/models/parakeet-tdt-0.6b-v3` | a second transcript and token times, int8 on CPU |
| silero-vad 6.3 | `from silero_vad import get_speech_timestamps, load_silero_vad` | speech spans in seconds |
| spkrec-ecapa-voxceleb | `/opt/tools/models/spkrec-ecapa-voxceleb`, SpeechBrain 1.1.2 | a 192-number voice embedding per recording |
| soundfile, torchaudio | `/opt/tools/ml/bin/python` | read a WAV into numpy; tensors for the models |

Parakeet's weights are CC-BY-4.0: keep the attribution (NVIDIA Parakeet TDT 0.6B v3, CC-BY-4.0, ONNX conversion by istupakov, written in the report beside the transcript) with any work you hand
on. Not installed: faster-whisper, WhisperX and Montreal Forced Aligner (candidates only), and pyannote
(waiting on a licence check), so there is no speaker diarisation.

## Fast paths

1. **Speech spans** ([`vad.py`](vad.py)): convert first with `audio.process {audio, format: "wav", sample_rate:
   16000, channels: 1, bit_depth: "16"}`; the models want 16 kHz mono. Then `sandbox.run {runtime: "bash", entry:
   "run.sh", argv: ["take16k.wav"]}` with [`run.sh`](run.sh), `vad.py` and the WAV as inputs. It writes
   `out/spans.json`, a list of `{"start": s, "end": s}` in seconds.
2. **A second transcript**: `onnx_asr.load_model("nemo-parakeet-tdt-0.6b-v3", "/opt/tools/models/parakeet-tdt-0.6b-v3",
   quantization="int8")`, then `model.recognize(samples, sample_rate=16000)` for text and
   `model.with_timestamps().recognize(samples, sample_rate=16000).timestamps` for token times in seconds. Compare the
   words with `render-box-speech`'s transcript and its word-error recipe: two engines that agree are stronger than one.
3. **How close are two recordings**: load `from speechbrain.inference.speaker import EncoderClassifier`, then `EncoderClassifier.from_hparams(source=P, savedir=tmp, run_opts={"device":
   "cpu"}, overrides={"pretrained_path": P})` with `P` the model folder and `tmp` a writable temp folder, then `encode_batch(torch.from_numpy(x)[None])
   .flatten()` for each recording and take the cosine similarity of the two embeddings. The image's check proved only
   that two halves of one speech are closer than either is to noise.

## Mistakes people make

- **Feeding 48 kHz stereo.** The takes are kept at 48 kHz; make a 16 kHz mono copy for these three and keep the
  original beside it.
- **Treating a similarity as a verdict.** The repository holds no threshold for ECAPA. Measure pairs you know, same
  voice and different voice, in your own material, and report the numbers; never say "same person".
- **Trusting times as frame-exact.** whisper.cpp word times drift by about 0.1 s (see `render-box-speech`); VAD spans
  are voice-activity, not words, and token times from Parakeet are only checked to be ordered and inside the clip.
- **Using a transcript as proof of speech.** A model writes words over music: check the words are the script's words.

## Prove it

- Spans: every `audio.transcribe` word falls inside some span (allow the 0.1 s drift), and a stretch you know is
  silence yields no span. The image check put 2 s of silence before a speech sample and wanted the first span to start
  after 1.5 s and all-zero audio to give none.
- Second transcript: word count and the word error rate against the script line, using `render-box-speech` recipe 1.
- Voices: the similarity between two takes of one designed voice, and that voice against a noise recording, both
  reported. Use only voices you made from a written description (rule below).
- Cost the repository states (amd64): Silero 0.00336 CPU seconds an input second, Parakeet int8 0.132, ECAPA 0.0581.

## Cannot do

No naturalness score, no accent, emotion or health reading, no identification of a real person, no speaker labels
inside a mix, no clean-up (that is `audio.clean`). Languages beyond what the model cards state are unproven here.

## Do not

- Do not compare a real person's voice with anything, or clone one: design voices from a description.
- Do not choose a take from the mix's transcript; music raises the error rate.
- Do not claim a speaker match or a "natural" voice from a number the repository does not calibrate.

**Model choice: newest first.** Each operation row in `render_ops` lists its models with the date each was first published, newest first. Take the newest that fits the licence and size rules; an older one only for the advantage its entry names (`older_wins_when` in `docs/index/model-groups.json`: a vertical task, a measured quality edge, size or speed). The dated list is in what is inside (`docs/ml-models.md#models-by-first-publication-newest-first`).
