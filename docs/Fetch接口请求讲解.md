# 前端 `fetch` 接口请求讲解（山野咖啡项目版）

> 对应项目：`E:\web开发\sishi-shitie-style-preview`  
> 适用场景：课堂讲解 / 项目答辩 / 梳理“Vue 前端如何通过 `fetch` 与 FastAPI 后端通信”  
> 涉及核心文件：`src/api/client.js`、`src/api/index.js`、`src/data/remote.js`、`src/main.js`、`src/views/CartView.vue`、`vite.config.js`、`backend/main.py`

---

## 一、先用一句话理解：`fetch` 是什么？

**`fetch` 是浏览器原生提供的网络请求函数，用来让前端 JavaScript 在不刷新页面的情况下向后端发 HTTP 请求并拿回数据。**

在早年项目里，前端常用 `XMLHttpRequest` 或第三方库 `axios`；而在现代浏览器和 Vue 3 项目中，原生 `fetch` 已经足够简洁：
- **零依赖**：浏览器自带，不需要额外 `npm install`。
- **基于 `Promise`**：天然配合 `async / await`，写起来像同步代码一样清晰。
- **可控性强**：通过一次轻量封装（本项目写在 `src/api/client.js`），就能统一处理请求头、JSON 解析、错误提示和接口前缀。

---

## 二、`fetch` 最基础的用法与“两个 `await`”原理

在讲项目代码前，先看懂原生 `fetch` 的最小模型：

### 1. 发一个最简单的 `GET` 请求

```js
const response = await fetch('/api/products')
const payload = await response.json()
console.log(payload)
```

### 2. 为什么一定要写**两次 `await`**？

这是课堂和面试中最常被问到的问题：

1. **第一次 `await fetch(...)`**：只代表“浏览器收到了服务器返回的**响应头（状态码、Headers）**”，这时你拿到的不是最终数据，而是一个 `Response` 对象。
2. **第二次 `await response.json()`**：因为响应体（Body）是网络流，可能很大，需要继续异步读取并把 JSON 字符串解析成 JavaScript 对象。

常见 `Response` 属性：
- `response.status`：HTTP 状态码（如 `200`、`201`、`400`、`404`、`500`）
- `response.ok`：布尔值，**状态码在 `200–299` 之间为 `true`，其余（如 `400`、`404`、`500`）为 `false`**
- `response.json()`：把响应体流解析为 JS 对象（注意：**同一个 `Response` 的响应体只能读取一次**）

### 3. 发一个 `POST` 请求（提交数据）

```js
const response = await fetch('/api/orders', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({ storeId: 'st-01', time: '14:30' }),
})
```

这里有三个关键点：
1. `method` 默认是 `'GET'`，提交/创建数据必须显式写 `'POST'`。
2. `fetch` 不会自动把 JS 对象转成 JSON 字符串，必须手动 `JSON.stringify(...)`。
3. 必须告诉后端“我发的是 JSON”——即请求头里带上 `'Content-Type': 'application/json'`，FastAPI 的 Pydantic 模型才会按 JSON 解析。

### 4. 原生 `fetch` 最容易踩的 4 个坑

| 坑点 | 现象 | 本项目的处理方式 |
| --- | --- | --- |
| **HTTP 错误不会进 `catch`** | 后端返回 `400`、`404`、`500` 时，`fetch` 依然算请求完成，不会自动抛错；只有断网/跨域拦截才会 reject | 在 `client.js` 里手动判断 `if (!response.ok) throw new Error(...)` |
| **空响应或 HTML 错误页导致二次崩坏** | 后端挂了或网关返回 502 HTML 时，直接调 `response.json()` 会抛解析错误，掩盖真正状态码 | 写成 `await response.json().catch(() => null)` |
| **忘了序列化的 `body` 与请求头** | 直接传对象会变成 `"[object Object]"`，或后端无法按 JSON 读取 | 在 `client.js` 默认带上 `Content-Type`，在 `index.js` 统一 `JSON.stringify` |
| **URL 特殊字符与查询参数拼错** | 搜索关键词或 ID 含中文、空格、`&` 时直接拼接会破坏 URL | 使用 `URLSearchParams` 和 `encodeURIComponent()` |

