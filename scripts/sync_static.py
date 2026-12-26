#!/usr/bin/env python3
"""Export published SQLite records to the static FEED JSON."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from server import export_static, init_db  # noqa: E402

init_db()
payload = export_static()
print(f"已同步 {len(payload['items'])} 条已发布作品到 data/feed.json")
