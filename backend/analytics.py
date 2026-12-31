"""山野咖啡离线数仓（ODS -> DWD -> ADS）与大数据挖掘引擎。

纯 Python 标准库 + sqlite3 实现，零新增第三方依赖：
1. 60 天多门店真实业务规律模拟数据生成（固定种子 random.Random(20261213)）
2. Apriori 2-项集商品关联规则挖掘（Support / Confidence / Lift）
3. RFM 五类客户价值分群（基于分位打分自动识别高价值与流失预警客群）
4. 多维度经营概览、热销榜单、转化漏斗、峰谷时段与客制化偏好查询
"""

from __future__ import annotations

import json
import random
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from typing import Any

from . import db

SIM_SEED = 20261213
SIM_DAYS = 60
MIN_SEEDED_ORDERS = 50
APRIORI_MIN_CO_COUNT = 15
APRIORI_MIN_LIFT = 1.05

FUNNEL_STEPS: tuple[tuple[str, str], ...] = (
    ("page_view", "浏览页面"),
    ("product_view", "查看商品"),
    ("add_to_cart", "加入购物车"),
    ("order_submit", "提交订单"),
)

RFM_SEGMENT_SPECS: tuple[dict[str, str], ...] = (
    {
        "key": "important_value",
        "label": "重要价值客户",
        "description": "近期频繁到店且客单价与累计消费均居前列的品牌核心铁粉",
        "action": "定向开放翡翠庄园等限量手冲抢先预约与季度单品豆礼遇，巩固长期复购",
    },
    {
        "key": "important_develop",
        "label": "重要发展客户",
        "description": "近期消费金额高但复购频次仍在爬坡的高潜力高客单客群",
        "action": "结合常购单品推送 Apriori 黄金搭档组合券，引导养成每周 2 次到店习惯",
    },
    {
        "key": "important_retain",
        "label": "重要挽留客户",
        "description": "历史累计贡献高或曾高频复购，但已超过 3 周未下单的高价值流失预警客群",
        "action": "立即触达老客回归礼遇（SANWILD10 升级满减券）并附带熟悉门店新品试饮邀请",
    },
    {
        "key": "potential_active",
        "label": "潜力活跃客户",
        "description": "近期保持活跃到店但单笔客单价偏低，适合通过连带推荐提升客单",
        "action": "在点单页与购物车强化「咖啡 + 现烤甜点」加购推荐，拉升连带率与客单价",
    },
    {
        "key": "dormant_general",
        "label": "一般沉睡客户",
        "description": "历史消费频次与金额均偏低且近期未活跃的长尾客群",
        "action": "通过节气限定特调上新与低门槛打卡活动进行低成本批量唤醒",
    },
)

RFM_SEGMENT_ORDER = {spec["key"]: idx for idx, spec in enumerate(RFM_SEGMENT_SPECS)}

SURNAMES = (
    "陈", "林", "周", "吴", "许", "沈", "陆", "顾", "苏", "江",
    "唐", "宋", "程", "韩", "冯", "董", "叶", "温", "谢", "孟",
    "梁", "曹", "袁", "魏", "薛", "贺", "秦", "范", "杜", "戴",
)
GIVEN_NAMES = (
    "知秋", "明远", "清河", "安然", "云舒", "闻溪", "景行", "子墨",
    "嘉禾", "南风", "书瑶", "亦辰", "语桐", "思远", "若初", "北辰",
    "星河", "青岚", "映雪", "时序", "山青", "野渡", "晚照", "微凉",
    "木棉", "长风", "初见", "怀瑾", "白露", "听雨",
)

# 门店级主选商品分布（体现天目里手冲+巴斯克、武康路桂花/山胡椒+可颂、玉林晚间气泡/冷萃）
STORE_PRIMARY_WEIGHTS: dict[str, dict[str, float]] = {
    "tianmuli": {
        "yirgacheffe-pour-over": 24.0,
        "huila-pour-over": 18.0,
        "cloud-cold-brew": 14.0,
        "basque-cheesecake": 11.0,
        "osmanthus-oat-latte": 9.0,
        "mountain-pepper-latte": 8.0,
        "matcha-hill": 6.0,
        "chestnut-hojicha": 4.0,
        "butter-croissant": 4.0,
        "plum-sparkling": 2.0,
    },
    "wukang": {
        "osmanthus-oat-latte": 24.0,
        "mountain-pepper-latte": 20.0,
        "butter-croissant": 11.0,
        "chestnut-hojicha": 12.0,
        "matcha-hill": 9.0,
        "cloud-cold-brew": 7.0,
        "basque-cheesecake": 6.0,
        "yirgacheffe-pour-over": 4.0,
        "huila-pour-over": 4.0,
        "plum-sparkling": 3.0,
    },
    "yulin": {
        "plum-sparkling": 24.0,
        "cloud-cold-brew": 22.0,
        "mountain-pepper-latte": 13.0,
        "matcha-hill": 11.0,
        "osmanthus-oat-latte": 8.0,
        "basque-cheesecake": 6.0,
        "butter-croissant": 5.0,
        "chestnut-hojicha": 5.0,
        "huila-pour-over": 3.0,
        "yirgacheffe-pour-over": 3.0,
    },
}

YULIN_EVENING_WEIGHTS: dict[str, float] = {
    "plum-sparkling": 34.0,
    "cloud-cold-brew": 28.0,
    "mountain-pepper-latte": 10.0,
    "matcha-hill": 8.0,
    "basque-cheesecake": 6.0,
    "osmanthus-oat-latte": 5.0,
    "butter-croissant": 3.0,
    "chestnut-hojicha": 3.0,
    "huila-pour-over": 2.0,
    "yirgacheffe-pour-over": 1.0,
}

# 明确主副高频搭配，确保 Apriori 挖掘产生真实高置信度与 Lift > 1.25 的黄金组合
COMPANION_AFFINITY: dict[str, list[tuple[str, float]]] = {
    "yirgacheffe-pour-over": [
        ("basque-cheesecake", 60.0),
        ("huila-pour-over", 22.0),
        ("butter-croissant", 10.0),
        ("cloud-cold-brew", 8.0),
    ],
    "huila-pour-over": [
        ("basque-cheesecake", 55.0),
        ("yirgacheffe-pour-over", 22.0),
        ("butter-croissant", 15.0),
        ("cloud-cold-brew", 8.0),
    ],
    "osmanthus-oat-latte": [
        ("butter-croissant", 60.0),
        ("chestnut-hojicha", 18.0),
        ("mountain-pepper-latte", 12.0),
        ("basque-cheesecake", 10.0),
    ],
    "mountain-pepper-latte": [
        ("butter-croissant", 54.0),
        ("osmanthus-oat-latte", 18.0),
        ("basque-cheesecake", 16.0),
        ("plum-sparkling", 12.0),
    ],
    "plum-sparkling": [
        ("cloud-cold-brew", 56.0),
        ("matcha-hill", 20.0),
        ("basque-cheesecake", 14.0),
        ("butter-croissant", 10.0),
    ],
    "cloud-cold-brew": [
        ("plum-sparkling", 48.0),
        ("butter-croissant", 24.0),
        ("basque-cheesecake", 18.0),
        ("huila-pour-over", 10.0),
    ],
    "chestnut-hojicha": [
        ("butter-croissant", 52.0),
        ("matcha-hill", 26.0),
        ("osmanthus-oat-latte", 14.0),
        ("basque-cheesecake", 8.0),
    ],
    "matcha-hill": [
        ("basque-cheesecake", 54.0),
        ("chestnut-hojicha", 24.0),
        ("butter-croissant", 14.0),
        ("plum-sparkling", 8.0),
    ],
    "basque-cheesecake": [
        ("yirgacheffe-pour-over", 42.0),
        ("huila-pour-over", 24.0),
        ("matcha-hill", 20.0),
        ("cloud-cold-brew", 14.0),
    ],
    "butter-croissant": [
        ("osmanthus-oat-latte", 42.0),
        ("mountain-pepper-latte", 28.0),
        ("chestnut-hojicha", 18.0),
        ("cloud-cold-brew", 12.0),
    ],
}