---

## 三、项目中的 `fetch` 分层架构：为什么不直接在页面里写 `fetch`？

如果每个 `.vue` 页面里都手写一遍 `fetch('/api/...')`、`headers`、`if (!response.ok)` 和 `response.json()`，很快就会又乱又难改。

本项目把前端请求拆成了清晰的**四层**，职责单一、方便讲解：

```text
src/
├─ api/
│  ├─ client.js        第 1 层：底层请求器，封装原生 fetch（统一前缀、请求头、JSON、报错）
│  └─ index.js         第 2 层：业务接口清单（把 URL 封装成 getProducts / createOrder 等函数）
├─ data/
│  └─ remote.js        第 3 层：启动数据水合（并发拉取商品/豆单/门店并刷新本地响应式数据）
├─ main.js             第 4 层（入口）：挂载 Vue 前执行 hydrateCatalog()，失败时优雅降级
└─ views/
   └─ CartView.vue     第 4 层（页面）：结账时调用 createOrder() 把订单发给后端
```

配角（同样关键）：
- `vite.config.js`：开发服务器配置 `/api` 代理，把前端请求无缝转给 FastAPI。
- `backend/main.py`：FastAPI 后端，接收这些 `fetch` 请求并返回统一格式的 JSON。

---

## 四、逐文件代码精讲

### 1. 底层封装：`src/api/client.js`

```js
const API_BASE = import.meta.env.VITE_API_BASE || ''

export async function request(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      'Content-Type': 'application/json',
      ...(options.headers || {}),
    },
    ...options,
  })

  const payload = await response.json().catch(() => null)
  if (!response.ok) {
    throw new Error(payload?.error?.message || `请求失败（${response.status}）`)
  }

  return payload?.data
}
```

逐行讲解要点：

1. **`const API_BASE = import.meta.env.VITE_API_BASE || ''`**
   - 支持环境切换：本地开发时不配 `VITE_API_BASE`，默认空字符串 `''`，于是请求发往同源相对路径（如 `/api/products`），再由 Vite 代理转给后端；如果将来前后端分开部署到不同域名，只需要在环境变量里配置 `VITE_API_BASE=https://api.example.com`，业务代码一行不用改。

2. **`const response = await fetch(`${API_BASE}${path}`, { ... })`**
   - 把“通用默认配置”（JSON 请求头）和“单次请求配置”（`method`、`body` 等）合并后传给原生 `fetch`。
   - > **进阶细节提示**：在当前写法中，`...options` 写在 `headers: { ... }` 之后。如果将来某个调用方在 `options` 里传了自定义 `headers` 对象，`...options` 会整体覆盖前面的 `headers`（因此默认 `'Content-Type': 'application/json'` 会被盖掉）；目前项目里的调用都没传自定义 `headers`，如果需要同时保留默认 `Content-Type` 和自定义 `headers`，可以把 `headers` 合并放到 `...options` 之后或先把 `const { headers, ...restOptions } = options` 解构出来再传 `...restOptions`。

3. **`const payload = await response.json().catch(() => null)`**
   - 无论成功还是失败，先尝试把后端响应体按 JSON 解析。
   - 加上 `.catch(() => null)` 非常实用：万一后端没启动（Vite 代理返回空体或纯文本错误）或返回非 JSON，这里不会因为解析报错直接崩掉，而是得到 `null`，交由后面的 `!response.ok` 给出友好提示。

4. **`if (!response.ok) { throw new Error(...) }`**
   - 这段代码把 **HTTP 错误状态码** 真正转成了 JS 异常。
   - 配合后端 `backend/main.py` 里的 `@app.exception_handler(HTTPException)` 和 `@app.exception_handler(RequestValidationError)`：后端失败时统一返回 `{"error": {"message": "商品不存在"}}` 这种结构，前端通过可选链 `payload?.error?.message` 就能直接拿到中文错误原因；如果后端没给出具体结构，则兜底抛出 ``请求失败（${response.status}）``。

