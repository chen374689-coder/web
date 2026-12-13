import { chromium } from 'playwright-core'

const browser = await chromium.launch({ channel: 'msedge', headless: true })
const page = await browser.newPage({ viewport: { width: 1440, height: 950 } })
const errors = []
page.on('pageerror', (error) => errors.push(error.message))
page.on('console', (message) => {
  if (message.type() === 'error') errors.push(message.text())
})

await page.goto('http://127.0.0.1:5186/menu', { waitUntil: 'networkidle' })
await page.waitForTimeout(400)
await page.locator('.product-card__add').first().click()
await page.waitForTimeout(300)
await page.locator('.detail__add').click()
await page.waitForTimeout(300)

await page.goto('http://127.0.0.1:5186/cart', { waitUntil: 'networkidle' })
await page.waitForTimeout(300)
console.log('cart lines:', await page.locator('.line').count())

await page.locator('button.summary__action').click()
await page.waitForTimeout(300)
await page.locator('#cart-name').fill('测试同学')
await page.locator('#cart-phone').fill('13800138000')
await page.locator('button.summary__action').click()

const response = await page.waitForResponse(
  (res) => res.url().includes('/api/orders') && res.request().method() === 'POST',
  { timeout: 10000 },
)
console.log('order response:', response.status())
const payload = await response.json()
console.log('order no:', payload.data?.orderNo, 'total:', payload.data?.total)
await page.waitForTimeout(500)
console.log('success:', await page.locator('.order-ticket').count())
console.log('errors:', errors.slice(0, 5))

await browser.close()
