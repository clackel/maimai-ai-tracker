# maimai-ai-tracker

基于落雪咖啡屋 maimai DX 查分器 API 与 OpenAI-compatible/DeepSeek API 的智能查分系统。

## 项目目标

Maimai AI Tracker 面向 maimai DX 玩家。玩家输入好友码或已绑定 QQ 后，系统从落雪查分器获取玩家信息与 Best 50 成绩，用网页展示曲绘、曲名、难度、达成率、DX 分数和评级，并调用 AI 智能体分析成绩结构、短板和推荐练习曲目。

## 核心功能

- 通过好友码或 QQ 查询玩家信息。
- 拉取 Best 50 成绩并转换为网页卡片数据。
- 展示玩家概览、Best 35/15 总分、评级分布和难度分布。
- AI 智能体调用工具分析成绩，并输出练习建议。
- 记录工具调用、耗时、错误类型和脱敏日志。
- 提供模型连通性检查命令、自动化测试和 MCP 风格工具契约。

## 环境准备

```bash
conda env create -f environment.yml
conda activate maimai-ai-tracker
python -m pip install -r requirements.txt
```

复制 `.env.example` 为 `.env`，填入本地密钥。不要提交真实 `.env`。

```env
LXNS_DEVELOPER_TOKEN=your_lxns_developer_token_here
AI_API_KEY=your_ai_api_key_here
AI_BASE_URL=https://api.deepseek.com
AI_MODEL=deepseek-chat
```

## 运行后端

```bash
cd backend
uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

## 运行前端

```bash
cd frontend
npm install
npm run dev
```

前端默认请求 `http://127.0.0.1:8000`。

## 验收命令

```bash
python -m pytest -q
python backend/main.py --check-model
python backend/main.py --goal "分析好友码 123456789000000 的成绩并推荐练习曲" --identifier 123456789000000
```

## Docker

```bash
docker build -t maimai-ai-tracker .
docker run --rm --env-file .env -p 8000:8000 maimai-ai-tracker
```

## MCP 风格工具契约

见 `docs/tool_contracts.md`。其中 `fetch_player_scores` 是协议化工具，实际由智能体流程调用。

## 安全说明

- 开发者密钥只在后端环境变量中读取，不进入前端。
- 日志会脱敏 `LXNS_DEVELOPER_TOKEN`、`AI_API_KEY`、Authorization 等字段。
- 查询输入限制为 `friend_code` 或 `qq`，拒绝空值和异常格式。
- AI 只接收成绩摘要，不直接接收完整原始响应，降低成本和隐私风险。