STORE_HOUR_WEIGHTS: dict[str, dict[int, float]] = {
    "tianmuli": {
        8: 4, 9: 11, 10: 13, 11: 10, 12: 7, 13: 8,
        14: 12, 15: 13, 16: 10, 17: 6, 18: 3, 19: 2, 20: 1,
    },
    "wukang": {
        9: 9, 10: 14, 11: 12, 12: 8, 13: 9,
        14: 14, 15: 14, 16: 10, 17: 6, 18: 3, 19: 1,
    },
    "yulin": {
        10: 5, 11: 6, 12: 6, 13: 7, 14: 10, 15: 11,
        16: 10, 17: 9, 18: 11, 19: 11, 20: 9, 21: 5,
    },
}


def _now_local() -> datetime:
    return datetime.now().astimezone()


def _parse_iso_datetime(value: str, fallback: datetime) -> datetime:
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=fallback.tzinfo)
        return dt
    except ValueError:
        return fallback


def _weighted_choice(rng: random.Random, items: list[tuple[Any, float]]) -> Any:
    total = sum(weight for _, weight in items)
    r = rng.uniform(0.0, total)
    acc = 0.0
    for item, weight in items:
        acc += weight
        if r <= acc:
            return item
    return items[-1][0]


def _normalize_store_and_days(store_id: str = "all", days: int = 30) -> tuple[str, int]:
    clean_store = (store_id or "all").strip() or "all"
    try:
        safe_days = int(days)
    except (TypeError, ValueError):
        safe_days = 30
    safe_days = max(1, min(safe_days, 90))
    return clean_store, safe_days


def _window_bounds(days: int, now: datetime | None = None) -> tuple[date, date, str, str, str, str]:
    ref = now or _now_local()
    end_date = ref.date()
    start_date = end_date - timedelta(days=days - 1)
    next_date = end_date + timedelta(days=1)
    prev_start_date = start_date - timedelta(days=days)
    curr_start_iso = f"{start_date.isoformat()}T00:00:00"
    curr_end_iso = f"{next_date.isoformat()}T00:00:00"
    prev_start_iso = f"{prev_start_date.isoformat()}T00:00:00"
    prev_end_iso = curr_start_iso
    return start_date, end_date, curr_start_iso, curr_end_iso, prev_start_iso, prev_end_iso


def _load_etl_meta(conn: Any) -> dict[str, Any]:
    row = conn.execute(
        "SELECT value_json FROM analytics_meta WHERE key = 'etl_summary'"
    ).fetchone()
    if row:
        try:
            return json.loads(row["value_json"])
        except json.JSONDecodeError:
            pass
    return {
        "lastRunAt": "",
        "ordersCount": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
        "orderItemsCount": conn.execute("SELECT COUNT(*) FROM order_items").fetchone()[0],
        "eventsCount": conn.execute("SELECT COUNT(*) FROM user_events").fetchone()[0],
        "bookingsCount": conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
        "customersCount": conn.execute(
            "SELECT COUNT(DISTINCT customer_phone) FROM orders WHERE customer_phone != ''"
        ).fetchone()[0],
        "rulesCount": conn.execute("SELECT COUNT(*) FROM analytics_association_rules").fetchone()[0],
    }


def _pick_item_options(
    rng: random.Random,
    product: dict[str, Any],
    store_id: str,
    hour: int,
) -> tuple[list[dict[str, Any]], int]:
    """基于商品真实 options 配置抽样客制化选项并计算单价。"""
    selected: list[dict[str, Any]] = []
    unit_price = int(product["price"])
    pid = product["id"]

    for group in product.get("options", []):
        key = group["key"]
        choices = group.get("choices", [])
        if not choices:
            continue

        if not group.get("multiple", False):
            if key == "size":
                if choices[0]["id"] == "single":
                    # 天目里手冲更常点双人分享
                    share_prob = 0.34 if store_id == "tianmuli" else 0.22
                    choice = choices[1] if len(choices) > 1 and rng.random() < share_prob else choices[0]
                else:
                    large_prob = 0.42 if store_id == "wukang" else 0.35
                    choice = choices[1] if len(choices) > 1 and rng.random() < large_prob else choices[0]
            elif key == "temp":
                if len(choices) == 1:
                    choice = choices[0]
                else:
                    if pid in ("chestnut-hojicha", "osmanthus-oat-latte"):
                        hot_prob = 0.56 if hour < 12 else 0.44
                    elif pid == "cloud-cold-brew":
                        hot_prob = 0.14
                    elif store_id == "yulin" and hour >= 18:
                        hot_prob = 0.22
                    else:
                        hot_prob = 0.36
                    choice = choices[1] if rng.random() < hot_prob else choices[0]
            elif key == "sugar":
                # 精品咖啡客群偏好不另外加糖与微甜
                weights = [0.42, 0.41, 0.17][: len(choices)]
                choice = _weighted_choice(rng, list(zip(choices, weights)))
            else:
                choice = choices[0]

            delta = int(choice.get("delta", 0))
            unit_price += delta
            selected.append(
                {
                    "key": key,
                    "groupLabel": group["label"],
                    "value": choice["id"],
                    "valueLabel": choice["label"],
                    "delta": delta,
                }
            )
        else:
            # extras 加料（约 34% 概率加 1 项，偶发 2 项）
            if rng.random() < 0.34:
                extra_weights = [0.38, 0.40, 0.22][: len(choices)]
                first = _weighted_choice(rng, list(zip(choices, extra_weights)))
                chosen_extras = [first]
                if len(choices) > 1 and rng.random() < 0.12:
                    rest = [c for c in choices if c["id"] != first["id"]]
                    chosen_extras.append(rng.choice(rest))
                for choice in chosen_extras:
                    delta = int(choice.get("delta", 0))
                    unit_price += delta
                    selected.append(
                        {
                            "key": key,
                            "groupLabel": group["label"],
                            "value": choice["id"],
                            "valueLabel": choice["label"],
                            "delta": delta,
                        }
                    )

    return selected, unit_price


def _generate_customers(rng: random.Random) -> list[dict[str, Any]]:
    """生成约 460 位覆盖 5 类行为画像的顾客池，使 RFM 分群呈现自然业务结构。"""
    archetypes = [
        # (name, count, min_orders, max_orders, recent_share, min_recency, max_recency, multi_prob)
        ("vip", 72, 10, 16, 0.58, 0, 4, 0.74),
        ("rising", 104, 3, 5, 0.94, 0, 6, 0.72),
        ("churn_risk", 70, 6, 10, 0.14, 23, 48, 0.62),
        ("active", 108, 4, 7, 0.66, 0, 10, 0.42),
        ("dormant", 106, 1, 3, 0.24, 24, 57, 0.28),
    ]
    store_weights = [("tianmuli", 36.0), ("wukang", 35.0), ("yulin", 29.0)]
    prefixes = ("138", "139", "158", "186", "177", "152", "188", "136")

    customers: list[dict[str, Any]] = []
    used_phones: set[str] = set()
    idx = 0
    for archetype, count, min_f, max_f, recent_share, min_rec, max_rec, multi_prob in archetypes:
        for _ in range(count):
            idx += 1
            while True:
                phone = f"{rng.choice(prefixes)}{rng.randint(10000000, 99999999)}"
                if phone not in used_phones:
                    used_phones.add(phone)
                    break
            name = f"{rng.choice(SURNAMES)}{rng.choice(GIVEN_NAMES)}"
            home_store = _weighted_choice(rng, store_weights)
            customers.append(
                {
                    "id": idx,
                    "archetype": archetype,
                    "name": name,
                    "phone": phone,
                    "homeStore": home_store,
                    "orderCount": rng.randint(min_f, max_f),
                    "recentShare": recent_share,
                    "minRecency": min_rec,
                    "maxRecency": max_rec,
                    "multiProb": multi_prob,
                }
            )
    return customers