5. **`return payload?.data`**
   - **统一拆包**：后端成功响应固定套一层壳 `{"data": ...}`（例如 `{"data": [...]}` 或 `{"data": { orderNo: ... }}`），`request()` 在出口处统一剥掉外层 `data`，业务函数拿到的直接就是数组或订单对象。
   - > **补充小观察**：`backend/main.py` 里的健康检查接口 `GET /api/health` 返回的是 `{"ok": True, "service": ...}`，没有包一层 `{"data": ...}`，因此通过 `getHealth()` 调用时 `payload?.data` 会得到 `undefined`。如果在课堂上演示 `/api/health`，可以直接在浏览器访问或用单独请求查看完整响应体；业务接口（`/api/products`、`/api/beans`、`/api/stores`、`/api/orders`）全部遵循 `{"data": ...}` 规范。

---

### 2. 接口清单：`src/api/index.js`

```js
import { request } from './client'

export function getProducts(params = {}) {
  const query = new URLSearchParams()
  if (params.category && params.category !== 'all') query.set('category', params.category)
  if (params.q) query.set('q', params.q)
  const suffix = query.toString() ? `?${query}` : ''
  return request(`/api/products${suffix}`)
}

export function getProduct(id) {
  return request(`/api/products/${encodeURIComponent(id)}`)
}

export function getBeans() {
  return request('/api/beans')
}

export function getBean(id) {
  return request(`/api/beans/${encodeURIComponent(id)}`)
}

export function getStores() {
  return request('/api/stores')
}

export function createOrder(payload) {
  return request('/api/orders', {
    method: 'POST',
    body: JSON.stringify(payload),
  })
}

export function getOrder(orderNo) {
  return request(`/api/orders/${encodeURIComponent(orderNo)}`)
}

export function getHealth() {
  return request('/api/health')
}
```

这一层展示了日常用 `fetch` 的 **3 种常见传参方式**：
1. **Query 查询参数（`URLSearchParams`）**：如 `getProducts({ category: 'milk', q: '桂花' })`，会自动编码并拼出 `/api/products?category=milk&q=%E6%A1%82%E8%8A%B1`，避免手写 `?` 和 `&` 出错。
2. **Path 路径参数（`encodeURIComponent`）**：如 `getProduct(id)`、`getOrder(orderNo)`，先对动态 ID 编码再拼到路径中，防止特殊字符破坏路由。
3. **JSON 请求体（`method: 'POST'` + `JSON.stringify`）**：`createOrder(payload)` 把下单表单和购物项序列化成 JSON 文本放进 `body` 提交给后端。

---

### 3. 启动加载与降级：`src/data/remote.js` 与 `src/main.js`

#### `src/data/remote.js`：并发请求 + 原地替换

```js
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
```

这里有 **3 个非常好的工程细节** 可以讲给听众：
1. **为什么用 `Promise.all`？**  
   如果按顺序 `await getProducts()` → `await getBeans()` → `await getStores()`，3 个接口会串行排队；用 `Promise.all([...])` 可以让浏览器**同时发出 3 个 `fetch` 请求**，总耗时取决于最慢的那一个，显著减少白屏等待。
2. **为什么用 `target.splice(0, target.length, ...next)` 而不是 `products = remoteProducts`？**  
   因为其他组件早已 `import { products } from '@/data/products'`。直接重新赋值不会改变别的模块拿到的数组引用，还会报错（ES Module 导出只读）；用 `splice` **原地清空再填入**，可以保证整个项目引用的还是同一块数组内存。
3. **为什么挂载前才做，且要写 `src/main.js` 里的 `try / catch`？**

看 `src/main.js`（第 10–24 行）：

```js
try {
  const counts = await hydrateCatalog()
  console.info('[catalog] 已从 FastAPI API 加载', counts)
} catch (error) {
  console.warn('[catalog] FastAPI API 不可用，使用本地静态数据：', error.message)
}

const app = createApp(App)
app.use(createPinia())
app.use(router)
app.use(appPlugin)
app.mount('#app')
```

- **Top-level `await`（顶层 await）**：在 `app.mount('#app')` 之前等待 `hydrateCatalog()` 完成，这样首页（`HomeView`）和菜单页在首次渲染时拿到的就是后端最新数据。
- **优雅降级（Fallback）**：如果只启动了前端没启动 FastAPI 后端，`fetch` 请求失败抛错被 `catch` 接住，仅在控制台打印一条 `warn`，页面依然使用 `src/data/` 里的本地静态数据正常渲染，**网站不会白屏报错**。

