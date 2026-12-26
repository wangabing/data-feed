# Codex 分析提示词

请读取已经导入数据库的原始信息，围绕“对普通人有什么价值”进行筛选和分析。

请完成以下工作。

- 识别重复和同一事件的不同报道
- 提取关键事实，区分事实和推测
- 判断技术价值、实用价值、商业价值和传播潜力
- 标记需要人工核验的内容
- 找出一个清晰、有依据的内容角度
- 保留所有相关来源

请输出 JSON 数组，不要编造来源。每项格式如下。

```json
[
  {
    "raw_item_ids": ["raw-item-id"],
    "insight": "最值得读者知道的结论",
    "facts": ["可由来源支持的事实"],
    "angle": "推荐的内容角度",
    "category": "AI工具",
    "tags": ["效率", "自动化"],
    "scores": {
      "usefulness": 1,
      "novelty": 1,
      "credibility": 1,
      "shareability": 1
    },
    "needs_review": false,
    "sources": ["https://example.com/article"]
  }
]
```
