import fs from 'node:fs'
import os from 'node:os'
import path from 'node:path'
import { fileURLToPath, pathToFileURL } from 'node:url'

const here = path.dirname(fileURLToPath(import.meta.url))
const projectRoot = path.resolve(here, '../..')
const dataDir = path.resolve(here, '../data')
const backendDataDir = path.resolve(projectRoot, 'backend', 'data')
const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'sanwild-catalog-'))

const files = ['products.js', 'beans.js', 'stores.js']
const loaded = {}

for (const file of files) {
  const sourcePath = path.join(projectRoot, 'src', 'data', file)
  let source = fs.readFileSync(sourcePath, 'utf8')

  // Node 不认识 Vite 的图片导入和 @ 别名，转成静态 URL。
  source = source.replace(
    /import\s+(\w+)\s+from\s+'@\/assets\/images\/([^']+)'/g,
    (_, name, image) => `const ${name} = '/images/${image}'`,
  )

  const tempFile = path.join(tmpDir, file.replace('.js', '.mjs'))
  fs.writeFileSync(tempFile, source, 'utf8')
  loaded[file] = await import(pathToFileURL(tempFile).href)
}

const payload = {
  generatedAt: new Date().toISOString(),
  categories: loaded['products.js'].categories,
  products: loaded['products.js'].products,
  beans: loaded['beans.js'].beans,
  stores: loaded['stores.js'].stores,
}

// 写入旧 Express 的 server/data/catalog.json
fs.mkdirSync(dataDir, { recursive: true })
fs.writeFileSync(path.join(dataDir, 'catalog.json'), JSON.stringify(payload, null, 2) + '\n', 'utf8')

// 同步写入 FastAPI 的 backend/data/catalog.json
fs.mkdirSync(backendDataDir, { recursive: true })
fs.writeFileSync(path.join(backendDataDir, 'catalog.json'), JSON.stringify(payload, null, 2) + '\n', 'utf8')

// 旧 Express 首次生成时创建空订单文件；不要覆盖 FastAPI 的 orders.json
fs.writeFileSync(path.join(dataDir, 'orders.json'), '[]\n', 'utf8')
fs.rmSync(tmpDir, { recursive: true, force: true })

console.log(`catalog.json: ${payload.products.length} products, ${payload.beans.length} beans, ${payload.stores.length} stores`)
