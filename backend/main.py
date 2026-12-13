"""山野咖啡 FastAPI 后端（SQLite 存储版）。

数据层已由原先的 catalog.json / orders.json 迁移为 SQLite（backend/data/coffee.db），
并配套 schema.sql 与 seed.sql 初始化脚本；对外 API 路径与 JSON 结构保持完全兼容：
    成功：{"data": ...}
    失败：{"error": {"message": "..."}}
"""

from __future__ import annotations

import re
import secrets
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from . import ai_beans, db

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# 启动时确保 SQLite 表结构存在；若为空库则自动导入 seed.sql。
db.init_db()

app = FastAPI(
    title="山野咖啡 API",
    description="Vue 3 前端使用的商品、豆单、门店和订单接口（SQLite 存储）",
    version="1.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class OptionIn(BaseModel):
    """前端提交的单个商品选项，例如 size=large。"""

    key: str
    value: str


class CustomerIn(BaseModel):
    """取餐人信息。"""

    name: str
    phone: str


class OrderItemIn(BaseModel):
    """前端提交的订单项；这里没有 unitPrice，价格由后端从数据库重算。"""

    productId: str
    qty: int
    options: list[OptionIn] = Field(default_factory=list)

    @field_validator("qty", mode="before")
    @classmethod
    def reject_bool_qty(cls, value: Any) -> Any:
        if isinstance(value, bool):
            raise ValueError("qty 不能是布尔值")
        return value


class OrderIn(BaseModel):
    """POST /api/orders 的完整请求体。"""

    items: list[OrderItemIn]
    customer: CustomerIn
    storeId: str
    time: str
    note: str = ""
    coupon: str = ""
    payment: str = "到店支付"


class BeanChatMessageIn(BaseModel):
    """AI 豆子讲解对话中的单条历史消息。"""

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=1000)


class BeanChatIn(BaseModel):
    """POST /api/ai/beans/chat 的请求体。"""

    messages: list[BeanChatMessageIn] = Field(min_length=1, max_length=20)
    beanId: str | None = None


@app.exception_handler(HTTPException)
async def http_exception_handler(_request: Request, exc: HTTPException):
    """把 FastAPI 的 detail 转成前端约定的 error.message 格式。"""
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"message": str(exc.detail)}},
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(_request: Request, _exc: RequestValidationError):
    """请求字段不合法时统一返回 400，前端只读取 error.message。"""
    return JSONResponse(
        status_code=400,
        content={"error": {"message": "请求参数不合法，请检查 JSON 字段和类型"}},
    )


def validate_customer(customer: CustomerIn) -> dict[str, str]:
    """校验称呼和手机号，与原接口规则保持一致。"""
    name = customer.name.strip()
    phone = customer.phone.strip()

    if len(name) < 2:
        raise HTTPException(status_code=400, detail="请填写至少 2 个字的称呼")
    if not re.fullmatch(r"1[3-9]\d{9}", phone):
        raise HTTPException(status_code=400, detail="请填写 11 位手机号")

    return {"name": name, "phone": phone}


def normalize_order_items(raw_items: list[OrderItemIn]) -> list[dict[str, Any]]:
    """从 SQLite 查询商品与选项价格，重新校验并计算每个商品单价。"""
    if not raw_items:
        raise HTTPException(status_code=400, detail="订单里没有商品")
    if len(raw_items) > 50:
        raise HTTPException(status_code=400, detail="单笔订单商品过多")

    normalized: list[dict[str, Any]] = []

    for raw in raw_items:
        product = db.fetch_product(raw.productId)
        if product is None:
            raise HTTPException(status_code=400, detail=f"商品不存在：{raw.productId}")

        qty = raw.qty
        if isinstance(qty, bool) or not isinstance(qty, int) or qty < 1 or qty > 99:
            raise HTTPException(status_code=400, detail=f"商品数量不合法：{product['name']}")

        unit_price = product["price"]
        options: list[dict[str, Any]] = []
        seen_single_keys: set[str] = set()
        seen_pairs: set[tuple[str, str]] = set()

        for option in raw.options:
            group = next(
                (group for group in product.get("options", []) if group["key"] == option.key),
                None,
            )
            if group is None:
                raise HTTPException(status_code=400, detail=f"商品选项不存在：{option.key}")

            choice = next(
                (choice for choice in group.get("choices", []) if choice["id"] == option.value),
                None,
            )
            if choice is None:
                raise HTTPException(status_code=400, detail=f"商品选项值不存在：{option.value}")

            if not group.get("multiple", False):
                if group["key"] in seen_single_keys:
                    raise HTTPException(status_code=400, detail=f"商品选项重复：{group['label']}")
                seen_single_keys.add(group["key"])
            else:
                pair = (group["key"], choice["id"])
                if pair in seen_pairs:
                    raise HTTPException(status_code=400, detail=f"商品加料重复：{choice['label']}")
                seen_pairs.add(pair)

            delta = int(choice.get("delta", 0))
            unit_price += delta
            options.append(
                {
                    "key": group["key"],
                    "groupLabel": group["label"],
                    "value": choice["id"],
                    "valueLabel": choice["label"],
                    "delta": delta,
                }
            )

        normalized.append(
            {
                "id": "|".join(
                    [product["id"], *[f"{option['key']}:{option['value']}" for option in options]]
                ),
                "productId": product["id"],
                "name": product["name"],
                "en": product["en"],
                "image": product["image"],
                "basePrice": product["price"],
                "unitPrice": unit_price,
                "qty": qty,
                "options": options,
            }
        )

    return normalized


