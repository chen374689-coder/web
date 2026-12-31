"""山野咖啡 FastAPI 后端（SQLite 存储 + 大数据分析 + 智谱 AI 服务）。

数据层基于 SQLite（backend/data/coffee.db），配套 schema.sql 与 seed.sql 初始化脚本，
并内置 ODS→DWD→ADS 离线数仓管道、Apriori 关联推荐、RFM 客户分群及智谱 AI 服务；
对外 API 路径与 JSON 结构保持统一规范：
    成功：{"data": ...}
    失败：{"error": {"message": "..."}}
"""

from __future__ import annotations

import re
import secrets
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from fastapi import Body, FastAPI, HTTPException, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, field_validator

from . import ai_analyst, ai_beans, analytics, db

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent

# 启动时确保 SQLite 表结构存在；若为空库则自动导入 seed.sql，并补齐数仓种子与分析结果表。
db.init_db()
analytics.ensure_analytics_seeded()

app = FastAPI(
    title="山野咖啡 API",
    description="Vue 3 前端使用的商品、豆单、门店、订单、预约、数据分析与 AI 接口（SQLite 存储）",
    version="2.0.0",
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
    sessionId: str = ""


class BeanChatMessageIn(BaseModel):
    """AI 对话中的单条历史消息。"""

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=1000)


class BeanChatIn(BaseModel):
    """POST /api/ai/beans/chat 的请求体。"""

    messages: list[BeanChatMessageIn] = Field(min_length=1, max_length=20)
    beanId: str | None = None


EventTypeLiteral = Literal[
    "page_view",
    "menu_filter",
    "product_view",
    "add_to_cart",
    "checkout_start",
    "order_submit",
    "booking_submit",
    "ai_chat",
    "rec_click",
]


