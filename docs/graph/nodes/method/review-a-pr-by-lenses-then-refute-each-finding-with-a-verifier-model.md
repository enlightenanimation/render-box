# Review a PR by lenses, then refute each finding with a verifier model

Method · `method:review-a-pr-by-lenses-then-refute-each-finding-with-a-verifier-model`

Run separate reviewer passes per lens under the repository's own rule pack with severity and an evidence ladder, then hand the candidate findings to another model whose job is to refute each against the code before anything is posted.

- Also called: code review ci, lens review, mcode review, pr review bot, refutation verifier

## When to use

Automated review on every pull request produces noise or unsupported findings.

## Decide

A finding survives only if the verifier cannot refute it from the code; severity follows the evidence ladder.

## Inputs

PR diff, repository rule pack and notes, lens checklists, models per role.

## Method

Per lens, load the review skill in CI mode and produce candidate findings with cited lines; pass all candidates to a verifier prompt that returns to the cited lines and callers and tries to disprove each; post only survivors with severity; summarise missing PR description sections.

## Expected artifact

Posted review threads with severity and evidence.

## Check

Each posted thread cites code that the verifier re-read; thread count per PR tracked over time.

## Failure clue

Speculative findings posted, one lens drowning others, reviews on unchanged code.

## Provenance

MiniMax-AI/mcode-stack stacks/jiachen/ci/prompts/{lens.md,verify.md}, skills/pr-review/SKILL.md

## Links

- alternative to [Fan out bounded reviewers and reconcile structured findings](fan-out-bounded-reviewers-and-reconcile-structured-findings.md) (`method:fan-out-bounded-reviewers-and-reconcile-structured-findings`): adds an adversarial refutation pass that must re-read cited lines and call sites
- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`)

## Linked from

- [Tune a review bot weekly by backtesting rule changes](tune-a-review-bot-weekly-by-backtesting-rule-changes.md) (`method:tune-a-review-bot-weekly-by-backtesting-rule-changes`) uses this
