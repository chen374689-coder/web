import { getBeans, getProducts, getStores } from '@/api'
import { beans, beanMap } from './beans'
import { products, productMap } from './products'
import { stores, storeMap } from './stores'

function replaceArray(target, next) {
  if (!Array.isArray(next)) return
  target.splice(0, target.length, ...next)
}

function rebuildMap(target, list) {
  for (const key of Object.keys(target)) delete target[key]
  for (const item of list) target[item.id] = item
}

/**
 * 启动时从 FastAPI API 拉取商品、豆单和门店。
 * 接口失败时保留 data 目录里的静态数据，页面仍然可以打开。
 * 因为这里在 app.mount 之前执行，HomeView 里的常量快照也能拿到最新数据。
 */
export async function hydrateCatalog() {
  const [remoteProducts, remoteBeans, remoteStores] = await Promise.all([
    getProducts(),
    getBeans(),
    getStores(),
  ])

  replaceArray(products, remoteProducts)
  replaceArray(beans, remoteBeans)
  replaceArray(stores, remoteStores)
  rebuildMap(productMap, products)
  rebuildMap(beanMap, beans)
  rebuildMap(storeMap, stores)

  return {
    products: products.length,
    beans: beans.length,
    stores: stores.length,
  }
}
