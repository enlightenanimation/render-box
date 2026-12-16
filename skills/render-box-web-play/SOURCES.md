# Sources: render-box-web-play

Every sentence and every line of code in this skill was written for it; nothing below was copied. Facts come from the
engine's own driver (`worker/web_play.mjs`), its scorer (`worker/play.py`) and the bake's smoke case.

- Puppeteer, https://pptr.dev, Apache-2.0: `page.click`, `page.type`, `page.keyboard.press`, `page.select`,
  `page.hover`, `page.screenshot`, `evaluateOnNewDocument`, request interception, as the driver calls them.
- Playwright, https://playwright.dev, Apache-2.0 (method only): an action script with assertions, and its screenshot
  option that cuts finite animations to their end; Playwright itself is not in the image.
- pyxel-mcp (map dig-31), method only: a game or page played by a script and judged by its state.
