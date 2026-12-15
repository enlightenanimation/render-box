# Lessons

These rules come from published work and from reading the tools, not yet from runs of this skill. When a run fails for a
reason this skill did not warn about, add one line below: the rule, its reason and the check that taught it. Keep only
rules that still hold, and prune the list at each release.

## Rules

- Design with real content and the longest strings. Otherwise: screens that break on the first real name.
- Name colours by role. Otherwise: a dark mode that needs every component rewritten.
- Let components read only tokens. Otherwise: one-off values that drift screen by screen.
- Draw every state of every component. Otherwise: focus and error states invented later by whoever builds it.
- One primary action a screen. Otherwise: an accent that means nothing.
- Measure every target size. Otherwise: a desktop design that overlaps on a phone.

## Practice from public skills and guides

Restated from the public sources named on each line, in this project's words; nothing is pasted from them. None of it has been tried on Render Box yet.

**From nexu-io/open-design, design-templates/dashboard and live-dashboard SKILL.md (Apache-2.0).**
- Read the design system first and invent no new token; every colour, size and space on the screen comes from it.
- Say what the dashboard monitors and use specific, plausible metric names and values; never "Metric A".
- A workable dashboard frame: a left sidebar of 220 to 260 px with 6 to 8 links, a top bar with the page title and search, then a row of 3 to 4 key-number cards (label, big number, change against the prior period), one primary chart, one secondary chart or table.
- Body text 14 px on a 22 px line for dense screens; hairline 1 px dividers rather than heavy cards.
- A failed data read shows a small grey note, never a broken layout or a red banner. Cover every state: loading, empty, error.
- Criticise before delivering: name the weakest element and fix it; avoid the stock look of a rounded card with a coloured left border.
- checked: ops ok (`web.snapshot`, `measure.layout`) · names: the template's own component names not carried · licence read (Apache-2.0)

**From nexu-io/open-design, community design-system and UI-kit plugins (Apache-2.0; structure read).**
- A design system package is: one token CSS file (colour, type, spacing, radius, icon and stroke sizes, display modes), a component folder with one file a role, an applied interface example that opens in a browser, and a read-me that names what was verified.
- Tokens are named from evidence (the brand's own names where they exist), and the applied example must run, not be a picture.
- checked: ops ok (`web.snapshot`) · licence read (Apache-2.0)

**From Donchitos/Claude-Code-Game-Studios, skills/design-system (MIT; headings and first lines read).**
- In that project "design system" means a game design document for one system, reviewed through several lenses (creative direction, systems design, QA). It is not an interface system; only the review-by-lens idea carries over: check a screen once for hierarchy, once for states, once for accessibility.
- checked: ops none named · licence read (MIT)
- Make light and dark tokens from the same Leonardo ratios. Otherwise: a token passes in light mode and fails in dark.
- Feed every platform from one token file through `tokens.build`, write native sizes in rem and read the report's warnings. Otherwise: Style Dictionary reads a `px` size as rem on iOS, Android and Compose (`4px` became `64.00dp` in 5.8.0) and writes durations and font stacks bare into Swift and Kotlin. checked: test_render_tokens_build.py ran Style Dictionary 5.8.0 here; licence read (Apache-2.0)
