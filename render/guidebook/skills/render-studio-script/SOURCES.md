# Sources

Every sentence in this skill is our own. These are the outside sources whose ideas it uses; no text was copied.
"Search only" means the page was seen in search results and not opened, so its claim is unverified.

| Source | URL | Licence | What we learned |
| --- | --- | --- | --- |
| Fountain syntax | https://fountain.io/syntax/ | Not stated (copyright line only) | The plain-text screenplay elements we write: headings, action, cues, parentheticals, `[[notes]]`, boneyard, title page. |
| screenplay-tools (PyPI) | https://pypi.org/project/screenplay-tools/ | MIT | A Python Fountain parser; the full parser we would use, not installed yet. |
| Dramatron (paper and code) | https://github.com/google-deepmind/dramatron | Apache-2.0 code, CC BY 4.0 other material | Top-down generation: premise, characters, beats, locations, then dialogue, each level approved first. |
| HoLLMwood | https://arxiv.org/abs/2406.11683 | Not stated | Writer, editor and actor role-play; the role-play pass in step 4. |
| Plug-and-Play Dramaturge | https://arxiv.org/abs/2510.05188 | Not stated | Story-level review, then scene, then line, repeated until nothing substantive changes. |
| Agents' Room | https://arxiv.org/abs/2410.02603 | Paper CC BY 4.0 (abstract page checked 2026-11-27) | Planning on a shared scratchpad before writing; long loops add length and repetition. |
| FilmAgent | https://arxiv.org/abs/2501.12909 | Paper CC BY 4.0 (abstract page checked 2026-11-27) | Critique-correct-verify loops capped at a few rounds beat a single pass. |
| LLM Review | https://arxiv.org/abs/2601.08003 | Not stated | Drafts that influence each other converge: critique shared, revision independent. |
| DramaBench | https://iclr.cc/virtual/2026/10014654 | Not stated | Frontier models still contradict themselves in scripts; single model judges are unreliable, so checks run first and votes are majority. |
| CML-Bench | https://arxiv.org/html/2510.06231v1 | Not stated | Structured output parses where free text fails; character originality stays below human scripts. |
| FlawedFictions | https://arxiv.org/abs/2504.11900 | Not stated | Generated stories carry more plot holes; ask why each causal link holds. |
| Pixar's 22 rules (article) | https://www.openculture.com/2013/03/pixars_22_rules_of_good_storytelling.html | Not stated | Fix the ending before the middle; simplify; find the most economical telling. |
| Short-film beat compression (blog) | https://hackernoon.com/your-five-minute-ai-film-does-not-need-a-15-beat-structure | Not stated | Shorts keep 3–5 beats; each beat justified in one sentence; price beats in shots. |
| Kishotenketsu | https://en.wikipedia.org/wiki/Kish%C5%8Dtenketsu | CC BY-SA 4.0 (ideas only, no text used) | A four-part shape with a turn that needs no antagonist. |
| Micro-drama scripts (StudioBinder) | https://www.studiobinder.com/blog/micro-drama-script/ | Not stated | Write the ending first, open near the conflict, every line shifts power, failures of padded pilots. |
| Vertical micro-drama format (Film Threat) | https://www.filmthreat.com/features/what-are-the-characteristics-of-vertical-micro-dramas-key-insights-on-length-and-format/ | Not stated | A 10–15 s set-up and a 10–15 s cliffhanger around the development. |
| Explainer word counts (Breadnbeyond) | https://breadnbeyond.com/how-many-words-does-a-60-seconds-explainer-video-needs/ | Not stated | About 140–150 words for a 60 s explainer; we cap lower on purpose. |
| Hook types (dev.to post) | https://dev.to/bulkdl/hook-engineering-the-science-of-the-first-3-seconds-in-short-form-video-2026-2jp9 | Not stated | Hook vocabulary (curiosity gap, pattern interrupt); its numbers are not used. |
| Cinemetrics shot-length article | https://cinemetrics.uchicago.edu/article/5dcb488e-0f5c-4a5c-824b-a052518861ba | Not stated | Shot-length ranges and why median and spread matter more than the mean. |
| Editing generated clips (invideo FAQ) | https://invideo.io/faq/how-do-you-edit-ai-generated-video-clips-into-a-short/ | Not stated (vendor) | Cut during motion; generated clips come out near-uniform in length. |
| Ad, long-form and A/V script guides | (search only: fluxnote.io, zeely.ai, outlierkit, mysocial.io, StudioBinder A/V guides) | Not stated | Hook, Problem, Solution, Proof, CTA; 8–30 s promise hook with re-hooks; the two-column A/V layout and audio labels. |
| stickman-video-director | https://github.com/kaomei/stickman-video-director | MIT (README; LICENSE file not opened) | A 3 s hook, planned pauses and reaction shots; approval before expensive steps. Nothing vendored. |
| 2.5D vertical-episode guide | https://pasqualepillitteri.it/en/news/31182/how-to-make-25d-animated-videos-claude-blender | Not stated | Scripts with sourced facts; fix notes written as WHERE / PROBLEM / CHANGE / KEEP. |
| Sora2-alike ComfyUI workflow | https://github.com/lovisdotio/ComfyUI-Workflow-Sora2Alike-Full-loop-video | MIT | Audio duration first: a line's measured length sets its shot length. |

Internal design notes used: the studio pipeline design and its critique (spoken share, lock rule, voice-test limits at
low line counts) and the studio kit specification (report envelope, ballot and reducer rules).