---

### 4. 下单业务全链路：`src/views/CartView.vue` → `vite.config.js` → `backend/main.py`

这是整套项目里唯一一个 **`POST` 写入型 `fetch` 请求**，最适合在课堂上串联前后端闭环。

前端代码（`src/views/CartView.vue` 第 111–163 行节选）：

```js
async function placeOrder() {
  if (submitting.value) return
  const snapshot = items.value.map((item) => ({ ...item }))
  // ...组装展示用 localOrder 快照

  submitting.value = true
  try {
    // 实际金额由后端根据商品和选项重新计算，前端只提交商品、数量和选项。
    const order = await createOrder({
      items: snapshot.map((item) => ({
        productId: item.productId,
        qty: item.qty,
        options: item.options,
      })),
      customer: { name: form.name, phone: form.phone },
      storeId: form.storeId,
      time: form.time,
      note: form.note,
      coupon: appliedCoupon.value,
      payment: localOrder.payment,
    })

    lastOrder.value = {
      ...localOrder,
      number: order.orderNo,
      subtotal: order.subtotal,
      discount: order.discount,
      total: order.total,
    }
    cart.clearCart()
    appliedCoupon.value = ''
    step.value = 3
    window.scrollTo({ top: 0, behavior: 'smooth' })
    ui.notify('下单成功，订单已保存到后端')
  } catch (error) {
    ui.notify(error.message || '下单失败，请确认后端服务已启动', 'error')
  } finally {
    submitting.value = false
  }
}
```

#### 完整时序流向图

```mermaid
sequenceDiagram
    actor User as 用户（浏览器）
    participant Cart as CartView.vue
    participant API as src/api/client.js<br/>(fetch)
    participant Vite as Vite Dev Server<br/>(127.0.0.1:5186)
    participant FastAPI as FastAPI<br/>(127.0.0.1:8000)

    User->>Cart: 点击“提交订单”
    Cart->>Cart: validatePickup() 校验姓名/手机/门店
    Cart->>Cart: submitting = true（防止连点重复下单）
    Cart->>API: createOrder(payload)
    API->>Vite: fetch('/api/orders', { method: 'POST', body: JSON })
    Note over Vite: vite.config.js proxy 匹配 /api<br/>自动转发到 http://127.0.0.1:8000
    Vite->>FastAPI: POST http://127.0.0.1:8000/api/orders
    FastAPI->>FastAPI: OrderIn 校验字段 + 重算价格与折扣<br/>生成 SW-... 订单号 + 写入 orders.json
    alt 校验失败 / 数据有误（如 400）
        FastAPI-->>Vite: 400 {"error": {"message": "..."}}
        Vite-->>API: 透传 400 响应
        API-->>Cart: !response.ok -> throw Error(message)
        Cart-->>User: catch 弹出错误提示，保留购物车不清空
    else 创建成功（201）
        FastAPI-->>Vite: 201 {"data": order}
        Vite-->>API: 透传 201 响应
        API-->>Cart: 返回 payload.data (order)
        Cart->>Cart: 用后端 orderNo/total 生成凭证<br/>清空购物车并跳到第 3 步
        Cart-->>User: 显示取餐码与下单成功提示
    end
    Cart->>Cart: finally: submitting = false
```

这短短 50 行代码体现了前端 `fetch` 实战的 **5 条黄金习惯**：
1. **防重提交锁（`submitting`）**：请求发出前锁住，不管成功还是失败都在 `finally` 里解锁，防止网络慢时用户连点两次生成两笔订单。
2. **不信任前端价格**：提交时只发 `productId`、`qty`、`options` 和优惠码 `coupon`，**不传 `unitPrice` 或 `total`**，最终金额以 FastAPI 后端重新计算并返回的为准。
3. **成功再改本地状态**：必须等 `await createOrder(...)` 真正成功返回后，才执行 `cart.clearCart()` 和跳到第 3 步；一旦进 `catch`，购物车完整保留，用户修改信息即可重试。
4. **先快照再清理**：提前用 `snapshot` 留好商品展示字段，下单成功后合并后端返回的 `orderNo`、`subtotal`、`discount`、`total` 渲染凭证页。
5. **借助 Vite 代理解决开发期跨域**：浏览器运行在 `http://127.0.0.1:5186`，FastAPI 运行在 `http://127.0.0.1:8000`，端口不同本来属于“跨域”。`vite.config.js` 里配置了 `server.proxy['/api']`，所以前端只需用同源相对路径 `/api/orders`，既简洁又能避免浏览器跨域拦截（同时后端 `backend/main.py` 也配置了 `CORSMiddleware`，即便以后分开部署通过 `VITE_API_BASE` 直连也能正常通信）。

