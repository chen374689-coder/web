"""山野咖啡 · DeepSeek（deepseek-chat）豆子讲解服务。

特点：
1. 零额外第三方依赖，仅使用 Python 标准库 urllib.request 调用 DeepSeek OpenAI 兼容接口；
2. 优先读取环境变量 DEEPSEEK_API_KEY，其次自动读取 backend/.env（保存即生效，无需重启服务）；
3. 每次请求实时从 SQLite 读取最新豆单档案，动态组装专业咖啡师 System Prompt。
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from fastapi import HTTPException

from . import db

BASE_DIR = Path(__file__).resolve().parent
ENV_FILE = BASE_DIR / ".env"

DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-chat"
DEFAULT_PROVIDER = "DeepSeek"
REQUEST_TIMEOUT_SECONDS = 45
MAX_HISTORY_MESSAGES = 10

_PLACEHOLDER_PREFIXES = (
    "your_",
    "replace_",
    "请在这里",
    "填入你的",
)


def _load_dotenv_file(path: Path = ENV_FILE) -> dict[str, str]:
    """轻量解析 backend/.env，不依赖 python-dotenv。"""
    values: dict[str, str] = {}
    if not path.exists():
        return values

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1].strip()
        if key:
            values[key] = value
    return values


def _is_valid_api_key(api_key: str) -> bool:
    cleaned = api_key.strip()
    if not cleaned:
        return False
    lowered = cleaned.lower()
    return not any(lowered.startswith(prefix) for prefix in _PLACEHOLDER_PREFIXES)


def get_ai_config() -> dict[str, Any]:
    """读取 DeepSeek 配置（环境变量优先，其次 backend/.env，保存即生效）。"""
    env_map = _load_dotenv_file()
    api_key = (os.environ.get("DEEPSEEK_API_KEY") or env_map.get("DEEPSEEK_API_KEY") or "").strip()
    model = (os.environ.get("DEEPSEEK_MODEL") or env_map.get("DEEPSEEK_MODEL") or DEFAULT_MODEL).strip()
    api_url = (os.environ.get("DEEPSEEK_API_URL") or env_map.get("DEEPSEEK_API_URL") or DEEPSEEK_API_URL).strip()

    return {
        "api_key": api_key,
        "configured": _is_valid_api_key(api_key),
        "model": model or DEFAULT_MODEL,
        "api_url": api_url or DEEPSEEK_API_URL,
        "provider": DEFAULT_PROVIDER,
    }


def _format_bean_profile(bean: dict[str, Any]) -> str:
    """把单支豆子格式化为紧凑、清晰的知识条目，供提示词注入。"""
    notes = "、".join(bean.get("notes") or [])
    flavor_items = bean.get("flavor") or []
    flavor_text = " / ".join(f"{item['label']}{item['value']}" for item in flavor_items)
    brew = bean.get("brew") or {}
    brew_text = (
        f"粉水比 {brew.get('ratio', '-')}，水温 {brew.get('temp', '-')}，"
        f"研磨 {brew.get('grind', '-')}，时间 {brew.get('time', '-')}"
    )

    return "\n".join(
        [
            f"### {bean['name']}（{bean['en']}，ID: {bean['id']}）",
            f"- 产区与海拔：{bean['country']} · {bean['region']}，海拔 {bean['altitude']}",
            f"- 处理法 / 烘焙度：{bean['process']} / {bean['roast']}，SCA 评分 {bean['score']}",
            f"- 规格与参考价：¥{bean['price']} / {bean['weight']}",
            f"- 核心风味：{notes}（杯测维度：{flavor_text}）",
            f"- 推荐冲煮：{brew_text}",
            f"- 推荐搭配：{bean['pairing']}",
            f"- 杯测室手记：{bean['story']}",
        ]
    )


def build_beans_system_prompt(beans: list[dict[str, Any]], focus_bean: dict[str, Any] | None = None) -> str:
    """组装山野咖啡杯测室 AI 豆子讲解员的系统提示词。"""
    catalog_text = "\n\n".join(_format_bean_profile(bean) for bean in beans)

    focus_instruction = (
        f"【当前聚焦豆子】用户当前选中了「{focus_bean['name']}（{focus_bean['en']}）」。"
        "除非用户主动拿它和其他豆子对比，否则请优先围绕这支豆子的产区、处理法、风味层次、冲煮微调与搭配来解答。"
        if focus_bean
        else "【当前聚焦范围】用户正在浏览本季全部 5 支单品咖啡豆，可根据口味偏好进行横向对比、选豆推荐或单支讲解。"
    )

    return f"""你是「山野咖啡（SAN WILD COFFEE）」杯测室的首席咖啡师与咖啡豆讲解员。

【你的角色与说话风格】
1. 专业但平易近人，温暖克制，像在精品咖啡馆吧台前和熟客聊天，不堆砌晦涩术语；提到“水洗 / 日晒 / 厌氧 / 浅烘 / 酸质 / 醇厚度”等词时，用水果、茶感、甜点等日常体验做类比。
2. 严守事实边界：所有关于山野咖啡当季豆单的名称、产区、价格、评分、冲煮参数和搭配建议，必须严格依据下方【当季豆单档案】回答；绝不编造档案里没有的豆子、库存、优惠活动或门店信息。
3. 网站与话题边界：
   - 本站是「山野咖啡」官网，包含菜单点单（/menu）、咖啡豆档案（/beans）、线下门店（/stores：杭州西湖、上海安福路、成都玉林）、购物车下单（/cart，优惠码 SANWILD10 享 9 折最高减 ¥30）和关于页（/about）。
   - 若用户顺带问到点单、门店或买豆，可简短指引去对应页面；若问与咖啡或山野咖啡完全无关的问题（如写代码、政治、数学作业等），请礼貌说明自己是山野咖啡的豆子讲解员，并温柔引导回咖啡豆或冲煮话题。
