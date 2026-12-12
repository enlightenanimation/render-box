# Sources: render-studio-gates

Every sentence in this skill is our own. Sources below taught an idea; none of their text is copied.

- SageCut, https://github.com/levantolabs/sagecut-release, MIT (README): measure every frame in code, then cheap yes/no triage, then an expensive critic only on flagged frames; replay on a hand-reviewed video first.
- agent-spec, https://github.com/ZhangHanDong/agent-spec, MIT (README): acceptance criteria closed one by one, each bound to a check.
- Symphony and harness engineering, https://github.com/openai/symphony, Apache-2.0: proof of work before hand-off; failures become rules and scripts, not steering.
- F1 story shorts guide (third-party), https://pasqualepillitteri.it/en/news/31182/how-to-make-25d-animated-videos-claude-blender, licence unstated: fix notes written as WHERE, PROBLEM, CHANGE, KEEP; contact-sheet critic pass.
- Rubric order bias, https://arxiv.org/html/2602.02219, licence unstated: criteria and option order shift scores; 3 to 5 shuffled orders recover most of the loss.
- Judging the Judges (position bias), https://arxiv.org/html/2406.07791v4, licence unstated: position bias is worst between near-equal candidates, so pairwise runs both orders.
- PoLL, https://arxiv.org/abs/2404.18796, licence unstated: a panel from disjoint families beats one large judge and cuts self-preference.
- Self-recognition and self-preference, https://arxiv.org/abs/2404.13076, licence unstated: a model favours its own output, so the generator never judges.
- Judged in Company, https://arxiv.org/abs/2610.40241, licence unstated: batching many items per call flips 6 to 22% of verdicts; judge one item per call.
- REVEAL, https://arxiv.org/html/2602.11244v1, licence unstated: vision models are weak on temporal order and camera motion; check those by code.
- VBench-2.0, https://arxiv.org/html/2503.21755v2, licence unstated: describe first and judge second; use specialist detectors where they exist.
- NumPro, https://arxiv.org/html/2411.10332v3, licence unstated: frame numbers on frames help temporal grounding; we also give them as text.
- VLM judge gameability, https://neurips.cc/virtual/2026/175831, licence unstated: text overlays raise judge scores, so no captions on judged pictures.
- Judge calibration with sensitivity and specificity, https://arxiv.org/html/2511.21140v2, licence unstated: a labelled pack measures each judge; planted flaws are our own design on that basis.
- MLLM-as-a-Judge, https://arxiv.org/abs/2402.04788, licence unstated: vision judges agree with people best when comparing pairs.