class EventIn(BaseModel):
    """POST /api/events 的用户行为埋点请求体。"""

    sessionId: str = Field(min_length=1, max_length=120)
    eventType: EventTypeLiteral
    page: str = Field(default="", max_length=200)
    productId: str = Field(default="", max_length=80)
    storeId: str = Field(default="", max_length=80)
    meta: dict[str, Any] = Field(default_factory=dict)

    @field_validator("sessionId")
    @classmethod
    def validate_session_id(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("sessionId 不能为空")
        return cleaned

    @field_validator("page", "productId", "storeId", mode="before")
    @classmethod
    def normalize_optional_str(cls, value: Any) -> str:
        if value is None:
            return ""
        return str(value).strip()

    @field_validator("meta", mode="before")
    @classmethod
    def normalize_meta(cls, value: Any) -> dict[str, Any]:
        if value is None:
            return {}
        if not isinstance(value, dict):
            raise ValueError("meta 必须是对象")
        return value


class BookingIn(BaseModel):
    """POST /api/bookings 的门店预约请求体。"""

    storeId: str = Field(min_length=1, max_length=80)
    date: str = Field(min_length=8, max_length=20)
    time: str = Field(min_length=1, max_length=20)
    guests: int = Field(ge=1, le=8)
    name: str = Field(min_length=1, max_length=60)
    phone: str = Field(min_length=1, max_length=20)
    note: str = Field(default="", max_length=300)
    sessionId: str = Field(default="", max_length=120)

    @field_validator("guests", mode="before")
    @classmethod
    def reject_bool_guests(cls, value: Any) -> Any:
        if isinstance(value, bool):
            raise ValueError("guests 不能是布尔值")
        return value

    @field_validator("note", "sessionId", mode="before")
    @classmethod
    def normalize_optional_text(cls, value: Any) -> str:
        if value is None:
            return ""
        return str(value)


class AnalyticsScopeIn(BaseModel):
    """POST /api/analytics/refresh 与 POST /api/ai/analyst/report 的可选筛选范围。"""

    storeId: str = Field(default="all", max_length=80)
    days: int = Field(default=30, ge=1, le=90)

    @field_validator("days", mode="before")
    @classmethod
    def reject_bool_days(cls, value: Any) -> Any:
        if isinstance(value, bool):
            raise ValueError("days 不能是布尔值")
        return value

    @field_validator("storeId", mode="before")
    @classmethod
    def normalize_store_id(cls, value: Any) -> str:
        cleaned = str(value or "").strip()
        return cleaned or "all"


class AnalystChatIn(AnalyticsScopeIn):
    """POST /api/ai/analyst/chat 的请求体。"""

    messages: list[BeanChatMessageIn] = Field(min_length=1, max_length=20)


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


def make_booking_no() -> str:
    return f"BK-{date_stamp()}-{secrets.token_hex(2).upper()}"


def validate_store_scope(store_id: str) -> str:
    """校验分析筛选门店：允许 all 或真实门店 ID。"""
    cleaned = (store_id or "").strip() or "all"
    if cleaned != "all" and db.fetch_store(cleaned) is None:
        raise HTTPException(status_code=400, detail=f"门店不存在：{cleaned}")
    return cleaned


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
        "bookings": counts.get("bookings", 0),
        "events": counts.get("events", counts.get("user_events", 0)),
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
    # 严格四舍五入（(subtotal + 5) // 10），与前端 JS Math.round(subtotal * 0.1) 在 .5 边界完全一致。
    discount = min(30, (subtotal + 5) // 10) if coupon == "SANWILD10" else 0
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

    # 下单落库后自动补记一条带 orderNo 标记的 order_submit 事件，便于实时漏斗统计。
    order_session_id = payload.sessionId.strip() or f"order-{order['orderNo']}"
    db.insert_event(
        {
            "sessionId": order_session_id,
            "eventType": "order_submit",
            "page": "/cart",
            "productId": items[0]["productId"] if items else "",
            "storeId": store["id"],
            "meta": {
                "orderNo": order["orderNo"],
                "total": order["total"],
                "count": order["count"],
                "source": "backend",
            },
            "createdAt": order["createdAt"],
        }
    )

    return {"data": order}


@app.post("/api/events", status_code=201)
def create_event(payload: EventIn) -> dict[str, Any]:
    """写入用户行为埋点事件，用于漏斗与点击转化分析。"""
    now = datetime.now().astimezone().isoformat(timespec="milliseconds")
    event_id = db.insert_event(
        {
            "sessionId": payload.sessionId,
            "eventType": payload.eventType,
            "page": payload.page,
            "productId": payload.productId,
            "storeId": payload.storeId,
            "meta": payload.meta,
            "createdAt": now,
        }
    )
    return {"data": {"ok": True, "id": event_id}}


@app.post("/api/bookings", status_code=201)
def create_booking(payload: BookingIn) -> dict[str, Any]:
    """创建门店到店预约：校验参数与门店存在、落库 bookings 表并记一条埋点。"""
    store = db.fetch_store(payload.storeId.strip())
    if store is None:
        raise HTTPException(status_code=400, detail="请选择有效的预约门店")

    booking_date = payload.date.strip()
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", booking_date):
        raise HTTPException(status_code=400, detail="预约日期格式不正确，请使用 YYYY-MM-DD")
    try:
        datetime.strptime(booking_date, "%Y-%m-%d")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail="预约日期无效，请重新选择") from exc

    booking_time = payload.time.strip()
    if not booking_time:
        raise HTTPException(status_code=400, detail="请选择到店时间")

    name = payload.name.strip()
    if len(name) < 2:
        raise HTTPException(status_code=400, detail="请填写至少 2 个字的称呼")

    phone = payload.phone.strip()
    if not re.fullmatch(r"1[3-9]\d{9}", phone):
        raise HTTPException(status_code=400, detail="请填写 11 位手机号")

    now = datetime.now().astimezone().isoformat(timespec="milliseconds")
    booking = {
        "bookingNo": make_booking_no(),
        "storeId": store["id"],
        "storeName": store["name"],
        "date": booking_date,
        "time": booking_time,
        "guests": payload.guests,
        "name": name,
        "phone": phone,
        "note": payload.note.strip()[:200],
        "status": "confirmed",
        "createdAt": now,
    }

    saved = db.insert_booking(booking)

    booking_session_id = payload.sessionId.strip() or f"booking-{saved['bookingNo']}"
    db.insert_event(
        {
            "sessionId": booking_session_id,
            "eventType": "booking_submit",
            "page": "/stores",
            "productId": "",
            "storeId": store["id"],
            "meta": {
                "bookingNo": saved["bookingNo"],
                "guests": saved["guests"],
                "date": saved["date"],
                "time": saved["time"],
                "source": "backend",
            },
            "createdAt": now,
        }
    )

    return {"data": saved}


@app.get("/api/bookings")
def list_bookings(
    phone: str | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
) -> dict[str, Any]:
    """查询门店预约列表（支持按手机号过滤）。"""
    return {"data": db.fetch_bookings(phone=phone, limit=limit)}


@app.get("/api/recommendations")
def list_recommendations(
    productIds: str = Query(default=""),
    limit: int = Query(default=4, ge=1, le=8),
) -> dict[str, Any]:
    """基于 Apriori 关联规则与热销兜底返回商品搭配推荐。"""
    ids: list[str] = []
    seen: set[str] = set()
    for raw_id in productIds.split(","):
        cleaned = raw_id.strip()
        if cleaned and cleaned not in seen:
            seen.add(cleaned)
            ids.append(cleaned)

    return {"data": analytics.get_recommendations_for_products(ids, limit=limit)}


@app.get("/api/analytics/overview")
def analytics_overview(
    storeId: str = Query(default="all"),
    days: int = Query(default=30, ge=1, le=90),
) -> dict[str, Any]:
    """返回 ODS→DWD→ADS 全量经营看板与数据挖掘概览。"""
    valid_store_id = validate_store_scope(storeId)
    return {
        "data": analytics.get_full_analytics_overview(
            store_id=valid_store_id,
            days=days,
        )
    }


@app.post("/api/analytics/refresh")
def refresh_analytics(
    payload: AnalyticsScopeIn | None = Body(default=None),
) -> dict[str, Any]:
    """触发离线数仓 ETL 全量重算（Apriori 规则与 RFM 客户分群），并返回最新看板。"""
    scope = payload or AnalyticsScopeIn()
    valid_store_id = validate_store_scope(scope.storeId)
    meta = analytics.run_etl_pipeline()
    overview = analytics.get_full_analytics_overview(
        store_id=valid_store_id,
        days=scope.days,
    )
    return {"data": {"meta": meta, "overview": overview}}


@app.get("/api/ai/status")
def ai_status() -> dict[str, Any]:
    """查询智谱 AI 豆子讲解与经营分析配置状态（不暴露真实 API Key）。"""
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


@app.post("/api/ai/analyst/chat")
def chat_analyst_ai(payload: AnalystChatIn) -> dict[str, Any]:
    """AI 经营分析师多轮问数对话（基于受控只读数仓工具调用）。"""
    valid_store_id = validate_store_scope(payload.storeId)
    result = ai_analyst.ask_analyst_ai(
        messages=[msg.model_dump() for msg in payload.messages],
        store_id=valid_store_id,
        days=payload.days,
    )
    return {"data": result}


@app.post("/api/ai/analyst/report")
def generate_analyst_report(
    payload: AnalyticsScopeIn | None = Body(default=None),
) -> dict[str, Any]:
    """一键生成结构化《山野咖啡经营诊断周报》。"""
    scope = payload or AnalyticsScopeIn()
    valid_store_id = validate_store_scope(scope.storeId)
    result = ai_analyst.generate_analyst_report(
        store_id=valid_store_id,
        days=scope.days,
    )
    return {"data": result}


# 商品图片：优先使用生产 dist/images，其次回退源码 src/assets/images。
DIST_DIR = PROJECT_ROOT / "dist"
IMAGES_DIR = DIST_DIR / "images" if (DIST_DIR / "images").is_dir() else (PROJECT_ROOT / "src" / "assets" / "images")
if IMAGES_DIR.is_dir():
    app.mount(
        "/images",
        StaticFiles(directory=str(IMAGES_DIR)),
        name="images",
    )

if (DIST_DIR / "assets").is_dir():
    app.mount(
        "/assets",
        StaticFiles(directory=str(DIST_DIR / "assets")),
        name="assets",
    )


@app.get("/")
def root():
    """若存在前端生产产物 dist/index.html 则直接返回单页应用，否则返回 API 服务提示。"""
    index_html = DIST_DIR / "index.html"
    if index_html.is_file():
        return FileResponse(index_html)
    return {"service": "san-wild-coffee-fastapi", "storage": "sqlite", "docs": "/docs"}


@app.get("/{full_path:path}")
def spa_fallback(full_path: str):
    """生产单容器模式下支持 Vue Router History 模式刷新（绝不拦截 /api/* 与 /docs）。"""
    if full_path.startswith("api/") or full_path in ("api", "docs", "openapi.json", "redoc"):
        raise HTTPException(status_code=404, detail="接口不存在")

    if DIST_DIR.is_dir():
        candidate = (DIST_DIR / full_path).resolve()
        try:
            candidate.relative_to(DIST_DIR.resolve())
            if candidate.is_file():
                return FileResponse(candidate)
        except ValueError:
            pass
        index_html = DIST_DIR / "index.html"
        if index_html.is_file():
            return FileResponse(index_html)

    raise HTTPException(status_code=404, detail="页面不存在")
