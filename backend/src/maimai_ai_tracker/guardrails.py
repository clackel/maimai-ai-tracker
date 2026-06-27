from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Mapping


class GuardrailError(ValueError):
    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code
        self.message = message


@dataclass(frozen=True)
class QueryIdentity:
    query_type: str
    identifier: str


SECRET_PATTERNS = [
    re.compile(r"(Authorization\s*[:=]\s*)[A-Za-z0-9_\-=]{16,}", re.I),
    re.compile(r"(LXNS_DEVELOPER_TOKEN\s*[:=]\s*)[^\s,]+", re.I),
    re.compile(r"(AI_API_KEY\s*[:=]\s*)[^\s,]+", re.I),
]


def validate_identity(query_type: str, identifier: str) -> QueryIdentity:
    query_type = (query_type or "").strip().lower()
    identifier = (identifier or "").strip()
    if query_type not in {"friend_code", "qq"}:
        raise GuardrailError("invalid_query_type", "查询方式只能是 friend_code 或 qq")
    if not identifier:
        raise GuardrailError("empty_identifier", "查询编号不能为空")
    if not identifier.isdigit():
        raise GuardrailError("invalid_identifier", "查询编号只能包含数字")
    if query_type == "friend_code" and not (8 <= len(identifier) <= 18):
        raise GuardrailError("invalid_friend_code", "好友码长度不合法")
    if query_type == "qq" and not (5 <= len(identifier) <= 12):
        raise GuardrailError("invalid_qq", "QQ 号长度不合法")
    return QueryIdentity(query_type=query_type, identifier=identifier)


def redact_text(value: str) -> str:
    redacted = value
    for pattern in SECRET_PATTERNS:
        redacted = pattern.sub(r"\1[REDACTED]", redacted)
    return redacted


def redact_mapping(payload: Mapping[str, object]) -> dict[str, object]:
    safe: dict[str, object] = {}
    for key, value in payload.items():
        if any(marker in key.lower() for marker in ("token", "key", "authorization", "secret")):
            safe[key] = "[REDACTED]"
        elif isinstance(value, str):
            safe[key] = redact_text(value)
        else:
            safe[key] = value
    return safe