def _seed_simulated_warehouse() -> None:
    """用固定种子批量生成近 60 天模拟订单、明细、行为埋点与门店预约。"""
    rng = random.Random(SIM_SEED)
    now = _now_local()
    today = now.date()

    products = db.fetch_products()
    stores = db.fetch_stores()
    if not products or not stores:
        return

    product_map = {p["id"]: p for p in products}
    store_map = {s["id"]: s for s in stores}
    store_ids = [s["id"] for s in stores]
    store_snapshots = {
        sid: json.dumps(store_map[sid], ensure_ascii=False, separators=(",", ":"))
        for sid in store_ids
    }

    customers = _generate_customers(rng)
    order_rows: list[tuple[Any, ...]] = []
    item_rows: list[tuple[Any, ...]] = []
    event_rows: list[tuple[Any, ...]] = []
    booking_rows: list[tuple[Any, ...]] = []

    payments = [("微信支付", 58.0), ("支付宝", 24.0), ("到店支付", 18.0)]
    pickup_slots = ("立即制作", "15 分钟后", "30 分钟后", "1 小时后")
    order_seq = 0

    for cust in customers:
        n_orders = cust["orderCount"]
        min_rec = cust["minRecency"]
        max_rec = cust["maxRecency"]

        # 为该顾客分配每笔订单的“距今天数”，确保最后一次下单落在该画像的 recency 区间
        last_offset = rng.randint(min_rec, max_rec)
        offsets = [last_offset]
        for _ in range(n_orders - 1):
            if cust["archetype"] == "churn_risk":
                off = rng.randint(last_offset, SIM_DAYS - 1)
            elif cust["archetype"] == "rising":
                if rng.random() < cust["recentShare"]:
                    off = (
                        rng.randint(last_offset, 6)
                        if last_offset <= 6 and rng.random() < 0.12
                        else rng.randint(max(last_offset, 7), min(28, SIM_DAYS - 1))
                    )
                else:
                    off = rng.randint(29, SIM_DAYS - 1)
            elif cust["archetype"] == "dormant":
                off = rng.randint(last_offset, SIM_DAYS - 1)
            else:
                if rng.random() < cust["recentShare"]:
                    off = (
                        rng.randint(last_offset, 6)
                        if last_offset <= 6 and rng.random() < 0.11
                        else rng.randint(max(last_offset, 7), min(29, SIM_DAYS - 1))
                    )
                else:
                    off = rng.randint(max(last_offset, 30), SIM_DAYS - 1)
            offsets.append(off)

        for day_offset in offsets:
            order_seq += 1
            store_id = (
                cust["homeStore"]
                if rng.random() < 0.84
                else rng.choice(store_ids)
            )
            order_day = today - timedelta(days=day_offset)

            hour_weights = list(STORE_HOUR_WEIGHTS.get(store_id, STORE_HOUR_WEIGHTS["tianmuli"]).items())
            hour = int(_weighted_choice(rng, hour_weights))
            minute = rng.randint(0, 59)
            second = rng.randint(0, 59)
            if day_offset == 0:
                max_hour = max(8, now.hour)
                if hour > max_hour:
                    hour = rng.randint(8, max_hour)
                if hour == now.hour and minute > now.minute:
                    minute = rng.randint(0, now.minute)

            created_dt = datetime(
                order_day.year,
                order_day.month,
                order_day.day,
                hour,
                minute,
                second,
                rng.randint(100, 999) * 1000,
                tzinfo=now.tzinfo,
            )
            created_iso = created_dt.isoformat(timespec="milliseconds")
            date_str = order_day.strftime("%Y%m%d")
            order_no = f"SW-SIM-{date_str}-{order_seq:04X}"

            # 选主商品
            if store_id == "yulin" and hour >= 18:
                primary_pool = list(YULIN_EVENING_WEIGHTS.items())
            else:
                primary_pool = list(
                    STORE_PRIMARY_WEIGHTS.get(store_id, STORE_PRIMARY_WEIGHTS["tianmuli"]).items()
                )
            primary_pid = _weighted_choice(rng, primary_pool)
            chosen_pids = [primary_pid]

            # 选搭配商品（形成稳定可挖掘的高 Lift 关联规则）
            multi_prob = cust["multiProb"]
            if store_id == "tianmuli":
                multi_prob = min(0.84, multi_prob + 0.06)
            if rng.random() < multi_prob:
                aff = COMPANION_AFFINITY.get(primary_pid, [])
                if aff:
                    second_pid = _weighted_choice(rng, aff)
                    if second_pid not in chosen_pids and second_pid in product_map:
                        chosen_pids.append(second_pid)
                # 约 14% 订单含 3 款商品（多人小聚）
                if rng.random() < 0.14:
                    extra_pool = [(pid, w) for pid, w in primary_pool if pid not in chosen_pids]
                    if extra_pool:
                        chosen_pids.append(_weighted_choice(rng, extra_pool))

            subtotal = 0
            total_qty = 0
            order_item_tuples: list[tuple[Any, ...]] = []
            for pid in chosen_pids:
                prod = product_map[pid]
                opts, unit_price = _pick_item_options(rng, prod, store_id, hour)
                qty = 2 if (cust["archetype"] == "vip" and rng.random() < 0.12) else 1
                subtotal += unit_price * qty
                total_qty += qty
                signature = "|".join([pid, *[f"{o['key']}:{o['value']}" for o in opts]])
                order_item_tuples.append(
                    (
                        order_no,
                        signature,
                        pid,
                        prod["name"],
                        prod["en"],
                        prod["image"],
                        int(prod["price"]),
                        unit_price,
                        qty,
                        json.dumps(opts, ensure_ascii=False, separators=(",", ":")),
                    )
                )

            use_coupon = rng.random() < (0.29 if cust["archetype"] in ("vip", "rising") else 0.19)
            coupon = "SANWILD10" if use_coupon else ""
            discount = min(30, (subtotal + 5) // 10) if coupon else 0
            total = max(0, subtotal - discount)
            is_today_recent = day_offset == 0 and (now - created_dt).total_seconds() < 3600
            status = "preparing" if is_today_recent else "completed"
            status_text = "制作中" if is_today_recent else "已完成"

            order_rows.append(
                (
                    order_no,
                    status,
                    status_text,
                    total_qty,
                    subtotal,
                    discount,
                    total,
                    coupon,
                    store_id,
                    store_snapshots[store_id],
                    rng.choice(pickup_slots),
                    cust["name"],
                    cust["phone"],
                    "",
                    _weighted_choice(rng, payments),
                    date_str,
                    created_iso,
                )
            )
            item_rows.extend(order_item_tuples)

            # 为每笔订单写入完整 4 步漏斗会话埋点（page_view -> product_view -> add_to_cart -> order_submit）
            sess_id = f"sim-ord-{order_seq:05d}"
            t_pv = (created_dt - timedelta(seconds=rng.randint(180, 360))).isoformat(timespec="milliseconds")
            t_prod = (created_dt - timedelta(seconds=rng.randint(90, 175))).isoformat(timespec="milliseconds")
            t_cart = (created_dt - timedelta(seconds=rng.randint(25, 85))).isoformat(timespec="milliseconds")
            event_rows.append((sess_id, "page_view", "/menu", "", store_id, "{}", t_pv))
            event_rows.append((sess_id, "product_view", "/menu", primary_pid, store_id, "{}", t_prod))
            event_rows.append((sess_id, "add_to_cart", "/menu", primary_pid, store_id, "{}", t_cart))
            event_rows.append(
                (
                    sess_id,
                    "order_submit",
                    "/cart",
                    primary_pid,
                    store_id,
                    json.dumps({"orderNo": order_no, "total": total}, ensure_ascii=False, separators=(",", ":")),
                    created_iso,
                )
            )

    # 补充未转化的浏览 / 看详情 / 加购流失会话，使漏斗各层转化率真实且暴露清晰的流失环节
    # 目标：page_view -> product_view (~75%), product_view -> add_to_cart (~56% 最大流失), add_to_cart -> order_submit (~72%)
    non_conv_specs = [
        ("cart_drop", 1020),     # 3 events each
        ("product_drop", 2550),  # 2 events each
        ("bounce", 1950),        # 1 event each
    ]
    all_pids = list(product_map.keys())
    store_traffic = [("tianmuli", 34.0), ("wukang", 35.0), ("yulin", 31.0)]
    non_conv_seq = 0
    for kind, count in non_conv_specs:
        for _ in range(count):
            non_conv_seq += 1
            sess_id = f"sim-vis-{non_conv_seq:05d}"
            store_id = _weighted_choice(rng, store_traffic)
            # 近期 30 天流量略高于前 30 天（与订单增长一致）
            if rng.random() < 0.54:
                day_offset = rng.randint(0, 29)
            else:
                day_offset = rng.randint(30, SIM_DAYS - 1)
            ev_day = today - timedelta(days=day_offset)
            hour_weights = list(STORE_HOUR_WEIGHTS.get(store_id, STORE_HOUR_WEIGHTS["tianmuli"]).items())
            hour = int(_weighted_choice(rng, hour_weights))
            minute = rng.randint(0, 59)
            second = rng.randint(0, 59)
            if day_offset == 0 and hour > now.hour:
                hour = rng.randint(8, max(8, now.hour))
            base_dt = datetime(
                ev_day.year, ev_day.month, ev_day.day, hour, minute, second,
                rng.randint(0, 999) * 1000, tzinfo=now.tzinfo,
            )
            pid = rng.choice(all_pids)
            event_rows.append(
                (sess_id, "page_view", rng.choice(("/", "/menu", "/beans", "/stores")), "", store_id, "{}", base_dt.isoformat(timespec="milliseconds"))
            )
            if kind in ("product_drop", "cart_drop"):
                t2 = (base_dt + timedelta(seconds=rng.randint(20, 90))).isoformat(timespec="milliseconds")
                event_rows.append((sess_id, "product_view", "/menu", pid, store_id, "{}", t2))
            if kind == "cart_drop":
                t3 = (base_dt + timedelta(seconds=rng.randint(95, 180))).isoformat(timespec="milliseconds")
                event_rows.append((sess_id, "add_to_cart", "/menu", pid, store_id, "{}", t3))

    # 生成 180 条近 60 天门店预约记录及 booking_submit 埋点
    booking_times = ("10:00", "11:00", "13:30", "14:30", "15:30", "16:30", "19:00", "20:00")
    booking_notes = ("", "想坐手冲吧台", "靠窗座位", "带宠物", "两位手冲品鉴", "静谧办公位")
    store_booking_weights = [("tianmuli", 42.0), ("wukang", 34.0), ("yulin", 24.0)]

    for b_idx in range(1, 181):
        cust = rng.choice(customers)
        store_id = _weighted_choice(rng, store_booking_weights)
        store_name = store_map[store_id]["name"]
        day_offset = rng.randint(0, 29) if rng.random() < 0.56 else rng.randint(30, SIM_DAYS - 1)
        created_day = today - timedelta(days=day_offset)
        visit_day = created_day + timedelta(days=rng.randint(0, 3))
        hour = rng.randint(9, 20)
        if day_offset == 0 and hour > now.hour:
            hour = max(8, now.hour)
        created_dt = datetime(
            created_day.year, created_day.month, created_day.day,
            hour, rng.randint(0, 59), rng.randint(0, 59),
            rng.randint(0, 999) * 1000, tzinfo=now.tzinfo,
        )
        created_iso = created_dt.isoformat(timespec="milliseconds")
        booking_no = f"BK-SIM-{created_day.strftime('%Y%m%d')}-{b_idx:04X}"
        guests = int(_weighted_choice(rng, [(1, 15.0), (2, 48.0), (3, 18.0), (4, 14.0), (5, 3.0), (6, 2.0)]))
        booking_rows.append(
            (
                booking_no,
                store_id,
                store_name,
                visit_day.isoformat(),
                rng.choice(booking_times),
                guests,
                cust["name"],
                cust["phone"],
                rng.choice(booking_notes),
                "confirmed",
                created_iso,
            )
        )
        event_rows.append(
            (
                f"sim-bk-{b_idx:04d}",
                "booking_submit",
                "/stores",
                "",
                store_id,
                json.dumps({"bookingNo": booking_no, "guests": guests}, ensure_ascii=False, separators=(",", ":")),
                created_iso,
            )
        )

    with db.db_session() as conn:
        conn.executemany(
            """
            INSERT OR IGNORE INTO orders (
              order_no, status, status_text, count, subtotal, discount, total, coupon,
              store_id, store_snapshot_json, pickup_time, customer_name, customer_phone,
              note, payment, order_date, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            order_rows,
        )
        conn.executemany(
            """
            INSERT INTO order_items (
              order_no, item_signature, product_id, name, en, image,
              base_price, unit_price, qty, options_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            item_rows,
        )
        conn.executemany(
            """
            INSERT INTO user_events (
              session_id, event_type, page, product_id, store_id, meta_json, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            event_rows,
        )
        conn.executemany(
            """
            INSERT OR IGNORE INTO bookings (
              booking_no, store_id, store_name, booking_date, booking_time,
              guests, customer_name, customer_phone, note, status, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            booking_rows,
        )


def _assign_quantile_scores(values: list[float], higher_is_better: bool = True) -> list[int]:
    """将一组指标按排名分位均匀映射为 1..5 分（妥善处理相同值并列）。"""
    n = len(values)
    if n == 0:
        return []
    if n == 1:
        return [3]

    indexed = sorted(enumerate(values), key=lambda pair: pair[1], reverse=not higher_is_better)
    scores = [3] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and indexed[j + 1][1] == indexed[i][1]:
            j += 1
        avg_rank = (i + j) / 2.0
        pct = (avg_rank + 0.5) / n
        score = min(5, max(1, int(pct * 5) + 1))
        for k in range(i, j + 1):
            scores[indexed[k][0]] = score
        i = j + 1
    return scores


def run_etl_pipeline() -> dict[str, Any]:
    """执行 ODS -> DWD -> ADS 全量重算：Apriori 关联规则 + RFM 5 类客户分群 + 元信息刷新。"""
    now = _now_local()
    now_iso = now.isoformat(timespec="seconds")

    with db.db_session() as conn:
        # ---------- 1. Apriori 2-项集商品关联规则挖掘 ----------
        product_names = {
            row["id"]: row["name"]
            for row in conn.execute("SELECT id, name FROM products").fetchall()
        }
        order_item_rows = conn.execute(
            "SELECT order_no, product_id, name FROM order_items"
        ).fetchall()

        baskets: dict[str, set[str]] = defaultdict(set)
        for row in order_item_rows:
            pid = row["product_id"]
            baskets[row["order_no"]].add(pid)
            if pid not in product_names:
                product_names[pid] = row["name"]

        total_orders_with_items = len(baskets)
        item_support_count: Counter[str] = Counter()
        pair_count: Counter[tuple[str, str]] = Counter()

        for pids in baskets.values():
            for pid in pids:
                item_support_count[pid] += 1
            if len(pids) >= 2:
                pid_list = sorted(pids)
                for idx_a, a in enumerate(pid_list):
                    for b in pid_list[idx_a + 1 :]:
                        pair_count[(a, b)] += 1
                        pair_count[(b, a)] += 1

        rules_to_insert: list[tuple[Any, ...]] = []
        if total_orders_with_items > 0:
            for (ant_id, con_id), co_cnt in pair_count.items():
                if co_cnt < APRIORI_MIN_CO_COUNT:
                    continue
                ant_cnt = item_support_count[ant_id]
                con_cnt = item_support_count[con_id]
                if ant_cnt == 0 or con_cnt == 0:
                    continue
                support = co_cnt / total_orders_with_items
                confidence = co_cnt / ant_cnt
                con_support = con_cnt / total_orders_with_items
                lift = confidence / con_support if con_support > 0 else 0.0
                if lift > APRIORI_MIN_LIFT:
                    rules_to_insert.append(
                        (
                            ant_id,
                            product_names.get(ant_id, ant_id),
                            con_id,
                            product_names.get(con_id, con_id),
                            int(co_cnt),
                            round(support, 4),
                            round(confidence, 4),
                            round(lift, 3),
                            now_iso,
                        )
                    )

        rules_to_insert.sort(key=lambda r: (r[7], r[6], r[4]), reverse=True)
        conn.execute("DELETE FROM analytics_association_rules")
        if rules_to_insert:
            conn.executemany(
                """
                INSERT INTO analytics_association_rules (
                  antecedent_id, antecedent_name, consequent_id, consequent_name,
                  co_count, support, confidence, lift, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                rules_to_insert,
            )

        # ---------- 2. RFM 五类客户价值分群 ----------
        cust_rows = conn.execute(
            """
            SELECT
              customer_phone,
              COUNT(*) AS frequency,
              SUM(total) AS monetary,
              MAX(created_at) AS last_order_at
            FROM orders
            WHERE customer_phone != ''
            GROUP BY customer_phone
            """
        ).fetchall()

        customers_metrics: list[dict[str, Any]] = []
        for row in cust_rows:
            last_dt = _parse_iso_datetime(row["last_order_at"], now)
            recency_days = max(0.0, (now - last_dt).total_seconds() / 86400.0)
            customers_metrics.append(
                {
                    "phone": row["customer_phone"],
                    "recency": recency_days,
                    "frequency": float(row["frequency"]),
                    "monetary": float(row["monetary"]),
                }
            )

        r_scores = _assign_quantile_scores([c["recency"] for c in customers_metrics], higher_is_better=False)
        f_scores = _assign_quantile_scores([c["frequency"] for c in customers_metrics], higher_is_better=True)
        m_scores = _assign_quantile_scores([c["monetary"] for c in customers_metrics], higher_is_better=True)

        grouped: dict[str, list[dict[str, Any]]] = {spec["key"]: [] for spec in RFM_SEGMENT_SPECS}
        for idx, cust in enumerate(customers_metrics):
            r_s = r_scores[idx]
            f_s = f_scores[idx]
            m_s = m_scores[idx]
            if r_s >= 3 and f_s >= 4 and m_s >= 4:
                seg_key = "important_value"
            elif r_s <= 2 and (f_s >= 3 or m_s >= 3):
                seg_key = "important_retain"
            elif r_s >= 3 and m_s >= 3 and f_s < 4:
                seg_key = "important_develop"
            elif r_s >= 3:
                seg_key = "potential_active"
            else:
                seg_key = "dormant_general"
            grouped[seg_key].append(cust)

        total_customers = len(customers_metrics)
        rfm_rows: list[tuple[Any, ...]] = []
        for spec in RFM_SEGMENT_SPECS:
            seg_key = spec["key"]
            members = grouped[seg_key]
            cnt = len(members)
            share = round(cnt / total_customers, 4) if total_customers > 0 else 0.0
            total_rev = int(round(sum(m["monetary"] for m in members)))
            avg_m = round(total_rev / cnt, 1) if cnt > 0 else 0.0
            avg_f = round(sum(m["frequency"] for m in members) / cnt, 2) if cnt > 0 else 0.0
            avg_r = round(sum(m["recency"] for m in members) / cnt, 1) if cnt > 0 else 0.0
            rfm_rows.append(
                (
                    seg_key,
                    spec["label"],
                    spec["description"],
                    cnt,
                    share,
                    total_rev,
                    avg_m,
                    avg_f,
                    avg_r,
                    spec["action"],
                    now_iso,
                )
            )

        conn.execute("DELETE FROM analytics_rfm_segments")
        conn.executemany(
            """
            INSERT INTO analytics_rfm_segments (
              segment_key, segment_label, description, customer_count, customer_share,
              total_revenue, avg_monetary, avg_frequency, avg_recency_days,
              suggested_action, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            rfm_rows,
        )

        # ---------- 3. 写入离线数仓 ETL 元信息 ----------
        summary = {
            "lastRunAt": now_iso,
            "ordersCount": conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0],
            "orderItemsCount": conn.execute("SELECT COUNT(*) FROM order_items").fetchone()[0],
            "eventsCount": conn.execute("SELECT COUNT(*) FROM user_events").fetchone()[0],
            "bookingsCount": conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0],
            "customersCount": total_customers,
            "rulesCount": len(rules_to_insert),
        }
        conn.execute(
            """
            INSERT OR REPLACE INTO analytics_meta (key, value_json, updated_at)
            VALUES ('etl_summary', ?, ?)
            """,
            (json.dumps(summary, ensure_ascii=False, separators=(",", ":")), now_iso),
        )

    return summary


def ensure_analytics_seeded() -> dict[str, Any]:
    """确保 SQLite 具备足量模拟经营数据及最新 ADS 分析结果表；若已就绪直接返回元信息。"""
    with db.db_session() as conn:
        orders_count = conn.execute("SELECT COUNT(*) FROM orders").fetchone()[0]
        rules_count = conn.execute("SELECT COUNT(*) FROM analytics_association_rules").fetchone()[0]
        rfm_count = conn.execute("SELECT COUNT(*) FROM analytics_rfm_segments").fetchone()[0]
        meta_row = conn.execute(
            "SELECT value_json FROM analytics_meta WHERE key = 'etl_summary'"
        ).fetchone()

    if orders_count >= MIN_SEEDED_ORDERS:
        if rules_count > 0 and rfm_count > 0 and meta_row:
            try:
                return json.loads(meta_row["value_json"])
            except json.JSONDecodeError:
                pass
        return run_etl_pipeline()

    _seed_simulated_warehouse()
    return run_etl_pipeline()


def get_funnel_metrics(store_id: str = "all", days: int = 30) -> dict[str, Any]:
    """查询 4 步用户行为转化漏斗：浏览页面 -> 查看商品 -> 加入购物车 -> 提交订单。"""
    clean_store, safe_days = _normalize_store_and_days(store_id, days)
    _, _, curr_start, curr_end, _, _ = _window_bounds(safe_days)

    step_keys = [k for k, _ in FUNNEL_STEPS]
    placeholders = ",".join("?" for _ in step_keys)
    params: list[Any] = [curr_start, curr_end, *step_keys]
    store_clause = ""
    if clean_store != "all":
        store_clause = " AND store_id = ?"
        params.append(clean_store)

    with db.db_session() as conn:
        rows = conn.execute(
            f"""
            SELECT
              event_type,
              COUNT(DISTINCT session_id) AS sessions,
              COUNT(*) AS events
            FROM user_events
            WHERE created_at >= ? AND created_at < ?
              AND event_type IN ({placeholders})
              {store_clause}
            GROUP BY event_type
            """,
            params,
        ).fetchall()

    stats = {row["event_type"]: (int(row["sessions"]), int(row["events"])) for row in rows}
    start_sessions = stats.get(FUNNEL_STEPS[0][0], (0, 0))[0]
    steps: list[dict[str, Any]] = []
    prev_sessions = start_sessions

    for idx, (key, label) in enumerate(FUNNEL_STEPS):
        sessions, events = stats.get(key, (0, 0))
        if idx == 0:
            conv_prev = 1.0 if sessions > 0 else 0.0
        else:
            conv_prev = round(sessions / prev_sessions, 4) if prev_sessions > 0 else 0.0
        conv_start = round(sessions / start_sessions, 4) if start_sessions > 0 else 0.0
        steps.append(
            {
                "key": key,
                "label": label,
                "sessions": sessions,
                "events": events,
                "conversionFromPrev": conv_prev,
                "conversionFromStart": conv_start,
            }
        )
        prev_sessions = sessions

    overall_conversion = steps[-1]["conversionFromStart"] if steps else 0.0
    return {
        "steps": steps,
        "overallConversion": overall_conversion,
    }


def get_overview_metrics(store_id: str = "all", days: int = 30) -> dict[str, Any]:
    """查询核心经营 KPI、环比变化、三城门店对比与每日营收趋势。"""
    clean_store, safe_days = _normalize_store_and_days(store_id, days)
    start_date, _, curr_start, curr_end, prev_start, prev_end = _window_bounds(safe_days)
    funnel = get_funnel_metrics(clean_store, safe_days)

    with db.db_session() as conn:
        store_rows = conn.execute(
            "SELECT id, name, city FROM stores ORDER BY sort_order ASC"
        ).fetchall()
        store_info = {row["id"]: {"name": row["name"], "city": row["city"]} for row in store_rows}
        if clean_store != "all" and clean_store not in store_info:
            clean_store = "all"
        store_name = "全部门店" if clean_store == "all" else store_info[clean_store]["name"]

        # 当期 KPI
        if clean_store != "all":
            curr_row = conn.execute(
                """
                SELECT
                  COALESCE(SUM(total), 0) AS revenue,
                  COUNT(*) AS orders,
                  COALESCE(SUM(count), 0) AS cups,
                  COALESCE(SUM(CASE WHEN coupon != '' THEN 1 ELSE 0 END), 0) AS coupon_orders
                FROM orders
                WHERE created_at >= ? AND created_at < ? AND store_id = ?
                """,
                (curr_start, curr_end, clean_store),
            ).fetchone()
            prev_row = conn.execute(
                """
                SELECT COALESCE(SUM(total), 0) AS revenue, COUNT(*) AS orders
                FROM orders
                WHERE created_at >= ? AND created_at < ? AND store_id = ?
                """,
                (prev_start, prev_end, clean_store),
            ).fetchone()
            booking_count = conn.execute(
                """
                SELECT COUNT(*) FROM bookings
                WHERE created_at >= ? AND created_at < ? AND store_id = ?
                """,
                (curr_start, curr_end, clean_store),
            ).fetchone()[0]
            trend_rows = conn.execute(
                """
                SELECT
                  substr(created_at, 1, 10) AS day,
                  COALESCE(SUM(total), 0) AS revenue,
                  COUNT(*) AS orders
                FROM orders
                WHERE created_at >= ? AND created_at < ? AND store_id = ?
                GROUP BY day
                ORDER BY day ASC
                """,
                (curr_start, curr_end, clean_store),
            ).fetchall()
        else:
            curr_row = conn.execute(
                """
                SELECT
                  COALESCE(SUM(total), 0) AS revenue,
                  COUNT(*) AS orders,
                  COALESCE(SUM(count), 0) AS cups,
                  COALESCE(SUM(CASE WHEN coupon != '' THEN 1 ELSE 0 END), 0) AS coupon_orders
                FROM orders
                WHERE created_at >= ? AND created_at < ?
                """,
                (curr_start, curr_end),
            ).fetchone()
            prev_row = conn.execute(
                """
                SELECT COALESCE(SUM(total), 0) AS revenue, COUNT(*) AS orders
                FROM orders
                WHERE created_at >= ? AND created_at < ?
                """,
                (prev_start, prev_end),
            ).fetchone()
            booking_count = conn.execute(
                "SELECT COUNT(*) FROM bookings WHERE created_at >= ? AND created_at < ?",
                (curr_start, curr_end),
            ).fetchone()[0]
            trend_rows = conn.execute(
                """
                SELECT
                  substr(created_at, 1, 10) AS day,
                  COALESCE(SUM(total), 0) AS revenue,
                  COUNT(*) AS orders
                FROM orders
                WHERE created_at >= ? AND created_at < ?
                GROUP BY day
                ORDER BY day ASC
                """,
                (curr_start, curr_end),
            ).fetchall()

        # 三城门店横向对比（始终返回全部门店以便横向比较）
        store_order_rows = conn.execute(
            """
            SELECT
              store_id,
              COALESCE(SUM(total), 0) AS revenue,
              COUNT(*) AS orders
            FROM orders
            WHERE created_at >= ? AND created_at < ?
            GROUP BY store_id
            """,
            (curr_start, curr_end),
        ).fetchall()
        store_booking_rows = conn.execute(
            """
            SELECT store_id, COUNT(*) AS bookings
            FROM bookings
            WHERE created_at >= ? AND created_at < ?
            GROUP BY store_id
            """,
            (curr_start, curr_end),
        ).fetchall()

        meta = _load_etl_meta(conn)

    total_revenue = int(curr_row["revenue"])
    order_count = int(curr_row["orders"])
    total_cups = int(curr_row["cups"])
    coupon_orders = int(curr_row["coupon_orders"])
    avg_order_value = round(total_revenue / order_count, 1) if order_count > 0 else 0.0
    coupon_rate = round(coupon_orders / order_count, 4) if order_count > 0 else 0.0

    prev_revenue = int(prev_row["revenue"])
    prev_orders = int(prev_row["orders"])
    revenue_change_pct = (
        round((total_revenue - prev_revenue) / prev_revenue * 100.0, 1) if prev_revenue > 0 else 0.0
    )
    order_change_pct = (
        round((order_count - prev_orders) / prev_orders * 100.0, 1) if prev_orders > 0 else 0.0
    )

    store_order_map = {
        row["store_id"]: (int(row["revenue"]), int(row["orders"])) for row in store_order_rows
    }
    store_booking_map = {row["store_id"]: int(row["bookings"]) for row in store_booking_rows}
    all_stores_revenue = sum(v[0] for v in store_order_map.values())

    stores_list: list[dict[str, Any]] = []
    for row in store_rows:
        sid = row["id"]
        s_rev, s_ord = store_order_map.get(sid, (0, 0))
        stores_list.append(
            {
                "storeId": sid,
                "storeName": row["name"],
                "city": row["city"],
                "revenue": s_rev,
                "orderCount": s_ord,
                "avgOrderValue": round(s_rev / s_ord, 1) if s_ord > 0 else 0.0,
                "bookingCount": store_booking_map.get(sid, 0),
                "revenueShare": round(s_rev / all_stores_revenue, 4) if all_stores_revenue > 0 else 0.0,
            }
        )
    stores_list.sort(key=lambda s: s["revenue"], reverse=True)

    trend_map = {row["day"]: (int(row["revenue"]), int(row["orders"])) for row in trend_rows}
    daily_trend: list[dict[str, Any]] = []
    for offset in range(safe_days):
        d_str = (start_date + timedelta(days=offset)).isoformat()
        d_rev, d_ord = trend_map.get(d_str, (0, 0))
        daily_trend.append({"date": d_str, "revenue": d_rev, "orders": d_ord})

    return {
        "storeId": clean_store,
        "storeName": store_name,
        "days": safe_days,
        "kpi": {
            "totalRevenue": total_revenue,
            "orderCount": order_count,
            "avgOrderValue": avg_order_value,
            "totalCups": total_cups,
            "couponRate": coupon_rate,
            "bookingCount": int(booking_count),
            "conversionRate": funnel["overallConversion"],
            "revenueChangePct": revenue_change_pct,
            "orderChangePct": order_change_pct,
        },
        "stores": stores_list,
        "dailyTrend": daily_trend,
        "meta": meta,
    }


def get_top_products(store_id: str = "all", days: int = 30, limit: int = 8) -> list[dict[str, Any]]:
    """查询指定门店与周期内的热销及高营收商品排行。"""
    clean_store, safe_days = _normalize_store_and_days(store_id, days)
    safe_limit = max(1, min(int(limit or 8), 20))
    _, _, curr_start, curr_end, _, _ = _window_bounds(safe_days)

    params: list[Any] = [curr_start, curr_end]
    store_clause = ""
    if clean_store != "all":
        store_clause = " AND o.store_id = ?"
        params.append(clean_store)

    with db.db_session() as conn:
        rows = conn.execute(
            f"""
            SELECT
              oi.product_id,
              COALESCE(p.name, oi.name) AS name,
              COALESCE(p.en, oi.en) AS en,
              COALESCE(p.category_id, '') AS category,
              COALESCE(p.image, oi.image) AS image,
              COALESCE(p.price, oi.base_price) AS price,
              SUM(oi.qty) AS qty_sold,
              COUNT(DISTINCT oi.order_no) AS order_count,
              SUM(oi.unit_price * oi.qty) AS revenue
            FROM order_items oi
            JOIN orders o ON oi.order_no = o.order_no
            LEFT JOIN products p ON oi.product_id = p.id
            WHERE o.created_at >= ? AND o.created_at < ? {store_clause}
            GROUP BY oi.product_id
            ORDER BY revenue DESC, qty_sold DESC
            """,
            params,
        ).fetchall()

    total_rev = sum(int(row["revenue"]) for row in rows)
    result: list[dict[str, Any]] = []
    for row in rows[:safe_limit]:
        rev = int(row["revenue"])
        result.append(
            {
                "productId": row["product_id"],
                "name": row["name"],
                "en": row["en"],
                "category": row["category"],
                "image": row["image"],
                "price": int(row["price"]),
                "qtySold": int(row["qty_sold"]),
                "orderCount": int(row["order_count"]),
                "revenue": rev,
                "revenueShare": round(rev / total_rev, 4) if total_rev > 0 else 0.0,
            }
        )
    return result


def get_association_rules(product_id: str | None = None, limit: int = 12) -> list[dict[str, Any]]:
    """读取离线 Apriori 商品关联规则表（支持按前件商品筛选）。"""
    safe_limit = max(1, min(int(limit or 12), 50))
    clean_pid = (product_id or "").strip()

    with db.db_session() as conn:
        if clean_pid:
            rows = conn.execute(
                """
                SELECT * FROM analytics_association_rules
                WHERE antecedent_id = ?
                ORDER BY (confidence * lift) DESC, lift DESC, co_count DESC
                LIMIT ?
                """,
                (clean_pid, safe_limit),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT * FROM analytics_association_rules
                ORDER BY lift DESC, confidence DESC, co_count DESC
                LIMIT ?
                """,
                (safe_limit,),
            ).fetchall()

    return [
        {
            "antecedentId": row["antecedent_id"],
            "antecedentName": row["antecedent_name"],
            "consequentId": row["consequent_id"],
            "consequentName": row["consequent_name"],
            "coCount": int(row["co_count"]),
            "support": float(row["support"]),
            "confidence": float(row["confidence"]),
            "lift": float(row["lift"]),
        }
        for row in rows
    ]


def get_recommendations_for_products(
    product_ids: list[str],
    limit: int = 4,
) -> list[dict[str, Any]]:
    """基于 Apriori 关联规则（confidence*lift 排序）推荐黄金搭档，不足时用热销品补齐。"""
    safe_limit = max(1, min(int(limit or 4), 8))
    clean_ids = [pid.strip() for pid in (product_ids or []) if isinstance(pid, str) and pid.strip()]
    exclude_ids = set(clean_ids)

    all_products = db.fetch_products()
    product_map = {p["id"]: p for p in all_products}

    recommendations: list[dict[str, Any]] = []
    chosen_ids: set[str] = set()

    if clean_ids:
        placeholders = ",".join("?" for _ in clean_ids)
        with db.db_session() as conn:
            rule_rows = conn.execute(
                f"""
                SELECT * FROM analytics_association_rules
                WHERE antecedent_id IN ({placeholders})
                ORDER BY (confidence * lift) DESC, lift DESC, co_count DESC
                """,
                clean_ids,
            ).fetchall()

        best_by_consequent: dict[str, dict[str, Any]] = {}
        for row in rule_rows:
            cid = row["consequent_id"]
            if cid in exclude_ids or cid not in product_map:
                continue
            score = float(row["confidence"]) * float(row["lift"])
            prev = best_by_consequent.get(cid)
            if prev is None or score > prev["score"]:
                best_by_consequent[cid] = {
                    "productId": cid,
                    "score": score,
                    "confidence": float(row["confidence"]),
                    "lift": float(row["lift"]),
                    "sourceProductName": row["antecedent_name"],
                }

        ranked = sorted(best_by_consequent.values(), key=lambda x: x["score"], reverse=True)
        for cand in ranked[:safe_limit]:
            prod = product_map[cand["productId"]]
            conf_pct = round(cand["confidence"] * 100)
            lift_val = round(cand["lift"], 2)
            recommendations.append(
                {
                    "id": prod["id"],
                    "name": prod["name"],
                    "en": prod["en"],
                    "category": prod["category"],
                    "price": prod["price"],
                    "image": prod["image"],
                    "badge": prod["badge"],
                    "flavor": prod["flavor"],
                    "description": prod["description"],
                    "options": prod["options"],
                    "reason": (
                        f"购买「{cand['sourceProductName']}」的顾客中，有 {conf_pct}% 同时搭配"
                        f"（提升度 {lift_val:.2f}×）"
                    ),
                    "confidence": round(cand["confidence"], 4),
                    "lift": lift_val,
                    "sourceProductName": cand["sourceProductName"],
                    "strategy": "apriori",
                }
            )
            chosen_ids.add(prod["id"])

    if len(recommendations) < safe_limit:
        top_products = get_top_products(store_id="all", days=30, limit=12)
        for item in top_products:
            pid = item["productId"]
            if pid in exclude_ids or pid in chosen_ids or pid not in product_map:
                continue
            prod = product_map[pid]
            recommendations.append(
                {
                    "id": prod["id"],
                    "name": prod["name"],
                    "en": prod["en"],
                    "category": prod["category"],
                    "price": prod["price"],
                    "image": prod["image"],
                    "badge": prod["badge"],
                    "flavor": prod["flavor"],
                    "description": prod["description"],
                    "options": prod["options"],
                    "reason": f"近 30 天门店人气热销之选（已售 {item['qtySold']} 份）",
                    "confidence": 0.0,
                    "lift": 1.0,
                    "sourceProductName": "",
                    "strategy": "popular",
                }
            )
            chosen_ids.add(pid)
            if len(recommendations) >= safe_limit:
                break

    if len(recommendations) < safe_limit:
        for prod in all_products:
            if prod["id"] in exclude_ids or prod["id"] in chosen_ids:
                continue
            recommendations.append(
                {
                    "id": prod["id"],
                    "name": prod["name"],
                    "en": prod["en"],
                    "category": prod["category"],
                    "price": prod["price"],
                    "image": prod["image"],
                    "badge": prod["badge"],
                    "flavor": prod["flavor"],
                    "description": prod["description"],
                    "options": prod["options"],
                    "reason": "山野咖啡主理人精选风味推荐",
                    "confidence": 0.0,
                    "lift": 1.0,
                    "sourceProductName": "",
                    "strategy": "popular",
                }
            )
            chosen_ids.add(prod["id"])
            if len(recommendations) >= safe_limit:
                break

    return recommendations[:safe_limit]


def get_rfm_segments() -> list[dict[str, Any]]:
    """读取 RFM 五类客户价值分群结果。"""
    with db.db_session() as conn:
        rows = conn.execute("SELECT * FROM analytics_rfm_segments").fetchall()

    segments = [
        {
            "segmentKey": row["segment_key"],
            "segmentLabel": row["segment_label"],
            "description": row["description"],
            "customerCount": int(row["customer_count"]),
            "customerShare": float(row["customer_share"]),
            "totalRevenue": int(row["total_revenue"]),
            "avgMonetary": float(row["avg_monetary"]),
            "avgFrequency": float(row["avg_frequency"]),
            "avgRecencyDays": float(row["avg_recency_days"]),
            "suggestedAction": row["suggested_action"],
        }
        for row in rows
    ]
    segments.sort(key=lambda s: RFM_SEGMENT_ORDER.get(s["segmentKey"], 99))
    return segments


def get_hourly_and_options(store_id: str = "all", days: int = 30) -> dict[str, Any]:
    """统计营业小时段峰谷分布、四大消费时段占比与饮品客制化选项偏好。"""
    clean_store, safe_days = _normalize_store_and_days(store_id, days)
    _, _, curr_start, curr_end, _, _ = _window_bounds(safe_days)

    params: list[Any] = [curr_start, curr_end]
    store_clause = ""
    if clean_store != "all":
        store_clause = " AND store_id = ?"
        params.append(clean_store)

    item_params: list[Any] = [curr_start, curr_end]
    item_store_clause = ""
    if clean_store != "all":
        item_store_clause = " AND o.store_id = ?"
        item_params.append(clean_store)

    with db.db_session() as conn:
        hour_rows = conn.execute(
            f"""
            SELECT
              CAST(substr(created_at, 12, 2) AS INTEGER) AS hr,
              COUNT(*) AS orders,
              COALESCE(SUM(total), 0) AS revenue
            FROM orders
            WHERE created_at >= ? AND created_at < ? {store_clause}
            GROUP BY hr
            ORDER BY hr ASC
            """,
            params,
        ).fetchall()

        opt_rows = conn.execute(
            f"""
            SELECT oi.qty, oi.options_json
            FROM order_items oi
            JOIN orders o ON oi.order_no = o.order_no
            WHERE o.created_at >= ? AND o.created_at < ? {item_store_clause}
              AND oi.options_json != '[]'
            """,
            item_params,
        ).fetchall()

    hour_map: dict[int, tuple[int, int]] = {
        int(row["hr"]): (int(row["orders"]), int(row["revenue"]))
        for row in hour_rows
        if row["hr"] is not None
    }
    all_hours = sorted(set(range(8, 22)) | set(hour_map.keys()))
    peak_hours = [
        {
            "hour": f"{hr:02d}:00",
            "orders": hour_map.get(hr, (0, 0))[0],
            "revenue": hour_map.get(hr, (0, 0))[1],
        }
        for hr in all_hours
    ]

    daypart_buckets = [
        ("早高峰 (08:00-11:00)", lambda h: h < 11),
        ("午间时段 (11:00-14:00)", lambda h: 11 <= h < 14),
        ("下午茶 (14:00-18:00)", lambda h: 14 <= h < 18),
        ("晚间实验室 (18:00-22:00)", lambda h: h >= 18),
    ]
    total_orders = sum(v[0] for v in hour_map.values())
    dayparts: list[dict[str, Any]] = []
    for label, matcher in daypart_buckets:
        cnt = sum(ord_cnt for hr, (ord_cnt, _) in hour_map.items() if matcher(hr))
        dayparts.append(
            {
                "label": label,
                "orders": cnt,
                "share": round(cnt / total_orders, 4) if total_orders > 0 else 0.0,
            }
        )

    option_counters: dict[str, Counter[tuple[str, str]]] = {
        "temp": Counter(),
        "sugar": Counter(),
        "size": Counter(),
        "extras": Counter(),
    }
    for row in opt_rows:
        qty = int(row["qty"] or 1)
        try:
            opts = json.loads(row["options_json"])
        except json.JSONDecodeError:
            continue
        for opt in opts:
            key = opt.get("key")
            if key in option_counters:
                val = str(opt.get("value") or "")
                lbl = str(opt.get("valueLabel") or val)
                option_counters[key][(val, lbl)] += qty

    option_preferences: dict[str, list[dict[str, Any]]] = {}
    for key, counter in option_counters.items():
        group_total = sum(counter.values())
        option_preferences[key] = [
            {
                "value": val,
                "label": lbl,
                "count": cnt,
                "share": round(cnt / group_total, 4) if group_total > 0 else 0.0,
            }
            for (val, lbl), cnt in counter.most_common()
        ]

    return {
        "peakHours": peak_hours,
        "dayparts": dayparts,
        "optionPreferences": option_preferences,
    }


def get_full_analytics_overview(store_id: str = "all", days: int = 30) -> dict[str, Any]:
    """一次性聚合返回大数据洞察看板全部模块数据，供 GET /api/analytics/overview 输出。"""
    clean_store, safe_days = _normalize_store_and_days(store_id, days)
    overview = get_overview_metrics(store_id=clean_store, days=safe_days)
    top_products = get_top_products(store_id=clean_store, days=safe_days, limit=8)
    funnel = get_funnel_metrics(store_id=clean_store, days=safe_days)
    rules = get_association_rules(product_id=None, limit=12)
    rfm_segments = get_rfm_segments()
    hourly_and_options = get_hourly_and_options(store_id=clean_store, days=safe_days)

    return {
        "storeId": overview["storeId"],
        "storeName": overview["storeName"],
        "days": overview["days"],
        "kpi": overview["kpi"],
        "stores": overview["stores"],
        "dailyTrend": overview["dailyTrend"],
        "topProducts": top_products,
        "funnel": funnel,
        "associationRules": rules,
        "rfmSegments": rfm_segments,
        "hourlyAndOptions": hourly_and_options,
        "meta": overview["meta"],
    }
