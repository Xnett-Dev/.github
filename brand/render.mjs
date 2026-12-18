// Draws the PNG files from the SVGs that brand/make.py writes, with Playwright's Chromium:
//   node brand/render.mjs
// Playwright is looked up from this folder, or from the package.json named in PLAYWRIGHT_FROM.
import { readFileSync, writeFileSync } from 'node:fs'
import { createRequire } from 'node:module'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url))
const require = createRequire(process.env.PLAYWRIGHT_FROM || import.meta.url)
let chromium
try { ({ chromium } = require('playwright')) } catch { ({ chromium } = require('@playwright/test')) }

// [svg, png, width, height, scale, background]
const FILES = [
  ['xnett-avatar.svg', 'xnett-mark-512.png', 512, 512, 1, 'transparent'],
  ['xnett-avatar.svg', 'xnett-mark-1024.png', 1024, 1024, 1, 'transparent'],
  ['favicon.svg', 'favicon-32.png', 32, 32, 1, 'transparent'],
  ['apple-touch-icon.svg', 'apple-touch-icon.png', 180, 180, 1, 'transparent'],
  ['xnett-banner.svg', 'xnett-banner.png', 1280, 400, 2, '#090D12'],
  ['xnett-banner-light.svg', 'xnett-banner-light.png', 1280, 400, 2, '#F8FAFC'],
]
const browser = await chromium.launch()
for (const [svg, png, width, height, scale, background] of FILES) {
  const page = await browser.newPage({ viewport: { width, height }, deviceScaleFactor: scale })
  const data = readFileSync(join(here, svg)).toString('base64')
  await page.setContent(`<body style="margin:0;background:${background}">
    <img src="data:image/svg+xml;base64,${data}" style="display:block;width:${width}px;height:${height}px"></body>`)
  await page.waitForFunction(() => document.images[0].complete)
  writeFileSync(join(here, png), await page.screenshot({ omitBackground: background === 'transparent' }))
  await page.close()
}
await browser.close()
