"""山野咖啡 SQLite 数据库访问层。

替代原先直接读写 catalog.json / orders.json 的方式：
- 建表脚本：backend/data/schema.sql
- 初始数据：backend/data/seed.sql
- 运行数据库：backend/data/coffee.db
"""

from __future__ import annotations

import json
import os
import sqlite3
from collections import defaultdict
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Any, Iterator

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
SCHEMA_PATH = DATA_DIR / "schema.sql"
SEED_PATH = DATA_DIR / "seed.sql"


def _resolve_db_path() -> Path:
    """本地默认使用 backend/data/coffee.db；Vercel 等只读 Serverless 环境自动切换至 /tmp。"""
    custom = (os.environ.get("SQLITE_DB_PATH") or "").strip()
    if custom:
        return Path(custom)
    if os.environ.get("VERCEL") or os.environ.get("AWS_LAMBDA_FUNCTION_NAME"):
        return Path("/tmp/sanwild_coffee.db")
    return DATA_DIR / "coffee.db"


DB_PATH = _resolve_db_path()


def get_connection() -> sqlite3.Connection:
    """打开一条 SQLite 连接，启用行字典访问与外键约束。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


@contextmanager
def db_session() -> Iterator[sqlite3.Connection]:
    """上下文管理事务：正常结束自动提交，异常自动回滚并关闭连接。"""
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    """初始化数据库：执行 schema.sql 建表，并在空库时导入 seed.sql。"""
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")

    with db_session() as conn:
        try:
            conn.execute("PRAGMA journal_mode = WAL;")
        except sqlite3.OperationalError:
            pass
        conn.executescript(schema_sql)

        category_count = conn.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
        if category_count == 0 and SEED_PATH.exists():
            seed_sql = SEED_PATH.read_text(encoding="utf-8")
            conn.executescript(seed_sql)


def _row_to_category(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "label": row["label"],
        "en": row["en"],
    }


def _row_to_product(row: sqlite3.Row) -> dict[str, Any]:
    """转成前端所需的商品 JSON 结构。"""
    return {
        "id": row["id"],
        "name": row["name"],
        "en": row["en"],
        "category": row["category_id"],
        "price": row["price"],
        "description": row["description"],
        "image": row["image"],
        "badge": row["badge"],
        "flavor": json.loads(row["flavor_json"]),
        "options": json.loads(row["options_json"]),
    }


def _row_to_bean(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "en": row["en"],
        "country": row["country"],
        "region": row["region"],
        "altitude": row["altitude"],
        "process": row["process"],
        "roast": row["roast"],
        "score": row["score"],
        "price": row["price"],
        "weight": row["weight"],
        "image": row["image"],
        "accent": row["accent"],
        "notes": json.loads(row["notes_json"]),
        "flavor": json.loads(row["flavor_json"]),
        "story": row["story"],
        "brew": json.loads(row["brew_json"]),
        "pairing": row["pairing"],
    }


def _row_to_store(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "en": row["en"],
        "city": row["city"],
        "address": row["address"],
        "hours": row["hours"],
        "openHour": row["open_hour"],
        "closeHour": row["close_hour"],
        "phone": row["phone"],
        "image": row["image"],
        "tags": json.loads(row["tags_json"]),
        "note": row["note"],
        "x": row["x"],
        "y": row["y"],
    }


def _row_to_order_item(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["item_signature"],
        "productId": row["product_id"],
        "name": row["name"],
        "en": row["en"],
        "image": row["image"],
        "basePrice": row["base_price"],
        "unitPrice": row["unit_price"],
        "qty": row["qty"],
        "options": json.loads(row["options_json"]),
    }


def _row_to_order(row: sqlite3.Row, items: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "orderNo": row["order_no"],
        "status": row["status"],
        "statusText": row["status_text"],
        "items": items,
        "count": row["count"],
        "subtotal": row["subtotal"],
        "discount": row["discount"],
        "total": row["total"],
        "coupon": row["coupon"],
        "store": json.loads(row["store_snapshot_json"]),
        "time": row["pickup_time"],
        "customer": {
            "name": row["customer_name"],
            "phone": row["customer_phone"],
        },
        "note": row["note"],
        "payment": row["payment"],
        "date": row["order_date"],
        "createdAt": row["created_at"],
    }


def _row_to_booking(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "bookingNo": row["booking_no"],
        "storeId": row["store_id"],
        "storeName": row["store_name"],
        "date": row["booking_date"],
        "time": row["booking_time"],
        "guests": row["guests"],
        "name": row["customer_name"],
        "phone": row["customer_phone"],
        "note": row["note"],
        "status": row["status"],
        "createdAt": row["created_at"],
    }


def fetch_counts() -> dict[str, int]:
    """统计数据库各核心表行数，用于健康检查。"""
    with db_session() as conn:
        return {
            "products": conn.execute("SELECT COUNT(*) FROM products").fetchone()[0],
            "beans": conn.execute("SELECT COUNT(*) FROM beans").fetchone()[0],
            "stores": conn.execute("SELECT COUNT(*) FROM stores").fetchone()[0],
            "orders": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "bookings": conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
            "events": conn.execute("SELECT COUNT(*) FROM user_events").fetchone()[0],
        }


def fetch_categories() -> list[dict[str, Any]]:
    with db_session() as conn:
        rows = conn.execute(
            "SELECT id, label, en FROM categories ORDER BY sort_order ASC"
        ).fetchall()
        return [_row_to_category(row) for row in rows]


def fetch_products(category: str = "all", q: str = "") -> list[dict[str, Any]]:
    """按分类 SQL 过滤，并按关键词匹配名称/英文名/描述/风味。"""
    query = q.strip().lower()
    with db_session() as conn:
        if category != "all":
            rows = conn.execute(
                "SELECT * FROM products WHERE available = 1 AND category_id = ? ORDER BY sort_order ASC",
                (category,),
            ).fetchall()
        else:
            rows = conn.execute(
                "SELECT * FROM products WHERE available = 1 ORDER BY sort_order ASC"
            ).fetchall()

    products = [_row_to_product(row) for row in rows]
    if not query:
        return products

    return [
        product
        for product in products
        if query
        in " ".join(
            [
                product["name"],
                product["en"],
                product["description"],
                *product.get("flavor", []),
            ]
        ).lower()
    ]


def fetch_product(product_id: str) -> dict[str, Any] | None:
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE available = 1 AND id = ?",
            (product_id,),
        ).fetchone()
        return _row_to_product(row) if row else None


def fetch_beans() -> list[dict[str, Any]]:
    with db_session() as conn:
        rows = conn.execute("SELECT * FROM beans ORDER BY sort_order ASC").fetchall()
        return [_row_to_bean(row) for row in rows]


def fetch_bean(bean_id: str) -> dict[str, Any] | None:
    with db_session() as conn:
        row = conn.execute("SELECT * FROM beans WHERE id = ?", (bean_id,)).fetchone()
        return _row_to_bean(row) if row else None


def fetch_stores() -> list[dict[str, Any]]:
    with db_session() as conn:
        rows = conn.execute("SELECT * FROM stores ORDER BY sort_order ASC").fetchall()
        return [_row_to_store(row) for row in rows]


def fetch_store(store_id: str) -> dict[str, Any] | None:
    with db_session() as conn:
        row = conn.execute("SELECT * FROM stores WHERE id = ?", (store_id,)).fetchone()
        return _row_to_store(row) if row else None


def fetch_orders(phone: str | None = None, limit: int = 50) -> list[dict[str, Any]]:
    """查询订单列表（最新在前），并一次性关联查询所有订单明细。"""
    clean_phone = (phone or "").strip()
    with db_session() as conn:
        if clean_phone:
            order_rows = conn.execute(
                "SELECT * FROM orders WHERE customer_phone = ? ORDER BY created_at DESC, rowid DESC LIMIT ?",
                (clean_phone, limit),
            ).fetchall()
        else:
            order_rows = conn.execute(
                "SELECT * FROM orders ORDER BY created_at DESC, rowid DESC LIMIT ?",
                (limit,),
            ).fetchall()

        if not order_rows:
            return []

        order_nos = [row["order_no"] for row in order_rows]
        placeholders = ",".join("?" for _ in order_nos)
        item_rows = conn.execute(
            f"SELECT * FROM order_items WHERE order_no IN ({placeholders}) ORDER BY id ASC",
            order_nos,
        ).fetchall()

    items_by_order: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for item_row in item_rows:
        items_by_order[item_row["order_no"]].append(_row_to_order_item(item_row))

    return [_row_to_order(row, items_by_order[row["order_no"]]) for row in order_rows]


def fetch_order(order_no: str) -> dict[str, Any] | None:
    with db_session() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE order_no = ?",
            (order_no,),
        ).fetchone()
        if not row:
            return None
        item_rows = conn.execute(
            "SELECT * FROM order_items WHERE order_no = ? ORDER BY id ASC",
            (order_no,),
        ).fetchall()

    items = [_row_to_order_item(item_row) for item_row in item_rows]
    return _row_to_order(row, items)


def insert_order(order: dict[str, Any]) -> dict[str, Any]:
    """在单次事务内写入 orders 主表与 order_items 明细表。"""
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO orders (
              order_no, status, status_text, count, subtotal, discount, total, coupon,
              store_id, store_snapshot_json, pickup_time, customer_name, customer_phone,
              note, payment, order_date, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order["orderNo"],
                order["status"],
                order["statusText"],
                order["count"],
                order["subtotal"],
                order["discount"],
                order["total"],
                order["coupon"],
                order["store"]["id"],
                json.dumps(order["store"], ensure_ascii=False, separators=(",", ":")),
                order["time"],
                order["customer"]["name"],
                order["customer"]["phone"],
                order["note"],
                order["payment"],
                order["date"],
                order["createdAt"],
            ),
        )

        conn.executemany(
            """
            INSERT INTO order_items (
              order_no, item_signature, product_id, name, en, image,
              base_price, unit_price, qty, options_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    order["orderNo"],
                    item["id"],
                    item["productId"],
                    item["name"],
                    item["en"],
                    item["image"],
                    item["basePrice"],
                    item["unitPrice"],
                    item["qty"],
                    json.dumps(item["options"], ensure_ascii=False, separators=(",", ":")),
                )
                for item in order["items"]
            ],
        )

    return order


