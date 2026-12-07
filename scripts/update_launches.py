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
BUDGET = 15 * 60  # stop fetching details after 15 minutes; finish them on later runs
PHOTO_BUDGET = 30 * 60  # gallery photos and site plans continue until 30 minutes, the rest next night
GALLERY_MAX = 4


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


def rsc_text(page_html):
    """The page's embedded data (Next.js flight payload) as one string."""
    out = []
    for m in re.finditer(r'self\.__next_f\.push\(\[1,("(?:[^"\\]|\\.)*")\]\)', page_html):
        try:
            out.append(json.loads(m.group(1)))
        except ValueError:
            pass
    return "".join(out)


def json_after(blob, key):
    i = blob.find(key)
    if i < 0:
        return None
    try:
        return json.JSONDecoder().raw_decode(blob, i + len(key))[0]
    except ValueError:
        return None


def near(items, n):
    seen, out = set(), []
    for x in items if isinstance(items, list) else []:
        if not isinstance(x, dict):
            continue
        name = (x.get("name") or "").strip()
        key = re.sub(r"\(.*?\)", "", name).strip().lower()
        if not name or key in seen:
            continue
        seen.add(key)
        out.append([re.sub(r"^#\d+\s*", "", name), x.get("distance", "")])
        if len(out) >= n:
            break
    return out


def parse_extra(page_html):
    """Description, unit mix, nearby places, photos and site plan from the project page data."""
    blob = rsc_text(page_html)
    p = json_after(blob, '"project":')
    if not isinstance(p, dict):
        return {}
    D = lambda v: v if isinstance(v, dict) else {}
    L = lambda v: v if isinstance(v, list) else []
    S = lambda v: v if isinstance(v, str) else ""
    units = []
    for u in L(p.get("units")):
        if not isinstance(u, dict):
            continue
        pr = S(u.get("priceRange")).replace("$$", "$").strip()
        units.append({"type": S(u.get("type")), "size": S(u.get("size")), "price": "" if pr in ("—", "-", "$") else pr})
    lc = D(p.get("locationCategories"))
    nearby = {k: v for k, v in [("MRT / LRT", near(lc.get("mrtLrt"), 4)), ("Schools", near(lc.get("schools"), 5)),
                                ("Supermarkets", near(lc.get("supermarkets"), 3)), ("Clinics and hospitals", near(lc.get("healthCare"), 3))] if v}
    k = blob.find('"media":[{"kind"')
    media = L(json_after(blob[k:], '"media":')) if k >= 0 else []
    photos = [m["url"] for m in media if isinstance(m, dict) and m.get("kind") == "image" and isinstance(m.get("url"), str) and m["url"].startswith("http")]
    plans = [u for u in L(p.get("planImages")) if isinstance(u, str) and u.startswith("http")]
    psf = D(p.get("unitSummary")).get("minPsf")
    psf = psf if isinstance(psf, (int, float)) else None
    pc = p.get("planImagesCount")
    return {"description": S(p.get("description")).strip()[:2500], "unit_mix": units, "nearby": nearby,
            "address_full": S(p.get("locationAddress")).title(), "psf_from": round(psf) if psf else None,
            "plans_count": pc if isinstance(pc, int) else len(plans),
            "_photos": photos[:GALLERY_MAX + 1], "_plan": plans[0] if plans else ""}


def save_image(pid, src, name=None, size=960, quality=78):
    if not src:
        return ""
    rel = f"images/p/{name or pid}.jpg"
    dest = os.path.join(ROOT, rel)
    if os.path.exists(dest) and os.path.getsize(dest) > 1000:
        return rel
    try:
        from PIL import Image
        try:
            raw = get(f"{BASE}/api/media?url={urllib.parse.quote(src, safe='')}&w={1000 if size <= 1000 else 1600}", binary=True)
        except Exception:
            raw = get(src, binary=True, timeout=60)
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        im.thumbnail((size, size))
        os.makedirs(IMG_DIR, exist_ok=True)
        im.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)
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
        d, x = {}, {}
        if time.time() - START < BUDGET:
            try:
                page_html = get(f"{BASE}/projects/{c['id']}")
                d = parse_detail(page_html)
                try:
                    x = parse_extra(page_html)
                except Exception as e:
                    print(f"  extra details for {c['name']} not read ({e})")
            except Exception as e:
                print(f"  details for {c['name']} not read ({e})")
        if not x and old:
            x = {k: old[k] for k in ("description", "unit_mix", "nearby", "address_full", "psf_from", "plans_count", "gallery", "plan") if k in old}
        c.update({k: v for k, v in x.items() if not k.startswith("_")})
        c["_photos"], c["_plan"] = x.get("_photos", []), x.get("_plan", "")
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

    # gallery photos and site plan (saved once; later runs only fetch what's missing)
    for c in projects:
        photos, plan = c.pop("_photos", []), c.pop("_plan", "")
        if "gallery" not in c:
            c["gallery"] = []
        if photos or plan:
            late = time.time() - START > PHOTO_BUDGET  # out of time: list only photos already saved
            have = lambda name: os.path.exists(os.path.join(IMG_DIR, name + ".jpg"))
            gal = []
            for k, src in enumerate(photos[1:] if c.get("image") else photos, 1):
                if len(gal) >= GALLERY_MAX:
                    break
                name = f"{c['id']}-{k}"
                r = f"images/p/{name}.jpg" if have(name) else ("" if late else save_image(c["id"], src, name, 1100, 76))
                if r:
                    gal.append(r)
            c["gallery"] = gal
            if plan:
                name = f"{c['id']}-plan"
                c["plan"] = f"images/p/{name}.jpg" if have(name) else ("" if late else save_image(c["id"], plan, name, 1400, 82))

    # remove photos of projects no longer listed
    keep = {p["id"] for p in projects}
    if os.path.isdir(IMG_DIR):
        for fn in os.listdir(IMG_DIR):
            if fn.split("-")[0].split(".")[0] not in keep:
                os.remove(os.path.join(IMG_DIR, fn))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"source": f"{BASE}/projects", "updated": time.strftime("%Y-%m-%d"), "projects": projects}, f, ensure_ascii=False, indent=0)
    print(f"Launches: saved {len(projects)} projects, {sum(1 for p in projects if p['image'])} with photos")


if __name__ == "__main__":
    main()
