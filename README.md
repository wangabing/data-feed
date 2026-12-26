# Feed Atelier

一个面向个人运营的 AI 情报 FEED。后端在本机运行，使用 SQLite 保存原始数据和 FEED 作品，静态前端发布到 GitHub Pages。

## 快速开始

```bash
python3 backend/server.py
```

打开 `http://127.0.0.1:4321` 查看 FEED，打开 `http://127.0.0.1:4321/studio.html` 导入或生成作品。

后端启动时会自动创建 `data/feed.sqlite3`，并写入一条示例作品。数据库内容可以通过以下命令同步到前端静态数据。

```bash
python3 scripts/sync_static.py
```

## Codex 工作方式

1. 使用 `prompts/collect.md` 让 Codex 收集并整理原始信息。
2. 使用 `prompts/analyze.md` 让 Codex 分析已导入的数据。
3. 使用 `prompts/generate-feed.md` 让 Codex 生成 FEED 作品 JSON。
4. 在 `studio.html` 导入作品并审核。
5. 执行 `python3 scripts/sync_static.py`，然后提交到 GitHub。

平台发布素材位于 `publish/`，也可以用 `python3 scripts/export_platform_pack.py` 根据最新已发布作品重新生成。

## 目录

- `index.html`、`app.js`、`styles.css` 组成公开 FEED
- `studio.html` 是本地内容工作台
- `backend/server.py` 提供 SQLite 和本地 HTTP 接口
- `scripts/sync_static.py` 将已发布内容导出为静态 JSON
- `data/feed.json` 是 GitHub Pages 使用的静态内容
- `docs/design.md` 记录产品和数据设计
- `docs/implementation.md` 记录实施方案和验收方法
- `prompts/` 存放 Codex 的采集、分析和生成提示词

## GitHub Pages

仓库已经包含 GitHub Pages Actions 配置和 `CNAME`。在仓库设置中将 Pages 的 Source 选择为 GitHub Actions，推送后会自动部署。

`CNAME` 当前使用 `feed.xiaozhan.info`。域名 DNS 需要将根域名或对应子域名指向 GitHub Pages，并在 GitHub 仓库中完成自定义域名设置。
