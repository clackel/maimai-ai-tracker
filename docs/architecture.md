# 系统架构

```mermaid
flowchart LR
  User["玩家"] --> Web["React 查询页面"]
  Web --> API["FastAPI 后端"]
  API --> Guard["输入校验与日志脱敏"]
  API --> LxnsTool["fetch_player_scores"]
  LxnsTool --> Lxns["落雪 maimai API"]
  API --> ProfileTool["analyze_score_profile"]
  API --> RecommendTool["recommend_songs"]
  API --> Model["DeepSeek/OpenAI-compatible 模型"]
  Model --> API
  API --> Web
  API --> Log["logs/agent_runs.jsonl"]
```

## 模块说明

- `frontend/`：网页入口，负责查询表单、成绩卡片、AI 分析面板。
- `backend/main.py`：FastAPI 接口和命令行验收入口。
- `lxns_client.py`：落雪 API 只读客户端。
- `tools.py`：智能体工具，包括查分、统计和推荐。
- `agent.py`：目标输入、工具调用、预算检查、模型总结和执行日志。
- `guardrails.py`：输入校验和日志脱敏。
- `model_client.py`：OpenAI-compatible 模型调用。
