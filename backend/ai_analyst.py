"""山野咖啡 · AI 经营分析师智能体服务（DeepSeek OpenAI 兼容接口 + 只读数仓 Function Calling）。

特点：
1. 复用 ai_beans.get_ai_config() 与零第三方依赖 urllib.request 调用 DeepSeek Chat Completions 接口；
2. 注册 6 个受控只读数仓工具（OpenAI Function Calling 标准 tools），所有业务数字严格溯源至 SQLite 数仓分析结果；
3. 内置智能问数工具调用循环（最多 2 轮、单轮最多 4 工具）、429/5xx 退避重试与关键词智能路由兜底降级机制，杜绝大模型幻觉编造数字；
4. 提供多轮智能问数 ask_analyst_ai() 与一键结构化《山野咖啡经营诊断周报》generate_analyst_report()。
"""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from datetime import datetime
from typing import Any

from fastapi import HTTPException

from . import ai_beans, analytics

MAX_HISTORY_MESSAGES = 10
MAX_MESSAGE_LENGTH = 1200
MAX_TOOL_ROUNDS = 2
MAX_TOOLS_PER_ROUND = 4
CHAT_TIMEOUT_SECONDS = 50
REPORT_TIMEOUT_SECONDS = 70
ROUND_INTERVAL_SECONDS = 0.25
TRANSIENT_HTTP_CODES = {429, 502, 503, 504}
PRIMARY_RETRY_DELAYS: tuple[float, ...] = (1.0, 2.5)
FALLBACK_RETRY_DELAYS: tuple[float, ...] = (1.5,)
ZHIPU_FALLBACK_MODELS: tuple[str, ...] = ("glm-4.5-flash", "glm-4-flash")

STORE_NAME_MAP: dict[str, str] = {
    "all": "全部门店",
    "tianmuli": "天目里店",
    "wukang": "武康路店",
    "yulin": "玉林店",
}

_STORE_ALIASES: dict[str, str] = {
    "all": "all",
    "全部": "all",
    "全部门店": "all",
    "全门店": "all",
    "所有门店": "all",
    "tianmuli": "tianmuli",
    "天目里": "tianmuli",
    "天目里店": "tianmuli",
    "杭州": "tianmuli",
    "杭州天目里": "tianmuli",
    "杭州天目里店": "tianmuli",
    "wukang": "wukang",
    "武康路": "wukang",
    "武康路店": "wukang",
    "上海": "wukang",
    "上海武康路": "wukang",
    "上海武康路店": "wukang",
    "yulin": "yulin",
    "玉林": "yulin",
    "玉林店": "yulin",
    "成都": "yulin",
    "成都玉林": "yulin",
    "成都玉林店": "yulin",
}

TOOL_LABELS: dict[str, str] = {
    "query_store_overview": "门店与整体经营概览",
    "query_top_products": "热销与营收商品排行",
    "query_association_rules": "Apriori 商品关联规则与套餐组合",
    "query_rfm_segments": "RFM 客户价值分群与流失预警",
    "query_conversion_funnel": "用户行为转化漏斗诊断",
    "query_hourly_and_options": "24小时高峰时段与客制化偏好",
}

ANALYST_TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "query_store_overview",
            "description": (
                "查询山野咖啡整体或指定门店在统计周期内的核心经营指标（总营收、订单数、客单价、总杯数、"
                "优惠码使用率、预约数、下单转化率、营收环比与订单环比）、三城门店横向对比及日趋势。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "store_id": {
                        "type": "string",
                        "enum": ["all", "tianmuli", "wukang", "yulin"],
                        "description": "门店ID：all=全部门店，tianmuli=杭州天目里店，wukang=上海武康路店，yulin=成都玉林店。",
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 90,
                        "description": "统计周期天数，例如 7、14、30、60。",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_top_products",
            "description": "查询指定门店和统计周期内销量与营收排行靠前的饮品及烘焙商品，返回销量、订单数、营收及营收占比。",
            "parameters": {
                "type": "object",
                "properties": {
                    "store_id": {
                        "type": "string",
                        "enum": ["all", "tianmuli", "wukang", "yulin"],
                        "description": "门店ID，默认使用当前筛选门店。",
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 90,
                        "description": "统计周期天数。",
                    },
                    "limit": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 20,
                        "description": "返回商品条数，默认 8。",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_association_rules",
            "description": (
                "查询基于同订单购物篮挖掘的 Apriori 商品关联规则（前件→后件、共现次数、支持度、置信度、提升度 Lift），"
                "用于套餐组合、连带销售与搭配推荐分析。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "product_id": {
                        "type": "string",
                        "description": "可选，指定商品ID以筛选相关规则；不传则返回全局最强关联规则。",
                    },
                    "limit": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 30,
                        "description": "返回规则数量，默认 12。",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_rfm_segments",
            "description": (
                "查询全量顾客的 RFM 5 类客户价值分群结果（重要价值、重要发展、重要挽留、潜力活跃、一般沉睡），"
                "包含人数、占比、贡献营收、均消费、均频次、最近消费距今天数及运营建议。"
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_conversion_funnel",
            "description": (
                "查询 4 步用户行为转化漏斗（浏览页面 → 查看商品 → 加入购物车 → 提交订单）的各环节会话数、"
                "事件数、环比转化率、累计转化率与整体转化率，用于定位核心流失环节。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "store_id": {
                        "type": "string",
                        "enum": ["all", "tianmuli", "wukang", "yulin"],
                        "description": "门店ID，默认使用当前筛选门店。",
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 90,
                        "description": "统计周期天数。",
                    },
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "query_hourly_and_options",
            "description": (
                "查询 24 小时订单与营收分布、分时段（早/午/下午茶/晚间）占比，以及顾客对冰度/温度、"
                "甜度、杯型、加料的客制化偏好，用于排班备货与时段营销。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "store_id": {
                        "type": "string",
                        "enum": ["all", "tianmuli", "wukang", "yulin"],
                        "description": "门店ID，默认使用当前筛选门店。",
                    },
                    "days": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 90,
                        "description": "统计周期天数。",
                    },
                },
                "required": [],
            },
        },
    },
]

