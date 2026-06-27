from __future__ import annotations

from collections import Counter, defaultdict
from statistics import mean
from typing import Any

from .guardrails import validate_identity
from .lxns_client import LxnsClient


LEVEL_NAMES = {0: "BASIC", 1: "ADVANCED", 2: "EXPERT", 3: "MASTER", 4: "Re:MASTER"}


async def fetch_player_scores(query_type: str, identifier: str, lxns_client: LxnsClient, asset_base: str) -> dict[str, Any]:
    identity = validate_identity(query_type, identifier)
    if identity.query_type == "qq":
        player = await lxns_client.get_player_by_qq(identity.identifier)
    else:
        player = await lxns_client.get_player_by_friend_code(identity.identifier)
    friend_code = str(player["friend_code"])
    bests = await lxns_client.get_best_50(friend_code)
    return {
        "player": player,
        "bests": {"standard_total": bests.get("standard_total", 0), "dx_total": bests.get("dx_total", 0)},
        "scores": normalize_best_scores(bests, asset_base),
    }


def normalize_best_scores(bests: dict[str, Any], asset_base: str) -> list[dict[str, Any]]:
    scores: list[dict[str, Any]] = []
    for bucket in ("standard", "dx"):
        for score in bests.get(bucket, []) or []:
            song_id = score.get("id")
            scores.append({
                "id": song_id,
                "song_name": score.get("song_name") or f"#{song_id}",
                "level": score.get("level") or "",
                "level_index": score.get("level_index"),
                "difficulty": LEVEL_NAMES.get(score.get("level_index"), "UNKNOWN"),
                "achievements": float(score.get("achievements") or 0),
                "dx_score": int(score.get("dx_score") or 0),
                "dx_rating": float(score.get("dx_rating") or 0),
                "rate": score.get("rate"),
                "fc": score.get("fc"),
                "fs": score.get("fs"),
                "type": score.get("type") or bucket,
                "jacket_url": f"{asset_base.rstrip('/')}/jacket/{song_id}.png" if song_id else "",
                "bucket": bucket,
            })
    return scores


def analyze_score_profile(scores: list[dict[str, Any]]) -> dict[str, Any]:
    if not scores:
        return {"status": "empty_scores", "message": "没有可分析的成绩，智能体停止生成建议。"}
    by_level: dict[str, list[float]] = defaultdict(list)
    for score in scores:
        by_level[str(score.get("level") or "unknown")].append(float(score.get("achievements") or 0))
    level_summary = [
        {"level": level, "count": len(values), "avg_achievements": round(mean(values), 4)}
        for level, values in sorted(by_level.items())
    ]
    return {
        "status": "ok",
        "score_count": len(scores),
        "avg_achievements": round(mean(float(s.get("achievements") or 0) for s in scores), 4),
        "avg_dx_rating": round(mean(float(s.get("dx_rating") or 0) for s in scores), 2),
        "rate_distribution": dict(Counter(str(s.get("rate") or "unknown") for s in scores)),
        "level_summary": level_summary,
        "weak_levels": [item for item in level_summary if item["avg_achievements"] < 99.5][:5],
        "strong_levels": [item for item in level_summary if item["avg_achievements"] >= 100.0][-5:],
    }


def recommend_songs(scores: list[dict[str, Any]], target: str = "冲分") -> dict[str, Any]:
    if not scores:
        return {"status": "insufficient_data", "recommendations": []}
    candidates = [
        score for score in scores
        if 96.0 <= float(score.get("achievements") or 0) < 100.5 and score.get("rate") not in {"sssp"}
    ]
    candidates.sort(key=lambda item: (abs(99.8 - float(item.get("achievements") or 0)), -float(item.get("dx_rating") or 0)))
    recommendations = []
    for score in candidates[:8]:
        achievements = float(score.get("achievements") or 0)
        reason = "接近 SSS/SSS+，适合短期冲分"
        if achievements < 98:
            reason = "达成率偏低，适合补基础和稳定性"
        elif target == "补短板":
            reason = "该难度段仍有提升空间，适合专项练习"
        recommendations.append({
            "song_name": score.get("song_name"),
            "level": score.get("level"),
            "difficulty": score.get("difficulty"),
            "achievements": achievements,
            "jacket_url": score.get("jacket_url"),
            "reason": reason,
        })
    return {"status": "ok", "target": target, "recommendations": recommendations}
