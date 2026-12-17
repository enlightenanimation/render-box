# Outside models: documented inputs and limits

## Hosted input checks

For [SuperDirector](SKILL.md#hosted-superdirector), check live `gen_models`
once for the current brief. The direct provider notes below cannot establish hosted support or pricing.

- Send all approved `reference_image` views and `reference_video` clips together, up to the model's limits
  ([references](references.md)). Compare eligible Omni and Veo rows by mode, resolution, duration and reference
  limits. Check video reference capacity at the requested duration. Never drop inputs to fit. A reference cannot guarantee
  a camera path or a particular first frame. Review the transition between endpoints.
- For a new picture from words check `image.generate` with `t2i`. For edits from fresh photos omit
  `previousJobId`. Inspect beyond the mask and composite original pixels where exact preservation matters.
- Use stable voice IDs per speaker in dialogue. A fictional reusable voice uses `voice.design`.
  An authorized profile variation uses `voice.remix` with `baseVoiceId`. For `voice.clone`, stop without
  documented consent. Before authorized enrollment, fetch the locale script from `gen_voices` with `action: "consent_script"`. Require
  distinct `reference_audio` and `consent_audio` recordings plus `consentAttestation`.
- For music choose `instrumental` without lyrics or `vocal` with lyrics. Confirm duration and inspect the mix.

### Examples for hosted tools

For example, send an anonymous brief to `gen_models`. Count only `reference_image` views, excluding masks, endpoint frames and videos.

```json
{"brief":"Make an 8-second shot using both kettle photos for shape. Choose a new opening.","referenceImageCount":2}
```

- **Change the setting of a photo.** Compare eligible GPT Image and Gemini editors for `r2i`. Use current approved
  photos, strongest view first, then complementary angles. Exclude a rejected base and its history.
  For a new pose, inspect likeness and current age on one proposed still before proceeding.
  For ambiguous multi-picture photos, select the intended view and export a single upright RGB PNG.
  If the pose is already correct, preserve original pixels wherever possible. For local changes check `inpaint` with one
  aligned RGBA PNG `mask` on the first image. Check edges and the preserved area.
- **Make a new shot.** In `video.generate`, text alone uses `t2v`. An opening image uses `i2v` with
  `first_frame`. Two endpoints use `first_last` with `first_frame` then `last_frame`. Inspect both ends.
  The kettle example needs `r2v` with two `reference_image` views. Motion guidance uses `reference_video`.
  To edit an existing clip use `video.edit` with `source_video`. To continue it check `extend`.
- **Give this a voice.** Read [speech](../render-box-speech/SKILL.md) for a script. Compare `audio.tts`
  in `tts_single` or `tts_dialogue` with engine takes. For noise removal or consented voice conversion
  read [identity](../render-box-identity/SKILL.md). Check [voice requirements](#hosted-input-checks)
  before creating a reusable voice.
- **Add sound.** Check stock effects first. For a custom effect use `audio.sfx`, optionally with
  `source_video`. For a mixed cue check `music.generate`. For editable notes, samples or stems read
  [sound synthesis](../render-box-sound-synthesis/SKILL.md).

## Direct provider notes

All of these run **outside the image and outside the engine**: the engine never calls them. Figures were initially read
from the providers' pages on 27 November 2026 and refreshed with verified late-2026 specifications on 16 December 2026
(see [render-box-frontier-video-models](../render-box-frontier-video-models/SKILL.md) for full interleaving recipes).
Model ids, limits and prices change without notice: before the first call of a project, open the provider's live page,
compare it with this file, and record any difference in `lessons.md`. A figure marked (third party) was not confirmed on
the provider's own page.

## MiniMax H3 & Hailuo 2.3 video (No official MiniMax-H4)

- **Lineup status (checked 16 December 2026):** Active models on `platform.minimax.io` and `github.com/MiniMax-AI/MiniMax-H3`
  are `MiniMax-H3` (`H3-Base-FL2VA`, `H3-Base-Ref2VA`, `H3-Regenerate-2K`, Community License), `MiniMax-Hailuo-2.3`,
  `MiniMax-Hailuo-2.3-Fast`, `MiniMax-Hailuo-02`, and `S2V-01`. **No official `MiniMax-H4` exists as of late 2026.**
- Create: `POST /v2/video_generation` (H3) or `POST /v1/video_generation` (Hailuo 2.3 / S2V-01); poll
  `GET /v2/query/video_generation/{task_id}` (or `/v1/query/video_generation?task_id=...`) about every 10 s until
  `succeeded`, which carries `content.url` (or `file_id` on v1, expiring after 9 hours). Download at once: the link expires.
  Tasks stay listable for 7 days.
- Duration 4 to 15 s, whole seconds on H3 (Hailuo 2.3: 6 s or 10 s; **1080P is capped at 6 s**). Resolution 480P, 768P or
  2K on base H3 (`H3-Regenerate-2K`, 24 FPS, 32 kHz stereo native audio across 11 stable languages); the Highspeed, Lite
  and Max variants stop at 768P. Frame rate is not documented on all H3 tiers: probe every output.
- `content[]` items are `text`, `image_url`, `video_url` or `audio_url`, each with a role:
  - `first_frame`, `last_frame`: up to 2 images, each side 256 to 5,760 px, aspect between 2:5 and 5:2.
  - `reference_image`: up to 9. `reference_video`: up to 3, MP4 or MOV, H.264 or H.265, 50 MB each, 2 to 15 s each,
    15 s in all. `reference_audio`: up to 3, WAV or MP3, 15 MB each, 2 to 15 s each, 15 s in all (requires at least one
    `reference_image` or `reference_video` visual anchor). At most 12 files.
  - **A call with any `reference_*` role may not carry `first_frame` or `last_frame` (HTTP 400).** Choose one mode per shot.
- Text to video needs `ratio` (not `adaptive`); image to video and reference mode use `adaptive` (the input sets it).
- Prompt up to 7,000 characters. `generate_audio` defaults to true. Images over 30 MB are refused. H3 Ref2VA uses
  `<Subject N>`, `<Picture N>`, `<Video N>`, `<Audio N>`, `[Shot N]`, and `<d>dialogue</d>`. Hailuo 2.3 supports 15
  camera brackets (`[Truck left]`, `[Push in]`, `[Pan left, Pedestal up]`, etc.) — set `"prompt_optimizer": false` so
  brackets are not rewritten away, and keep `"fast_pretreatment": false` on close-up hand/face shots.
- 768P to 2K regeneration needs a source task id with whitelist access; plan to re-run at 2K instead.
- Prices per output second: H3 2K $0.13, 768P $0.08; Highspeed 768P $0.06, 480P $0.04; Lite 768P $0.04, 480P $0.025.
  A reference video is billed at the output rate; images past the fifth cost $0.02 to $0.04 each. Hailuo 2.3 ~$0.20–$0.28
  per 6 s run (third party).
- Practitioner notes (third party): give each reference one job and say what not to copy; one camera control, either
  a reference video or a written move; keep dialogue blocks to 3 to 5 s with one speaker each; hands and feet break first.

## Gemini Omni video (`gemini-omni-1.2-flash`; 1.1 is routed to it from 3 December 2026)

- Endpoint: Interactions API (`POST https://generativelanguage.googleapis.com/v1beta/interactions`, `google-genai >= 2.30.1`);
  also routed on Runway Dev as `gemini_omni_flash`. Note: `interaction.output_video` is SDK-only; raw REST returns the
  video under `steps[type == "model_output"].content[0]`.
- Text, one image as first frame, or first and last frames (interpolation strictly 3 to 10 s; the last frame needs a first).
- Up to 6 reference images (across gen, edit, and prompt-based extend when `task` is unset; at most 3 per character,
  2 characters recommended). Reference videos: 1 clip up to 3 s for an 11 to 15 s output, or up to 3 clips up to 3 s each
  for 3 to 10 s (new generation only; blocked on edit/extend/`previous_interaction_id`); their audio is ignored. **No audio input.**
  Hosted `r2v` on 14 December 2026 accepted 6 images of one person and a whole 21 s clip ([references](references.md)).
- Bind assets in plain natural language by `input[]` order (never use deprecated `<FIRST_FRAME>`, `<IMAGE_REF_N>`, or
  `[# Sources]` tags). Leave `generation_config.video_config.task` unset by default (`task="extend"` blocks `--image`).
- 3 to 15 s; 16:9 or 9:16; 360p, 720p (default), 1080p and 4K (the last two upscaled; set HTTP timeout 900–1200 s for 4K).
  Native audio, always returned. Editing a source clip preserves its audio by default; strip audio with `ffmpeg -an`
  (`--strip-audio`) before upload to force full audio regeneration.
- No negative-prompt field, no seed, no temperature, no system instructions: negatives go in the prompt in plain words.
  Bracketed timecodes `[0-5s] [5-10s]` are supported.
- Extension appends 3 to 10 s a turn from the last 10 s, up to 30 s. `store=false` blocks later edits by
  `previous_interaction_id`. Output over 4 MB is delivered by `uri` (`delivery: "uri"`, requires `store=true`). SynthID is
  on every output.
- Editing or extending uploaded video, reference videos and images of minors are unavailable in the EEA, Switzerland,
  the UK, and some US states (manifests as `total_output_tokens: 0`); certain recognisable people are refused.
- Left alone it invents cuts: write "single unbroken shot, no scene cuts". It tends to repaint stylised frames
  toward photoreal (third party): name the look in the prompt and check frame 0.
- Prices per second: 360p about $0.023, 720p $0.07, 1080p $0.104, 4K $0.209. No free tier.

## Google Veo 3.1 (Vertex AI GA — Gemini API Preview shut down 22 Oct 2026)

- **Availability:** `veo-3.1-*-preview` on the public Gemini API was **shut down on 22 October 2026**. Active GA access
  is on **Vertex AI (`us-central1`)**: `veo-3.1-generate-001` (Standard), `veo-3.1-fast-generate-001` (Fast), and
  `veo-3.1-lite-generate-001` (Lite Preview), or via Runway Dev (`veo3.1`, `veo3.1_fast`).
- Specs: 4, 6, or 8 s at 24 FPS (`16:9`, `9:16`); up to **3 asset `referenceImages`** on Standard/Fast (locks duration to
  **8 s**; unsupported on Lite); supports first+last frame interpolation and extension; embeds SynthID + C2PA.
- Native synchronized dialogue, SFX, and ambience. Keep dialogue ≤10–12 words per 8 s shot, anchor the speaker visually,
  and add `"No background music, dry room tone only"`.
- Vertex AI pricing per second: Standard `$0.40` (720p/1080p audio), `$0.20` (video-only), `$0.60` (4K); Fast `$0.10` /
  `$0.12` / `$0.30` (`$0.08`/`$0.10`/`$0.25` video-only); Lite `$0.05`/`$0.08` (`$0.03`/`$0.05` video-only).

## ByteDance Seedance 1.5 Pro / 2.0 / 2.5

- IDs: `doubao-seedance-1-5-pro` (4–12 s), `seedance-2-0` / `seedance-2-0-fast` (4–15 s), `seedance-2-5` (up to 30 s) on
  Volcano Engine Ark / BytePlus ModelArk / fal.ai. Resolutions `480p`/`720p`/`1080p`, 24/30 FPS, `return_last_frame`.
- Quad-modal 1-indexed syntax: `@Image1`..`@Image9` (≤9 images, up to 4K), `@Video1`..`@Video3` (≤3 videos, ≤15 s each in
  2.0), `@Audio1`..`@Audio3` (≤3 audio files, ≤30 s each). Dual-Branch DiT renders joint A/V lip-sync across 9+ languages.
- Practitioner notes (third party): ~$0.55 per 10 s clip (~50% cheaper than Kling 3.0 Pro); bind each `@Tag` to one role
  with an ignore clause; lock left/right screen geography in two-shots to avoid outfit/face bleed; leave a 0.5 s beat at
  hard cut boundaries so visemes do not desync.

## Kuaishou Kling 2.5 Turbo / 2.6 / 3.0 / O1 / Elements / Motion Control

- Base URL: `https://api.klingai.com/v1`. IDs: `kling-v2-5-turbo`, `kling-v2-6`, `kling-v3`, `kling-video-o1` (`kling-v3-omni`).
- **Elements & O1:** Up to **4 active elements** (`<<<element_1>>>`..`<<<element_4>>>`), pre-registered from 1 frontal +
  1–3 angle images (>300 px) or a 3–8 s realistic humanoid `feature_video`. Element names must not be substrings of each
  other. **Exclusivity:** `image_tail` cannot be combined with Elements or `multi_shot: true`.
- **Audio & Storyboard:** `sound: "on"`, up to **2 bound voices** (`<<<voice_1>>>`/`<<<voice_2>>>`), dedicated
  `/v1/videos/lip-sync`, and `multi_shot: true` (up to 6 shots / 15 s total).
- **Motion Control (`/v1/videos/motion-control`):** up to **30 s** with `character_orientation: "video"` (required for
  element face-binding) or **10 s** with `"image"`. `cfg_scale` (default `0.5`) is ignored on `kling-v2-5-turbo` and Omni.

## Runway Gen-4.5 / Gen-4 Turbo / Aleph 2.0 / Act-Two

- Endpoint: `docs.dev.runwayml.com` (`1 credit = $0.01 USD`).
- **Act-Two (`act_two`, `POST /v1/character_performance`, 5 cr/s = `$0.05/s`):** 3–30 s driving actor video onto 1
  character image/video (`expressionIntensity` 1–5, `bodyControl` bool, `seed`). Keep `expressionIntensity` at 1–2 for
  subtle photoreal acting and match framing before enabling `bodyControl`.
- **Aleph 2.0 (`aleph2`, `POST /v1/video_to_video`, 28 cr/s = `$0.28/s`, 56 cr / `$0.56` min):** Supersedes `gen4_aleph`;
  ≤30 s input, `promptText` ≤1,000 chars, **1–5 timed `keyframes`** (`seconds`/`range`/`at`), aspect outpainting, ProRes/HDR.
- **Gen-4.5 (`gen4.5`, `$0.12/s`, `+5 cr/s` ProRes/PNG seq)** and **Gen-4 Turbo (`gen4_turbo`, `$0.05/s`)** for T2V/I2V.

## Alibaba Wan 2.1 VACE / 2.2 (MoE / S2V / Animate) / Phantom / Wan 2.6 R2V

- **Open weights (Apache 2.0):** `Wan2.2-T2V/I2V-A14B` (27B MoE, 14B active), `Wan2.2-TI2V-5B` (720P@24fps on 24 GB GPU),
  `Wan2.2-S2V-14B` (audio + optional `--pose_video`; chunk audio to 5–8 s), `Wan2.2-Animate-14B` (character retarget/replace),
  `Wan2.1-VACE-1.3B/14B` (depth/pose/flow/mask/inpaint; snap masks to 16 px grid and disable `TeaCache`), `Phantom-Wan` (≤4 `--ref_image`).
- **Commercial DashScope (`wan2.6-r2v`):** 1–3 ref videos (2–30 s, <30 MB) or ≤5 images (`character1..3`), up to 15 s
  multi-shot; cannot co-invoke external `audio_url` when extracting voice from reference videos.

## Shengshu Vidu Q1 / Q2

- Base URL: `https://api.vidu.com/ent/v2/reference2video` (and `start-end2video`, `img2video`, `text2video`). IDs:
  `viduq1` (fixed 5 s), `viduq2`, `viduq2-pro`, `viduq2-turbo`, `viduq2-pro-fast` (1–10 s, 540p/720p/1080p).
- Up to **7 reference images** globally via `subjects[]` (`@subject_id`, per-subject `voice_id`, `bgm: true`); `viduq2-pro`
  allows max 2 video subjects + 4 image/text subjects. `movement_amplitude` (`auto`/`small`/`medium`/`large`); `off_peak: true`
  cuts credits ~50%. Keep ≤2–3 active characters per shot to avoid identity bleed.

## ByteDance OmniHuman 1.5 & HeyGen v3 (`Avatar IV/V/6`, `LiveAvatar`)

- **OmniHuman 1.5 (`fal-ai/bytedance/omnihuman/v1.5`, BytePlus Vision):** Single `image_url` + dry `audio_url` + optional
  `prompt` + `mask_url` (multi-person isolation); up to **60 s at 720p**, capped at **30 s at 1080p**; ~$0.16/s (`v1` ~$0.14/s).
- **HeyGen v3 (`POST https://api.heygen.com/v3/videos`; v1/v2 retired):** `avatar_iv` (default), `avatar_v`,
  `heygen-avatar-6`, `motion_prompt`, `expressiveness`; separate `heygen-video-1` for non-presenter scenes and
  `api.liveavatar.com` for real-time WebRTC (`1 cr/min` LITE / `2 cr/min` FULL).
- **Guardrail:** Use only for verbatim presenters, testimonials, singing, or WebRTC agents — never dynamic cinematic scenes.

## OpenAI Sora 2 / Sora 2 Pro (DISCONTINUED — Do Not Integrate)

- **Permanently shut down:** Consumer app (`sora.com`) closed **26 April 2026**; Developer API (`POST /v1/videos`,
  `sora-2`, `sora-2-pro`) deprecated 24 March 2026 and **shut down 24 September 2026 (`410 Gone`)**.
- **Migration:** Route multi-shot Storyboard prompts to **Seedance 2.0** or **Kling 3.0**, stateful multi-turn editing and
  extension to **Gemini Omni 1.2 Flash**, native-audio hero shots to **Veo 3.1 (Vertex AI GA)**, and acted character
  performance to **Runway Act-Two**.

## Speech

- **Gemini speech** (`gemini-3.8-flash-tts`; `-lite-` variant): the text field is the verbatim line; delivery goes
  in the per-turn style field (`speech_metadata.style` as documented); about 40 inline tags in angle brackets such as
  `<breath>`, `<short pause>`, `<long pause>`, `<sigh>`; capitals add stress; at most 2 speakers a request, prebuilt
  voices only, so synthesise each custom-voice turn alone. Output 24 kHz mono 16-bit WAV. Custom voices: up to 200 a
  project, expiring a year after last use. Price per million tokens at 25 audio tokens a second: $0.50 in, $9 out
  through 31 December 2026, then $1 and $18. Never use voice replication.
- **MiniMax T2A v2** (`speech-2.8-hd`, `-turbo`): `voice_setting` speed 0.5 to 2, pitch -12 to 12; one `emotion` a
  call (happy, sad, angry, fearful, disgusted, surprised, calm; 2.8 has no whisper); pauses `<#0.6#>` between speakable
  words, never two in a row; interjections such as `(breath)`, `(sighs)`, `(gasps)`; `subtitle_enable` with word
  timing; text under 10,000 characters; output up to 44.1 kHz. Voice Design price and terms were not confirmed.

## Images with reference images

- Use the provider's image model that accepts reference images (a Gemini image model id was not confirmed by the
  research: read it from the provider's model list). One frame a call; character pack (front, three-quarter, full
  body) and the location plate as references, reused unchanged across a sequence; 1K for thumbnails, 2K for keepers.
- Practitioner method (third party): to put a subject on a new plate, first replace the background with flat green,
  then send that image with the new plate; compare against a one-step edit on your own anchors before adopting it.

## Concurrency (slots)

None of the provider pages read for this file publishes a concurrent-task limit for H3, Omni, the speech models or
the image models (H3's rate limits are stated as unpublished). Use the slots your host client enforces; with none,
keep at most two tasks in flight per provider and back off on HTTP 429. Record any limit you find in `lessons.md`.
