"""Downloads listing photos named in LISTING_PHOTO_SOURCES into images/l/, resized for the web. Skips files already there."""
import io, os, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from data import LISTING_PHOTO_SOURCES
from PIL import Image

OUTD = os.path.join(os.path.dirname(__file__), "..", "images", "l")
os.makedirs(OUTD, exist_ok=True)
for name, url in LISTING_PHOTO_SOURCES.items():
    dest = os.path.join(OUTD, name)
    if os.path.exists(dest):
        continue
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.propertyguru.com.sg/"})
        im = Image.open(io.BytesIO(urllib.request.urlopen(req, timeout=40).read())).convert("RGB")
        im.thumbnail((1400, 1400))
        im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)
        print("saved", name, im.size)
    except Exception as ex:
        print("skip", name, ex)
