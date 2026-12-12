# Outside models: documented inputs and limits

All of these run **outside the image and outside the engine**: the engine never calls them. Figures were read from
the providers' pages by this project's research on 27 November 2026. Model ids, limits and prices change without
notice: before the first call of a project, open the provider's live page, compare it with this file, and record any
difference in `lessons.md`. A figure marked (third party) was not confirmed on the provider's own page.

## MiniMax H3 video

- Create: `POST /v2/video_generation`; poll `GET /v2/query/video_generation/{task_id}` about every 10 s until
  `succeeded`, which carries `content.url`. Download at once: the link expires. Tasks stay listable for 7 days.
- Duration 4 to 15 s, whole seconds. Resolution 480P, 768P or 2K on base H3; the Highspeed, Lite and Max variants stop
  at 768P. Frame rate is not documented: probe every output.
- `content[]` items are `text`, `image_url`, `video_url` or `audio_url`, each with a role:
  - `first_frame`, `last_frame`: up to 2 images, each side 256 to 5,760 px, aspect between 2:5 and 5:2.
  - `reference_image`: up to 9. `reference_video`: up to 3, MP4 or MOV, H.264 or H.265, 50 MB each, 2 to 15 s each,
    15 s in all. `reference_audio`: up to 3, WAV or MP3, 15 MB each, 2 to 15 s each, 15 s in all. At most 12 files.
  - **A call with any `reference_*` role may not carry `first_frame` or `last_frame`.** Choose one mode per shot.
- Text to video needs `ratio` (not `adaptive`); image to video and reference mode use `adaptive` (the input sets it).
- Prompt up to 7,000 characters. `generate_audio` defaults to true. Images over 30 MB are refused.
- 768P to 2K regeneration needs a source task id with whitelist access; plan to re-run at 2K instead.
- Prices per output second: H3 2K $0.13, 768P $0.08; Highspeed 768P $0.06, 480P $0.04; Lite 768P $0.04, 480P $0.025.
  A reference video is billed at the output rate; images past the fifth cost $0.02 to $0.04 each.
- Practitioner notes (third party): give each reference one job and say what not to copy; one camera control, either
  a reference video or a written move; keep dialogue blocks to 3 to 5 s with one speaker each; hands and feet break first.

## Gemini Omni video (`gemini-omni-1.2-flash`; 1.1 is routed to it from 3 December 2026)

- Text, one image as first frame, or first and last frames (interpolation 3 to 10 s; the last frame needs a first).
- Up to 6 reference images (at most 3 per character, 2 characters). Reference videos: 1 clip up to 3 s for an 11 to
  15 s output, or up to 3 clips up to 3 s each for 3 to 10 s; their audio is ignored. **No audio input.**
- 3 to 15 s; 16:9 or 9:16; 360p, 720p (default), 1080p and 4K (the last two upscaled). Native audio, always returned.
- No negative-prompt field, no seed, no temperature, no system instructions: negatives go in the prompt in plain words.
- Extension appends 3 to 10 s a turn from the last 10 s, up to 30 s. `store=false` blocks later edits by
  `previous_interaction_id`. Output over 4 MB is delivered by uri. SynthID is on every output.
- Editing or extending uploaded video, reference videos and images of minors are unavailable in the EEA, Switzerland
  and the UK; certain recognisable people are refused.
- Left alone it invents cuts: write "single unbroken shot, no scene cuts". It tends to repaint stylised frames
  toward photoreal (third party): name the look in the prompt and check frame 0.
- Prices per second: 360p about $0.023, 720p $0.07, 1080p $0.104, 4K $0.209. No free tier.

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