_TOOL_ROUTING_KEYWORDS: dict[str, tuple[str, ...]] = {
    "query_top_products": (
        "商品",
        "热销",
        "畅销",
        "爆款",
        "销量",
        "排行",
        "榜单",
        "单品",
        "饮品",
        "烘焙",
        "甜点",
        "拿铁",
        "冷萃",
        "手冲",
        "美式",
        "抹茶",
        "巴斯克",
        "可颂",
        "主推",
        "卖得",
        "客单价",
        "毛利",
        "品类",
        "菜单",
    ),
    "query_association_rules": (
        "关联",
        "规则",
        "apriori",
        "套餐",
        "组合",
        "搭配",
        "一起买",
        "连带",
        "购物篮",
        "lift",
        "提升度",
        "置信度",
        "支持度",
        "捆绑",
        "推荐",
        "交叉销售",
        "配什么",
    ),
    "query_rfm_segments": (
        "rfm",
        "客户",
        "客群",
        "顾客",
        "会员",
        "复购",
        "流失",
        "挽留",
        "沉睡",
        "高价值",
        "重要价值",
        "重要发展",
        "潜力",
        "活跃",
        "分层",
        "分群",
        "老客",
        "新客",
        "唤醒",
        "留存",
    ),
    "query_conversion_funnel": (
        "漏斗",
        "转化",
        "转化率",
        "流失环节",
        "浏览",
        "查看商品",
        "看详情",
        "加购",
        "购物车",
        "下单",
        "提交订单",
        "跳出",
        "埋点",
        "路径",
        "成交",
        "弃单",
    ),
    "query_hourly_and_options": (
        "时段",
        "小时",
        "高峰",
        "早高峰",
        "午高峰",
        "下午茶",
        "晚间",
        "夜间",
        "几点",
        "排班",
        "备货",
        "冰度",
        "温度",
        "去冰",
        "少冰",
        "热饮",
        "冷饮",
        "甜度",
        "无糖",
        "微甜",
        "杯型",
        "大杯",
        "加料",
        "燕麦奶",
        "浓缩",
        "奶盖",
        "偏好",
        "口味",
        "客制化",
    ),
}

_BUSINESS_KEYWORDS: tuple[str, ...] = (
    "营收",
    "收入",
    "营业额",
    "订单",
    "单量",
    "门店",
    "店长",
    "天目里",
    "武康路",
    "玉林",
    "杭州",
    "上海",
    "成都",
    "客单价",
    "环比",
    "同比",
    "趋势",
    "增长",
    "下滑",
    "预约",
    "优惠",
    "优惠码",
    "sanwild10",
    "经营",
    "运营",
    "诊断",
    "周报",
    "总结",
    "分析",
    "对比",
    "建议",
    "优化",
    "策略",
    "方案",
    "最高",
    "最低",
    "最好",
    "最差",
    "原因",
    "为什么",
    "如何",
    "怎么",
    "多少",
    "哪些",
    "哪家",
    "哪个",
    "数据",
    "指标",
    "表现",
    "杯数",
    *(kw for kws in _TOOL_ROUTING_KEYWORDS.values() for kw in kws),
)

_SMALLTALK_EXACT: set[str] = {
    "你好",
    "您好",
    "hi",
    "hello",
    "hey",
    "在吗",
    "你是谁",
    "你叫什么",
    "你能做什么",
    "你可以做什么",
    "谢谢",
    "感谢",
    "再见",
    "拜拜",
}


class _ToolsUnsupportedError(Exception):
    """智谱接口不支持 tools 参数或返回 400 时触发的内部降级信号。"""


def _normalize_store_id(store_id: Any, fallback: str = "all") -> str:
    if not isinstance(store_id, str):
        return fallback
    cleaned = store_id.strip()
    if not cleaned:
        return fallback
    lowered = cleaned.lower()
    if lowered in _STORE_ALIASES:
        return _STORE_ALIASES[lowered]
    if cleaned in _STORE_ALIASES:
        return _STORE_ALIASES[cleaned]
    return fallback


def _normalize_days(days: Any, fallback: int = 30) -> int:
    if isinstance(days, bool):
        return fallback
    try:
        value = int(days)
    except (TypeError, ValueError):
        return fallback
    return max(1, min(90, value))


def _normalize_limit(limit: Any, default: int, max_value: int) -> int:
    if isinstance(limit, bool):
        return default
    try:
        value = int(limit)
    except (TypeError, ValueError):
        return default
    return max(1, min(max_value, value))


def _resolve_store_name(store_id: str, overview_data: dict[str, Any] | None = None) -> str:
    if overview_data and isinstance(overview_data.get("storeName"), str) and overview_data["storeName"].strip():
        return overview_data["storeName"].strip()
    return STORE_NAME_MAP.get(store_id, store_id)


def _to_percent(value: Any, assume_ratio: bool | None = None) -> float:
    """将比例值（0~1）或百分比值（0~100）统一为 0~100 浮点百分比用于摘要展示。"""
    try:
        num = float(value or 0)
    except (TypeError, ValueError):
        return 0.0
    if assume_ratio is True:
        return num * 100.0
    if assume_ratio is False:
        return num
    if 0.0 < abs(num) <= 1.0:
        return num * 100.0
    return num


