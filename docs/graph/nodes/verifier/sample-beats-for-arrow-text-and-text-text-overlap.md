# Sample every beat for arrows through text and text on text

Verifier · `verifier:sample-beats-for-arrow-text-and-text-text-overlap`

Step through each beat, read the drawn elements' boxes and paths, and report with times where an arrow crosses a label or two texts collide, so a reviewer opens exactly those frames.

- Source: https://github.com/DozenTwelve/Papermorph/blob/f8b453fbeee73e9d8c8d365dd6a9be3169b0ab34/.claude/skills/papermorph/scripts/overlap.py
- Also called: arrow text overlap, label collision check, layout overlap

## Links

- part of [Papermorph](../repo/dozentwelve--papermorph.md) (`repo:dozentwelve/papermorph`)
- requires [Playwright](../tool/playwright.md) (`tool:playwright`)
- verifies [SVG](../format/svg.md) (`format:svg`)
