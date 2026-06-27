# MCP 风格工具契约

## 协议化工具：fetch_player_scores

用途：根据玩家好友码或已绑定 QQ 从落雪查分器读取玩家信息和 Best 50 成绩，并转换成网站展示与 AI 分析可用的结构化数据。

输入：

```json
{
  "query_type": "friend_code 或 qq",
  "identifier": "数字字符串"
}
```

输出：

```json
{
  "player": {
    "name": "玩家名",
    "rating": 15000,
    "friend_code": 123456789000000
  },
  "bests": {
    "standard_total": 12345,
    "dx_total": 6789
  },
  "scores": [
    {
      "id": 834,
      "song_name": "曲名",
      "level": "13+",
      "difficulty": "MASTER",
      "achievements": 100.1234,
      "dx_score": 1234,
      "dx_rating": 300.0,
      "rate": "sss",
      "fc": "fc",
      "fs": null,
      "type": "standard",
      "jacket_url": "https://assets2.lxns.net/maimai/jacket/834.png"
    }
  ]
}
```

失败语义：

- `invalid_query_type`：查询方式不是 `friend_code` 或 `qq`。
- `empty_identifier`：查询编号为空。
- `invalid_identifier`：查询编号包含非数字字符。
- `invalid_friend_code`：好友码长度不合法。
- `invalid_qq`：QQ 号长度不合法。
- `missing_lxns_token`：后端没有配置落雪开发者密钥。
- `player_not_found`：落雪 API 未找到玩家。
- `lxns_api_error`：落雪 API 返回错误或权限不足。

安全边界：

- 开发者密钥只由后端读取，前端不能直接访问。
- 工具只允许访问 `https://maimai.lxns.net/api/v0` 下的只读查询接口。
- 日志只记录查询方式、编号后 4 位、工具状态、耗时和错误类型，不记录完整密钥。
- 该工具不写入落雪数据，不执行上传、修改、删除类高风险操作。

## 工具：analyze_score_profile

用途：统计 Best 50 的平均达成率、平均 DX Rating、评级分布、难度分布、强项难度和薄弱难度。

输入：`scores`，即 `fetch_player_scores` 输出中的成绩数组。

输出：统计摘要对象，供前端图表与 AI 提示词使用。

失败：成绩为空时返回 `empty_scores`，智能体停止生成建议，避免编造。

## 工具：recommend_songs

用途：根据成绩达成率和目标推荐练习曲。

输入：

```json
{
  "scores": ["成绩数组"],
  "target": "冲分 或 补短板"
}
```

输出：推荐曲目列表，每条包含曲名、难度、达成率、曲绘和推荐理由。

失败：成绩为空时返回 `insufficient_data`。
