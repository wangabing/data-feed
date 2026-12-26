# Codex 采集提示词

请根据我提供的主题和范围，收集与 AI 技术、AI 工具、AI 开源项目、AI 变现或 AI 行业趋势相关的信息。

要求如下。

- 优先使用官方页面、GitHub、RSS、公开文档和已授权数据源
- 每条信息保留标题、摘要、来源、作者、发布时间和原文链接
- 过滤广告、明显重复内容和无法验证的夸张说法
- 同一事件有多个来源时保留多个来源并标注主来源
- 不要编造缺失事实
- 如果需要登录，使用我提供的合法授权，并且不要把凭证写入结果

请只输出 JSON 数组，格式如下。不要使用 Markdown 代码围栏。

```json
[
  {
    "title": "原始标题",
    "summary": "忠实于原文的摘要",
    "source_name": "来源名称",
    "source_url": "https://example.com/article",
    "author": "作者或机构",
    "published_at": "2026-12-27",
    "platform": "github|rss|official|other",
    "tags": ["AI", "开源"],
    "evidence": "支持摘要的关键原文或数据"
  }
]
```
