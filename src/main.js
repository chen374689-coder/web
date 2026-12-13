import { createApp } from 'vue'
import { createPinia } from 'pinia'
import App from './App.vue'
import router from './router'
import appPlugin from './plugins/appPlugin'
import { hydrateCatalog } from './data/remote'
import './assets/styles/base.css'
import './assets/styles/noir.css'

// 先尝试从 FastAPI 后端读取商品/豆单/门店；后端未启动时自动使用本地静态数据。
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
