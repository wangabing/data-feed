#!/usr/bin/env python3
"""Small local API and static server for Feed Atelier."""

from __future__ import annotations

import json
import sqlite3
import sys
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DB_PATH = DATA_DIR / "feed.sqlite3"
STATIC_DATA = DATA_DIR / "feed.json"
HOST = "127.0.0.1"
PORT = 4321


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_db() -> None:
    with connect() as db:
        db.executescript(
            """
            CREATE TABLE IF NOT EXISTS feed_items (
                id TEXT PRIMARY KEY,
                slug TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL DEFAULT '',
                category TEXT NOT NULL DEFAULT '未分类',
                tags_json TEXT NOT NULL DEFAULT '[]',
                payload_json TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'draft',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                published_at TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_feed_status_date
              ON feed_items(status, published_at DESC);
            """
        )
        if db.execute("SELECT COUNT(*) FROM feed_items").fetchone()[0] == 0:
            seed_path = DATA_DIR / "feed.json"
            if seed_path.exists():
                payload = json.loads(seed_path.read_text(encoding="utf-8"))
                for item in payload.get("items", []):
                    save_item(db, item, status=item.get("status", "published"))


def save_item(db: sqlite3.Connection, item: dict, status: str | None = None) -> dict:
    timestamp = now_iso()
    item_id = item.get("id") or f"feed-{timestamp.replace(':', '').replace('+', '-') }"
    item = {**item, "id": item_id}
    selected_status = status or item.get("status", "draft")
    item["status"] = selected_status
    item.setdefault("created_at", timestamp)
    item.setdefault("updated_at", timestamp)
    with db:
        db.execute(
            """
            INSERT INTO feed_items
              (id, slug, title, subtitle, category, tags_json, payload_json,
               status, created_at, updated_at, published_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(id) DO UPDATE SET
              slug=excluded.slug, title=excluded.title, subtitle=excluded.subtitle,
              category=excluded.category, tags_json=excluded.tags_json,
              payload_json=excluded.payload_json, status=excluded.status,
              updated_at=excluded.updated_at, published_at=excluded.published_at
            """,
            (
                item_id,
                item["slug"],
                item["title"],
                item.get("subtitle", ""),
                item.get("category", "未分类"),
                json.dumps(item.get("tags", []), ensure_ascii=False),
                json.dumps(item, ensure_ascii=False),
                selected_status,
                item["created_at"],
                timestamp,
                item.get("published_at") if selected_status == "published" else None,
            ),
        )
    return item


def row_to_item(row: sqlite3.Row) -> dict:
    return json.loads(row["payload_json"])


def list_items(status: str = "published") -> list[dict]:
    with connect() as db:
        rows = db.execute(
            "SELECT * FROM feed_items WHERE status = ? ORDER BY COALESCE(published_at, created_at) DESC",
            (status,),
        ).fetchall()
    return [row_to_item(row) for row in rows]


def export_static() -> dict:
    payload = {"generated_at": now_iso(), "items": list_items("published")}
    STATIC_DATA.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return payload


class Handler(BaseHTTPRequestHandler):
    server_version = "FeedAtelier/0.1"

    def log_message(self, format: str, *args: object) -> None:
        sys.stderr.write(f"[{self.log_date_time_string()}] {format % args}\n")

    def send_json(self, data: object, status: int = 200) -> None:
        body = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def read_json(self) -> dict:
        size = int(self.headers.get("Content-Length", "0"))
        if size > 2_000_000:
            raise ValueError("请求体超过 2 MB")
        return json.loads(self.rfile.read(size).decode("utf-8"))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        if path == "/api/health":
            self.send_json({"ok": True, "database": str(DB_PATH), "time": now_iso()})
            return
        if path == "/api/feed":
            status = parse_qs(parsed.query).get("status", ["published"])[0]
            self.send_json({"generated_at": now_iso(), "items": list_items(status)})
            return
        if path.startswith("/api/feed/"):
            slug = path.removeprefix("/api/feed/")
            with connect() as db:
                row = db.execute("SELECT * FROM feed_items WHERE slug = ?", (slug,)).fetchone()
            if row is None:
                self.send_json({"error": "作品不存在"}, 404)
            else:
                self.send_json(row_to_item(row))
            return
        self.serve_static(path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        path = unquote(parsed.path)
        try:
            if path == "/api/feed":
                item = self.read_json()
                for field in ("slug", "title", "pages"):
                    if field not in item:
                        raise ValueError(f"缺少字段 {field}")
                with connect() as db:
                    saved = save_item(db, item)
                self.send_json(saved, 201)
                return
            if path.startswith("/api/publish/"):
                slug = path.removeprefix("/api/publish/")
                with connect() as db:
                    row = db.execute("SELECT payload_json FROM feed_items WHERE slug = ?", (slug,)).fetchone()
                    if row is None:
                        self.send_json({"error": "作品不存在"}, 404)
                        return
                    item = json.loads(row["payload_json"])
                    item["status"] = "published"
                    item["published_at"] = now_iso()
                    save_item(db, item, status="published")
                self.send_json(item)
                return
            if path == "/api/sync":
                self.send_json(export_static())
                return
            self.send_json({"error": "接口不存在"}, 404)
        except (ValueError, json.JSONDecodeError) as error:
            self.send_json({"error": str(error)}, 400)
        except sqlite3.IntegrityError as error:
            self.send_json({"error": f"数据冲突：{error}"}, 409)

    def serve_static(self, path: str) -> None:
        relative = path.lstrip("/") or "index.html"
        candidate = (ROOT / relative).resolve()
        if ROOT not in candidate.parents and candidate != ROOT:
            self.send_json({"error": "禁止访问"}, 403)
            return
        if not candidate.is_file():
            candidate = ROOT / "index.html"
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "text/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
        }.get(candidate.suffix, "application/octet-stream")
        body = candidate.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    init_db()
    if "--sync" in sys.argv:
        export_static()
        print(f"已同步 {STATIC_DATA}")
        raise SystemExit(0)
    print(f"Feed Atelier running at http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
