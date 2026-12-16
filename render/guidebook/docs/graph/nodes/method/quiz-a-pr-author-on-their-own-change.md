# Quiz a PR author on their own change

Method · `method:quiz-a-pr-author-on-their-own-change`

For risky or agent-written PRs, generate a few plain-language multiple-choice questions whose answers require understanding the change's behaviour, so the author proves they can stand behind it.

- Source: https://github.com/minimax-ai/mcode-stack/blob/0db1b4fb3b6270e173080d87b72c28516b299ddd/stacks/jiachen/skills/pr-quiz/SKILL.md
- First published 2026-10-28 (day; repository created on GitHub) · [source](https://api.github.com/repos/MiniMax-AI/mcode-stack)
- Also called: agent code ownership, author comprehension check, pr quiz

## When to use

A PR is large, risky or mostly agent-written.

## Decide

Ask about behaviour and consequences, not trivia; the reason the PR got a quiz is stated.

## Inputs

PR diff, the trigger reason, language.

## Method

Pick the behaviours a reviewer would need the author to understand; write questions with one correct answer and plausible distractors drawn from real misreadings; post them; record answers.

## Expected artifact

A short quiz on the PR.

## Check

An author who skimmed the change gets at least one wrong.

## Failure clue

Questions answerable from the title alone.

## Provenance

MiniMax-AI/mcode-stack stacks/jiachen/skills/pr-quiz/SKILL.md, ci/prompts/quiz.en.md

## Links

- part of [mcode-stack](../repo/minimax-ai--mcode-stack.md) (`repo:minimax-ai/mcode-stack`): method:quiz-a-pr-author-on-their-own-change provenance names 'minimax ai mcode stack'
