# Lessons: render-box-documents-diagrams

When a document or diagram call fails or reads badly for a reason this skill did not warn about, add one rule below.
Write it as `- <rule>. Why: <what failed, with the number>. (call <op>, round <n>)`, newest first, one line each.
At each release, remove rules that SKILL.md has absorbed.

## Rules
- D2 lays out nested containers by itself, which Mermaid and DOT do poorly; its PNG and PDF export needs a downloaded browser, so `d2.render` writes SVG and `svg.render` rasterises it. checked: test_render_d2.py ran D2 0.11.0 here (every node label read back from the SVG under dagre and elk); licence read (MPL-2.0, separate program)
