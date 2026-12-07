"""
Nightly copy of the new launch projects listed on our ERA agent site
(r058874e.eraagent.sg/projects) into data/launches.json, with one photo per project
saved to images/p/. Runs in GitHub Actions before the site is rebuilt.

If the ERA site can't be read, the previous data/launches.json is kept.
"""
import functools, html, io, json, os, re, sys, time, urllib.parse, urllib.request
print = functools.partial(print, flush=True)

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
BASE = "https://r058874e.eraagent.sg"
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"
OUT = os.path.join(ROOT, "data", "launches.json")
IMG_DIR = os.path.join(ROOT, "images", "p")


START = time.time()
BUDGET = 15 * 60  # stop fetching details/photos after 15 minutes; finish them on later runs


def get(url, binary=False, tries=2, timeout=25):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Language": "en-SG,en"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = r.read()
            return data if binary else data.decode("utf-8", errors="replace")
        except Exception as e:
            if i == tries - 1:
                raise
            print(f"  retry {url[:80]} ({e})")
            time.sleep(2 * (i + 1))


def texts(fragment):
    """Visible text pieces in document order (scripts and styles removed)."""
    fragment = re.sub(r"<(script|style|noscript|svg)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    return [html.unescape(t).strip() for t in re.findall(r">([^<>]+)<", fragment) if html.unescape(t).strip()]


CARD = re.compile(r'<a[^>]+href="/projects/(\d+)"[^>]*>(.*?)</a>', re.S)
LOC = re.compile(r"^D\d\d\s")
BEDS = re.compile(r"^(studio|\d)([\s,]*(studio|\d))*$", re.I)


def parse_cards(page_html):
    cards = []
    for pid, inner in CARD.findall(page_html):
        t = texts(inner)
        if not t:
            continue
        img = ""
        m = re.search(r'<img[^>]+src="([^"]+)"', inner)
        if m:
            src = html.unescape(m.group(1))
            q = urllib.parse.urlparse(src).query
            img = urllib.parse.parse_qs(q).get("url", [src])[0]
        c = {"id": pid, "name": t[0].title(), "price": None, "district": "", "area": "", "address": "",
             "beds": "", "type": "", "tenure": "", "image_src": img}
        for x in t[1:]:
            if x.startswith("$"):
                c["price"] = int(re.sub(r"[^\d]", "", x) or 0) or None
            elif LOC.match(x):
                d, _, addr = x.partition("•")
                c["district"], c["area"] = d.strip()[:3], d.strip()[4:]
                c["address"] = addr.strip().title()
            elif BEDS.match(x):
                c["beds"] = x
        spans = re.findall(r"<span[^>]*>([^<]+)</span>", inner)
        if len(spans) >= 2:
            c["type"], c["tenure"] = html.unescape(spans[-2]).strip(), html.unescape(spans[-1]).strip()
        elif len(spans) == 1:
            c["type"] = html.unescape(spans[0]).strip()
        cards.append(c)
    return cards


LABELS = ["Tenure", "Type", "Developer", "Units", "TOP"]


def parse_detail(page_html):
    t = texts(page_html)
    out = {}
    if "Project info" in t:
        i = t.index("Project info") + 1
        labels = []
        while i < len(t) and t[i] in LABELS:
            labels.append(t[i])
            i += 1
        for k, lab in enumerate(labels):
            if i + k < len(t):
                out[lab] = t[i + k]
    if "Starting From" in t:
        j = t.index("Starting From") + 1
        if j < len(t) and BEDS.match(t[j]):
            out["beds"] = t[j]
    return out


def save_image(pid, src):
    if not src:
        return ""
    rel = f"images/p/{pid}.jpg"
    dest = os.path.join(ROOT, rel)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return rel
    try:
        from PIL import Image
        try:
            raw = get(f"{BASE}/api/media?url={urllib.parse.quote(src, safe='')}&w=1000", binary=True)
        except Exception:
            raw = get(src, binary=True, timeout=60)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((960, 960))
        os.makedirs(IMG_DIR, exist_ok=True)
        im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
        return rel
    except Exception as e:
        print(f"  photo for {pid} not saved ({e})")
        return ""


def main():
    projects, seen = [], set()
    try:
        for page in range(1, 30):
            cards = [c for c in parse_cards(get(f"{BASE}/projects?page={page}")) if c["id"] not in seen]
            if not cards:
                break
            for c in cards:
                seen.add(c["id"])
            projects.extend(cards)
            print(f"  list page {page}: {len(cards)} projects")
            time.sleep(0.5)
    except Exception as e:
        print(f"Launches: could not read the project list ({e}); keeping previous data")
        return
    if len(projects) < 10:
        print(f"Launches: only {len(projects)} projects found, keeping previous data")
        return
    print(f"Launches: {len(projects)} projects")

    previous = {}
    try:
        with open(OUT, encoding="utf-8") as f:
            previous = {p["id"]: p for p in json.load(f)["projects"]}
    except (FileNotFoundError, ValueError, KeyError):
        pass
    for n, c in enumerate(projects, 1):
        old = previous.get(c["id"], {})
        d = {}
        if time.time() - START < BUDGET:
            try:
                d = parse_detail(get(f"{BASE}/projects/{c['id']}"))
            except Exception as e:
                print(f"  details for {c['name']} not read ({e})")
        if not d and old:  # keep what we had
            d = {"Developer": old.get("developer", ""), "Units": str(old.get("units") or ""), "TOP": old.get("top", ""), "beds": old.get("beds", "")}
        if n % 20 == 0:
            print(f"  {n}/{len(projects)} projects read")
        c["developer"] = d.get("Developer", "")
        c["units"] = int(re.sub(r"[^\d]", "", d.get("Units", "")) or 0) or None
        c["top"] = d.get("TOP", "")
        c["type"] = d.get("Type") or c["type"]
        c["tenure"] = d.get("Tenure") or c["tenure"]
        if not c["type"] or re.search(r"freehold|leasehold|\byrs?\b", c["type"], re.I):
            c["type"] = "Residential"
        c["beds"] = d.get("beds") or c["beds"]
        m = re.search(r"(19|20)\d\d", c["top"])
        c["top_year"] = int(m.group(0)) if m else None
        src = c.pop("image_src")
        c["image"] = save_image(c["id"], src) if time.time() - START < BUDGET else (old.get("image") or "")
        time.sleep(0.25)

    projects = [p for p in projects if p.get("district")]  # Singapore projects only
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"source": f"{BASE}/projects", "updated": time.strftime("%Y-%m-%d"), "projects": projects}, f, ensure_ascii=False, indent=0)
    print(f"Launches: saved {len(projects)} projects, {sum(1 for p in projects if p['image'])} with photos")


if __name__ == "__main__":
    main()
