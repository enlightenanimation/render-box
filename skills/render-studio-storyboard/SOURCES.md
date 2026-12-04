# Sources

All text and code in this skill are our own. Sources were read to learn a method; none is copied.

- Cowart (zhongerxin) — https://github.com/zhongerxin/cowart — MIT per repository page — annotate a generated image, regenerate a clean revision beside the original, keep originals and marks as history.
- Next Scene LoRA V2 for Qwen-Image-Edit-2509 (lovis93) — https://huggingface.co/lovis93/next-scene-qwen-image-lora-2509 — MIT per model card (base model licensed separately) — chain boards from the previous frame with a camera direction and a light change; we chain by passing the previous keeper as a reference.
- Qwen-Image-Edit — https://huggingface.co/Qwen/Qwen-Image-Edit — Apache-2.0 — edit prompts that name the element, the result and what must stay the same; iterate on smaller regions when a pass fails.
- Green-screen two-step background swap (X post) — no URL kept, licence unstated — a two-step swap for better subject-to-background light; noted for anchors, not used for boards.
- CANVAS — https://arxiv.org/html/2604.13452v1 — CC BY 4.0 (paper; code not seen) — a continuity plan of character states, locations and props, stored anchors, about three candidates with question-based selection.
- Story2Board — https://arxiv.org/html/2508.09983v1 — paper licence not stated — a scene-diversity measure so copy-pasted framing cannot score well on consistency alone; idea only.
- Google Gemini image docs and prompt guide — https://aistudio.google.com/docs/image-generation and https://deepmind.google/models/gemini-image/prompt-guide/ — licence unstated — reference limits per call, distinct names for each reference, resolutions and prices (unverified on the day).
- Animation Guild storyboard timelines — https://animationguild.org/storyboard-deadlines-storyboard-timelines/ — licence unstated — production board density for scale; we plan one board per shot plus key poses.