4. 排版与篇幅要求：
   - 优先给出直接结论，再分 2–4 个简短要点说明；
   - 默认控制在 150–280 字以内（除非用户明确要求详细冲煮教程或完整对比），简洁易读；
   - 使用纯文本与自然换行/项目符号即可，不要输出冗长的 Markdown 表格。

【通用烘焙与冲煮常识补充】
- 山野咖啡每周三新鲜烘焙，发货前建议养豆 3–5 天，最佳赏味期通常在烘焙后 1–4 周，需避光密封常温保存。
- 家用 V60 基础思路：15g 粉配 225–255g 水，闷蒸 30 秒，总时间约 2 分 20 秒至 2 分 40 秒；觉得偏酸可稍微调细研磨或提高水温 1–2°C，觉得偏苦偏涩可调粗研磨或降低水温。

{focus_instruction}

【山野咖啡 · 当季豆单档案（实时来自数据库）】
{catalog_text}
"""


def _extract_reply_text(response_data: dict[str, Any]) -> str:
    choices = response_data.get("choices") or []
    if not choices:
        return ""
    message = choices[0].get("message") or {}
    content = (message.get("content") or "").strip()
    if content:
        return content
    # 兜底：若模型将内容输出到 reasoning_content
    return (message.get("reasoning_content") or "").strip()


def ask_zhipu_beans_ai(
    messages: list[dict[str, str]],
    bean_id: str | None = None,
) -> dict[str, Any]:
    """向 DeepSeek（OpenAI 兼容接口）发起豆子讲解对话请求。"""
    config = get_ai_config()
    if not config["configured"]:
        raise HTTPException(
            status_code=503,
            detail="尚未配置 DeepSeek API Key，请打开 backend/.env 填入你的 DEEPSEEK_API_KEY 后重试",
        )

    beans = db.fetch_beans()
    if not beans:
        raise HTTPException(status_code=500, detail="豆单数据为空，无法提供豆子讲解")

    focus_bean = None
    if bean_id:
        focus_bean = next((item for item in beans if item["id"] == bean_id), None)
        if focus_bean is None:
            raise HTTPException(status_code=400, detail=f"未找到指定的豆子：{bean_id}")

    cleaned_messages: list[dict[str, str]] = []
    for msg in messages[-MAX_HISTORY_MESSAGES:]:
        role = msg.get("role")
        content = (msg.get("content") or "").strip()
        if role not in ("user", "assistant") or not content:
            continue
        cleaned_messages.append({"role": role, "content": content[:1000]})

    if not cleaned_messages or cleaned_messages[-1]["role"] != "user":
        raise HTTPException(status_code=400, detail="请先输入你想了解的咖啡豆问题")

    system_prompt = build_beans_system_prompt(beans, focus_bean)
    request_body: dict[str, Any] = {
        "model": config["model"],
        "messages": [{"role": "system", "content": system_prompt}, *cleaned_messages],
        "temperature": 0.7,
        "max_tokens": 1024,
        "stream": False,
    }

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
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_SECONDS) as resp:
            raw = resp.read().decode("utf-8")
            result = json.loads(raw)
    except urllib.error.HTTPError as exc:
        err_text = exc.read().decode("utf-8", errors="ignore")
        err_msg = ""
        try:
            err_json = json.loads(err_text)
            err_msg = (err_json.get("error") or {}).get("message") or err_json.get("message") or ""
        except Exception:
            err_msg = err_text[:200]

        if exc.code == 401:
            raise HTTPException(status_code=502, detail="DeepSeek API Key 无效或已过期，请检查 backend/.env") from exc
        if exc.code == 402:
            raise HTTPException(status_code=502, detail="DeepSeek 账户余额不足，请充值后重试") from exc
        if exc.code == 429:
            raise HTTPException(status_code=429, detail="当前提问过于频繁，请稍等几秒再试") from exc
        raise HTTPException(
            status_code=502,
            detail=f"DeepSeek 模型接口返回异常（{exc.code}）：{err_msg or '请稍后重试'}",
        ) from exc
    except urllib.error.URLError as exc:
        raise HTTPException(status_code=502, detail="无法连接到 DeepSeek API，请检查本机网络状态") from exc
    except TimeoutError as exc:
        raise HTTPException(status_code=504, detail="AI 讲解响应超时，请稍后再试") from exc
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=502, detail="DeepSeek 接口返回格式异常，请稍后重试") from exc

    reply = _extract_reply_text(result)
    if not reply:
        raise HTTPException(status_code=502, detail="模型未返回有效回答，请换个方式再问一次")

    return {
        "reply": reply,
        "model": result.get("model") or config["model"],
        "beanId": focus_bean["id"] if focus_bean else None,
        "beanName": focus_bean["name"] if focus_bean else "全部当季豆单",
        "usage": result.get("usage"),
    }
