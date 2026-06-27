from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

from maimai_ai_tracker.agent import MaimaiAnalysisAgent
from maimai_ai_tracker.config import get_settings
from maimai_ai_tracker.guardrails import GuardrailError
from maimai_ai_tracker.logger import AuditLogger
from maimai_ai_tracker.lxns_client import LxnsApiError, LxnsClient
from maimai_ai_tracker.model_client import ModelClient, ModelClientError
from maimai_ai_tracker.tools import fetch_player_scores


app = FastAPI(title="Maimai AI Tracker", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AnalyzeRequest(BaseModel):
    query_type: str
    identifier: str
    target: str = "冲分"


def build_clients():
    settings = get_settings()
    logger = AuditLogger(settings.log_dir)
    lxns = LxnsClient(settings.lxns_api_base, settings.lxns_developer_token)
    model = ModelClient(settings.ai_api_key, settings.ai_base_url, settings.ai_model, settings.ai_max_tokens)
    return settings, logger, lxns, model


def api_error(exc: Exception) -> HTTPException:
    if isinstance(exc, GuardrailError):
        return HTTPException(status_code=400, detail={"code": exc.code, "message": exc.message})
    if isinstance(exc, LxnsApiError):
        return HTTPException(status_code=exc.status_code or 502, detail={"code": exc.code, "message": exc.message})
    if isinstance(exc, ModelClientError):
        return HTTPException(status_code=502, detail={"code": "model_error", "message": str(exc)})
    return HTTPException(status_code=500, detail={"code": "internal_error", "message": str(exc)})


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/player")
async def player(query_type: str, identifier: str):
    settings, logger, lxns, _model = build_clients()
    try:
        data = await fetch_player_scores(query_type, identifier, lxns, settings.lxns_asset_base)
        logger.write("api_player", {"status": "ok", "query_type": query_type, "identifier_tail": identifier[-4:]})
        return data
    except Exception as exc:
        logger.write("api_player", {"status": "error", "error": type(exc).__name__})
        raise api_error(exc)


@app.post("/api/analyze")
async def analyze(request: AnalyzeRequest):
    settings, logger, lxns, model = build_clients()
    agent = MaimaiAnalysisAgent(lxns, model, logger, settings.lxns_asset_base, settings.ai_budget_tokens)
    try:
        return await agent.run(request.query_type, request.identifier, request.target)
    except Exception as exc:
        logger.write("api_analyze", {"status": "error", "error": type(exc).__name__})
        raise api_error(exc)


@app.get("/api/check-model")
async def check_model():
    _settings, logger, _lxns, model = build_clients()
    try:
        result = await model.check()
        logger.write("check_model", {"status": "ok", "model": result["model"], "usage": result.get("usage", {})})
        return {"status": "ok", **result}
    except Exception as exc:
        logger.write("check_model", {"status": "error", "error": type(exc).__name__})
        raise api_error(exc)


async def run_cli(args: argparse.Namespace) -> None:
    settings, logger, lxns, model = build_clients()
    if args.check_model:
        result = await model.check()
        print(f"model={result['model']} status=ok elapsed_ms={result['elapsed_ms']} usage={result.get('usage', {})}")
        return
    if args.goal:
        if not args.identifier:
            raise SystemExit("--identifier 不能为空")
        agent = MaimaiAnalysisAgent(lxns, model, logger, settings.lxns_asset_base, settings.ai_budget_tokens)
        result = await agent.run(args.query_type, args.identifier, args.target)
        print(result.get("ai_report") or result)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-model", action="store_true")
    parser.add_argument("--goal", default="")
    parser.add_argument("--query-type", default="friend_code", choices=["friend_code", "qq"])
    parser.add_argument("--identifier", default="")
    parser.add_argument("--target", default="冲分")
    return parser.parse_args()


if __name__ == "__main__":
    asyncio.run(run_cli(parse_args()))