---

## 五、现场演示与答辩高频问题（Q&A）

### 演示时怎么用浏览器证明真的走了 `fetch`？

1. 运行 `npm run dev`，同时启动前端（`5186`）和 FastAPI（`8000`）。
2. 打开浏览器按 **`F12`** → 切换到 **`Network（网络）`** 面板 → 勾选筛选栏的 **`Fetch/XHR`**。
3. 刷新页面：可以看到启动时并发发出的 3 条请求：`products`、`beans`、`stores`，状态码均为 `200`。
4. 点开购物车提交一笔订单：能看到一条 `Method: POST` 的 `orders` 请求，状态码为 `201`，点开可现场展示：
   - **Headers**：`Request URL` 是 `/api/orders`，`Content-Type: application/json`。
   - **Payload**：前端只传了 `productId`、`qty`、`options`，没有传金额。
   - **Response / Preview**：后端返回了 `{"data": { "orderNo": "SW-...", "total": ... }}`。
5. 可以顺手演示**容错场景**：故意输入错误手机号或停掉后端再点提交，展示 `catch` 拦截错误后**提示报错且购物车数据不丢失**。

### 老师 / 评委可能会问的问题

1. **为什么直接用原生 `fetch`，不用 `axios`？**
   > 这个项目接口不多（查询目录 + 提交订单），需求主要是发送 JSON、解析结果和统一报错。基于原生 `fetch` 在 `src/api/client.js` 封装一个十几行的 `request()` 函数，既能满足全部需求，又零第三方依赖，打包体积更小。

2. **为什么 `fetch` 要封装 `request()`，还要再多一层 `src/api/index.js`？**
   > `client.js` 管“怎么发”（基础地址、JSON 头、错误处理、拆包 `data`），`index.js` 管“发给谁”（具体接口路径、参数编码、POST 方法）。将来后端接口路径改了，或者想把底层从 `fetch` 换成 `axios`，页面组件（如 `CartView.vue`）完全不用动。

3. **如果后端返回 400 或 500，`fetch` 会自动进入 `try ... catch` 的 `catch` 吗？**
   > **不会。** 原生 `fetch` 只有在网络断开、DNS 失败或被跨域拦截时才会 reject；只要服务器有回应（哪怕是 404/500），`fetch` 都算成功返回 `Response`。所以必须在 `client.js` 里主动检查 `if (!response.ok)` 并 `throw new Error(...)`，外层的 `try ... catch` 才能接住。

4. **为什么请求路径写 `/api/orders` 而不是 `http://127.0.0.1:8000/api/orders`？**
   > 开发阶段 Vite 监听在 `5186` 端口，我们在 `vite.config.js` 里配置了 `server.proxy`，遇到 `/api` 开头的请求会自动转发到 `127.0.0.1:8000` 的 FastAPI 服务。这样代码里不写死本地 IP 和端口，上线时如果通过 Nginx 反向代理同域部署也不用改代码；若需直连独立域名，只需配置 `VITE_API_BASE` 环境变量。

5. **后端没启动时，为什么首页和菜单页还能打开，点下单却会报错？**
   > 因为两处业务对数据一致性要求不同：`main.js` 启动加载目录时做了优雅降级，拉取失败会回退到 `src/data/` 静态数据，保证能正常浏览；但“下单”是真实写库操作，必须由后端校验库存/价格并生成订单号，所以 `CartView.vue` 里明确拦截失败并提示用户确认后端已启动。
