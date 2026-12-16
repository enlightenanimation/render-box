# Plan video generation requests as drafts to estimate cost before upload

Method · `method:plan-video-generation-requests-as-drafts-to-estimate-cost-before-upload`

Split a multi-provider video generation call into a draft phase that materialises resolution, duration and batch settings with unresolved media references and can price itself offline, and a finalise phase that uploads media, resolves tokens and only then sends the request.

- Source: https://github.com/storytold/artcraft/blob/02f782f20aec5e375f199f0fc1030b95786d75a1/crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/AGENTS.md
- First published 2022-03-31 (day; repository created on GitHub) · [source](https://api.github.com/repos/storytold/artcraft)
- Also called: cost estimate before upload, draft then finalize, provider adapter, video generation router

## When to use

An app routes one generation request to many video providers whose media handling and prices differ.

## Decide

Providers that take stored media tokens skip the draft; providers needing uploads go through draft, estimate, finalise.

## Inputs

Provider, model, prompt, resolution, duration, batch count, local media references.

## Method

A generic builder produces either a draft (one variant per provider and model, settings fixed, media unresolved) or a ready request. Estimate cost from the draft with no network calls and show it. On confirmation finalise: upload media, resolve tokens, then estimate again from the final request and send it.

## Expected artifact

A priced, finalised provider request and its response.

## Check

Draft and final estimates agree unless media changed the price; nothing uploads before the user accepts the estimate.

## Failure clue

Uploading media before a user declines the price, or cost shown only after the job starts.

## Provenance

https://github.com/storytold/artcraft/blob/02f782f20aec5e375f199f0fc1030b95786d75a1/crates/api_clients/artcraft/artcraft_router/src/generate/generate_video/AGENTS.md

## Links

- part of [ArtCraft](../repo/storytold--artcraft.md) (`repo:storytold/artcraft`): method:plan-video-generation-requests-as-drafts-to-estimate-cost-before-upload provenance names 'storytold artcraft'
