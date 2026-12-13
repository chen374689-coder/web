import crypto from 'node:crypto'
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import cors from 'cors'
import express from 'express'

const here = path.dirname(fileURLToPath(import.meta.url))
const projectRoot = path.resolve(here, '..')
const dataDir = path.join(here, 'data')
const catalog = JSON.parse(fs.readFileSync(path.join(dataDir, 'catalog.json'), 'utf8'))
const ordersFile = path.join(dataDir, 'orders.json')

const app = express()
const PORT = Number(process.env.PORT || 3001)
const HOST = process.env.HOST || '0.0.0.0'

app.use(cors())
app.use(express.json({ limit: '1mb' }))

function readOrders() {
  try {
    const parsed = JSON.parse(fs.readFileSync(ordersFile, 'utf8'))
    return Array.isArray(parsed) ? parsed : []
  } catch {
    return []
  }
}

function writeOrders(orders) {
  const tmp = `${ordersFile}.tmp`
  fs.writeFileSync(tmp, JSON.stringify(orders.slice(0, 500), null, 2) + '\n', 'utf8')
  fs.renameSync(tmp, ordersFile)
}

function publicProduct(product) {
  return {
    id: product.id,
    name: product.name,
    en: product.en,
    category: product.category,
    price: product.price,
    description: product.description,
    image: product.image,
    badge: product.badge || '',
    flavor: product.flavor || [],
    options: product.options || [],
  }
}

function publicBean(bean) {
  return { ...bean }
}

function publicStore(store) {
  return { ...store }
}

function findById(list, id) {
  return list.find((item) => item.id === id)
}

function normalizeOrderItems(rawItems) {
  if (!Array.isArray(rawItems) || rawItems.length === 0) {
    throw new Error('订单里没有商品')
  }
  if (rawItems.length > 50) {
    throw new Error('单笔订单商品过多')
  }

  return rawItems.map((raw) => {
    const product = findById(catalog.products, raw.productId)
    if (!product) throw new Error(`商品不存在：${raw.productId}`)

    const qty = Number(raw.qty)
    if (!Number.isInteger(qty) || qty < 1 || qty > 99) {
      throw new Error(`商品数量不合法：${product.name}`)
    }

    const options = Array.isArray(raw.options) ? raw.options : []
    let unitPrice = product.price
    const normalizedOptions = []

    for (const option of options) {
      const group = (product.options || []).find((item) => item.key === option.key)
      if (!group) throw new Error(`商品选项不存在：${option.key}`)
      const choice = (group.choices || []).find((item) => item.id === option.value)
      if (!choice) throw new Error(`商品选项值不存在：${option.value}`)
      unitPrice += Number(choice.delta || 0)
      normalizedOptions.push({
        key: group.key,
        groupLabel: group.label,
        value: choice.id,
        valueLabel: choice.label,
        delta: Number(choice.delta || 0),
      })
    }

    return {
      id: [product.id, ...normalizedOptions.map((item) => `${item.key}:${item.value}`)].join('|'),
      productId: product.id,
      name: product.name,
      en: product.en,
      image: product.image,
      basePrice: product.price,
      unitPrice,
      qty,
      options: normalizedOptions,
    }
  })
}

function dateStamp(date = new Date()) {
  const offset = date.getTimezoneOffset()
  return new Date(date.getTime() - offset * 60_000).toISOString().slice(0, 10).replaceAll('-', '')
}

function makeOrderNo() {
  return `SW-${dateStamp()}-${crypto.randomBytes(2).toString('hex').toUpperCase()}`
}

function validateCustomer(customer = {}) {
  const name = String(customer.name || '').trim()
  const phone = String(customer.phone || '').trim()
  if (name.length < 2) throw new Error('请填写至少 2 个字的称呼')
  if (!/^1[3-9]\d{9}$/.test(phone)) throw new Error('请填写 11 位手机号')
  return { name, phone }
}

app.get('/api/health', (_req, res) => {
  res.json({
    ok: true,
    service: 'san-wild-coffee-api',
    products: catalog.products.length,
    beans: catalog.beans.length,
    stores: catalog.stores.length,
    time: new Date().toISOString(),
  })
})

