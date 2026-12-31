"""Vercel Python Serverless Function 入口，直接导出 FastAPI ASGI 应用。"""

from backend.main import app

__all__ = ["app"]
