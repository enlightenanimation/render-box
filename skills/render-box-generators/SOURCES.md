# Sources

Every sentence in this skill was written for it; nothing is copied from these sources. Hosted-service pages state no
open licence: only facts (field names, limits, prices) were taken, and nothing may be re-hosted. Output-use terms of
both providers were not read by the research: read them before using an output commercially.

- **MiniMax video generation guide**, https://platform.minimax.io/docs/guides/video-generation.md, unstated (facts only): H3 endpoints, modes, roles, durations, resolutions, prompt length, regeneration rule.
- **MiniMax video generation API reference**, https://platform.minimax.io/docs/api-reference/video-generation-v2-create, unstated (facts only): reference image, video and audio limits, and that reference mode excludes first and last frames.
- **MiniMax pay-as-you-go pricing**, https://platform.minimax.io/docs/guides/pricing-paygo, unstated (facts only): H3 per-second prices by tier.
- **MiniMax T2A v2 reference**, https://platform.minimax.io/docs/api-reference/speech-t2a-http.md, unstated (facts only): voice settings, emotions, pause markup, interjection tags, word timing.
- **Gemini Omni guide**, https://aistudio.google.com/docs/omni, unstated (facts only): modes, reference limits, durations, resolutions, extension, store, regional limits, SynthID.
- **Gemini video page**, https://aistudio.google.com/docs/video, unstated (facts only): the earlier video preview models were shut down on 22 October 2026 in favour of Omni.
- **Gemini pricing**, https://aistudio.google.com/docs/pricing, unstated (facts only): Omni per-second and speech per-token prices.
- **Gemini speech generation**, https://aistudio.google.com/docs/speech-generation, unstated (facts only): models, style field, inline tags, speaker limit, output format, custom-voice expiry.
- **gemini-skills, Omni Flash API skill**, https://github.com/google-gemini/gemini-skills, licence not read (facts only): "single continuous shot" wording, frame inputs, reference-video rules.
- **Runware H3 motion and camera guide**, https://runware.ai/docs/models/minimax-h3/guides/motion-camera-performance.md, unstated (facts only): one job per reference, camera-only reference clips, known failure modes.
- **apidot H3 reference guide**, https://apidot.ai/blog/minimax-h3-omni-reference-guide, unstated (facts only): numbered reference roles with "do not copy" limiters, 3 to 5 s dialogue blocks.
- **Morphic Omni 1.2 guide**, https://morphic.com/resources/how-to/gemini-omni-flash-1-2-guide, unstated (facts only): stylised guides drift toward photoreal; attach all references at the start.
- **gflow-cli**, https://github.com/ffroliva/gflow-cli, MIT: spend guard rails (no-spend, dry run, credit ceiling, charged or not per call) as an idea for the ledger.
- **seedance2-skill**, https://github.com/dexhunter/seedance2-skill, MIT: role-labelled references and time-segmented action blocks (its syntax is another model's and is not used).
- **ComfyUI H3 Continuity Studio**, https://github.com/KadoBOT/ComfyUI-H3-Continuity-Studio, MIT code: carrying frames of earlier shots forward as references for continuity.
- **VideoFrom3D**, https://github.com/KIMGEONUNG/VideoFrom3D, Apache-2.0: anchor frames from coarse geometry first, then motion between them.
