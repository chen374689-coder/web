import assert from 'node:assert/strict'
import { mkdir } from 'node:fs/promises'
import { chromium } from 'playwright-core'

const browser = await chromium.launch({ channel: 'msedge', headless: true })
const base = process.env.PREVIEW_URL || 'http://127.0.0.1:5186'
try {
  await mkdir('preview-shots', { recursive: true })
  for (const viewport of [{ width: 1440, height: 900 }, { width: 390, height: 844 }, { width: 320, height: 568 }]) {
    const page = await browser.newPage({ viewport, reducedMotion: 'reduce' })
    page.setDefaultTimeout(8000)
    const errors = []
    page.on('pageerror', error => errors.push(error.message))
    await page.goto(base, { waitUntil: 'networkidle' })
    await page.getByRole('heading', { name: '山野咖啡 SAN WILD COFFEE', exact: true }).waitFor({ timeout: 4000 })
    await page.getByText('NOIR ESPRESSO BAR', { exact: true }).waitFor({ timeout: 4000 })
    assert.equal(await page.locator('.noir-hero__photo').evaluate(img => img.complete && img.naturalWidth > 0), true)
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true)
    const shortcuts = await page.locator('.noir-guide').boundingBox()
    assert.ok(shortcuts.y < viewport.height, `No next section visible at ${viewport.width}px`)
    await page.waitForFunction(() => getComputedStyle(document.querySelector('.home')).opacity === '1')
    if (viewport.width > 320) await page.screenshot({ path: `preview-shots/home-${viewport.width}.png`, animations: 'disabled' })
    await page.getByRole('link', { name: '查看今日菜单', exact: true }).click()
    await page.waitForURL('**/menu')
    await page.getByRole('heading', { name: '今日菜单', exact: true }).waitFor()
    assert.equal(await page.locator('.noir-menu').count(), 1)
    assert.equal(await page.locator('.product-card__media').first().evaluate(el => getComputedStyle(el).aspectRatio), '16 / 10')
    assert.equal(await page.getByRole('tab', { selected: true }).evaluate(el => getComputedStyle(el).backgroundColor), 'rgb(212, 155, 84)')
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), true)
    if (viewport.width === 1440) {
      await page.waitForFunction(() => getComputedStyle(document.querySelector('.menu-page')).opacity === '1')
      await page.screenshot({ path: 'preview-shots/menu-1440.png', animations: 'disabled' })
      const search = page.getByRole('searchbox', { name: '搜索菜单' })
      await search.fill('山胡椒')
      await page.waitForFunction(() => document.querySelectorAll('.product-card').length === 1)
      await page.getByRole('button', { name: /山胡椒拿铁/ }).first().click({ timeout: 5000 })
      const dialog = page.getByRole('dialog')
      await dialog.waitFor()
      await dialog.getByRole('button', { name: /加入购物车/ }).click()
      const cart = page.getByRole('dialog', { name: '购物车', exact: true })
      await cart.getByText('山胡椒拿铁', { exact: true }).waitFor()
      await cart.locator('a[href="/cart"]').click()
      await page.waitForURL('**/cart')
      await page.getByText('山胡椒拿铁', { exact: true }).first().waitFor()
    }
    assert.deepEqual(errors, [])
    await page.close()
    console.log(`${viewport.width}×${viewport.height}: OK`)
  }
} finally {
  await browser.close()
}
