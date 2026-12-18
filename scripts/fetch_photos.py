"""Download the free-licence area photos listed in scripts/area_photos.json into images/area/,
resized to 2000 px wide. Run by the 'Fetch photos' workflow, since Wikimedia limits shared servers."""
import json, os, time, urllib.request, urllib.error, io
from PIL import Image
UA = {"User-Agent": "FindSGPropertiesBot/1.0 (https://findsgproperties.com) GitHub-Actions"}
os.makedirs("images/area", exist_ok=True)
for fn, m in json.load(open("scripts/area_photos.json")).items():
    out = os.path.join("images/area", fn)
    if os.path.exists(out):
        continue
    for i in range(6):
        try:
            data = urllib.request.urlopen(urllib.request.Request(m["url"], headers=UA), timeout=120).read()
            break
        except urllib.error.HTTPError as ex:
            print("retry", ex.code, fn); time.sleep(30 * (i + 1))
    else:
        print("FAILED", fn); continue
    im = Image.open(io.BytesIO(data)).convert("RGB")
    if im.width > 2000:
        im = im.resize((2000, round(im.height * 2000 / im.width)), Image.LANCZOS)
    im.save(out, quality=84, optimize=False, progressive=True)
    print("ok", fn, im.size)
    time.sleep(5)