def _parse_tool_arguments(raw_args: Any) -> dict[str, Any]:
    if isinstance(raw_args, dict):
        return raw_args
    if isinstance(raw_args, str):
        stripped = raw_args.strip()
        if not stripped:
            return {}
        try:
            parsed = json.loads(stripped)
            return parsed if isinstance(parsed, dict) else {}
        except json.JSONDecodeError:
            return {}
    return {}


def _execute_tool(
    tool_name: str,
    raw_args: dict[str, Any],
    default_store_id: str,
    default_days: int,
) -> tuple[dict[str, Any], Any, str]:
    """安全执行单个受控只读数仓工具，返回 (normalized_args, evidence_payload, summary)。"""
    if tool_name == "query_store_overview":
        sid = _normalize_store_id(raw_args.get("store_id"), default_store_id)
        days = _normalize_days(raw_args.get("days"), default_days)
        args = {"store_id": sid, "days": days}
        data = analytics.get_overview_metrics(store_id=sid, days=days) or {}

        kpi = data.get("kpi") or {}
        store_name = _resolve_store_name(sid, data)
        revenue = float(kpi.get("totalRevenue") or 0)
        orders = int(kpi.get("orderCount") or 0)
        aov = float(kpi.get("avgOrderValue") or 0)
        bookings = int(kpi.get("bookingCount") or 0)
        rev_chg = float(kpi.get("revenueChangePct") or 0)
        conv = _to_percent(kpi.get("conversionRate"))
        sign = "+" if rev_chg >= 0 else ""

        summary = (
            f"{store_name}近 {days} 天总营收 ¥{revenue:,.0f}（环比 {sign}{rev_chg:.1f}%），"
            f"订单 {orders} 笔，客单价 ¥{aov:.1f}，转化率 {conv:.1f}%，预约 {bookings} 笔"
        )
        return args, data, summary

    if tool_name == "query_top_products":
        sid = _normalize_store_id(raw_args.get("store_id"), default_store_id)
        days = _normalize_days(raw_args.get("days"), default_days)
        limit = _normalize_limit(raw_args.get("limit"), default=8, max_value=20)
        args = {"store_id": sid, "days": days, "limit": limit}
        items = analytics.get_top_products(store_id=sid, days=days, limit=limit) or []

        if items:
            top_names = "、".join(str(item.get("name") or "") for item in items[:3])
            first = items[0]
            first_rev = float(first.get("revenue") or 0)
            first_qty = int(first.get("qtySold") or 0)
            summary = (
                f"{_resolve_store_name(sid)}近 {days} 天热销 Top {len(items)}："
                f"前三为 {top_names}（榜首营收 ¥{first_rev:,.0f}，售出 {first_qty} 件）"
            )
        else:
            summary = f"{_resolve_store_name(sid)}近 {days} 天暂无商品销售记录"
        return args, items, summary

    if tool_name == "query_association_rules":
        raw_pid = raw_args.get("product_id")
        pid: str | None = None
        if isinstance(raw_pid, str):
            cleaned_pid = raw_pid.strip()
            if cleaned_pid and cleaned_pid.lower() not in ("all", "none", "null"):
                pid = cleaned_pid
        limit = _normalize_limit(raw_args.get("limit"), default=12, max_value=30)
        args: dict[str, Any] = {"limit": limit}
        if pid:
            args["product_id"] = pid
        rules = analytics.get_association_rules(product_id=pid, limit=limit) or []

        if rules:
            is_ratio = max(float(r.get("confidence") or 0) for r in rules) <= 1.0
            top_rule = rules[0]
            conf_pct = _to_percent(top_rule.get("confidence"), assume_ratio=is_ratio)
            lift = float(top_rule.get("lift") or 0)
            co_cnt = int(top_rule.get("coCount") or 0)
            summary = (
                f"挖掘到 {len(rules)} 条关联规则，最强组合「{top_rule.get('antecedentName')} → "
                f"{top_rule.get('consequentName')}」（共现 {co_cnt} 次，置信度 {conf_pct:.1f}%，Lift {lift:.2f}x）"
            )
        else:
            summary = "当前筛选条件下未命中显著商品关联规则"
        return args, rules, summary

    if tool_name == "query_rfm_segments":
        args = {}
        segments = analytics.get_rfm_segments() or []
        if segments:
            total_customers = sum(int(seg.get("customerCount") or 0) for seg in segments)
            val_seg = next((s for s in segments if s.get("segmentKey") == "important_value"), None)
            retain_seg = next((s for s in segments if s.get("segmentKey") == "important_retain"), None)
            val_cnt = int((val_seg or {}).get("customerCount") or 0)
            retain_cnt = int((retain_seg or {}).get("customerCount") or 0)
            summary = (
                f"覆盖 {total_customers} 位顾客分为 {len(segments)} 类客群："
                f"重要价值 {val_cnt} 人，重要挽留预警 {retain_cnt} 人"
            )
        else:
            summary = "暂无 RFM 客户分群数据"
        return args, segments, summary

    if tool_name == "query_conversion_funnel":
        sid = _normalize_store_id(raw_args.get("store_id"), default_store_id)
        days = _normalize_days(raw_args.get("days"), default_days)
        args = {"store_id": sid, "days": days}
        funnel = analytics.get_funnel_metrics(store_id=sid, days=days) or {}
        steps = funnel.get("steps") or []

        if steps:
            first_start = float(steps[0].get("conversionFromStart") or 0)
            is_ratio = 0.0 < first_start <= 1.0
            overall = _to_percent(funnel.get("overallConversion"), assume_ratio=is_ratio)
            first_sessions = int(steps[0].get("sessions") or 0)
            last_sessions = int(steps[-1].get("sessions") or 0)

            worst_label = "—"
            if len(steps) > 1:
                worst_step = min(
                    steps[1:],
                    key=lambda s: _to_percent(s.get("conversionFromPrev"), assume_ratio=is_ratio),
                )
                worst_rate = _to_percent(worst_step.get("conversionFromPrev"), assume_ratio=is_ratio)
                worst_label = f"{worst_step.get('label')}（环节留存 {worst_rate:.1f}%）"

            summary = (
                f"{_resolve_store_name(sid)}近 {days} 天漏斗整体转化率 {overall:.1f}%"
                f"（浏览 {first_sessions} → 下单 {last_sessions}），最大流失环节：{worst_label}"
            )
        else:
            summary = f"{_resolve_store_name(sid)}近 {days} 天暂无漏斗行为数据"
        return args, funnel, summary

    if tool_name == "query_hourly_and_options":
        sid = _normalize_store_id(raw_args.get("store_id"), default_store_id)
        days = _normalize_days(raw_args.get("days"), default_days)
        args = {"store_id": sid, "days": days}
        data = analytics.get_hourly_and_options(store_id=sid, days=days) or {}

        peak_hours = data.get("peakHours") or []
        dayparts = data.get("dayparts") or []
        peak_text = "—"
        if peak_hours:
            top_hour = max(peak_hours, key=lambda item: int(item.get("orders") or 0))
            raw_hour = top_hour.get("hour")
            if isinstance(raw_hour, str) and ":" in raw_hour:
                hour_label = raw_hour.strip()
            else:
                try:
                    hour_label = f"{int(raw_hour or 0):02d}:00"
                except (TypeError, ValueError):
                    hour_label = str(raw_hour or "—")
            peak_text = f"{hour_label}（{int(top_hour.get('orders') or 0)} 单）"

        daypart_text = "—"
        if dayparts:
            share_sum = sum(float(item.get("share") or 0) for item in dayparts)
            is_ratio = 0.0 < share_sum <= 1.5
            top_dp = max(dayparts, key=lambda item: int(item.get("orders") or 0))
            dp_share = _to_percent(top_dp.get("share"), assume_ratio=is_ratio)
            daypart_text = f"{top_dp.get('label')}（占 {dp_share:.1f}%）"

        summary = (
            f"{_resolve_store_name(sid)}近 {days} 天峰值小时 {peak_text}，"
            f"核心时段 {daypart_text}，含温度/甜度/杯型/加料偏好统计"
        )
        return args, data, summary

    raise ValueError(f"未注册的只读数仓工具：{tool_name}")


