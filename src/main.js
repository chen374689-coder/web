import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import appPlugin from './plugins/appPlugin'
import { hydrateCatalog } from './data/remote'
import './assets/styles/base.css'
import './assets/styles/noir.css'

// 先尝试从 FastAPI 后端读取商品/豆单/门店；
// 为防止免费云端后端（如 Render Free）冷启动导致首屏长时间白屏，设置 3.5 秒首屏等待上限：
// 超时后立即使用本地静态数据挂载首屏，同时后台继续静默完成水合并提前唤醒后端。
const hydrateTask = hydrateCatalog()
  .then((counts) => {
    console.info('[catalog] 已从 FastAPI API 加载', counts)
    return true
  })
  .catch((error) => {
    console.warn('[catalog] FastAPI API 不可用，使用本地静态数据：', error.message)
    return false
  })

await Promise.race([
  hydrateTask,
  new Promise((resolve) => window.setTimeout(resolve, 3500)),
])

const app = createApp(App)

app.use(createPinia())
app.use(router)
app.use(appPlugin)

app.mount('#app')
