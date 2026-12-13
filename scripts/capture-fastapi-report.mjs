import { chromium } from 'playwright-core'
import { mkdir, copyFile } from 'node:fs/promises'

const assets = 'report-assets'
await mkdir(assets, { recursive: true })
await copyFile('preview-shots/home-1440.png', `${assets}/home.png`)
await copyFile('preview-shots/menu-1440.png', `${assets}/menu.png`)

const browser = await chromium.launch({ channel: 'msedge', headless: true })
const page = await browser.newPage({ viewport: { width: 1440, height: 950 } })

// FastAPI 自动生成的 Swagger 文档
await page.goto('http://127.0.0.1:8000/docs', { waitUntil: 'networkidle' })
await page.waitForTimeout(800)
await page.screenshot({ path: `${assets}/swagger.png`, fullPage: false })
console.log('swagger captured')

// 用试版 UI 完成一次下单，截取成功页
await page.goto('http://127.0.0.1:5186/menu', { waitUntil: 'networkidle' })
await page.waitForTimeout(400)
await page.locator('.product-card__add').first().click()
await page.waitForTimeout(300)
await page.locator('.detail__add').click()
await page.waitForTimeout(300)

await page.goto('http://127.0.0.1:5186/cart', { waitUntil: 'networkidle' })
await page.waitForTimeout(300)
await page.locator('button.summary__action').click()
await page.waitForTimeout(300)
await page.locator('#cart-name').fill('陈昊')
await page.locator('#cart-phone').fill('13800138000')
await page.locator('button.summary__action').click()

const response = await page.waitForResponse(
  (res) => res.url().includes('/api/orders') && res.request().method() === 'POST',
  { timeout: 10000 },
)
console.log('order response:', response.status())
await page.locator('.order-ticket').waitFor({ timeout: 5000 })
await page.waitForTimeout(500)
await page.locator('.order-ticket').screenshot({ path: `${assets}/order-success.png` })
console.log('order screenshot captured')

await browser.close()