def date_stamp() -> str:
    return datetime.now().strftime("%Y%m%d")


def make_order_no() -> str:
    return f"SW-{date_stamp()}-{secrets.token_hex(2).upper()}"


@app.get("/api/health")
def health() -> dict[str, Any]:
    """健康检查；可直接确认 SQLite 存储与数据行数。"""
    counts = db.fetch_counts()
    return {
        "ok": True,
        "service": "san-wild-coffee-fastapi",
        "storage": "sqlite",
        "database": db.DB_PATH.name,
        "products": counts["products"],
        "beans": counts["beans"],
        "stores": counts["stores"],
        "orders": counts["orders"],
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


@app.get("/api/categories")
def list_categories() -> dict[str, Any]:
    return {"data": db.fetch_categories()}


@app.get("/api/products")
def list_products(
    category: str = "all",
    q: str = "",
) -> dict[str, Any]:
    """商品列表；从 SQLite 查询并支持 category 和 q 过滤。"""
    data = db.fetch_products(category=category, q=q)
    return {"data": data, "total": len(data)}


@app.get("/api/products/{product_id}")
def get_product(product_id: str) -> dict[str, Any]:
    """按 id 查商品；路径参数用 {product_id} 声明。"""
    product = db.fetch_product(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="商品不存在")
    return {"data": product}


@app.get("/api/beans")
def list_beans() -> dict[str, Any]:
    return {"data": db.fetch_beans()}


@app.get("/api/beans/{bean_id}")
def get_bean(bean_id: str) -> dict[str, Any]:
    bean = db.fetch_bean(bean_id)
    if bean is None:
        raise HTTPException(status_code=404, detail="豆子不存在")
    return {"data": bean}


@app.get("/api/stores")
def list_stores() -> dict[str, Any]:
    return {"data": db.fetch_stores()}


@app.get("/api/stores/{store_id}")
def get_store(store_id: str) -> dict[str, Any]:
    store = db.fetch_store(store_id)
    if store is None:
        raise HTTPException(status_code=404, detail="门店不存在")
    return {"data": store}


@app.get("/api/orders")
def list_orders(phone: str | None = Query(default=None)) -> dict[str, Any]:
    """订单列表；手机号是可选的 query 参数。"""
    return {"data": db.fetch_orders(phone=phone, limit=50)}


@app.get("/api/orders/{order_no}")
def get_order(order_no: str) -> dict[str, Any]:
    """按订单号查询订单。"""
    order = db.fetch_order(order_no)
    if order is None:
        raise HTTPException(status_code=404, detail="订单不存在")
    return {"data": order}


@app.post("/api/orders", status_code=201)
def create_order(payload: OrderIn) -> dict[str, Any]:
    """创建订单：校验、服务端重算金额、生成订单号、写入 SQLite。"""
    customer = validate_customer(payload.customer)

    store = db.fetch_store(payload.storeId)
    if store is None:
        raise HTTPException(status_code=400, detail="请选择有效的取餐门店")
    if not payload.time.strip():
        raise HTTPException(status_code=400, detail="请选择取餐时间")

    items = normalize_order_items(payload.items)
    subtotal = sum(item["unitPrice"] * item["qty"] for item in items)

    coupon = payload.coupon.strip().upper()
    discount = min(30, round(subtotal * 0.1)) if coupon == "SANWILD10" else 0
    total = max(0, subtotal - discount)
    now = datetime.now().astimezone()

    order = {
        "orderNo": make_order_no(),
        "status": "preparing",
        "statusText": "制作中",
        "items": items,
        "count": sum(item["qty"] for item in items),
        "subtotal": subtotal,
        "discount": discount,
        "total": total,
        "coupon": coupon,
        "store": store,
        "time": payload.time.strip(),
        "customer": customer,
        "note": payload.note[:200],
        "payment": payload.payment or "到店支付",
        "date": date_stamp(),
        "createdAt": now.isoformat(timespec="milliseconds"),
    }

    db.insert_order(order)
    return {"data": order}


@app.get("/api/ai/status")
def ai_status() -> dict[str, Any]:
    """查询智谱 AI 豆子讲解配置状态（不暴露真实 API Key）。"""
    config = ai_beans.get_ai_config()
    return {
        "data": {
            "configured": config["configured"],
            "model": config["model"],
            "provider": config["provider"],
        }
    }


@app.post("/api/ai/beans/chat")
def chat_beans_ai(payload: BeanChatIn) -> dict[str, Any]:
    """使用智谱 GLM-4.7-Flash 回答用户关于当季咖啡豆的相关问题。"""
    result = ai_beans.ask_zhipu_beans_ai(
        messages=[msg.model_dump() for msg in payload.messages],
        bean_id=payload.beanId,
    )
    return {"data": result}


# 商品图片：http://127.0.0.1:8000/images/xxx.jpg
app.mount(
    "/images",
    StaticFiles(directory=str(PROJECT_ROOT / "src" / "assets" / "images")),
    name="images",
)


@app.get("/")
def root() -> dict[str, str]:
    """方便直接打开根地址时确认服务已启动。"""
    return {"service": "san-wild-coffee-fastapi", "storage": "sqlite", "docs": "/docs"}
