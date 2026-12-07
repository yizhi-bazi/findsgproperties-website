"""
Publish approved news drafts. Usage: python scripts/publish_news.py "3, 7, 12"
Moves those drafts from data/news/drafts.json to data/news/published.json (newest first).
Optional: "3, 7" plus "remove 5" style input is not needed; unpublish by editing published.json.
"""
import json, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DRAFTS = os.path.join(ROOT, "data", "news", "drafts.json")
PUB = os.path.join(ROOT, "data", "news", "published.json")

nums = {int(x) for x in re.findall(r"\d+", " ".join(sys.argv[1:]))}
if not nums:
    sys.exit("Give the draft numbers to publish, for example: 3, 7")
with open(DRAFTS, encoding="utf-8") as f:
    drafts = json.load(f)
try:
    with open(PUB, encoding="utf-8") as f:
        pub = json.load(f)
except (FileNotFoundError, ValueError):
    pub = []
keep, moved = [], []
for it in drafts["items"]:
    if it["n"] in nums:
        moved.append({"date": it["date"], "source": it["source"], "title": it["title"], "url": it["link"], "summary": it.get("summary", "")})
    else:
        keep.append(it)
missing = nums - {it["n"] for it in drafts["items"]}
drafts["items"] = keep
links = {p["url"] for p in pub}
pub = sorted([m for m in moved if m["url"] not in links] + pub, key=lambda p: p["date"], reverse=True)
with open(DRAFTS, "w", encoding="utf-8") as f:
    json.dump(drafts, f, ensure_ascii=False, indent=1)
with open(PUB, "w", encoding="utf-8") as f:
    json.dump(pub, f, ensure_ascii=False, indent=1)
print(f"Published {len(moved)} item(s): {', '.join(m['title'][:60] for m in moved)}")
if missing:
    print(f"Not found (already published or expired): {', '.join(map(str, sorted(missing)))}")
