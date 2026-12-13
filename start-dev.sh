#!/usr/bin/env bash
# 一键启动山野咖啡 Web 前端 + FastAPI 后端
# 用法（Git Bash / WSL）：
#   cd /e/web开发/sishi-shitie-style-preview
#   bash start-dev.sh
# 或在项目目录执行：
#   ./start-dev.sh

set -euo pipefail

# 不管从哪个目录调用，都先切到脚本所在的 sishi-shitie-style-preview 目录
cd "$(dirname "$0")"

echo "========================================"
echo "  山野咖啡 · 一键启动"
echo "========================================"
echo

# 检查 Node.js
if ! command -v node >/dev/null 2>&1; then
  echo "[错误] 没有找到 Node.js，请先安装 Node.js 并加入 PATH。"
  exit 1
fi

# 检查 npm
if ! command -v npm >/dev/null 2>&1; then
  echo "[错误] 没有找到 npm，请先安装 Node.js。"
  exit 1
fi

# 检查 Python
if ! command -v python >/dev/null 2>&1; then
  echo "[错误] 没有找到 Python，请先安装 Python 3.10+ 并加入 PATH。"
  exit 1
fi

# 第一次运行或依赖被删除时自动安装前端依赖
if [ ! -d "node_modules" ]; then
  echo "[1/3] 首次运行，正在安装前端依赖..."
  npm install
  echo
else
  echo "[1/3] 前端依赖已存在，跳过 npm install。"
fi

# 检查 FastAPI / Uvicorn；缺少时安装 Python 依赖
if ! python -c "import fastapi, uvicorn" >/dev/null 2>&1; then
  echo "[2/3] 正在安装 Python 后端依赖..."
  python -m pip install -r backend/requirements.txt
  echo
else
  echo "[2/3] FastAPI 依赖已存在。"
fi

echo "[3/3] 启动前端和 FastAPI 后端..."
echo "前端地址: http://127.0.0.1:5186"
echo "API 地址: http://127.0.0.1:8000/api/health"
echo "接口文档: http://127.0.0.1:8000/docs"
echo
echo "按 Ctrl+C 停止两个服务。"
echo

# npm run dev 内部使用 concurrently 同时启动：
#   WEB -> vite --host 127.0.0.1 --port 5186
#   API -> python -m uvicorn backend.main:app --port 8000
exec npm run dev