def _compact_tool_payload_for_llm(tool_name: str, data: Any) -> Any:
    """精简传给大模型的工具返回载荷，保留全部关键数值并去除无关图片路径等冗余字段。"""
    if tool_name == "query_store_overview" and isinstance(data, dict):
        trend = data.get("dailyTrend") or []
        compact_trend = trend[-21:] if len(trend) > 21 else trend
        return {
            "storeId": data.get("storeId"),
            "storeName": data.get("storeName"),
            "days": data.get("days"),
            "kpi": data.get("kpi"),
            "stores": data.get("stores"),
            "recentDailyTrend": compact_trend,
            "meta": data.get("meta"),
        }

    if tool_name == "query_top_products" and isinstance(data, list):
        return [
            {
                "productId": item.get("productId"),
                "name": item.get("name"),
                "category": item.get("category"),
                "price": item.get("price"),
                "qtySold": item.get("qtySold"),
                "orderCount": item.get("orderCount"),
                "revenue": item.get("revenue"),
                "revenueShare": item.get("revenueShare"),
            }
            for item in data
        ]

    return data


def _needs_warehouse_data(question: str) -> bool:
    """判断用户提问是否涉及经营/业务/数仓分析，决定是否触发兜底工具路由。"""
    cleaned = question.strip().lower()
    if not cleaned:
        return False
    stripped_punct = cleaned.strip("？?！!。.,， ")
    if stripped_punct in _SMALLTALK_EXACT:
        return False
    if any(keyword in cleaned for keyword in _BUSINESS_KEYWORDS):
        return True
    # 非纯寒暄且有一定长度的问题，默认拉取真实数仓数据防幻觉
    return len(stripped_punct) >= 6


def _select_fallback_tools(question: str, store_id: str, days: int) -> list[tuple[str, dict[str, Any]]]:
    """根据问题关键词智能路由 2–3 个最相关数仓工具（始终包含 query_store_overview）。"""
    lowered = question.lower()
    selected: list[tuple[str, dict[str, Any]]] = [
        ("query_store_overview", {"store_id": store_id, "days": days}),
    ]

    scores: list[tuple[int, str]] = []
    for tool_name, keywords in _TOOL_ROUTING_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in lowered)
        if score > 0:
            scores.append((score, tool_name))

    scores.sort(key=lambda item: item[0], reverse=True)
    chosen_names = [name for _, name in scores[:2]]

    if not chosen_names:
        chosen_names = ["query_top_products", "query_conversion_funnel"]

    for name in chosen_names:
        if name == "query_top_products":
            selected.append((name, {"store_id": store_id, "days": days, "limit": 8}))
        elif name == "query_association_rules":
            selected.append((name, {"limit": 10}))
        elif name == "query_rfm_segments":
            selected.append((name, {}))
        elif name == "query_conversion_funnel":
            selected.append((name, {"store_id": store_id, "days": days}))
        elif name == "query_hourly_and_options":
            selected.append((name, {"store_id": store_id, "days": days}))

    return selected[:3]