def insert_event(event: dict[str, Any]) -> int:
    """写入单条用户行为漏斗埋点，返回自增主键 ID。"""
    session_id = str(event.get("sessionId") or event.get("session_id") or "anonymous").strip() or "anonymous"
    event_type = str(event.get("eventType") or event.get("event_type") or "").strip()
    page = str(event.get("page") or "").strip()
    product_id = str(event.get("productId") or event.get("product_id") or "").strip()
    store_id = str(event.get("storeId") or event.get("store_id") or "").strip()

    if "meta_json" in event and isinstance(event["meta_json"], str):
        meta_json = event["meta_json"]
    else:
        meta_obj = event.get("meta") if isinstance(event.get("meta"), dict) else {}
        meta_json = json.dumps(meta_obj, ensure_ascii=False, separators=(",", ":"))

    created_at = (
        str(event.get("createdAt") or event.get("created_at") or "").strip()
        or datetime.now().astimezone().isoformat(timespec="milliseconds")
    )

    with db_session() as conn:
        cursor = conn.execute(
            """
            INSERT INTO user_events (
              session_id, event_type, page, product_id, store_id, meta_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (session_id, event_type, page, product_id, store_id, meta_json, created_at),
        )
        return int(cursor.lastrowid or 0)


def insert_booking(booking: dict[str, Any]) -> dict[str, Any]:
    """写入门店预约记录并返回标准化字典。"""
    customer_obj = booking.get("customer") if isinstance(booking.get("customer"), dict) else {}
    booking_no = str(booking.get("bookingNo") or booking.get("booking_no") or "").strip()
    store_id = str(booking.get("storeId") or booking.get("store_id") or "").strip()
    store_name = str(booking.get("storeName") or booking.get("store_name") or "").strip()
    booking_date = str(
        booking.get("date") or booking.get("bookingDate") or booking.get("booking_date") or ""
    ).strip()
    booking_time = str(
        booking.get("time") or booking.get("bookingTime") or booking.get("booking_time") or ""
    ).strip()
    guests = int(booking.get("guests") or 2)
    customer_name = str(
        booking.get("name")
        or booking.get("customerName")
        or booking.get("customer_name")
        or customer_obj.get("name")
        or ""
    ).strip()
    customer_phone = str(
        booking.get("phone")
        or booking.get("customerPhone")
        or booking.get("customer_phone")
        or customer_obj.get("phone")
        or ""
    ).strip()
    note = str(booking.get("note") or "").strip()
    status = str(booking.get("status") or "confirmed").strip() or "confirmed"
    created_at = (
        str(booking.get("createdAt") or booking.get("created_at") or "").strip()
        or datetime.now().astimezone().isoformat(timespec="milliseconds")
    )

    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO bookings (
              booking_no, store_id, store_name, booking_date, booking_time,
              guests, customer_name, customer_phone, note, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                booking_no,
                store_id,
                store_name,
                booking_date,
                booking_time,
                guests,
                customer_name,
                customer_phone,
                note,
                status,
                created_at,
            ),
        )

    return {
        "bookingNo": booking_no,
        "storeId": store_id,
        "storeName": store_name,
        "date": booking_date,
        "time": booking_time,
        "guests": guests,
        "name": customer_name,
        "phone": customer_phone,
        "note": note,
        "status": status,
        "createdAt": created_at,
    }


def fetch_bookings(phone: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    """查询门店预约列表（最新在前），支持按手机号筛选。"""
    clean_phone = (phone or "").strip()
    safe_limit = max(1, min(int(limit or 20), 200))
    with db_session() as conn:
        if clean_phone:
            rows = conn.execute(
                """
                SELECT * FROM bookings
                WHERE customer_phone = ?
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (clean_phone, safe_limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM bookings
                ORDER BY created_at DESC, rowid DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()
    return [_row_to_booking(row) for row in rows]
