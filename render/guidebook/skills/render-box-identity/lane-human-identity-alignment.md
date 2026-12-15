# Human identity alignment: what Render Box does today, and what is not available yet

Keeping one person the same person across shots, and measuring that it held.

## What Render Box does today

Operation names below were checked against the operation table of this release. Read each operation's own entry (`render_ops`) for its current parameters before a call.

| Operation | What it does | What it cannot do |
| --- | --- | --- |
| `video.face_match` (CPU, YuNet + SFace) | `reference`, `subject` (required); `every_s` 0.04 to 60 (default 1); `max_stills` 1 to 240 (default 120) | Reads only the largest face of each still; one embedding model, so no second opinion; no face-quality gate, so a blurred still scores low for the wrong reason; never proof of who someone is |
| `audio.speaker_match` (CPU, ECAPA) | `reference`, `subject` | First ten minutes; music and noise lower it |
| `audio.voice_consistency` (CPU, ECAPA) | lines by character | Same single model |
| `video.portrait_animate` metrics | `identity_cosine` blocker under 0.6 | Only inside that operation |
| `video.grade_match`, `video.upscale` | grade to a reference; SeedVR2 restore | No face-specific restore; upscale is about 165 s per input second |

## Not available yet

These toolkits are adopt-ready by their declared licence but have no operation in this release, and most are not in the image (the main skill file says so when one is). The operation names in this section are proposals: do not call them. Each `spec` is a design note kept with the project's research.

- **AuraFace v1** (n/a / Apache-2.0 (`glintr100.onnx` only)): A second, stronger face embedding beside SFace; two models agreeing is a firmer gate. Proposed as: extend `video.face_match` (`model: sface \| auraface \| both`). Size: 0.26 GB. Spec `auraface`.
- **GFPGAN v1.4** (Apache-2.0 / Apache-2.0): Face restore after a 256 px lip sync or a soft portrait crop, with a blend weight. Proposed as: new `video.face_restore`. Size: 0.35 GB. Spec `gfpgan`.
- **uniface** (MIT / mixed, per model): One MIT library for detection, landmarks and embeddings with a per-model licence table. Proposed as: package in image, allow-list of models. Size: about 0.5 GB chosen. Spec `uniface`.
- **eDifFIQA** (MIT / MIT): A face-quality score so bad stills are skipped, not scored. Proposed as: extend skill and `face_match` report. Size: small. Spec `ediffiqa`.
- **MiniFASNet** (Apache-2.0 / Apache-2.0): Detects a screen or print held to camera in a reference. Proposed as: extend skill (consent intake check). Size: 0.01 GB. Spec `minifasnet`.

Found and licence-clear, with no spec written yet:

- **HyperFace, PMRF** (MIT / MIT; 0.55, 0.92 GB): A third embedding; a newer restorer. No spec yet.
- **PhotoMaker V1, FLUX.2 klein 4B** (Apache-2.0; over the size gate): Identity-keeping generation. No spec yet.

## What published guides teach

Notes in our own words from the sources named in each heading (listed in `SOURCES.md`). A tool named here has no operation of its own unless the table above lists one; check that the image has it before relying on it, and treat its settings as starting points to verify.

### yakhyo/uniface/README.md (MIT library; each model's licence is in its docs/license-attribution.md)

- One library gives the whole check chain: detect → align → embed (ArcFace, AdaFace, AuraFace, EdgeFace and others) → quality score (eDifFIQA) → face parsing (19 classes) and face-only masks → liveness (MiniFASNet). One call returns box, confidence, landmarks and, when a recognizer is on, the embedding.
- Port as our identity judge: for each shot, similarity of the face to the consenting person's reference, plus a quality score so a blurred frame is not scored as a different person. Choose AuraFace (open weights) as the recognizer.
- Already ours in part: `video.face_match` (YuNet, MIT, and SFace, Apache-2.0, on CPU) returns a cosine a still, the median and the worst. What uniface adds: a quality score a frame and a liveness check for the consent clip. AuraFace weights are Apache-2.0, 0.43 GB.
- Maps to: `video.face_match` (`subject`, `reference`, `every_s`, `max_stills`).
- Loop: judge and compare.
- Does not transfer: recognizers whose weights were trained on restricted sets; read the table per model.

### deepinsight/insightface/python-package/README.md (code MIT; models non-commercial by its own words)

- The README states it plainly: the library code is MIT, the pretrained model packs it downloads (`buffalo_l` by default) are for non-commercial research only.
- Consequence to carry into every sheet: any tool that calls `FaceAnalysis()` with default packs (InstantID, PuLID, most swap nodes) inherits that limit. Our route uses open packs or other recognizers.
- Our rows already hold to this: `video.pose_track` and `video.portrait_animate` say "no InsightFace model" and find faces with YuNet.
- Maps to: the licence screen of any new tool.
- Loop: look up.

### serengil/deepface/README.md (MIT wrapper)

- Names the five stages every identity check has: detect, align, normalise, represent, verify; and shows that skipping detection and alignment lowers accuracy. Its verify call returns a distance and a per-model threshold.
- Port the shape of the answer: our judge returns distance, threshold used, model name and whether a face was found, never a bare yes or no.
- Maps to: `video.face_match` (its `out/report.json` already gives cosine a still, median and worst).
- Loop: judge.
- Does not transfer: its wrapped models without a licence read each; thresholds are per model and not copied here.
