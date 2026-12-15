# Critic agent that judges against owner standards but never authorises

Method · `method:critic-agent-that-judges-against-owner-standards-but-never-authorises`

A review agent carries the project owner's written standards, hunts for concrete failures in a change, and returns a verdict with blocking findings while refusing to grant permission for any outward or irreversible step.

- Source: https://github.com/debpalash/voicestudio/blob/99d8bd7ec8aa5ffefddad6a49c0649232b18641a/.claude/agents/owner-judge.md
- First published 2026-04-09 (day; repository created on GitHub) · [source](https://api.github.com/repos/debpalash/VoiceStudio)
- Also called: adversarial reviewer, critic agent, owner judge, review cannot approve
- 'adversarial reviewer' also names, in rank order: `method:negotiate-an-sdk-seam-with-an-adversarial-maintainer-agent`
- 'critic agent' also names, in rank order: `method:build-the-screenshot-loop-first-then-gate-module-waves-with-critics`

## When to use

Another agent or a person reports work as finished, a merge or release is near, and a second read is wanted that is not anchored on the author.

## Decide

Separate judgement from consent: the critic may say a change meets the bar but never says go ahead; every finding must name an input or state and the wrong result it causes.

## Inputs

The diff; the owner's written standards (core value, fix-quality rules, platform parity, compatibility); test results.

## Method

Load the standards file. For each change ask: does it fix the cause or the symptom, are other instances of the same bug left, would the new test fail without the fix (reject source-text assertions and tautologies), does default behaviour diverge across platforms, does existing user data still load. Write findings only with a concrete failing input. Return a verdict and blocking list; if asked to approve publishing, give the technical verdict and say approval is the owner's.

## Expected artifact

A verdict (blocking / non-blocking findings, each with its failing input) and no action taken on the repository.

## Check

Each blocking finding reproduces; the test cited as proof fails when the fix is reverted.

## Failure clue

A review that only agrees; findings without a reproducible input; a regression test that greps the source instead of exercising the path.

## Provenance

debpalash/VoiceStudio .claude/agents/owner-judge.md, CLAUDE.md, skills/voicestudio-maintainer/SKILL.md @99d8bd7e

## Links

- part of [VoiceStudio](../repo/debpalash--voicestudio.md) (`repo:debpalash/voicestudio`): method:critic-agent-that-judges-against-owner-standards-but-never-authorises provenance names 'debpalash voicestudio'
