"""Downloads free-licence (Unsplash License) photos listed in data/stock_photos.json into images/news/.
Each is fetched once; existing files are skipped."""
import io, json, os, urllib.request
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "images", "news")
with open(os.path.join(ROOT, "data", "stock_photos.json")) as f:
    photos = json.load(f)
os.makedirs(OUT, exist_ok=True)
for p in photos:
    dest = os.path.join(OUT, p["file"])
    if os.path.exists(dest):
        continue
    url = f"https://unsplash.com/photos/{p['id']}/download?force=true&w=1600"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        raw = urllib.request.urlopen(req, timeout=60).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(dest, "JPEG", quality=80, optimize=True, progressive=True)
        print("saved", p["file"], im.size)
    except Exception as e:
        print("failed", p["id"], e)
