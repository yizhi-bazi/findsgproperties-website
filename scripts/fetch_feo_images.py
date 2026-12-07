"""Saves a resized copy of each FEO project photo to images/feo/<slug>.jpg, so pages load fast."""
import io, os, re, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from data import FEO_PHOTOS
from PIL import Image

ROOT = os.path.join(os.path.dirname(__file__), "..")
OUTD = os.path.join(ROOT, "images", "feo")
os.makedirs(OUTD, exist_ok=True)

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

for name, url in FEO_PHOTOS.items():
    if not url.startswith("http"):
        continue
    dest = os.path.join(OUTD, slugify(name) + ".jpg")
    if os.path.exists(dest):
        continue
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((1000, 1000))
        im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)
        print("saved", dest, im.size)
    except Exception as ex:
        print("skip", name, ex)
