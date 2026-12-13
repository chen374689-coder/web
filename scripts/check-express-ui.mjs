import { chromium } from 'playwright-core'

const browser = await chromium.launch({
  executablePath: 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  headless: true,
  args: ['--no-sandbox', '--disable-gpu'],
})
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } })

const apiResponses = []
page.on('response', (response) => {
  if (response.url().includes('/api/')) apiResponses.push(`${response.status()} ${response.url()}`)
})
page.on('console', (message) => {
  if (message.type() === 'error' || message.type() === 'warning') {
    console.log(`[console:${message.type()}]`, message.text())
  }
})
page.on('pageerror', (error) => console.log('[pageerror]', error.message))

await page.goto('http://127.0.0.1:5173/menu', { waitUntil: 'networkidle' })
await page.waitForTimeout(1000)

const cards = await page.locator('.product-card').count()
const firstProduct = await page.locator('.product-card__name').first().textContent()
console.log('product cards:', cards, 'first:', firstProduct)
console.log('api responses:', apiResponses.join(' | '))

await page.locator('.product-card__add').first().click()
await page.waitForTimeout(500)
const modalVisible = await page.locator('.detail__add').count()
console.log('modal add button:', modalVisible)
if (modalVisible) {
  await page.locator('.detail__add').first().click()
  await page.waitForTimeout(500)
  const cartCount = await page.evaluate(() => {
    const raw = localStorage.getItem('sanwild-cart-v1')
    return raw ? JSON.parse(raw).length : 0
  })
  console.log('cart items after add:', cartCount)
}

await page.goto('http://127.0.0.1:5173/cart', { waitUntil: 'networkidle' })
await page.waitForTimeout(600)
console.log('cart lines:', await page.locator('.line').count())
console.log('cart empty:', await page.locator('.empty-state').count())

await browser.close()
