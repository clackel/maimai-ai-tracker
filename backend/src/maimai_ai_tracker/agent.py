from __future__ import annotations

import json
import time
from typing import Any

from .logger import AuditLogger
from .lxns_client import LxnsClient
from .model_client import ModelClient
from .tools import analyze_score_profile, fetch_player_scores, recommend_songs


SYSTEM_PROMPT = """你是 maimai DX 成绩分析智能体。
你必须基于工具给出的成绩摘要提出建议，不要编造未提供的成绩。
输出包含：总体评价、强项、短板、推荐练习曲、下一周练习计划。
如果数据不足，请明确说明无法分析。"""


class MaimaiAnalysisAgent:
    def __init__(self, lxns_client: LxnsClient, model_client: ModelClient, logger: AuditLogger, asset_base: str, budget_tokens: int):
        self.lxns_client = lxns_client
        self.model_client = model_client
        self.logger = logger
        self.asset_base = asset_base
        self.budget_tokens = budget_tokens

    async def run(self, query_type: str, identifier: str, target: str = "冲分") -> dict[str, Any]:
        started = time.perf_counter()
        self.logger.write("agent_start", {"query_type": query_type, "identifier_tail": identifier[-4:], "target": target})
        fetched = await fetch_player_scores(query_type, identifier, self.lxns_client, self.asset_base)
        self.logger.write("tool_result", {"tool": "fetch_player_scores", "status": "ok", "score_count": len(fetched["scores"])})
        profile = analyze_score_profile(fetched["scores"])
        self.logger.write("tool_result", {"tool": "analyze_score_profile", "status": profile["status"]})
        if profile["status"] != "ok":
            return {"status": profile["status"], "player": fetched["player"], "analysis": profile["message"]}
        recommendations = recommend_songs(fetched["scores"], target)
        self.logger.write("tool_result", {"tool": "recommend_songs", "status": recommendations["status"]})
        model_input = {
            "player": {"name": fetched["player"].get("name"), "rating": fetched["player"].get("rating")},
            "bests": fetched["bests"],
            "profile": profile,
            "recommendations": recommendations["recommendations"],
        }
        approx_tokens = len(json.dumps(model_input, ensure_ascii=False)) // 2
        if approx_tokens > self.budget_tokens:
            self.logger.write("agent_stop", {"reason": "budget_exceeded", "approx_tokens": approx_tokens})
            return {"status": "budget_exceeded", "message": "成绩摘要超过预算，已停止 AI 生成。"}
        model_result = await self.model_client.chat([
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(model_input, ensure_ascii=False)},
        ])
        self.logger.write("agent_finish", {
            "status": "ok",
            "model": model_result["model"],
            "elapsed_ms": round((time.perf_counter() - started) * 1000, 2),
            "usage": model_result.get("usage", {}),
        })
        return {
            "status": "ok",
            "player": fetched["player"],
            "bests": fetched["bests"],
            "scores": fetched["scores"],
            "profile": profile,
            "recommendations": recommendations["recommendations"],
            "ai_report": model_result["content"],
            "model_usage": model_result.get("usage", {}),
        }
