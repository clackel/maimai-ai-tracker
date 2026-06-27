from __future__ import annotations

from typing import Any

import httpx


class LxnsApiError(RuntimeError):
    def __init__(self, code: str, message: str, status_code: int | None = None):
        super().__init__(message)
        self.code = code
        self.message = message
        self.status_code = status_code


class LxnsClient:
    def __init__(self, api_base: str, token: str, timeout: float = 15.0):
        self.api_base = api_base.rstrip("/")
        self.token = token
        self.timeout = timeout

    def _headers(self) -> dict[str, str]:
        if not self.token:
            raise LxnsApiError("missing_lxns_token", "LXNS_DEVELOPER_TOKEN 未配置")
        return {"Authorization": self.token}

    async def _get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        url = f"{self.api_base}{path}"
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.get(url, headers=self._headers(), params=params)
        try:
            payload = response.json()
        except ValueError as exc:
            raise LxnsApiError("invalid_lxns_response", "落雪 API 返回了非 JSON 内容", response.status_code) from exc
        if response.status_code >= 400 or not payload.get("success", False):
            message = payload.get("message") or f"LXNS API HTTP {response.status_code}"
            code = "player_not_found" if response.status_code == 404 else "lxns_api_error"
            raise LxnsApiError(code, message, response.status_code)
        return payload.get("data")

    async def get_player_by_friend_code(self, friend_code: str) -> dict[str, Any]:
        return await self._get(f"/maimai/player/{friend_code}")

    async def get_player_by_qq(self, qq: str) -> dict[str, Any]:
        return await self._get(f"/maimai/player/qq/{qq}")

    async def get_best_50(self, friend_code: str) -> dict[str, Any]:
        return await self._get(f"/maimai/player/{friend_code}/bests")
