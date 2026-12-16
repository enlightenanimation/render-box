# LLM format-compliance judge (FOFO)

Verifier · `verifier:llm-format-compliance-judge`

A judge reads the original instruction and the answer and returns JSON with a 0/1 format-correctness flag and bullet reasons, checking only whether the requested output format was followed.

- Source: https://github.com/open-compass/opencompass/blob/1c373835e256ad7e8ae88018ec44de166eb55569/opencompass/configs/datasets/subjective/fofo/fofo_bilingual_judge_rawprompt.py
- Also called: FOFO, format following judge

## Links

- part of [OpenCompass](../repo/open-compass--opencompass.md) (`repo:open-compass/opencompass`): read in open-compass/opencompass at 1c373835e256: opencompass/configs/datasets/subjective/fofo/fofo_bilingual_judge_rawprompt.py
- verifies [JSON](../format/json.md) (`format:json`): verifier:llm-format-compliance-judge summary names 'json'
