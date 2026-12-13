# 深夜烘焙室 · 黑金暗调风试版

这是独立预览副本，不替换原项目（并在备份目录 `sishi-shitie-style-preview-backup-20261122` 中保留了上一版「复古餐车风」完整快照）。当前试版通过 `src/assets/styles/noir.css`、`src/components/NoirHero.vue` 与 `src/views/MenuView.vue` 实现「深夜烘焙室 · 黑金暗调风（Noir Espresso Bar）」，保留全部路由、前端业务逻辑及 FastAPI/Express 后端不变。

如需切换风格：
- 切回「复古餐车风」：在 `src/main.js` 引入 `diner.css`，在 `src/views/HomeView.vue` 改回 `DinerHero`，并将 `MenuView.vue` 头部改回 `.diner-menu`
- 切回「京都喫茶编辑风」：在 `src/main.js` 引入 `editorial.css`，在 `src/views/HomeView.vue` 改为 `EditorialHero`，并将 `MenuView.vue` 头部改为 `.editorial-menu`

在本目录运行前端与后端：

```bash
npm install
python -m pip install -r backend/requirements.txt
npm run dev
```

打开 `http://127.0.0.1:5186/`。前端通过 Vite 代理访问 FastAPI：

```text
API:  http://127.0.0.1:8000
文档: http://127.0.0.1:8000/docs
订单: backend/data/orders.json
```

Windows 本机装有 Edge 时，可以在服务运行后执行 `node scripts/check-style-preview.mjs` 与 `node scripts/check-page-hero-contrast.mjs`，验证三种屏宽、对比度与加购路径，并生成预览截图。
