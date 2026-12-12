# Chart screenshot, interaction and coverage end-to-end tests

Verifier · `verifier:chart-screenshot-interaction-and-coverage-e2e`

Browser tests for a canvas chart library: each graphics case renders one state and is compared to the previous build screenshot; interaction pages drive the chart and throw on wrong pixels, DOM or hit tests; a coverage run exercises the API and fails below a line threshold or on page errors; memory-leak and type checks.

- Source: https://github.com/tradingview/lightweight-charts/blob/a7beaab2bb758e247b3298e98e2d89d8b0004453/tests/README.md
- Also called: graphics regression, puppeteer chart tests, screenshot diff vs previous build

## Links

- part of [Lightweight Charts](../repo/tradingview--lightweight-charts.md) (`repo:tradingview/lightweight-charts`): verifier:chart-screenshot-interaction-and-coverage-e2e locator names 'tradingview lightweight charts'
- verifies [Write a canvas chart plugin as a custom series or a primitive](../method/write-a-canvas-chart-plugin-as-custom-series-or-primitive.md) (`method:write-a-canvas-chart-plugin-as-custom-series-or-primitive`): read in tradingview/lightweight-charts at a7beaab2bb75: .github/workflows/deploy.yml names 'lightweight charts plugin'
