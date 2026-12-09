# tasteskill gate (consistency and layout checks in a real browser)

Verifier · `verifier:design-taste-gate`

A Stop-hook gate that will not let a website build finish while a consistency script reports a failure or a layout checker reports a finding at several widths in headless Chrome; the kit's own model pages must pass the same checks.

- Source: https://github.com/leonxlnx/taste-skill/blob/952435f63acece7d2fcb4b4d3c1786c1c43603e0/skills/taste-skill/references/gate.md
- Also called: anti-slop gate, layout check, taste skill gate
- 'anti slop gate' also names, in rank order: `verifier:design-removal-test`

## Links

- part of [taste-skill](../repo/leonxlnx--taste-skill.md) (`repo:leonxlnx/taste-skill`): read in leonxlnx/taste-skill at 952435f63ace: tests/frontmatter.mjs, tests/kit-clean.mjs, tests/text-encoding.mjs
- verifies [HTML](../format/html.md) (`format:html`): read in leonxlnx/taste-skill at 952435f63ace: tests/kit-clean.mjs names 'html'
