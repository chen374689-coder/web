# ==============================================================================
# 山野咖啡（SAN WILD COFFEE）单容器全栈 Dockerfile
# 兼容：Hugging Face Spaces（纯邮箱免绑卡免费）、魔搭创空间 ModelScope、任意 Docker 云主机
# ==============================================================================

# 阶段 1：构建 Vue 3 前端静态产物 dist/（含自动复制的 dist/images/）
FROM node:22-slim AS web-builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY index.html vite.config.js ./
COPY public ./public
COPY src ./src
RUN npm run build

# 阶段 2：运行 FastAPI 后端 + SQLite 数仓 + DeepSeek AI + 托管 dist/
FROM python:3.12-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SQLITE_DB_PATH=/tmp/sanwild_coffee.db \
    DEEPSEEK_MODEL=deepseek-chat \
    PORT=7860

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY backend ./backend
COPY --from=web-builder /app/dist ./dist

EXPOSE 7860
CMD ["sh", "-c", "uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-7860}"]