app.get('/api/categories', (_req, res) => {
  res.json({ data: catalog.categories })
})

app.get('/api/products', (req, res) => {
  const category = String(req.query.category || 'all')
  const query = String(req.query.q || '').trim().toLowerCase()
  const list = catalog.products
    .filter((product) => category === 'all' || product.category === category)
    .filter((product) => {
      if (!query) return true
      return [product.name, product.en, product.description, ...(product.flavor || [])]
        .join(' ')
        .toLowerCase()
        .includes(query)
    })
    .map(publicProduct)

  res.json({ data: list, total: list.length })
})

app.get('/api/products/:id', (req, res) => {
  const product = findById(catalog.products, req.params.id)
  if (!product) return res.status(404).json({ error: { message: '商品不存在' } })
  res.json({ data: publicProduct(product) })
})

app.get('/api/beans', (_req, res) => {
  res.json({ data: catalog.beans.map(publicBean) })
})

app.get('/api/beans/:id', (req, res) => {
  const bean = findById(catalog.beans, req.params.id)
  if (!bean) return res.status(404).json({ error: { message: '豆子不存在' } })
  res.json({ data: publicBean(bean) })
})

app.get('/api/stores', (_req, res) => {
  res.json({ data: catalog.stores.map(publicStore) })
})

app.get('/api/stores/:id', (req, res) => {
  const store = findById(catalog.stores, req.params.id)
  if (!store) return res.status(404).json({ error: { message: '门店不存在' } })
  res.json({ data: publicStore(store) })
})

app.get('/api/orders', (req, res) => {
  const phone = String(req.query.phone || '').trim()
  const list = readOrders()
    .filter((order) => !phone || order.customer.phone === phone)
    .slice(0, 50)
  res.json({ data: list })
})

app.get('/api/orders/:orderNo', (req, res) => {
  const order = readOrders().find((item) => item.orderNo === req.params.orderNo)
  if (!order) return res.status(404).json({ error: { message: '订单不存在' } })
  res.json({ data: order })
})

app.post('/api/orders', (req, res) => {
  try {
    const body = req.body || {}
    const customer = validateCustomer(body.customer)
    const store = findById(catalog.stores, body.storeId)
    if (!store) throw new Error('请选择有效的取餐门店')
    if (!body.time) throw new Error('请选择取餐时间')

    const items = normalizeOrderItems(body.items)
    const subtotal = items.reduce((sum, item) => sum + item.unitPrice * item.qty, 0)
    const coupon = String(body.coupon || '').trim().toUpperCase()
    const discount = coupon === 'SANWILD10' ? Math.min(30, Math.round(subtotal * 0.1)) : 0
    const total = Math.max(0, subtotal - discount)
    const now = new Date()

    const order = {
      orderNo: makeOrderNo(),
      status: 'preparing',
      statusText: '制作中',
      items,
      count: items.reduce((sum, item) => sum + item.qty, 0),
      subtotal,
      discount,
      total,
      coupon,
      store: publicStore(store),
      time: String(body.time),
      customer,
      note: String(body.note || '').slice(0, 200),
      payment: String(body.payment || '到店支付'),
      date: dateStamp(now),
      createdAt: now.toISOString(),
    }

    const orders = readOrders()
    orders.unshift(order)
    writeOrders(orders)

    res.status(201).json({ data: order })
  } catch (error) {
    res.status(400).json({ error: { message: error.message || '订单创建失败' } })
  }
})

// 商品图片由 Express 提供，Vite 开发服务器会把 /images 代理到这里。
app.use('/images', express.static(path.join(projectRoot, 'src/assets/images'), { maxAge: '1d' }))

// 生产构建后，如果存在 dist，可以直接由 Express 提供静态页面。
const distDir = path.join(projectRoot, 'dist')
if (fs.existsSync(path.join(distDir, 'index.html'))) {
  app.use(express.static(distDir))
}

app.use((error, _req, res, _next) => {
  console.error(error)
  res.status(500).json({ error: { message: '服务器内部错误' } })
})

app.listen(PORT, HOST, () => {
  console.log(`San Wild Coffee API: http://127.0.0.1:${PORT}`)
  console.log(`Health: http://127.0.0.1:${PORT}/api/health`)
})