def _merge_usage(acc: dict[str, int] | None, new_usage: Any) -> dict[str, int] | None:
    if not isinstance(new_usage, dict):
        return acc
    result = dict(acc or {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    for key in ("prompt_tokens", "completion_tokens", "total_tokens"):
        val = new_usage.get(key)
        if isinstance(val, int):
            result[key] = result.get(key, 0) + val
    return result


def _extract_reply_text(response_data: dict[str, Any]) -> str:
    choices = response_data.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    content = (message.get("content") or "").strip()
    if content:
        return content
    return (message.get("reasoning_content") or "").strip()


def _extract_choice_message(response_data: dict[str, Any]) -> dict[str, Any]:
    choices = response_data.get("choices") or []
    if not choices:
        return {}
    message = choices[0].get("message")
    return message if isinstance(message, dict) else {}


def _supports_thinking_param(model_name: str) -> bool:
    """仅 GLM-4.7 / GLM-4.5 系列传递 thinking disabled，避免旧模型 400 报错。"""
    lowered = (model_name or "").strip().lower()
    return lowered.startswith("glm-4.7") or lowered.startswith("glm-4.5")


def _build_model_candidates(primary_model: str) -> list[str]:
    """构建主模型与可选降级链（DeepSeek 直接使用配置模型；GLM 系列保留 flash 降级链）。"""
    cleaned_primary = (primary_model or "deepseek-chat").strip() or "deepseek-chat"
    if not cleaned_primary.lower().startswith("glm-"):
        return [cleaned_primary]
    candidates: list[str] = []
    seen: set[str] = set()
    for name in (cleaned_primary, *ZHIPU_FALLBACK_MODELS):
        cleaned = (name or "").strip()
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            candidates.append(cleaned)
    return candidates or [cleaned_primary]


def _call_zhipu_chat(
    config: dict[str, Any],
    messages: list[dict[str, Any]],
    *,
    tools: list[dict[str, Any]] | None = None,
    tool_choice: str | None = None,
    temperature: float = 0.35,
    max_tokens: int = 1536,
    timeout: int = CHAT_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """零依赖调用 DeepSeek / OpenAI 兼容 Chat Completions 接口（含 429/5xx 退避重试）。"""
    provider = str(config.get("provider") or "DeepSeek")
    candidates = _build_model_candidates(str(config.get("model") or "deepseek-chat"))
    last_http_exc: HTTPException | None = None

    for idx, candidate_model in enumerate(candidates):
        retry_delays = PRIMARY_RETRY_DELAYS if idx == 0 else FALLBACK_RETRY_DELAYS
        max_attempts = 1 + len(retry_delays)

        for attempt in range(max_attempts):
            request_body: dict[str, Any] = {
                "model": candidate_model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
                "stream": False,
            }
            if _supports_thinking_param(candidate_model):
                request_body["thinking"] = {"type": "disabled"}
            if tools:
                request_body["tools"] = tools
                request_body["tool_choice"] = tool_choice or "auto"

            req = urllib.request.Request(
                url=config["api_url"],
                data=json.dumps(request_body, ensure_ascii=False).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {config['api_key']}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                method="POST",
            )

            try:
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw = resp.read().decode("utf-8")
                    data = json.loads(raw)
                    if isinstance(data, dict) and not data.get("model"):
                        data["model"] = candidate_model
                    return data
            except urllib.error.HTTPError as exc:
                err_text = exc.read().decode("utf-8", errors="ignore")
                err_msg = ""
                try:
                    err_json = json.loads(err_text)
                    err_msg = (err_json.get("error") or {}).get("message") or err_json.get("message") or ""
                except Exception:
                    err_msg = err_text[:200]

                if exc.code == 400 and tools:
                    raise _ToolsUnsupportedError(err_msg or "tools_unsupported") from exc
                if exc.code == 401:
                    raise HTTPException(
                        status_code=502,
                        detail=f"{provider} API Key 无效或已过期，请检查 backend/.env",
                    ) from exc
                if exc.code == 402:
                    raise HTTPException(
                        status_code=502,
                        detail=f"{provider} 账户余额不足，请充值后重试",
                    ) from exc

                if exc.code in TRANSIENT_HTTP_CODES:
                    if exc.code == 429:
                        last_http_exc = HTTPException(
                            status_code=429,
                            detail="当前分析请求过于频繁，请稍等几秒再试",
                        )
                    else:
                        last_http_exc = HTTPException(
                            status_code=502,
                            detail=f"{provider} 模型接口返回异常（{exc.code}）：{err_msg or '请稍后重试'}",
                        )
                    if attempt < len(retry_delays):
                        time.sleep(retry_delays[attempt])
                        continue
                    break

                if idx > 0 and exc.code in (400, 404):
                    last_http_exc = last_http_exc or HTTPException(
                        status_code=502,
                        detail=f"{provider} 模型接口返回异常（{exc.code}）：{err_msg or '请稍后重试'}",
                    )
                    break

                raise HTTPException(
                    status_code=502,
                    detail=f"{provider} 模型接口返回异常（{exc.code}）：{err_msg or '请稍后重试'}",
                ) from exc
            except TimeoutError as exc:
                last_http_exc = HTTPException(
                    status_code=504,
                    detail="AI 经营分析响应超时，请稍后再试",
                )
                if attempt < len(retry_delays):
                    time.sleep(retry_delays[attempt])
                    continue
                break
            except urllib.error.URLError as exc:
                if isinstance(exc.reason, TimeoutError):
                    last_http_exc = HTTPException(
                        status_code=504,
                        detail="AI 经营分析响应超时，请稍后再试",
                    )
                    if attempt < len(retry_delays):
                        time.sleep(retry_delays[attempt])
                        continue
                    break
                raise HTTPException(
                    status_code=502,
                    detail=f"无法连接到 {provider} API，请检查本机网络状态",
                ) from exc
            except json.JSONDecodeError as exc:
                raise HTTPException(
                    status_code=502,
                    detail=f"{provider} 接口返回格式异常，请稍后重试",
                ) from exc

    if last_http_exc is not None:
        raise last_http_exc
    raise HTTPException(status_code=502, detail=f"{provider} 模型接口暂不可用，请稍后重试")


def build_analyst_system_prompt(store_id: str, store_name: str, days: int) -> str:
    """构建 AI 经营分析师严格反幻觉 System Prompt。"""
    return f"""你是「山野咖啡（SAN WILD COFFEE）」的首席大数据经营分析师（AI 经营分析师），直接服务于门店店长与品牌运营团队。

【当前分析上下文】
- 当前筛选门店：{store_name}（store_id="{store_id}"）
- 当前统计周期：近 {days} 天
- 品牌门店分布：杭州天目里店（tianmuli）、上海武康路店（wukang）、成都玉林店（yulin）
- 常用营销权益：优惠码 SANWILD10（全单 9 折，最高减 ¥30）

【零幻觉铁律（必须严格遵守）】
1. 只能引用只读数仓工具返回的真实数值（营收、订单数、客单价、环比、销量、转化率、Apriori 置信度/Lift、RFM 分群人数与均消费、时段与口味占比等）；严禁编造、估算或篡改任何未在工具结果中出现的数字。
2. 凡涉及经营指标、商品排行、门店对比、关联套餐、RFM 客群、转化漏斗、时段/偏好的提问，必须先调用对应的只读数仓工具查数，再基于真实事实作答；可一次并行调用多个相关工具。
3. 若某项指标在工具结果中未提供或样本为空，请如实说明“当前数仓未返回该项数据”，切勿猜测填补。
4. 数值单位口径提示：工具 JSON 中 `conversionRate`、`couponRate`、`revenueShare`、`support`、`confidence`、`customerShare`、`share`、`conversionFromPrev`、`conversionFromStart`、`overallConversion` 为 0~1 小数比例（如 `0.3208` 表示 **32.1%**），而 `revenueChangePct` / `orderChangePct` 已是百分比数值（如 `8.7` 表示 **+8.7%**），输出中文结论时请统一换算为清晰百分比。

【输出规范】
1. 全程使用简洁、专业、店长可直接落地的中文表达。
2. 回答结构清晰分点，推荐按以下三部分组织：
   ### 核心结论
   （1–2 句直击要点的判断）
   ### 数据依据
   （用列表列出支撑结论的关键真实指标，关键数字用 **加粗** 标出）
   ### 可落地运营建议
   （给出 2–4 条可执行动作，明确“针对谁/哪个门店/哪个时段做什么、预期带动什么指标”）
3. 允许使用 `###` 标题、`**加粗**`、`-` 或 `1.` 列表，不要输出原始 JSON、代码块或冗长宽表格。
4. 若用户提出与咖啡门店经营完全无关的问题，请礼貌说明自己的经营分析职责并引导回门店数据洞察话题。
"""


def _format_evidence_block(
    tool_trace: list[dict[str, Any]],
    evidence: dict[str, Any],
) -> str:
    """将已执行的数仓工具结果格式化为紧凑 JSON 事实块，供模型基于事实生成结论。"""
    sections: list[str] = []
    seen: set[str] = set()
    for step in tool_trace:
        tool_name = step["tool"]
        if tool_name in seen:
            continue
        seen.add(tool_name)
        compact = _compact_tool_payload_for_llm(tool_name, evidence.get(tool_name))
        payload_text = json.dumps(compact, ensure_ascii=False, separators=(",", ":"))
        sections.append(
            f"【工具：{tool_name}（{step['label']}）｜参数：{json.dumps(step['args'], ensure_ascii=False)}】\n"
            f"摘要：{step['summary']}\n"
            f"数据：{payload_text}"
        )
    return "\n\n".join(sections)


def _run_tool_and_record(
    tool_name: str,
    raw_args: dict[str, Any],
    default_store_id: str,
    default_days: int,
    tool_trace: list[dict[str, Any]],
    evidence: dict[str, Any],
    cache: dict[tuple[str, str], tuple[dict[str, Any], Any, str]],
) -> tuple[dict[str, Any], Any, str]:
    """执行只读数仓工具并记录到 toolTrace 与 evidence（同参去重复用）。"""
    label = TOOL_LABELS.get(tool_name, tool_name)
    norm_args, data, summary = _execute_tool(tool_name, raw_args, default_store_id, default_days)
    cache_key = (tool_name, json.dumps(norm_args, sort_keys=True, ensure_ascii=False))
    if cache_key not in cache:
        cache[cache_key] = (norm_args, data, summary)
        tool_trace.append(
            {
                "tool": tool_name,
                "label": label,
                "args": norm_args,
                "summary": summary,
            }
        )
    evidence[tool_name] = data
    return norm_args, data, summary


def ask_analyst_ai(
    messages: list[dict[str, str]],
    store_id: str = "all",
    days: int = 30,
) -> dict[str, Any]:
    """AI 经营分析师多轮智能问数接口（Function Calling + 关键词路由兜底）。"""
    config = ai_beans.get_ai_config()
    if not config["configured"]:
        raise HTTPException(
            status_code=503,
            detail="尚未配置 DeepSeek API Key，请打开 backend/.env 填入你的 DEEPSEEK_API_KEY 后重试",
        )

    cleaned_messages: list[dict[str, str]] = []
    for msg in messages[-MAX_HISTORY_MESSAGES:]:
        if not isinstance(msg, dict):
            continue
        role = msg.get("role")
        content = (msg.get("content") or "").strip()
        if role not in ("user", "assistant") or not content:
            continue
        cleaned_messages.append({"role": role, "content": content[:MAX_MESSAGE_LENGTH]})

    if not cleaned_messages or cleaned_messages[-1]["role"] != "user":
        raise HTTPException(status_code=400, detail="请先输入你想咨询的经营分析问题")

    norm_store_id = _normalize_store_id(store_id, "all")
    norm_days = _normalize_days(days, 30)
    store_name = _resolve_store_name(norm_store_id)
    latest_question = cleaned_messages[-1]["content"]

    system_prompt = build_analyst_system_prompt(norm_store_id, store_name, norm_days)
    convo: list[dict[str, Any]] = [
        {"role": "system", "content": system_prompt},
        *cleaned_messages,
    ]

    tool_trace: list[dict[str, Any]] = []
    evidence: dict[str, Any] = {}
    exec_cache: dict[tuple[str, str], tuple[dict[str, Any], Any, str]] = {}
    total_usage: dict[str, int] | None = None
    used_model = config["model"]
    reply_text = ""
    tools_unsupported = False

    # 1. 首轮及最多 2 轮受控 Function Calling 循环
    for round_idx in range(MAX_TOOL_ROUNDS):
        if round_idx > 0 and ROUND_INTERVAL_SECONDS > 0:
            time.sleep(ROUND_INTERVAL_SECONDS)
        try:
            response = _call_zhipu_chat(
                config,
                convo,
                tools=ANALYST_TOOLS,
                tool_choice="auto",
                temperature=0.3,
                max_tokens=1536,
                timeout=CHAT_TIMEOUT_SECONDS,
            )
        except _ToolsUnsupportedError:
            tools_unsupported = True
            break

        used_model = response.get("model") or used_model
        total_usage = _merge_usage(total_usage, response.get("usage"))
        assistant_msg = _extract_choice_message(response)
        raw_tool_calls = assistant_msg.get("tool_calls") or []

        if not raw_tool_calls:
            reply_text = _extract_reply_text(response)
            break

        limited_calls = raw_tool_calls[:MAX_TOOLS_PER_ROUND]
        convo.append(
            {
                "role": "assistant",
                "content": assistant_msg.get("content") or "",
                "tool_calls": limited_calls,
            }
        )

        for call_idx, call in enumerate(limited_calls):
            call_id = str(call.get("id") or f"call_{round_idx}_{call_idx}")
            fn_obj = call.get("function") or {}
            fn_name = str(fn_obj.get("name") or "").strip()
            fn_args = _parse_tool_arguments(fn_obj.get("arguments"))

            if fn_name not in TOOL_LABELS:
                tool_output = json.dumps(
                    {"error": f"不支持的工具：{fn_name}，请仅调用已注册的 6 个只读数仓工具"},
                    ensure_ascii=False,
                )
            else:
                try:
                    _, raw_data, _ = _run_tool_and_record(
                        fn_name,
                        fn_args,
                        norm_store_id,
                        norm_days,
                        tool_trace,
                        evidence,
                        exec_cache,
                    )
                    compact_data = _compact_tool_payload_for_llm(fn_name, raw_data)
                    tool_output = json.dumps(compact_data, ensure_ascii=False, separators=(",", ":"))
                except Exception as exc:
                    tool_output = json.dumps(
                        {"error": f"工具执行失败：{exc}"},
                        ensure_ascii=False,
                    )

            convo.append(
                {
                    "role": "tool",
                    "tool_call_id": call_id,
                    "name": fn_name,
                    "content": tool_output,
                }
            )

    # 若完成最多 2 轮工具调用后仍需最终文本结论，则关闭 tools 发起最终总结请求
    if not tools_unsupported and tool_trace and not reply_text:
        if ROUND_INTERVAL_SECONDS > 0:
            time.sleep(ROUND_INTERVAL_SECONDS)
        final_response = _call_zhipu_chat(
            config,
            convo,
            tools=None,
            temperature=0.35,
            max_tokens=1536,
            timeout=CHAT_TIMEOUT_SECONDS,
        )
        used_model = final_response.get("model") or used_model
        total_usage = _merge_usage(total_usage, final_response.get("usage"))
        reply_text = _extract_reply_text(final_response)

    # 2. 兜底降级机制：接口不支持 tools 报错（400）或模型未调用任何工具但问题涉及业务指标
    if (tools_unsupported or not tool_trace) and _needs_warehouse_data(latest_question):
        routed_tools = _select_fallback_tools(latest_question, norm_store_id, norm_days)
        for fn_name, fn_args in routed_tools:
            _run_tool_and_record(
                fn_name,
                fn_args,
                norm_store_id,
                norm_days,
                tool_trace,
                evidence,
                exec_cache,
            )

        evidence_block = _format_evidence_block(tool_trace, evidence)
        grounded_system = (
            f"{system_prompt}\n\n"
            "【已实时拉取的只读数仓真实数据（严禁偏离以下数字）】\n"
            f"{evidence_block}\n\n"
            "请严格依据以上真实数仓数据回答用户最新问题，按「核心结论 / 数据依据 / 可落地运营建议」输出。"
        )
        grounded_messages: list[dict[str, Any]] = [
            {"role": "system", "content": grounded_system},
            *cleaned_messages,
        ]
        fallback_response = _call_zhipu_chat(
            config,
            grounded_messages,
            tools=None,
            temperature=0.35,
            max_tokens=1536,
            timeout=CHAT_TIMEOUT_SECONDS,
        )
        used_model = fallback_response.get("model") or used_model
        total_usage = _merge_usage(total_usage, fallback_response.get("usage"))
        reply_text = _extract_reply_text(fallback_response)
    elif tools_unsupported and not reply_text:
        # 纯寒暄场景下若首轮因 tools 400 中断，补一次无 tools 的直接回复
        plain_response = _call_zhipu_chat(
            config,
            convo,
            tools=None,
            temperature=0.5,
            max_tokens=512,
            timeout=CHAT_TIMEOUT_SECONDS,
        )
        used_model = plain_response.get("model") or used_model
        total_usage = _merge_usage(total_usage, plain_response.get("usage"))
        reply_text = _extract_reply_text(plain_response)

    if not reply_text:
        raise HTTPException(status_code=502, detail="AI 经营分析师未返回有效内容，请换个方式再问一次")

    overview_evidence = evidence.get("query_store_overview")
    resolved_store_name = _resolve_store_name(
        norm_store_id,
        overview_evidence if isinstance(overview_evidence, dict) else None,
    )

    return {
        "reply": reply_text,
        "model": used_model,
        "storeId": norm_store_id,
        "storeName": resolved_store_name,
        "days": norm_days,
        "toolTrace": tool_trace,
        "evidence": evidence,
        "usage": total_usage,
    }


def generate_analyst_report(
    store_id: str = "all",
    days: int = 30,
) -> dict[str, Any]:
    """一键拉齐全部 6 项只读数仓工具并生成结构化《山野咖啡经营诊断周报》。"""
    config = ai_beans.get_ai_config()
    if not config["configured"]:
        raise HTTPException(
            status_code=503,
            detail="尚未配置 DeepSeek API Key，请打开 backend/.env 填入你的 DEEPSEEK_API_KEY 后重试",
        )

    norm_store_id = _normalize_store_id(store_id, "all")
    norm_days = _normalize_days(days, 30)

    tool_trace: list[dict[str, Any]] = []
    evidence: dict[str, Any] = {}
    exec_cache: dict[tuple[str, str], tuple[dict[str, Any], Any, str]] = {}

    full_plan: list[tuple[str, dict[str, Any]]] = [
        ("query_store_overview", {"store_id": norm_store_id, "days": norm_days}),
        ("query_top_products", {"store_id": norm_store_id, "days": norm_days, "limit": 8}),
        ("query_association_rules", {"limit": 10}),
        ("query_rfm_segments", {}),
        ("query_conversion_funnel", {"store_id": norm_store_id, "days": norm_days}),
        ("query_hourly_and_options", {"store_id": norm_store_id, "days": norm_days}),
    ]

    for fn_name, fn_args in full_plan:
        _run_tool_and_record(
            fn_name,
            fn_args,
            norm_store_id,
            norm_days,
            tool_trace,
            evidence,
            exec_cache,
        )

    overview_data = evidence.get("query_store_overview")
    store_name = _resolve_store_name(
        norm_store_id,
        overview_data if isinstance(overview_data, dict) else None,
    )
    evidence_block = _format_evidence_block(tool_trace, evidence)

    report_system_prompt = f"""你是「山野咖啡（SAN WILD COFFEE）」首席数据经营分析师，正在为管理层与店长撰写正式的《山野咖啡经营诊断周报》。

【零幻觉铁律】
1. 报告中出现的每一项营收、订单量、客单价、环比、转化率、Apriori 规则（共现/置信度/Lift）、RFM 客群人数与消费额、时段与口味占比，必须 100% 严格来自下方提供的 6 项只读数仓真实数据；绝不可杜撰或臆测任何数字。
2. 数值口径：数据中的 `conversionRate`、`couponRate`、`revenueShare`、`support`、`confidence`、`customerShare`、`share`、`conversionFromPrev`、`conversionFromStart`、`overallConversion` 为 0~1 小数比例（如 `0.3208` = **32.1%**），`revenueChangePct` / `orderChangePct` 已是百分比数值（如 `8.7` = **+8.7%**），请在报告中全部换算为直观百分比。
3. 风格精炼、专业、结果导向，兼顾洞察深度与门店一线可执行性。

【排版要求】
- 使用规范 Markdown：`##` 主标题、`###` 小节标题、`**加粗**` 关键指标与行动项、`-` / `1.` 清晰列表；不要输出代码块、原始 JSON 或复杂宽表格。
- 严格按照以下 5 大章节结构输出：
  ## 山野咖啡经营诊断周报（{store_name} · 近 {norm_days} 天）
  ### 1. 核心经营盘点
  ### 2. 门店与时段表现
  ### 3. 转化漏斗诊断
  ### 4. 商品关联与套餐建议
  ### 5. RFM 客群精准运营动作
- 每个章节先给核心结论与真实数据依据，再落 2–3 条可执行门店运营动作（具体到商品/套餐、时段、客群触达与优惠码 SANWILD10 运用）。
"""

    report_user_prompt = (
        f"以下是系统刚刚从 SQLite 离线数仓实时提取的全部 6 项只读分析结果"
        f"（范围：{store_name}，周期：近 {norm_days} 天）。请严格基于这些数据撰写完整诊断周报：\n\n"
        f"{evidence_block}"
    )

    response = _call_zhipu_chat(
        config,
        [
            {"role": "system", "content": report_system_prompt},
            {"role": "user", "content": report_user_prompt},
        ],
        tools=None,
        temperature=0.35,
        max_tokens=2048,
        timeout=REPORT_TIMEOUT_SECONDS,
    )

    report_text = _extract_reply_text(response)
    if not report_text:
        raise HTTPException(status_code=502, detail="AI 未生成有效的经营诊断周报，请稍后重试")

    return {
        "report": report_text,
        "model": response.get("model") or config["model"],
        "storeId": norm_store_id,
        "storeName": store_name,
        "days": norm_days,
        "generatedAt": datetime.now().astimezone().isoformat(timespec="seconds"),
        "toolTrace": tool_trace,
        "evidence": evidence,
        "usage": response.get("usage"),
    }
