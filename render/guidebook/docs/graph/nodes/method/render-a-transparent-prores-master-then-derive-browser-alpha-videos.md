# Render a transparent ProRes master, then derive browser alpha videos

Method · `method:render-a-transparent-prores-master-then-derive-browser-alpha-videos`

Render one ProRes 4444 master with alpha, convert it to VP9 WebM for Chromium and HEVC-with-alpha MP4 for Safari, and prove the alpha survived.

- Source: https://github.com/remotion-dev/remotion/blob/890e728285d75657a411bc45994958a0026c0dd4/.agents/skills/homepage-video-assets/SKILL.md
- First published 2020-06-23 (day; repository created on GitHub) · [source](https://api.github.com/repos/remotion-dev/remotion)
- Also called: alpha webm, hevc alpha, prores 4444, transparent video, yuva420p

## When to use

A motion graphic must play over a web page with transparency in every browser.

## Decide

Always convert from a fresh lossless alpha master, never from a previous delivery file; WebM VP9 for Chromium, HEVC alpha for Safari.

## Inputs

A composition with transparent background; target size.

## Method

Render ProRes 4444 with yuva444p10le and PNG frames; scale and encode VP9 yuva420p with alt-ref off and no audio; encode a ProRes copy at target size and convert it to HEVC-with-alpha with the platform converter; upload under new versioned names and check the hosted hashes.

## Expected artifact

One alpha master .mov plus a WebM and an MP4 at the exact delivery size.

## Check

Probe the master reports prores 4444 and a yuva pixel format; extract one alpha frame and confirm it is not fully opaque; probe both deliveries for exact dimensions; view the Safari file over a coloured page.

## Failure clue

Alpha extract succeeds but every pixel is opaque: the master was rendered on a solid background or a stale opaque master was reused.

## Provenance

remotion-dev/remotion .agents/skills/homepage-video-assets/SKILL.md

## Links

- part of [Remotion](../repo/remotion-dev--remotion.md) (`repo:remotion-dev/remotion`): method:render-a-transparent-prores-master-then-derive-browser-alpha-videos provenance names 'remotion dev remotion'
- uses [MP4](../format/mp4.md) (`format:mp4`): method:render-a-transparent-prores-master-then-derive-browser-alpha-videos summary names 'mp4'
- uses [webm](../format/webm.md) (`format:webm`): method:render-a-transparent-prores-master-then-derive-browser-alpha-videos summary names 'webm'
- uses [ffmpeg](../tool/ffmpeg.md) (`tool:ffmpeg`): read in remotion-dev/remotion at 890e728285d7: .agents/skills/homepage-video-assets/SKILL.md names 'ffmpeg'
- uses [Remotion](../tool/remotion.md) (`tool:remotion`): method:render-a-transparent-prores-master-then-derive-browser-alpha-videos provenance names 'remotion'
