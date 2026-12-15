# Field notes for render-studio-animation

Notes in our own words from published guides and skills, one section a source (all listed in `SOURCES.md`). Operation names were checked against this release; a name marked "proposed" does not exist. A tool named here that the skill does not teach is not installed: verify before relying on it.

### TIGER-AI-Lab/TheoremExplainAgent (MIT)

**What it teaches.** Long Manim videos (several scenes with narration) from one theorem. Two switches matter: `--use_rag` retrieves Manim documentation pages into the coder's context (the same "look up the tool documentation during the step" as goal 4), and `--use_visual_fix_code` shows a rendered frame back to the model to repair layout. `--max_retries` bounds the repair loop per scene. Evaluation takes the video plus its SRT file and scores text, image and video separately (`--eval_type text|video|image|all`).
**Mapping.** Retrieval = knowledge index lookup before `manim.render`; visual fix = `video.frames` then judge; narration = `audio.speak` with the SRT kept for `measure.text_match`. Test set: `TIGER-Lab/TheoremExplainBench` (240 theorems). **Loop position:** look up, render, judge.
**Does not transfer.** Scoring calls two hosted models; we keep the method (score the transcript and the frames separately) and not the calls. The five score dimensions are in the paper, not read here.
