import assert from 'node:assert/strict'
import { chromium } from 'playwright-core'

const base = process.env.PREVIEW_URL || 'http://127.0.0.1:5186'
const routes = {
  '/beans': ['.origin-wheel__note', '.origin-wheel__center strong', '.origin-wheel__center small'],
  '/stores': ['.hero-status', '.hero-hours > span', '.hero-hours p', '.hero-hours em'],
  '/cart': ['.hero-cart-note > span', '.hero-cart-note strong', '.hero-cart-note p'],
  '/about': ['.about-stamp strong', '.about-stamp small'],
}

const browser = await chromium.launch({ channel: 'msedge', headless: true })
try {
  const failures = []
  for (const width of [390, 1440]) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, reducedMotion: 'reduce' })
    for (const [route, extra] of Object.entries(routes)) {
      await page.goto(new URL(route, base).href)
      const hero = page.locator('.page-hero')
      await hero.locator('h1').waitFor()
      const results = await hero.evaluate((header, selectors) => {
        const rgb = css => (css.match(/[\d.]+/g) || []).map(Number)
        const over = ([r, g, b, alpha = 1], background) =>
          [r, g, b].map((channel, index) => channel * alpha + background[index] * (1 - alpha))
        const luminance = color => color.reduce((sum, channel, index) => {
          const s = channel / 255
          return sum + [0.2126, 0.7152, 0.0722][index] * (s <= 0.04045 ? s / 12.92 : ((s + 0.055) / 1.055) ** 2.4)
        }, 0)

        return selectors.map(selector => {
          const el = header.querySelector(selector)
          let background = [255, 255, 255]
          const layers = []
          for (let node = el; node; node = node.parentElement) layers.unshift(rgb(getComputedStyle(node).backgroundColor))
          for (const layer of layers) background = over(layer, background)
          const color = getComputedStyle(el).color
          const levels = [luminance(over(rgb(color), background)), luminance(background)].sort((a, b) => b - a)
          return { selector, color, background, ratio: (levels[0] + 0.05) / (levels[1] + 0.05) }
        })
      }, ['h1', '.page-hero__intro', '.page-hero__index', '.page-hero__eyebrow-row .eyebrow', ...extra])
      const min = Math.min(...results.map(({ ratio }) => ratio))
      console.log(`${width}px ${route}: minimum ${min.toFixed(2)}:1`)
      for (const { selector, color, background, ratio } of results) {
        if (ratio < 4.5) failures.push(`${width}px ${route} ${selector}: ${ratio.toFixed(2)}:1 (${color} on ${background.join(', ')})`)
      }
    }
    await page.close()
  }
  assert.deepEqual(failures, [], 'Page hero text must reach at least 4.5:1 against its background')
} finally {
  await browser.close()
}
