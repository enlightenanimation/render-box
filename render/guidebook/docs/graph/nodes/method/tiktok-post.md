# Post to TikTok through TikTok Studio while the API app is unapproved

Method · `method:tiktok-post`

Unapproved TikTok API apps can only post private drafts, so post through TikTok Studio on the web in a browser pane, confirm the upload, set caption, AI label and settings, and post only after its checks pass.

- Source: https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/tiktok-post/SKILL.md
- First published 2026-02-03 (day; repository created on GitHub) · [source](https://api.github.com/repos/MengTo/Skills)
- Also called: tiktok studio, unapproved tiktok app

## When to use

A TikTok post must go out public but the posting app is not approved by TikTok.

## Decide

Use TikTok Studio, never the unapproved API; never type passwords or codes.

## Inputs

The video file, caption, browser pane signed in by the owner.

## Method

Open Studio content page; upload; confirm name and size; fill caption and AI-generated label; read the Checks block and post only when copyright and content checks pass; reopen to confirm it is public.

## Expected artifact

A public TikTok post.

## Check

Studio shows the post public; checks block passed.

## Failure clue

Tool says posted but Studio shows nothing or only-me visibility.

## Provenance

https://github.com/MengTo/Skills/blob/6f5ed48224e2ae56f5f9b18cbbd804dbfc233076/agent-skills/video-editing/tiktok-post/SKILL.md

## Links

- part of [MengTo Skills](../repo/mengto--skills.md) (`repo:mengto/skills`): method:tiktok-post provenance names 'mengto skills'

## Linked from

- [Open-the-live-post readback](../verifier/open-the-live-post-readback.md) (`verifier:open-the-live-post-readback`) verifies this
