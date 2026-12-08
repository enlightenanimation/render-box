# Write a product film brief with a role, references and banned moves

Method · `method:write-a-product-film-brief-with-role-references-and-banned-moves`

Long-form brief that casts the model as a senior motion designer, names reference quality, states what the film is not, and lists banned clichés before any scene.

- Also called: anti-goal prompt, role prompt motion design, this is not a generic explainer

## When to use

A one-shot product or brand film where generic SaaS-explainer output is the main risk.

## Decide

Bound the taste with explicit negatives and a quality bar before describing content.

## Inputs

Product facts, UI to show, reference films, deliverable specs (size, fps, duration, loudness).

## Method

State the role and quality bar; list what the film must not be; give deliverables in numbers; describe the narrative; list banned moves (crossfades, stock gradients, glows); require self-review against references before declaring done.

## Expected artifact

A brand film plus the model own review notes against the bar.

## Check

Check each banned move is absent and the deliverable specs (resolution, fps, duration, LUFS) are met.

## Failure clue

Output defaults to templated explainer tropes when only positives are given.

## Provenance

github.com/yihui-dev/awesome-opus5-5-videos@92aee2f5 prompts/ (Taxtello, Mimicly, Spotify, TechHalla briefs)

## Links

- alternative to [Structure a launch video as problem, solution, use cases, offer](aida-launch-video-structure.md) (`method:aida-launch-video-structure`): structure prompt vs anti-goal brief: one orders beats, the other bounds taste
- part of [awesome-opus5-5-videos](../repo/yihui-dev--awesome-opus5-5-videos.md) (`repo:yihui-dev/awesome-opus5-5-videos`)
