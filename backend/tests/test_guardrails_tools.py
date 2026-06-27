import sys
from pathlib import Path

import pytest

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from maimai_ai_tracker.guardrails import GuardrailError, redact_mapping, validate_identity
from maimai_ai_tracker.tools import analyze_score_profile, normalize_best_scores, recommend_songs


def test_validate_friend_code_success():
    identity = validate_identity("friend_code", "123456789000000")
    assert identity.query_type == "friend_code"
    assert identity.identifier.endswith("0000")


def test_validate_qq_rejects_letters():
    with pytest.raises(GuardrailError) as exc:
        validate_identity("qq", "12ab34")
    assert exc.value.code == "invalid_identifier"


def test_redact_mapping_hides_tokens():
    payload = {"LXNS_DEVELOPER_TOKEN": "abc123secret", "message": "Authorization: abcdefghijklmnop"}
    safe = redact_mapping(payload)
    assert safe["LXNS_DEVELOPER_TOKEN"] == "[REDACTED]"
    assert "abcdefghijklmnop" not in safe["message"]


def test_normalize_best_scores_adds_jacket_url():
    data = {"standard": [{"id": 834, "song_name": "Test Song", "level": "13", "level_index": 3, "achievements": 99.5}], "dx": []}
    scores = normalize_best_scores(data, "https://assets.example/maimai")
    assert scores[0]["jacket_url"] == "https://assets.example/maimai/jacket/834.png"
    assert scores[0]["difficulty"] == "MASTER"


def test_analyze_score_profile_empty_stops():
    profile = analyze_score_profile([])
    assert profile["status"] == "empty_scores"


def test_recommend_songs_returns_candidates():
    scores = [
        {"song_name": "A", "level": "13+", "difficulty": "MASTER", "achievements": 99.2, "dx_rating": 310, "rate": "sss"},
        {"song_name": "B", "level": "14", "difficulty": "MASTER", "achievements": 100.8, "dx_rating": 320, "rate": "sssp"},
    ]
    result = recommend_songs(scores)
    assert result["status"] == "ok"
    assert result["recommendations"][0]["song_name"] == "A"
