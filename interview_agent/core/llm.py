"""LLM 统一调用模块。

当前使用 DeepSeek API（兼容 OpenAI 格式）。
优先从环境变量 DEEPSEEK_API_KEY 读取 key。
"""

import json
import os
import re
import urllib.request
from typing import Optional


DEEPSEEK_API_URL = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-chat"


def get_deepseek_api_key() -> Optional[str]:
    """从环境变量获取 DeepSeek API Key。"""
    return os.getenv("DEEPSEEK_API_KEY")


def call_deepseek(
    prompt: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 2000,
    temperature: float = 0.7,
) -> Optional[str]:
    """调用 DeepSeek API，返回响应文本。失败返回 None。"""
    api_key = get_deepseek_api_key()
    if not api_key:
        print("  [LLM] 未设置 DEEPSEEK_API_KEY 环境变量")
        return None

    data = json.dumps({
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens,
        "temperature": temperature,
    }).encode("utf-8")

    req = urllib.request.Request(
        DEEPSEEK_API_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )

    try:
        handler = urllib.request.ProxyHandler({})
        opener = urllib.request.build_opener(handler)
        with opener.open(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
            return result["choices"][0]["message"]["content"]

    except urllib.error.HTTPError as e:
        print(f"  [LLM] HTTP 错误 {e.code}: {e.read().decode()[:200]}")
    except urllib.error.URLError as e:
        print(f"  [LLM] 网络错误: {e.reason}")
    except Exception as e:
        print(f"  [LLM] 调用失败: {e}")

    return None


def _strip_markdown(text: str) -> str:
    """去掉 markdown 代码块、json 标记等。"""
    text = re.sub(r"```(?:json)?\s*|\s*```", "", text)
    text = re.sub(r"^json\s*", "", text, flags=re.IGNORECASE)
    return text.strip()


def _try_parse_json(text: str) -> Optional[list]:
    """多轮尝试解析 JSON 数组。"""
    # 1. 直接整体解析
    try:
        result = json.loads(text)
        if isinstance(result, list):
            return result
        # 可能是包裹对象
        for key in ("questions", "answers", "items", "data"):
            if key in result and isinstance(result[key], list):
                return result[key]
    except json.JSONDecodeError:
        pass

    # 2. 尝试提取 [...] 区域
    for pattern in [r"\[.*\]", r"(\[.*\])"]:
        m = re.search(r"\[.*\]", text, re.DOTALL)
        if m:
            try:
                result = json.loads(m.group())
                if isinstance(result, list):
                    return result
            except json.JSONDecodeError:
                pass

    # 3. 尝试提取 {...} 区域（包裹字段）
    for pattern in [r"\{.*\}"]:
        m = re.search(pattern, text, re.DOTALL)
        if m:
            try:
                result = json.loads(m.group())
                for key in ("questions", "answers", "items", "data"):
                    if key in result and isinstance(result[key], list):
                        return result[key]
            except json.JSONDecodeError:
                pass

    # 4. 最后手段：逐行拼接
    lines = text.strip().split("\n")
    in_json = False
    json_lines = []
    for line in lines:
        s = line.strip()
        if s.startswith("[") and not in_json:
            in_json = True
        if in_json:
            json_lines.append(s)
            if s.endswith("]") and s != "[":
                try:
                    result = json.loads("\n".join(json_lines))
                    if isinstance(result, list):
                        return result
                except json.JSONDecodeError:
                    pass

    return None


def call_deepseek_structured(
    prompt: str,
    model: str = DEFAULT_MODEL,
    max_tokens: int = 2000,
    temperature: float = 0.3,
) -> Optional[list]:
    """调用 DeepSeek API 并尝试解析 JSON 数组。"""
    text = call_deepseek(
        prompt=prompt,
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
    )
    if not text:
        return None

    # 先去 markdown 包裹，再尝试解析
    cleaned = _strip_markdown(text)
    result = _try_parse_json(cleaned)
    if result is not None:
        return result

    # 原始文本兜底
    result = _try_parse_json(text)
    if result is not None:
        return result

    print(f"  [LLM] 无法解析返回结果: {text[:200]}")
    return None
