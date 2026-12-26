#!/usr/bin/env python3
"""Write platform-ready copy for the latest published FEED item."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
source = json.loads((ROOT / "data" / "feed.json").read_text(encoding="utf-8"))
items = source.get("items", [])
if not items:
    raise SystemExit("没有已发布的 FEED 作品")

item = items[0]
copy = item.get("platform_copy", {})
output = ROOT / "publish" / f"{item['slug']}.md"
output.parent.mkdir(exist_ok=True)

lines = [
    f"# {item['title']}",
    "",
    f"> {item.get('subtitle', '')}",
    "",
    "## FEED 页面文案",
    "",
]
for index, page in enumerate(item.get("pages", []), start=1):
    lines.extend([f"### {index:02d} · {page.get('eyebrow', page.get('type', 'page'))}", f"**{page.get('title', '')}**", "", page.get("body", ""), ""])

for platform, content in copy.items():
    lines.extend([f"## {platform}", "", f"### {content.get('title', '')}", "", content.get("body", ""), ""])
    if content.get("tags"):
        lines.extend([" ".join(content["tags"]), ""])

if item.get("sources"):
    lines.extend(["## 来源", ""])
    lines.extend([f"- [{source.get('name', source.get('url'))}]({source.get('url')})" for source in item["sources"]])

output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
print(f"已生成平台发布素材：{output}")
