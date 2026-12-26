# Codex FEED 生成提示词

请根据我提供的原始数据和分析结果，生成一条可以直接进入 FEED 审核的作品。

内容要求如下。

- 标题具体、清晰、有吸引力，避免夸张标题
- 开头在几秒内说明读者为什么值得看
- 用事实、案例和解释组织内容
- 让普通用户能够理解技术或项目的实际意义
- 保留局限、风险和不确定性
- 每一页只表达一个重点
- 结尾给出可执行的观察或行动建议

请只输出 JSON，不要使用 Markdown 代码围栏。格式如下。

```json
{
  "slug": "short-english-slug",
  "title": "作品标题",
  "subtitle": "一句话说明这条内容的价值",
  "category": "AI工具",
  "tags": ["AI", "效率"],
  "cover_kicker": "AI SIGNAL 001",
  "cover_note": "给读者的短提示",
  "summary": "一段 80 字以内的摘要",
  "pages": [
    {"type": "cover", "eyebrow": "AI SIGNAL 001", "title": "作品标题", "body": "封面短句"},
    {"type": "text", "eyebrow": "WHY IT MATTERS", "title": "为什么现在值得看", "body": "正文"},
    {"type": "quote", "eyebrow": "THE SIGNAL", "title": "关键判断", "body": "一句重要判断"},
    {"type": "stat", "eyebrow": "TAKEAWAY", "title": "带走什么", "body": "可执行建议", "stat": "01"},
    {"type": "source", "eyebrow": "SOURCES", "title": "来源", "body": "来源说明"}
  ],
  "sources": [
    {"name": "来源名称", "url": "https://example.com/article"}
  ],
  "platform_copy": {
    "xiaohongshu": {"title": "平台标题", "body": "平台正文", "tags": ["#AI"]},
    "zhihu": {"title": "平台标题", "body": "平台正文", "tags": []},
    "wechat": {"title": "平台标题", "body": "平台正文", "tags": []}
  }
}
```
