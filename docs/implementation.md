# Feed Atelier 实施方案

## 第一阶段已实现范围

- 无构建依赖的移动端 FEED 页面
- 本地 Python HTTP 后端
- SQLite 数据库初始化和种子数据
- FEED 列表、详情和来源展示
- 本地 Studio 的 JSON 导入
- 已发布内容导出为静态 `data/feed.json`
- GitHub Pages Actions 部署
- Codex 采集、分析和生成提示词模板
- 第一条作品的知乎、小红书和微信公众号发布素材

## 接口

### `GET /api/health`

返回服务状态。

### `GET /api/feed`

返回已发布的 FEED 作品。支持 `?status=draft` 查询草稿。

### `GET /api/feed/<slug>`

返回指定作品。

### `POST /api/feed`

写入一条 FEED 作品。请求体是 `prompts/generate-feed.md` 中定义的 JSON。新内容默认保存为 `draft`。

### `POST /api/publish/<slug>`

将指定作品标记为 `published`。

### `POST /api/sync`

将已发布内容写入 `data/feed.json`。

## 运行方式

```bash
python3 backend/server.py
python3 scripts/sync_static.py
```

后端只使用 Python 标准库，不需要安装依赖。数据文件位于 `data/feed.sqlite3`，已被 Git 忽略。

## 发布方式

1. 在本地 Studio 导入 Codex 生成的 JSON
2. 审核后点击发布
3. 点击同步静态数据，或者执行同步脚本
4. 提交 `data/feed.json` 和前端文件到 GitHub
5. GitHub Actions 自动部署 GitHub Pages

## 平台发布素材

`publish/` 保存适合复制到各个平台的标题、正文和标签。当前版本先采用人工发布，避免依赖未确认的第三方登录或平台接口。后续可以在平台官方 API 和授权条件明确后增加适配器。

## 后续扩展

- 增加原始数据和分析结果的 Studio 页面
- 增加 Markdown、PNG 和 PDF 导出
- 增加平台专用文案包
- 接入合法的官方数据 API
- 增加 FEED 反馈数据和选题复盘
