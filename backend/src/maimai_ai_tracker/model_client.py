from __future__ import annotations

import time
from typing import Any

import httpx


class ModelClientError(RuntimeError):
    pass


class ModelClient:
    def __init__(self, api_key: str, base_url: str, model: str, max_tokens: int):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.max_tokens = max_tokens

    async def chat(self, messages: list[dict[str, str]]) -> dict[str, Any]:
        if not self.api_key:
            raise ModelClientError("AI_API_KEY 未配置")
        started = time.perf_counter()
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,
            "max_tokens": self.max_tokens,
        }
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(f"{self.base_url}/v1/chat/completions", headers=headers, json=payload)
        if response.status_code >= 400:
            raise ModelClientError(f"模型服务返回 HTTP {response.status_code}")
        data = response.json()
        return {
            "model": self.model,
            "content": data["choices"][0]["message"]["content"],
            "usage": data.get("usage") or {},
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
        }

    async def check(self) -> dict[str, Any]:
        return await self.chat([
            {"role": "system", "content": "你是模型连通性检查助手。"},
            {"role": "user", "content": "请用一句中文回复：maimai-ai-tracker 模型连接正常。"},
        ])
