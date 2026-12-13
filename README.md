# 山野咖啡 SAN WILD COFFEE

> 把山野的风，装进一杯咖啡。

一个使用 **Vue 3 + Vite + Vue Router + Pinia + FastAPI** 构建的精品咖啡品牌站。包含 7 个页面路由、32 个 Vue 单文件组件，覆盖 Vue 官方教程的核心知识点，并新增本地 FastAPI API 提供商品、豆单、门店和订单数据。

## 快速开始

```bash
# 首次运行：安装前端依赖和 Python 后端依赖
npm install
python -m pip install -r backend/requirements.txt

npm run dev          # 同时启动 Vite 前端和 FastAPI 后端
# 前端：http://127.0.0.1:5186
# API：  http://127.0.0.1:8000/api/health
# 接口文档：http://127.0.0.1:8000/docs

npm run build        # 产物输出到 dist/
npm run dev:web      # 只启动 Vite
npm run dev:server   # 只启动 FastAPI
npm run server       # 启动 FastAPI（生产模式）
npm run catalog      # 从 src/data 重新生成后端 catalog.json
```

> 如果只想看页面，也可以只运行 `npm run dev:web`。后端不可用时，前端会自动回退到 `src/data` 中的静态数据；但下单会失败。

### 一键启动（Git Bash / WSL）

项目根目录提供了 `start-dev.sh`，会自动检查 Node/npm 和 Python/FastAPI，缺少依赖时自动安装，然后同时启动前端和 API：

```bash
cd /e/web开发/sishi-shitie-style-preview
bash start-dev.sh
```

也可以直接：

```bash
./start-dev.sh
```

> Windows 的 cmd 不能直接运行 `.sh` 文件；在 cmd 中使用 `npm run dev`，或者打开 Git Bash 再执行脚本。

## FastAPI 后端

后端位于 `backend/`，使用 FastAPI + Pydantic + JSON 文件存储，适合课程演示，不需要数据库。旧的 Express 代码保留在 `server/` 作为对照，不再作为运行入口。

```text
backend/
├─ main.py                  # FastAPI 入口和全部 API
├─ requirements.txt         # Python 依赖
└─ data/
   ├─ catalog.json          # 商品、豆单、门店
   └─ orders.json           # 订单持久化
```

接口文档：

- Swagger UI：`http://127.0.0.1:8000/docs`
- OpenAPI JSON：`http://127.0.0.1:8000/openapi.json`

接口：

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/health` | 健康检查 |
| GET | `/api/products` | 商品列表，支持 `category`、`q` |
| GET | `/api/products/:id` | 单个商品 |
| GET | `/api/beans` | 豆单 |
| GET | `/api/beans/:id` | 豆子详情 |
| GET | `/api/stores` | 门店 |
| POST | `/api/orders` | 创建订单，后端重新计算金额 |
| GET | `/api/orders/:orderNo` | 查询订单 |

启动后：

- 前端通过 Vite 代理 `/api` 和 `/images` 访问 `http://127.0.0.1:8000`
- 页面首次加载会先请求商品/豆单/门店；接口失败则保留本地静态数据
- 下单时 `CartView` 调用 `POST /api/orders`，成功后才清空购物车
- 订单金额由后端根据商品和选项重新计算，不直接信任前端传的价格

## 页面路由

| 路由 | 页面 | 主要内容 |
|---|---|---|
| `/` | 首页 | 品牌首屏、本季精选、产地、异步引言、门店 |
| `/menu` | 今日菜单 | 分类 / 搜索 / 排序、商品定制弹窗、加入购物车 |
| `/beans` | 咖啡豆档案 | 处理法筛选、豆单收藏、冲煮计算器 |
| `/beans/:id` | 豆子详情 | 动态路由、风味雷达条、推荐冲煮、加购 |
| `/stores` | 门店与预约 | 交互地图、营业状态、预约表单与校验 |
| `/cart` | 购物车 | 三步结算、优惠码、取餐信息、下单成功小票 |
| `/about` | 关于与代码手记 | 技术地图、数据流、知识覆盖、讲解提纲 |
| `/:pathMatch(.*)*` | 404 | 迷路提示 |

## 32 个单文件组件

- **根组件**：`App.vue`
- **页面**（8）：`HomeView`、`MenuView`、`BeansView`、`BeanDetailView`、`StoresView`、`CartView`、`AboutView`、`NotFoundView`
- **业务组件**（15）：`AppHeader`、`AppFooter`、`ProductCard`、`ProductModal`、`BeanCard`、`FlavorMeter`、`BrewCalculator`、`StoreCard`、`StoreMap`、`BookingForm`、`CartDrawer`、`CartLineItem`、`OrderSummary`、`QuantityStepper`、`EmptyState`
- **基础 / 展示组件**（8）：`BaseIcon`、`BaseModal`、`BrandLogo`、`PageHero`、`SectionTitle`、`ScrollProgress`、`ToastStack`、`CoffeeQuote`

## 技术点落点

