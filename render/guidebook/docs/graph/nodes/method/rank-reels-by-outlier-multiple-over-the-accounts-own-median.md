# Rank reels by outlier multiple over the account's own median

Method · `method:rank-reels-by-outlier-multiple-over-the-accounts-own-median`

Judge a reel by its views divided by that account's recent median, not raw views; collect accounts within about 10x of the user's size; treat over 3x as signal and under 1.5x as noise; name each outlier's hook formula into a swipe file.

- Source: https://github.com/jakeschincariol/instagram-agent-skill/blob/d03c56bb598be770c60b201f94237e5d1a4268a6/skills/ig-viral/SKILL.md
- First published 2026-09-13 (day; repository created on GitHub) · [source](https://api.github.com/repos/Jakeschincariol/instagram-agent-skill)
- Also called: hook formula, outlier score, swipe file, viral reels research

## When to use

Choosing what to make next in a niche, or explaining why a reel performed.

## Decide

Comparable-size accounts only; monthly, not daily.

## Inputs

Captured reel stats per account (views, account median), hooks.

## Method

Pick accounts near the user's size; capture recent reels with views; compute each account's median and every reel's multiple; keep multiples over 3; label the hook formula of each; write the swipe file with examples to shoot.

## Expected artifact

A ranked swipe file.

## Check

Every listed reel beats its own account by 3x or more.

## Failure clue

Big-account reels ranked on raw views.

## Provenance

jakeschincariol/instagram-agent-skill skills/ig-viral/SKILL.md

## Links

- part of [Instagram agent skills](../repo/jakeschincariol--instagram-agent-skill.md) (`repo:jakeschincariol/instagram-agent-skill`): method:rank-reels-by-outlier-multiple-over-the-accounts-own-median provenance names 'jakeschincariol instagram agent skill'
