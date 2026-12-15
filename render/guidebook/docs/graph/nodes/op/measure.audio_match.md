# measure.audio_match

Render Box operation · `op:measure.audio_match`

Scores sounds with LAION CLAP larger_clap_general (Apache-2.0, its weights in fp16, 0.39 GB), an audio-text embedding model, on a GPU machine: against a text prompt (one text, as a one-item list), against a reference set, or both.

- Source: ops.py (OPS['measure.audio_match'])
- Status: offered
- State: reads
- Operation version 1
- Eligible workers in preference order · g4, l4
- Also called: audio similarity, match reference sound, measure.audio_match, 音频相似度

## Guidance

Scores sounds with LAION CLAP larger_clap_general (Apache-2.0, its weights in fp16, 0.39 GB), an audio-text embedding model, on a GPU machine: against a text prompt (one text, as a one-item list), against a reference set, or both. candidate lists 1 to 32 sound or video files (the first audio stream; at most 600 s a side). Each clip is cut into 10 s windows from its start (a longer clip's last window is its last 10 s) and its embedding is their normalised mean. With a prompt, each clip is compared with the prompt, your negatives (at most 16 texts it must not be) and fixed foils (silence, white noise, a pure sine tone, an unrelated sound); A02_match is the prompt's mean share of that softmax, 0 to 1. With reference (1 to 32 files: the sound you want, or the stems a mix should keep), A03_similarity is each clip's cosine to the reference set's mean embedding, averaged (same instrument about 0.97, another about 0.40 on the bench), and A04_fad the Frechet audio distance between the two sides' 10 s windows (lower is closer; 0.08 for two sets of one distribution, 1.4 against noise and tones on the bench); FAD is a reading for comparing calls of similar size, since under a few hundred windows a side it rests on few samples. The score is the mean of the share and the similarity. Blockers: every input holds sound, and no candidate is silent (under silent_dbfs, default -60). min_match, min_similarity and max_fad (default none) make a low or high reading a failed warning. A text prompt is the weak side. On 12 single instruments, noise and a tone it named 9 of 14 clips: close percussion was confused (bass drum and snare read as tom, marimba as kalimba), and short decaying notes (a 25 s piano clip scored 0.15 against "piano"; piano and xylophone read as glockenspiel) lose most of their share to the sine-tone foil, probably because a struck note fading to a pure tone sounds like one to the model. A reference clip is the strong side: the same bench paired every instrument with its own recording (cosine 0.97 against 0.40 for the next). So for percussion, plucked or struck notes, sparse or quiet sounds, or any call that must tell near neighbours apart, give reference (one to 32 clips of the wanted sound) rather than a prompt, or both and gate on min_similarity; keep prompts for broad classes (rain, speech, a crowd), add negatives for the near misses you care about, and read A02_match as relative between your candidates, never as a probability. Writes out/metrics.json with each clip's cosine, share, nearest text, reference cosines and FAD, and the model named. A learned similarity is a weak judge: use it as a minor reward term beside measured checks (sound.measure), never alone. A call's items share machines: each item starts on a machine of its own as soon as one is free, one machine runs up to 2 items at once while more are slow to start, and a machine that finishes an item takes the next at once. While a workspace has calls running, a machine one of them leaves stays up 15 seconds for that workspace's next call, and calls of one workspace started together share a busy machine's 2 seats, so send many files or variants as one call with items, or as calls started together. State: reads. Keep reports and metrics outside source-only projects. Record the version measured. An identical repeat call from the same workspace returns the earlier outputs at once, at no cost. Best for scoring sounds against a text or reference set. Not for loudness checks: use sound.measure.

## Choice

- Best for: scoring sounds against a text or reference set
- Not for: loudness checks
- Instead: `sound.measure`
- Costs: cpu on g4, l4, start 45.0 s, 10 s per call (estimate), 1.0 GiB VRAM
- Limits: candidate lists 1 to 32 sound or video files (the first audio stream; at most 600 s a side); With a prompt, each clip is compared with the prompt, your negatives (at most 16 texts it must not be) and fixed foils (silence, white noise; wall 900 s
- Model: LAION CLAP larger_clap_general
- Evidence (best_for, row): ops.py OPS['measure.audio_match'] guidance
- Evidence (costs, estimate): estimate from an L4 measurement, 10 Dec 2026: a cold call 7.4 to 16.8 s (Python, imports and CLAP's load 6 to 11 s of it), warm 0.12 s for one 10 s clip and fiv
- Evidence (limits, row): ops.py OPS['measure.audio_match'] params and guidance
- Evidence (instead, row): ops.py OPS['sound.measure'] guidance
- Empty for want of evidence: costs_measured, practitioner_link

## Links

- uses [JSON](../format/json.md) (`format:json`): ops.py row measure.audio_match: writes out/metrics.json

## Linked from

- [render-box-audio](../skill/render-box-audio.md) (`skill:render-box-audio`) uses this
- [render-box-audio-visualizer-and-lyric-video](../skill/render-box-audio-visualizer-and-lyric-video.md) (`skill:render-box-audio-visualizer-and-lyric-video`) uses this
- [render-box-hosted-voice-music-and-effects](../skill/render-box-hosted-voice-music-and-effects.md) (`skill:render-box-hosted-voice-music-and-effects`) uses this
- [render-box-sound-synthesis](../skill/render-box-sound-synthesis.md) (`skill:render-box-sound-synthesis`) uses this
- [render-studio-score-sound](../skill/render-studio-score-sound.md) (`skill:render-studio-score-sound`) uses this

## Primary sources and limits

These references explain methods and tools. Check the installed version and test your own output.

- [CLAP audio and language pretraining](https://arxiv.org/pdf/2211.06687) · Reviewed 2026-12-12 · measure.audio_match — The authors use representation alignment and a fusion mechanism for variable length audio. The worker compares the larger general checkpoint embeddings with prompt text or a reference set.
  **Limit** · The local clip and reference scores do not establish clone fidelity. Silence, clip boundaries and the reference distribution affect interpretation. Use independent listening for artifacts.
- [Kilgour et al. on Fréchet Audio Distance](https://arxiv.org/abs/1812.08466) · Reviewed 2026-12-12 · measure.audio_match compares distributions of CLAP window embeddings when a reference set is supplied. Check the window counts on both sides before using max_fad.
  **Limit** · The paper used VGGish. Its numerical results do not transfer to CLAP. The worker needs at least two windows per side, and small samples can give unstable covariance estimates.