| Vue 教程知识点 | 项目中的实现 |
|---|---|
| 创建应用 / 插件 | `src/main.js`、`src/plugins/appPlugin.js` |
| 模板语法、v-bind、v-on | 全站模板，如 `HomeView.vue` |
| ref / reactive | `stores/cart.js`、`BookingForm.vue`、`CartView.vue` |
| computed | 购物车数量与总价、菜单筛选、表单校验 |
| watch | 购物车 localStorage 持久化、筛选条件同步 URL、购物车徽标动画 |
| watchEffect | `BeanDetailView.vue` 同步页面标题 |
| 条件渲染 / 列表渲染 | `v-if`、`v-else`、`v-for`（全部列表组件） |
| class / style 绑定 | 激活态、选中态、风味条宽度、主题色 |
| 事件处理与修饰符 | `.stop`、`.prevent`、`.self`、`@keydown.enter`、`@keydown.esc` |
| 表单 v-model | 菜单定制、门店预约、取餐信息 |
| 表单修饰符 | `.trim`、`.number`、`.lazy` |
| 组件 props / emits | `ProductCard`、`BeanCard`、`StoreCard`、`OrderSummary` |
| 组件 v-model | `QuantityStepper.vue` 使用 `defineModel()` |
| 插槽 | `BaseModal`、`PageHero`、`OrderSummary` 默认 / 具名插槽 |
| 生命周期 | `AppHeader.vue` 滚动监听、`useNow()` 定时器 |
| 模板引用 | `MenuView.vue` 搜索框 `/` 快捷键 |
| 动态组件 | `BaseIcon.vue` 中 `<component :is="shape[0]">` |
| 异步组件 / Suspense | 懒加载路由、`CoffeeQuote.vue` + 首页 `<Suspense>` |
| 组合式函数 | `useLocalStorage`、`useNow`、`useScrollLock` |
| 自定义指令 | `v-reveal`（`src/directives/reveal.js`） |
| provide / inject | `appPlugin` 注入品牌信息，页脚与关于页读取 |
| Transition | 页面切换、弹窗、抽屉、Toast、结算步骤 |
| TransitionGroup | 购物车行、商品网格、Toast 队列 |
| Teleport | `BaseModal.vue`、`CartDrawer.vue`、`ToastStack.vue` |
| KeepAlive | `App.vue` 缓存 `MenuView`，返回菜单保留筛选 |
| Vue Router | 8 条路由、懒加载、动态路由、路由 query 同步 |
| Pinia | `cart`、`favorites`、`ui` 三个 store |
| localStorage | 购物车与豆单收藏刷新不丢 |

## 关键目录

```text
src/
├─ api/                       # FastAPI 客户端
├─ assets/styles/base.css     # 设计变量、全局样式、动画
├─ assets/styles/diner.css    # 复古餐车风试版样式
├─ assets/images/             # 已压缩的本地图片
├─ components/                # 23 个可复用组件
├─ composables/               # 组合式函数
├─ data/                      # 菜单、豆单、门店数据 + 远程加载
├─ directives/                # v-reveal
├─ plugins/                   # 全局插件 / provide / 指令
├─ router/                    # 路由表
├─ stores/                    # Pinia
├─ utils/                     # 价格、时间、订单号
├─ views/                     # 8 个页面
├─ App.vue
└─ main.js

backend/
├─ main.py                    # FastAPI API
├─ requirements.txt           # Python 依赖
└─ data/                      # catalog.json、orders.json

server/
├─ index.js                   # 旧 Express 版本，保留对照
└─ scripts/build-catalog.mjs  # 生成两份 catalog.json
```

## 一次完整的业务流

1. `/menu` 选择商品，打开 `ProductModal`。
2. 选择杯型、温度、甜度、加料，`computed` 计算实时价格。
3. 点击“加入购物车”，调用 `cart.addItem()`，Pinia 更新购物车。
4. 页头徽标、购物车抽屉、`OrderSummary` 同时响应。
5. `/cart` 填写取餐门店、时间、称呼、手机号，表单校验通过后“下单”。
6. `POST /api/orders` 创建订单，FastAPI 后端重新计算商品单价、优惠和总价，保存到 `backend/data/orders.json`。
7. 后端返回订单号，前端展示取餐码并清空购物车；购物车 `watch` 自动写入 `localStorage`。

## 部署到 Netlify

项目已包含 `netlify.toml` 和 `public/_redirects`，SPA 刷新不会 404。

**方式一：拖拽部署（最快）**

1. 运行 `npm run build`。
2. 打开 <https://app.netlify.com/drop>。
3. 把整个 `dist` 文件夹拖进页面。
4. 得到 `https://xxxx.netlify.app` 链接。

**方式二：连接 Git 仓库**

- Build command: `npm run build`
- Publish directory: `dist`
- Node version: 22

## 修改内容

- 改菜单：`src/data/products.js`
- 改豆单：`src/data/beans.js`
- 改门店：`src/data/stores.js`
- 改配色：`src/assets/styles/base.css` 的 `:root`
- 改品牌名：`src/components/BrandLogo.vue`、`AppFooter.vue`、`index.html`

## 说明

- 本站为课程练习作品，已加入本地 FastAPI API；不产生真实支付。
- 商品、豆单、门店、订单通过 FastAPI 读写；订单保存在 `backend/data/orders.json`，没有数据库。
- 图片来自 [Unsplash](https://unsplash.com)，仅用于学习演示。
- 部署到 Netlify 时只部署 `dist` 前端；FastAPI API 需要单独运行，并通过 `VITE_API_BASE` 指向线上 API。
