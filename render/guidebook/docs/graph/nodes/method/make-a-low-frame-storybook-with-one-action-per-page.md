# Make a low-frame storybook with one action per page

Method · `method:make-a-low-frame-storybook-with-one-action-per-page`

Turn a story into fixed-composition pages at a real 6 fps where each page performs one visible action, holds the result, and hands its end state to the next page through a continuity table.

- Source: https://github.com/WoYun520/gif-factory/blob/e89003a4a6ca4fd0e9e39c8859851b58c82bc368/skills/compact-storybook/SKILL.md
- First published 2026-11-05 (day; repository created on GitHub) · [source](https://api.github.com/repos/WoYun520/gif-factory)
- Also called: animated picture book, flip book animation, low frame rate story

## When to use

An illustrated story should become a gentle animated picture book or flip-book film.

## Decide

One clear state change per page, no camera moves; low frame rate is rhythm, not lower resolution.

## Inputs

story text, style references, image generation with transparent output

## Method

Split each page into start state, one action, end state. Keep a continuity table of characters and props (look, size, holder, count, position). Make a static background and transparent key poses, compose them on a timetable, check one page at real 6 fps before batching. For the book look, make a clean empty book plate and lay the approved animation on it; freeze the old page during the turn.

## Expected artifact

per-page clips or a flip-book film with stated duration and fps

## Check

first, middle and last frames per page show no floating props, duplicates or vanishing; clip inspector confirms size, fps and frame count

## Failure clue

action replaced by squashing the whole image or camera moves; next page not starting from the previous end state

## Provenance

WoYun520/gif-factory@e89003a4a6 skills/compact-storybook/SKILL.md; WoYun520/gif-factory@e89003a4a6 skills/compact-storybook/references/prompts.md; WoYun520/gif-factory@e89003a4a6 examples/storybooks/

## Links

- part of [gif-factory](../repo/woyun520--gif-factory.md) (`repo:woyun520/gif-factory`): method:make-a-low-frame-storybook-with-one-action-per-page provenance names 'woyun520 gif factory'
- uses [MP4](../format/mp4.md) (`format:mp4`): read in woyun520/gif-factory at e89003a4a6ca: examples/storybooks/tea-party/README.md names 'mp4'
