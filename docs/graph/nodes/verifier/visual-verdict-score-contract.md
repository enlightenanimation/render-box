# Visual verdict score contract

Verifier · `verifier:visual-verdict-score-contract`

End each visual capture round with one JSON verdict: integer score 0-100, PASS/REVISE/BLOCK, and differences each paired with the smallest fix; a threshold decides whether the loop stops.

- Also called: design loop stopping rule, visual QA score, visual verdict

## Links

- alternative to [Vision-language model judge](vlm-judge.md) (`verifier:vlm-judge`): fixes the output shape and stopping threshold rather than the judge model
- part of [oh-my-hermes](../repo/rlaope--oh-my-hermes.md) (`repo:rlaope/oh-my-hermes`)
