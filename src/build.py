"""Builds the static FindSGProperties.com site into ../site from data.py."""
import json, os, html, re, urllib.parse
from collections import defaultdict
from datetime import date
from data import *
# Hold back a listing until its photos have been saved locally (see scripts/fetch_listing_photos.py).
LISTINGS = [l for l in LISTINGS if not any(i in LISTING_PHOTO_SOURCES and not os.path.exists(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "images", "l", i)) for i in l.get("images", []))]
import hashlib as _hl
def _ver(f):
    try: return _hl.md5(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), f),"rb").read()).hexdigest()[:8]
    except OSError: return "1"
V_CSS, V_APP, V_TX, V_EC = _ver("assets/style.css"), _ver("assets/app.js"), _ver("assets/transactions.js"), _ver("assets/ec.js")
from images_map import localize

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
S = SITE
e = html.escape
TODAY = date.today().isoformat()
LOGO = asset("findsgproperties-logo-mk39QRBx1yCB4jQN.jpeg", 200)

def wa(text=None, number=None):
    n = number or S["wa"]
    if not text:
        return f"https://wa.me/{n}"
    from urllib.parse import quote
    return f"https://wa.me/{n}?text={quote(text)}"

def price_text(l):
    return f"S${l['price']:,}" if l.get("price") else "Price on request"


SENT_FROM = "(Sent from findsgproperties.com)"

def listing_brief(l):
    bits = [l.get("type_label"), f"{l['beds']} bed, {l['baths']} bath" if l.get("beds") else "", f"{l['sqft']:,} sqft" if l.get("sqft") else "", l.get("floor")]
    return (f"- {l['title']} ({l['district']}, {l.get('area','')})\n- " + ", ".join(b for b in bits if b) +
            f"\n- Asking {price_text(l)}")

def launch_brief(p):
    loc = ", ".join(x for x in [p.get("district"), p.get("area") or p.get("address")] if x)
    bits = [p.get("type"), p.get("tenure"), beds_text(p.get("beds")), f"{p['units']:,} units" if p.get("units") else "", ("TOP " + p["top"].replace(" of ", " ")) if p.get("top") else ""]
    lines = [f"- {p['name']}" + (f" ({loc})" if loc else ""), "- " + ", ".join(b for b in bits if b)]
    lines.append(f"- From S${p['price']:,}" if p.get("price") else "- Price: please advise")
    return "\n".join(lines)

# ---------------------------------------------------------------- HDB town data (from data/hdb, refreshed nightly)
def town_slug(t):
    import re
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

def town_title(t):
    return " ".join(w.capitalize() if w not in ("/",) else w for w in t.lower().replace("/", " / ").split()).replace(" / ", "/")

_TOWNS = None
def hdb_towns():
    """{town: stats} for towns with enough recent sales. Months run to the last complete month."""
    global _TOWNS
    if _TOWNS is not None:
        return _TOWNS
    _TOWNS = {}
    base = os.path.join(OUT, "data", "hdb")
    try:
        names = json.load(open(os.path.join(base, "index.json"), encoding="utf-8"))["towns"]
    except (FileNotFoundError, ValueError, KeyError):
        return _TOWNS
    this_m = date.today().strftime("%Y-%m")
    for t in names:
        try:
            d = json.load(open(os.path.join(base, t.replace("/", "-").replace(" ", "_") + ".json"), encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            continue
        months = d["months"]
        end = len(months)
        while end and months[end - 1] >= this_m:
            end -= 1
        if end < 24:
            continue
        def agg(series, a, b):
            n = sum(x[0] for x in series[a:b]); tot = sum(x[0] * x[1] for x in series[a:b])
            return n, (tot / n if n else 0)
        types = {}
        for ft, ser in d["series"].items():
            n1, a1 = agg(ser, end - 12, end); n0, a0 = agg(ser, end - 24, end - 12)
            types[ft] = {"n": n1, "avg": a1, "prev": a0, "chg": ((a1 / a0 - 1) * 100) if (a0 and n1 >= 5 and n0 >= 5) else None}
        if types.get("ALL", {}).get("n", 0) < 20:
            continue
        # quarterly averages for the last 5 years, per main flat type
        q = {}
        start = max(0, end - 60)
        for ft in ("ALL", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE"):
            ser = d["series"].get(ft)
            if not ser:
                continue
            pts = []
            for i in range(start, end, 3):
                n, a = agg(ser, i, min(i + 3, end))
                pts.append(round(a) if n >= 3 else None)
            q[ft] = pts
        labels = []
        for i in range(start, end, 3):
            y, m = months[i].split("-")
            labels.append(f"Q{(int(m) - 1) // 3 + 1} {y}")
        _TOWNS[t] = {"types": types, "q": q, "labels": labels, "from": months[end - 12], "to": months[end - 1]}
    return _TOWNS

def month_name(m):
    y, mm = m.split("-")
    return date(int(y), int(mm), 1).strftime("%b %Y")

def plate(d, big=False):
    return f'<span class="plate{" big" if big else ""}">District {int(d[1:])}</span>'

ICONS = {
    "fb": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 8V6.3c0-.8.2-1.3 1.4-1.3H17V2h-2.7C11 2 10 4 10 6.6V8H8v3h2v11h4V11h2.7l.3-3z"/></svg>',
    "ig": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7a5 5 0 100 10 5 5 0 000-10zm0 8.2a3.2 3.2 0 110-6.4 3.2 3.2 0 010 6.4zM17.3 5.5a1.2 1.2 0 100 2.4 1.2 1.2 0 000-2.4zM12 3.8c2.7 0 3 0 4 .1 2.7.1 4 1.4 4.1 4.1.1 1 .1 1.3.1 4s0 3-.1 4c-.1 2.7-1.4 4-4.1 4.1-1 .1-1.3.1-4 .1s-3 0-4-.1c-2.7-.1-4-1.4-4.1-4.1-.1-1-.1-1.3-.1-4s0-3 .1-4C4 5.3 5.3 4 8 3.9c1-.1 1.3-.1 4-.1zM12 2C9.3 2 9 2 7.9 2.1 4.2 2.2 2.2 4.2 2.1 7.9 2 9 2 9.3 2 12s0 3 .1 4.1c.1 3.7 2.1 5.7 5.8 5.8 1.1.1 1.4.1 4.1.1s3 0 4.1-.1c3.7-.1 5.7-2.1 5.8-5.8.1-1.1.1-1.4.1-4.1s0-3-.1-4.1c-.1-3.7-2.1-5.7-5.8-5.8C15 2 14.7 2 12 2z"/></svg>',
    "tt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M16.6 2h-3.3v13.2a2.9 2.9 0 11-2.9-2.9c.3 0 .6 0 .8.1V9a6.3 6.3 0 105.4 6.2V8.5a8 8 0 004.4 1.4V6.6a4.6 4.6 0 01-4.4-4.6z"/></svg>',
    "wa": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2a10 10 0 00-8.6 15.1L2 22l5-1.3A10 10 0 1012 2zm0 18.2c-1.5 0-3-.4-4.3-1.2l-.3-.2-3 .8.8-2.9-.2-.3A8.2 8.2 0 1112 20.2zm4.5-6.1c-.2-.1-1.5-.7-1.7-.8s-.4-.1-.6.1-.7.8-.8 1-.3.2-.5.1a6.7 6.7 0 01-3.3-2.9c-.3-.4.2-.4.7-1.4.1-.2 0-.3 0-.4l-.8-1.8c-.2-.5-.4-.4-.6-.4h-.5a1 1 0 00-.7.3 3 3 0 00-.9 2.2 5.2 5.2 0 001.1 2.8 11.9 11.9 0 004.6 4c1.7.7 2.4.8 3.2.7.5-.1 1.5-.6 1.8-1.2s.2-1.1.1-1.2-.2-.2-.4-.3z"/></svg>',
    "heart": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5s-7.5-4.6-7.5-10.3A4.3 4.3 0 0112 7.6a4.3 4.3 0 017.5 2.6c0 5.7-7.5 10.3-7.5 10.3z"/></svg>',
}

NAV = [
    ("listings.html", "Buy"),
    ("sell.html", "Sell"),
    ("new-launches.html", "New launches"),
    ("executive-condominiums.html", "ECs"),
    ("feo-deals.html", "FEO deals"),
    ("transactions.html", "Past transactions"),
    ("calculators.html", "Calculators"),
    ("news.html", "News"),
]

BRAND_SUFFIX = " | FindSGProperties.com"
SECTIONS = {"hdb": ("transactions", "Past transactions"), "new-launches": ("new-launches", "New launches"),
            "listings": ("listings", "Buy"), "knowledge": ("knowledge", "Property knowledge")}

def seo_title(t):
    t = " ".join(t.split())
    if len(t) > 60 and t.endswith(BRAND_SUFFIX):   # Google cuts titles at about 60 characters: drop the brand first
        t = t[:-len(BRAND_SUFFIX)]
    return t

def seo_desc(d):
    d = " ".join((d or "").split())
    if len(d) <= 160:
        return d
    cut = d[:160]
    end = max(cut.rfind(". "), cut.rfind("? "), cut.rfind("! "))
    if end >= 90:
        return cut[:end + 1]
    return cut[:157].rsplit(" ", 1)[0].rstrip(",;:–-") + "…"

def crumbs_schema(title, path):
    slug = path.replace(".html", "")
    if slug in ("index", "404"):
        return None
    name = " ".join(title.split()).replace(BRAND_SUFFIX, "")
    for sep in (" – ", " | ", ": "):
        name = name.split(sep)[0]
    items = [("FindSGProperties.com", S["url"] + "/")]
    sec = SECTIONS.get(slug.split("/")[0]) if "/" in slug else None
    if sec:
        items.append((sec[1], f"{S['url']}/{sec[0]}"))
    items.append((name, f"{S['url']}/{slug}"))
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}

def ga_tag():
    gid = S.get("ga_id")
    if not gid:
        return ""
    return (f'\n<script async src="https://www.googletagmanager.com/gtag/js?id={gid}"></script>'
            f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{gid}');</script>")

def head(title, desc, path, root, image=None, schema=None):
    full_title = " ".join(title.split())
    title, desc = seo_title(title), seo_desc(desc)
    bc = crumbs_schema(full_title, path)
    canon = S["url"] + "/" + (path.replace(".html", "") if path != "index.html" else "")
    img = image or asset("findsgproperties-logo-banner-A0xwLQQpWai4pWVk.png", 1200)
    sch = "".join(f'<script type="application/ld+json">{json.dumps(x)}</script>' for x in ((schema if isinstance(schema, list) else [schema]) + [bc]) if x)
    return f"""<!DOCTYPE html>
<html lang="en-SG" data-root="{root}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="FindSGProperties.com">
<meta property="og:title" content="{e(full_title.replace(BRAND_SUFFIX, ""))}">
<meta property="og:locale" content="en_SG">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{LOGO}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/style.css?v={V_CSS}">
{sch}{ga_tag()}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
"""

def header(active, root):
    links = "".join(
        f'<a href="{root}{h}"{" aria-current=\"page\"" if h == active else ""}>{t}</a>' for h, t in NAV)
    return f"""<div class="strip mq-strip"><div class="mq"><span>No agent fees for private property buyers. <a href="{wa('Hi, I saw the no agent fee offer for private property buyers on FindSGProperties.com.')}" target="_blank" rel="noopener">Ask us on WhatsApp</a></span><span>Free shortlist from your requirements</span><span>Data from official sources: HDB and URA</span><span class="dup" aria-hidden="true"><span>No agent fees for private property buyers. <a href="{wa('Hi, I saw the no agent fee offer for private property buyers on FindSGProperties.com.')}" target="_blank" rel="noopener">Ask us on WhatsApp</a></span><span>Free shortlist from your requirements</span><span>Data from official sources: HDB and URA</span></span></div></div>
<header class="site-header">
  <div class="wrap" style="position:relative">
    <a class="brand" href="{root}index.html" aria-label="FindSGProperties.com home"><img src="{LOGO}" alt="" width="44" height="44"><span>FindSG<b>Properties</b></span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
    <nav class="nav" id="nav" aria-label="Main">{links}</nav>
    <div class="header-actions">
      <button class="shortlist-btn" type="button" aria-haspopup="dialog">{ICONS['heart'].replace('<svg', '<svg width="16" height="16" style="fill:var(--red)"')}<span class="label">Shortlist</span><span class="count">0</span></button>
    </div>
  </div>
</header>
<main id="main">
"""

SRC_HDB = ("Source: Housing & Development Board (HDB) resale flat prices, retrieved from data.gov.sg, the Singapore Government's "
           "official open data portal, and updated nightly. Contains information from the Resale Flat Prices dataset accessed "
           f"on {date.today().strftime('%-d %b %Y')} from data.gov.sg, made available under the terms of the Singapore Open Data Licence version 1.0.")
SRC_URA = ("Source: Urban Redevelopment Authority (URA) private residential transactions (caveats lodged), retrieved from URA's "
           "official data service and updated as URA publishes.")
SRC_BOTH = ("Transaction data on this site is retrieved from official government sources: HDB resale flat prices from data.gov.sg "
            "(Singapore Open Data Licence version 1.0) and URA private residential transactions from URA's official data service. "
            "Past prices do not guarantee future values.")

def cea_line():
    return (f"Salesperson: {S['agent']}, Salesperson Registration Number {S['agent_reg']}, tel {S['phone']} · "
            f"Estate Agent: {S['agency']}, Estate Agent Licence Number {S['agency_licence']}")

def footer(root, extra_js=""):
    return f"""</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="brand" href="{root}index.html" style="color:#fff"><span>FindSG<b>Properties</b></span></a>
        <p style="margin-top:12px">HDB, condo and landed homes in Singapore, with the numbers worked out for you.</p>
        <div class="social">
          <a href="{S['facebook']}" target="_blank" rel="noopener" aria-label="Facebook">{ICONS['fb']}</a>
          <a href="{S['instagram']}" target="_blank" rel="noopener" aria-label="Instagram">{ICONS['ig']}</a>
          <a href="{S['tiktok']}" target="_blank" rel="noopener" aria-label="TikTok">{ICONS['tt']}</a>
        </div>
      </div>
      <div><h4>Buy</h4><ul>
        <li><a href="{root}listings.html">Resale listings</a></li>
        <li><a href="{root}new-launches.html">New launches</a></li>
        <li><a href="{root}executive-condominiums.html">Executive condos</a></li>
        <li><a href="{root}feo-deals.html">Far East deals</a></li></ul></div>
      <div><h4>Plan</h4><ul>
        <li><a href="{root}calculators.html#stamp-duty-calc">Stamp duty</a></li>
        <li><a href="{root}calculators.html#mortgage-calc">Mortgage</a></li>
        <li><a href="{root}calculators.html#afford-calc">Affordability</a></li>
        <li><a href="{root}sell.html">Sell your home</a></li>
        <li><a href="{root}transactions.html">Past transactions</a></li>
        <li><a href="{root}knowledge.html">Property knowledge</a></li>
        <li><a href="{root}transactions.html#towns">HDB prices by town</a></li>
        <li><a href="{root}find-a-home.html">Tell us what you need</a></li></ul></div>
      <div><h4>Contact</h4><ul>
        <li><a href="{wa()}" target="_blank" rel="noopener">WhatsApp {S['phone']}</a></li>
        <li><a href="tel:{S['phone'].replace(' ', '')}">Call {S['phone']}</a></li>
        <li><a href="mailto:{S['email']}">{S['email']}</a></li></ul></div>
    </div>
    <p class="small data-src">{e(SRC_BOTH)}</p>
    <div class="legal">
      <span>{e(cea_line())}</span>
      <span class="copy-line">© {date.today().year} FindSGProperties.com · <a href="{root}privacy.html">Privacy</a></span>
    </div>
  </div>
</footer>
<a class="wa-float" href="{wa('Hi, I have a question about a property.')}" target="_blank" rel="noopener" aria-label="Chat with us on WhatsApp">{ICONS['wa']}<span>WhatsApp us</span></a>
<div class="scrim"></div>
<aside class="drawer" role="dialog" aria-modal="true" aria-label="Your shortlist" aria-hidden="true">
  <header><h3 style="margin:0">Your shortlist</h3><button class="btn ghost small" type="button" data-close-drawer>Close</button></header>
  <div class="items" id="drawer-items"></div>
  <footer><a id="send-shortlist" class="btn wa" style="width:100%" target="_blank" rel="noopener" href="#" hidden>Send shortlist to us</a></footer>
</aside>
<script src="{root}assets/listings.js"></script>
<script src="{root}assets/app.js?v={V_APP}"></script>
{extra_js}
</body>
</html>
"""

def page(path, title, desc, body, active=None, root="", image=None, schema=None, extra_js=""):
    out = head(title, desc, path, root, image, schema) + header(active, root) + body + footer(root, extra_js)
    out = localize(out, root, S["url"])
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(out)

def yt(vid, label):
    return (f'<button class="yt" type="button" data-id="{vid}" aria-label="Play video: {e(label)}">'
            f'<img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" loading="lazy"></button>')

def listing_card(l, root, order):
    facts = []
    if l.get("beds"): facts.append(f"{l['beds']} bed")
    if l.get("baths"): facts.append(f"{l['baths']} bath")
    if l.get("sqft"): facts.append(f"{l['sqft']:,} sqft")
    search = " ".join([l["title"], l["area"], l["district"], l["type_label"]]).lower()
    pc = "price" if l.get("price") else "price ask"
    return f"""<article class="listing-card" data-type="{l['type']}" data-region="{l['district']}" data-beds="{l.get('beds') or 0}" data-price="{l.get('price') or ''}" data-size="{l.get('sqft') or 0}" data-order="{order}" data-search="{e(search)}">
  <div class="photo"><img src="{ecom(l['images'][0], 640)}" alt="{e(l['title'])}, {e(l['area'])}" loading="lazy">{plate(l['district'])}</div>
  <button class="heart" type="button" data-id="{l['id']}" data-name="{e(l['title'])}" aria-pressed="false" aria-label="Save {e(l['title'])} to shortlist">{ICONS['heart']}</button>
  <div class="body">
    <span class="type-chip">{e(l['type_label'])}</span>
    <h3><a href="{root}listings/{l['id']}.html">{e(l['title'])}</a></h3>
    <div class="facts"><span>{e(l['area'])}</span>{''.join(f'<span>{f}</span>' for f in facts)}</div>
    <div class="{pc}">{price_text(l)}</div>
  </div>
</article>"""

# free-licence area photos (from Wikimedia Commons); each needs its credit and licence shown
try:
    AREA = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "area_photos.json"), encoding="utf-8"))
except (FileNotFoundError, ValueError):
    AREA = {}

def area_credit(f):
    m = AREA.get(f) or {}
    return (f'Photo: <a href="{e(m.get("page", ""))}" target="_blank" rel="noopener">{e(m.get("artist", ""))}</a>, '
            f'<a href="{e(m.get("licurl", ""))}" target="_blank" rel="noopener">{e(m.get("license", ""))}</a>, via Wikimedia Commons (resized)')

def area_fig(f, cap, root):
    return (f'<figure class="area-fig"><img src="{root}images/area/{f}" alt="{e(cap)}" loading="lazy">'
            f'<figcaption>{e(cap)}<span>{area_credit(f)}</span></figcaption></figure>')

# The River Opus 3D surroundings block, pasted as supplied (src/snippets/river-opus-3d.html)
FILI289 = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets", "fili-289g.html"), encoding="utf-8").read()
OC3D = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets", "one-chuan-grove-3d.html"), encoding="utf-8").read()
RO3D = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "snippets", "river-opus-3d.html"), encoding="utf-8").read()

def area_gallery(p, name, root):
    ph = [x for x in (p.get("area_photos") or []) if x[0] in AREA]
    if not ph:
        return ""
    return (f'<h2>Around {e(name)}</h2><p class="small">Photos of the neighbourhood today. The project itself hasn\'t been built yet, and the developer hasn\'t released its artist\'s impressions.</p>'
            f'<div class="area-gal">{"".join(area_fig(f, c, root) for f, c in ph)}</div>')

def home_launch_band():
    h = HOME_LAUNCH
    if not h or date.today().isoformat() > h.get("until", "9999"):
        return ""
    L = load_launches() or {}
    p = next((x for x in L.get("projects", []) if x["name"].lower() == h["name"].lower()), None)
    if not p:
        return ""
    name = p["name"]
    stats = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in h.get("stats", []))
    big = e(h.get("big", ""))
    # three layers of river, each a repeating wave twice the band's width, drifting sideways
    def wave(y, amp, n):
        d = f"M0 {y}"
        for i in range(n * 2):
            x0 = i * 1600 / n
            d += f" Q{x0 + 400 / n:.0f} {y - amp} {x0 + 800 / n:.0f} {y} T{x0 + 1600 / n:.0f} {y}"
        return d + " V200 H0 Z"
    waves = "".join(f'<svg class="lb-w lb-w{i}" viewBox="0 0 3200 200" preserveAspectRatio="none" aria-hidden="true"><path d="{wave(y, a, n)}"/></svg>'
                    for i, (y, a, n) in enumerate([(120, 22, 3), (140, 16, 4), (158, 10, 5)], 1))
    reg = wa(f"Hi, I would like to register my interest in {name}.")
    ph = h.get("photo") if h.get("photo") in AREA else None
    bg = f'<img class="lb-bg" src="images/area/{ph}" alt="" aria-hidden="true">' if ph else ""
    cred = f'<p class="lb-cred">{area_credit(ph)}</p>' if ph else ""
    return f"""<section class="lb{' lb-photo' if ph else ''}" aria-labelledby="lb-h">
  {bg}<div class="lb-glow" aria-hidden="true"></div>{waves}{cred}
  <div class="wrap lb-in">
    <div class="lb-txt">
      <p class="lb-eye">{e(h.get("eyebrow", "Upcoming new launch"))}</p>
      <h2 id="lb-h"><span>{e(name)}</span></h2>
      <p class="lb-line">{e(h["line"])}</p>
      <ul class="lb-stats">{stats}</ul>
      <p class="lb-actions"><a class="btn red" href="new-launches/{p["slug"]}.html">See {e(name)}</a> <a class="btn lb-ghost" href="{reg}" target="_blank" rel="noopener">Register interest on WhatsApp</a>{f' <a class="btn lb-ghost" href="new-launches/{p["slug"]}.html#river-opus-3d">Explore in 3D</a>' if p["slug"] == "the-river-opus" else ""}</p>
    </div>
    {f'<p class="lb-big" aria-hidden="true">{big}</p>' if big else ""}
  </div>
</section>
<script>(function(){{var b=document.querySelector(".lb");if(!b)return;if(!("IntersectionObserver" in window)){{b.classList.add("lb-on");return;}}var o=new IntersectionObserver(function(x){{if(x[0].isIntersecting){{b.classList.add("lb-on");o.disconnect();}}}},{{threshold:.25}});o.observe(b);}})();</script>"""

def contact_section(root, heading="Questions about a property?", intro="Tell us what you're looking for, or ask about any listing. We usually reply on WhatsApp within the day."):
    return f"""<section class="section grey" id="contact">
  <div class="wrap contact-grid">
    <div>
      <h2>{heading}</h2>
      <p class="muted">{intro}</p>
      <ul class="contact-list">
        <li><strong>WhatsApp or call</strong><a href="{wa()}" target="_blank" rel="noopener">{S['phone']}</a></li>
        <li><strong>Email</strong><a href="mailto:{S['email']}">{S['email']}</a></li>
        <li><strong>Showflat viewings</strong>Daily, 10am to 7pm, by appointment</li>
        <li><strong>Office</strong><span>{S['office']}<br><span class="small muted">Registered office for mail. Meetings by appointment only.</span></span></li>
      </ul>
      <p class="cea">{e(cea_line())}</p>
    </div>
    <form class="panel" data-wa="Hi, I'm enquiring via FindSGProperties.com." novalidate>
      <div class="form-grid">
        <div class="field"><label for="c-name">Your name</label><input id="c-name" name="name" data-label="Name" autocomplete="name" required></div>
        <div class="field"><label for="c-phone">Mobile number</label><input id="c-phone" name="phone" data-label="Mobile" type="tel" autocomplete="tel" inputmode="tel"></div>
      </div>
      <div class="field"><label for="c-want">I'm looking to</label>
        <select id="c-want" name="want" data-label="Looking to"><option>Buy a resale home</option><option>Buy a new launch</option><option>Buy an EC</option><option>Sell my home</option><option>Rent out my home</option><option>Get a price review</option></select></div>
      <div class="field"><label for="c-msg">Message</label><textarea id="c-msg" name="msg" data-label="Message" required placeholder="Area, budget, number of rooms, timeline…"></textarea></div>
      <button class="btn wa" type="submit">{ICONS['wa'].replace('<svg', '<svg width="20" height="20" style="fill:#fff"')} Send on WhatsApp</button>
      <p class="small muted" style="margin:10px 0 0">Opens WhatsApp with your message filled in. Nothing is sent until you press send there.</p>
    </form>
  </div>
</section>"""

# ---------------------------------------------------------------- listings.js
os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
with open(os.path.join(OUT, "assets", "listings.js"), "w") as f:
    f.write("window.FSP=" + json.dumps({"ura": URA_FEED, "hdb": HDB_RESOURCE, "hdbBackup": URA_FEED.replace("/ura/transactions", "/hdb/transactions")}) + ";\n")
    f.write("window.LISTINGS=" + json.dumps([
        {"id": l["id"], "title": l["title"], "priceText": price_text(l), "thumb": localize(ecom(l["images"][0], 200))} for l in LISTINGS
    ]) + ";")

AGENT_SCHEMA = {
    "@context": "https://schema.org", "@type": "RealEstateAgent", "name": "FindSGProperties.com",
    "url": S["url"], "telephone": S["phone"], "email": S["email"], "image": LOGO,
    "areaServed": "Singapore",
    "parentOrganization": {"@type": "Organization", "name": S["agency"]},
    "sameAs": [S["facebook"], S["instagram"], S["tiktok"]],
}


# ---------------------------------------------------------------- home value (WhatsApp request page)
HDB_TOWNS = ["Ang Mo Kio", "Bedok", "Bishan", "Bukit Batok", "Bukit Merah", "Bukit Panjang", "Bukit Timah", "Central Area", "Choa Chu Kang", "Clementi", "Geylang", "Hougang", "Jurong East", "Jurong West", "Kallang/Whampoa", "Marine Parade", "Pasir Ris", "Punggol", "Queenstown", "Sembawang", "Sengkang", "Serangoon", "Tampines", "Toa Payoh", "Woodlands", "Yishun"]
DISTRICTS_HV = [('01', 'Raffles Place, Marina'), ('02', 'Tanjong Pagar, Chinatown'), ('03', 'Tiong Bahru, Queenstown'), ('04', 'Telok Blangah, HarbourFront'), ('05', 'Pasir Panjang, Clementi'), ('06', 'City Hall, Clarke Quay'), ('07', 'Beach Road, Bugis'), ('08', 'Farrer Park, Little India'), ('09', 'Orchard, River Valley'), ('10', 'Bukit Timah, Holland'), ('11', 'Novena, Newton'), ('12', 'Balestier, Toa Payoh'), ('13', 'Macpherson, Potong Pasir'), ('14', 'Geylang, Eunos'), ('15', 'Katong, Marine Parade'), ('16', 'Bedok, Upper East Coast'), ('17', 'Changi, Loyang'), ('18', 'Tampines, Pasir Ris'), ('19', 'Serangoon, Hougang, Punggol'), ('20', 'Bishan, Ang Mo Kio'), ('21', 'Upper Bukit Timah, Clementi Park'), ('22', 'Jurong, Boon Lay'), ('23', 'Bukit Batok, Bukit Panjang'), ('24', 'Lim Chu Kang, Tengah'), ('25', 'Kranji, Woodlands'), ('26', 'Upper Thomson, Springleaf'), ('27', 'Yishun, Sembawang'), ('28', 'Seletar, Yio Chu Kang')]
def hv_fields(px, need_addr):
    towns = "".join(f"<option>{t}</option>" for t in HDB_TOWNS)
    addr = f"""
      <div class="field"><label for="{px}-addr">Block and street, or condo name</label><input id="{px}-addr" name="addr" data-label="Address" required placeholder="e.g. Blk 679 Choa Chu Kang Crescent"></div>
      <div class="field"><label for="{px}-unit">Unit number</label><input id="{px}-unit" name="unit" data-label="Unit number" required placeholder="e.g. #08-123"><span class="hint">Used only to find sales of similar units in your block. We never publish it.</span></div>""" if need_addr else f"""
      <div class="field hv-hdb"><label for="{px}-town">HDB town</label><select id="{px}-town" name="estate" data-label="Estate"><option value="">Choose your town</option>{towns}</select></div>
      <div class="field hv-pte" hidden><label for="{px}-area">Estate, area or condo name</label><input id="{px}-area" data-label="Estate" placeholder="Condo name or area, e.g. Bishan, Seletar"></div>"""
    return f"""
      <fieldset class="hv-kind"><legend>Your home is</legend>
        <label><input type="radio" name="kind" value="HDB flat" data-label="Property" checked> HDB flat</label>
        <label><input type="radio" name="kind" value="Private property" data-label="Property"> Private: condo, EC or landed</label>
      </fieldset>
      <div class="field"><label for="{px}-type">Type of property</label><select id="{px}-type" name="type" data-label="Type" required></select></div>{addr}"""

hv_body = f"""
<section class="page-head"><div class="wrap"><h1>What's my home worth?</h1><p>Two free ways to find out, for HDB flats, condos, ECs and landed homes: ask us for a price review of your home on WhatsApp, or see the latest sales in your estate right now.</p></div></section>
<section class="section"><div class="wrap hv-grid">
  <form class="panel review-form hv-form" id="hv-review" data-wa="Hi, I'd like a free price review of my home." novalidate>
    <p class="hv-step">Option 1</p>
    <h2>Get a price review of my home</h2>
    <p class="small muted">We look at recent sales of similar units in your block or development and send you a likely price range and a short report.</p>
    {hv_fields("r", True)}
    <div class="field"><label for="r-name">Your name (optional)</label><input id="r-name" name="name" data-label="Name" autocomplete="name"></div>
    <button class="btn wa" type="submit" style="width:100%">Send on WhatsApp</button>
  </form>
  <div class="hv-or" aria-hidden="true"><span>Or</span></div>
  <form class="panel review-form hv-form" id="hv-estate" novalidate>
    <p class="hv-step">Option 2</p>
    <h2>Just show me recent sales in my estate</h2>
    <p class="small muted">Rather not share your address? Choose the type of home and the estate, and see the latest sales there right away. No WhatsApp needed.</p>
    {hv_fields("e", False)}
    <button class="btn red" type="submit" style="width:100%">Show recent sales</button>
  </form>
  <p class="small muted hv-note">For Option 1, nothing is sent until you press send in WhatsApp. We use your details only to prepare what you asked for. Figures come from HDB resale records (data.gov.sg) and URA caveat records; they are estimates from past sales, not a formal valuation by a licensed valuer.</p>
</div></section>
<section class="section hv-out" id="hv-out" hidden aria-live="polite" data-wa-number="{S["wa"]}" data-districts='{json.dumps(DISTRICTS_HV)}'></section>
<script>(function(){{
var T={{"HDB flat":["2-room flat","3-room flat","4-room flat","5-room flat","Executive flat","Multi-generation flat"],"Private property":["Condo or apartment","Executive condo (EC)","Terrace house","Semi-detached house","Detached house (bungalow)","Strata landed (cluster house)"]}};
document.querySelectorAll(".hv-form").forEach(function(f){{
  var sel=f.querySelector("select[name=type]");
  function sync(){{
    var k=f.querySelector("input[name=kind]:checked").value,cur=sel.value;
    sel.innerHTML=T[k].map(function(t){{return "<option"+(t===cur?" selected":"")+">"+t+"</option>";}}).join("");
    if(k==="HDB flat"&&T[k].indexOf(cur)<0)sel.value="4-room flat";
    var h=f.querySelector(".hv-hdb"),p=f.querySelector(".hv-pte");
    if(h&&p){{var hs=h.querySelector("select"),pi=p.querySelector("input"),isH=k==="HDB flat";
      h.hidden=!isH;p.hidden=isH;
      if(isH){{hs.name="estate";hs.required=true;pi.removeAttribute("name");pi.required=false;}}
      else{{pi.name="estate";pi.required=true;hs.removeAttribute("name");hs.required=false;}}}}
  }}
  f.addEventListener("change",function(e){{if(e.target.name==="kind")sync();}});sync();
}});
}})();</script>
"""
page("home-value.html", "What's My Home Worth? Free Price Review for HDB, Condo & Landed | FindSGProperties.com",
     "Find out what your HDB flat, condo, EC or landed home is worth: a free price review, or the last 3 years of sales in your estate with charts, sent to you on WhatsApp.",
     hv_body, "sell.html", extra_js='<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"></script><script src="assets/home-value.js?v='+_ver("assets/home-value.js")+'"></script>')

# ---------------------------------------------------------------- home
districts = sorted({l["district"] for l in LISTINGS})
dist_opts = "".join(f'<option value="{d}">{d} {next(l["area"] for l in LISTINGS if l["district"] == d)}</option>' for d in districts)
hero_l = LISTINGS[5]
home = f"""
<section class="hero hero-tasks">
  <div class="wrap">
    <div>
      <h1>Buying or selling a home in Singapore? Start here.</h1>
      <p class="lede">Free tools and plain-English guides, built on HDB and URA data. No sign-up needed.</p>
      <div class="task-cards">
        <a class="task" href="home-value.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg><span><b>What's my home worth?</b><small>HDB or private: a free price review, or recent sales in your estate</small></span></a>
        <a class="task" href="calculators.html#proceeds-calc"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M16 11h0M8 15h2M12 15h2M16 15v2"/></svg><span><b>How much cash will I get from selling?</b><small>After your loan, CPF refund and fees</small></span></a>
        <a class="task" href="knowledge.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/><path d="M9 8h6M9 12h6"/></svg><span><b>Buying or selling? Read our guides</b><small>Stamp duties, loans, ECs, new launches and HDB resale, step by step</small></span></a>
      </div>
      <p class="hero-more">Looking for a home? <a href="find-a-home.html">Search homes for sale</a> or <a href="new-launches.html">see new launches</a>.</p>
    </div>
    <div class="hero-photo">
      <img src="images/hero-family.jpg" srcset="images/hero-family-768.jpg 768w, images/hero-family.jpg 1024w" sizes="(max-width:900px) 92vw, 48vw" alt="A Singaporean family of four laughing over a board game in their living room" width="1024" height="768" fetchpriority="high">
    </div>
  </div>
</section>
<section class="review-band"><div class="wrap">
  <div><h2>Thinking of selling?</h2><p>Get a free price review of your home: recent sales in your block and street, a likely price range and a printed report, usually within a day.</p></div>
  <a class="btn red" href="sell.html#price-review">Get a free price review</a>
</div></section>
<!--HOME_LAUNCH-->

<section class="section feat-vid feat-month" aria-labelledby="fm-h">
  <div class="wrap fv-in">
    <div class="fv-txt">
      <p class="fv-eye">Feature of the month · January 2027</p>
      <h2 id="fm-h">Belgravia Ace, freehold semi-Ds you can view today</h2>
      <p>The final phase of the Belgravia collection in Seletar Hills is completed. Tour the houses in 360&deg;, explore the estate in 3D, and walk through a Type C house with the sun feature.</p>
      <ul class="fv-facts"><li><b>13</b> semi-detached houses left</li><li><b>From $5.19m</b> as at 27 Dec 2026</li><li><b>Freehold</b> strata landed</li></ul>
      <p class="fv-actions"><a class="btn red" href="feature.html">See the feature</a> <a class="btn ghost" href="feature.html#explore-3d">Explore in 3D</a></p>
    </div>
    <figure class="fv-media">
      <a href="feature.html"><img src="images/p/15981-1.jpg" alt="Belgravia Ace, artist's impression of the lap pool between the houses" loading="lazy"></a>
      <figcaption>Artist's impression from the developer, for reference only.</figcaption>
    </figure>
  </div>
</section>

<section class="section feat-vid" aria-labelledby="fv-h">
  <div class="wrap fv-in">
    <div class="fv-txt">
      <p class="fv-eye">Featured · New condo at Lorong Chuan</p>
      <h2 id="fv-h">One Chuan Grove, now in 3D</h2>
      <p>See the five blocks to scale on the official site plan, the sun and shadows through the day, and everything within 1 km, from Lorong Chuan MRT to the schools nearby.</p>
      <ul class="fv-facts"><li><b>1,000+</b> homes by Sing Holdings and Sunway</li><li><b>99-year</b> leasehold</li><li><b>Q4 2029</b> expected completion</li></ul>
      <p class="fv-actions"><a class="btn red" href="new-launches/one-chuan-grove.html">See One Chuan Grove</a> <a class="btn ghost" href="new-launches/one-chuan-grove.html#one-chuan-grove-3d">Explore in 3D</a></p>
    </div>
    <figure class="fv-media">
      <a href="new-launches/one-chuan-grove.html#one-chuan-grove-3d"><img src="images/one-chuan-grove-3d-still.jpg" srcset="images/one-chuan-grove-3d-still-768.jpg 768w, images/one-chuan-grove-3d-still.jpg 1280w" sizes="(max-width: 860px) 100vw, 560px" width="1280" height="800" alt="3D illustration of One Chuan Grove's five blocks beside Lorong Chuan MRT and the Central Expressway" loading="lazy"></a>
      <figcaption><b>3D illustration, not the actual design.</b> Blocks traced to scale from the developer's official site plan; surroundings &copy; OpenStreetMap contributors. Please refer to the developer's latest sales materials.</figcaption>
    </figure>
  </div>
</section>
<section class="section feat-vid" aria-labelledby="fr-h">
  <div class="wrap fv-in">
    <div class="fv-txt">
      <p class="fv-eye">Featured resale · HDB in Bukit Batok</p>
      <h2 id="fr-h">289G Bukit Batok Street 25, in a 360° tour</h2>
      <p>Walk through this ground-floor 4-room flat from your phone. Fili, our virtual guide, shows you each room in 360° photos of the actual home.</p>
      <ul class="fv-facts"><li><b>1,087</b> sqft, 4-room (Model A)</li><li><b>3</b> bedrooms, 2 bathrooms</li><li><b>Ground</b> floor, no waiting for lifts</li></ul>
      <p class="fv-actions"><a class="btn red" href="tours/289g-bukit-batok-st-25/index.html" target="_blank" rel="noopener">Start the 360° tour</a> <a class="btn ghost" href="listings/d23-289g-bukit-batok-st-25.html">See the listing</a></p>
    </div>
    <figure class="fv-media">
      <a href="tours/289g-bukit-batok-st-25/index.html" target="_blank" rel="noopener"><img src="tours/289g-bukit-batok-st-25/poster.jpg" width="1280" height="720" alt="Fili, our virtual guide, in the living room of 289G Bukit Batok Street 25" loading="lazy"></a>
      <figcaption>Real photos of the unit. Fili and the on-screen guides are illustrative. Room sizes are approximate, from the HDB floor plan.</figcaption>
    </figure>
  </div>
</section>
<script>(function(){{var v=document.getElementById("fv-video");if(!v||!("IntersectionObserver" in window))return;if(matchMedia("(prefers-reduced-motion: reduce)").matches)return;var o=new IntersectionObserver(function(x){{if(x[0].isIntersecting){{v.play().catch(function(){{}});}}else{{v.pause();}}}},{{threshold:.5}});o.observe(v);}})();</script>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><h2>Homes for sale</h2><p>Resale HDB flats, condos and landed homes we're marketing now. Save the ones you like and send us your shortlist.</p></div>
    <a class="btn ghost" href="listings.html">See all listings</a></div>
    <form class="quick-search" id="quick-search" action="find-a-home.html" data-decoy="1" role="search" aria-label="Search listings">
        <div><label for="qs-type">Type</label><select id="qs-type" name="type"><option value="">Any</option><option value="hdb">HDB</option><option value="condo">Condo</option><option value="landed">Landed</option></select></div>
        <div><label for="qs-dist">District</label><select id="qs-dist" name="district"><option value="">Any</option>{dist_opts}</select></div>
        <div><label for="qs-beds">Bedrooms</label><select id="qs-beds" name="beds"><option value="">Any</option><option value="1">1+</option><option value="2">2+</option><option value="3">3+</option><option value="4">4+</option></select></div>
        <button class="btn red" type="submit">Search homes</button>
      </form>
    <div class="grid cols-3">{''.join(listing_card(l, '', i) for i, l in enumerate(LISTINGS[:6]))}</div>
  </div>
</section>

<section class="section tight">
  <div class="wrap">
    <div class="section-head"><div><h2>What we help with</h2></div></div>
    <div class="services">
      <a class="service" href="new-launches.html"><img src="{asset('skywaters-residences-AQEpn1lvKqTj8bRr.png', 900)}" alt="" loading="lazy"><div><h3>New launches</h3><p>Developer prices with no agent fees for buyers, plus showflat bookings.</p></div></a>
      <a class="service" href="listings.html"><img src="{asset('living-room-1-YX4bp5RRkQSe1kqY.jpeg', 700)}" alt="" loading="lazy"><div><h3>HDB and private resale</h3><p>Photos, 360° tours and nearby schools for every listing.</p></div></a>
      <a class="service" href="sell.html"><img src="{asset('1x1_calculating_financial_budget_for-dOq4oxQ29LsLEyny.png', 700)}" alt="" loading="lazy"><div><h3>Selling your home</h3><p>A free price review and step-by-step guides for HDB, condo and landed sales.</p></div></a>
    </div>
  </div>
</section>

<section class="section about" id="about">
  <div class="wrap about-grid">
    <img class="about-photo" src="images/team.jpg" alt="The FindSGProperties.com team" width="1460" height="668" loading="lazy">
    <div class="about-text">
      <h2>About us</h2>
      <p>Our team brings more than 20 years of experience across residential, commercial and industrial property in Singapore, from HDB flats and condos to landed homes, shophouses and factories.</p>
      <p>We're honest, quick to reply and with you from the first viewing to the day you get your keys. We advise you on prices, financing and timing, and we guide you through every step so you can make the right decision with confidence.</p>
      <p style="margin-top:18px"><a class="btn" href="#contact">Talk to us</a></p>
    </div>
    <blockquote class="about-quote">"A home is more than a property. It's where your family grows, where you rest and where life's best moments happen. That's why we treat every move as if it were our own."</blockquote>
  </div>
</section>

<section class="section ink">
  <div class="wrap">
    <div class="section-head"><div><h2>Work out the numbers first</h2><p>Free calculators that use current IRAS stamp duty rates and MAS loan rules.</p></div></div>
    <div class="lcalc">
      <div>
        <label><span class="row">Loan amount <output id="lc-po"></output></span><input type="range" id="lc-p" min="100000" max="2000000" step="10000" value="600000"></label>
        <label><span class="row">Interest rate <output id="lc-ro"></output></span><input type="range" id="lc-r" min="1" max="6" step="0.05" value="3"></label>
        <label style="margin:0"><span class="row">Loan tenure <output id="lc-no"></output></span><input type="range" id="lc-n" min="5" max="35" step="1" value="25"></label>
      </div>
      <div class="lres"><div class="muted">Monthly instalment</div><div class="v" id="lc-m">S$0</div>
        <div class="lbar"><i id="lc-b"></i></div>
        <div class="llg"><span style="color:var(--red)">■ Principal <b id="lc-tp"></b></span><span style="color:var(--ink-2)">■ Interest <b id="lc-ti"></b></span></div>
        <p class="small muted" style="margin:12px 0 0">Illustration only. Your bank's actual rate and terms will differ.</p></div>
    </div>
    <div class="tools">
      <a class="tool" href="calculators.html#stamp-duty-calc"><h3>Stamp duty</h3><p>BSD and ABSD for citizens, PRs and foreigners.</p></a>
      <a class="tool" href="calculators.html#mortgage-calc"><h3>Monthly instalment</h3><p>Loan amount, monthly payment and total interest.</p></a>
      <a class="tool" href="calculators.html#afford-calc"><h3>How much can I borrow?</h3><p>Your loan limit under TDSR and MSR.</p></a>
      <a class="tool" href="executive-condominiums.html#ec-checker"><h3>Can I buy an EC?</h3><p>Six questions to check your eligibility.</p></a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="section-head"><div><h2>Watch before you visit</h2><p>Video walkthroughs of homes and new projects.</p></div>
    <a class="btn ghost" href="{S['tiktok']}" target="_blank" rel="noopener">More on TikTok</a></div>
    <div class="videos">{''.join(yt(v, t) for v, t in VIDEOS['home'] + VIDEOS['tours'][:1])}</div>
  </div>
</section>

<section class="section tight">
  <div class="wrap quotes">
    {''.join(f'<figure style="margin:0"><blockquote class="quote">“{e(q)}”</blockquote><figcaption class="muted">{e(n)}</figcaption></figure>' for q, n in TESTIMONIALS)}
  </div>
</section>
{contact_section('')}
"""

# ---------------------------------------------------------------- listings index
lst = f"""
<section class="page-head buy-sky"><div class="wrap"><div><h1>Search for your ideal home</h1><p>Tell us what you need, from budget and location to schools and MRT. We search the whole market, HDB, condo and landed, and send you a shortlist made for you, free of charge.</p><p>Every home on it comes with recent sale prices for the same block and estate, from official HDB and URA records, so you know what a fair price is before you make an offer.</p><p style="margin-top:22px"><a class="btn cta-xl" href="find-a-home.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>Tell us what you need</a></p></div><svg class="nlsvg" id="buysky" viewBox="0 0 600 340" role="img" aria-label="Our agent ticking off a checklist of location, near MRT, high floor and price with a couple at a home viewing, while the smiling seller waves from behind the sofa"></svg></div></section>
<section class="section tight">
  <div class="wrap">
    <form class="filters decoy" id="filters" data-decoy="1" role="search" aria-label="Filter listings">
      <div class="search"><label for="f-q">Search</label><input id="f-q" name="q" type="search" placeholder="Estate, street or project"></div>
      <div><label for="f-type">Type</label><select id="f-type" name="type"><option value="">Any</option><option value="hdb">HDB</option><option value="condo">Condo</option><option value="landed">Landed</option></select></div>
      <div><label for="f-dist">District</label><select id="f-dist" name="district"><option value="">Any</option>{dist_opts}</select></div>
      <div><label for="f-beds">Bedrooms</label><select id="f-beds" name="beds"><option value="">Any</option><option value="1">1+</option><option value="2">2+</option><option value="3">3+</option><option value="4">4+</option></select></div>
      <div><label for="f-sort">Sort by</label><select id="f-sort" name="sort"><option value="">Newest</option><option value="price-asc">Price, low to high</option><option value="price-desc">Price, high to low</option><option value="size">Largest first</option></select></div>
      <div class="go"><button class="btn red" type="submit">Go</button></div>
    </form>
    <p class="result-count" id="result-count" aria-live="polite"></p>
    <div class="grid cols-3" id="results">{''.join(listing_card(l, '', i) for i, l in enumerate(LISTINGS))}</div>
    <div class="empty" id="no-results" hidden><h3>No homes match these filters</h3><p class="muted">Try fewer filters, or tell us what you're after and we'll look beyond our listings.</p><div class="btn-row" style="justify-content:center"><button class="btn ghost" type="button" id="clear-filters">Clear filters</button><a class="btn wa finder-cta" href="find-a-home.html">Tell us what you need</a></div></div>
  </div>
</section>
<section class="section grey">
  <div class="wrap">
    <div class="section-head"><div><h2>360° tours and videos</h2><p>Walk through homes from your phone before booking a viewing.</p></div></div>
    <div class="videos">{''.join(yt(v, t) for v, t in VIDEOS['tours'])}</div>
  </div>
</section>
{contact_section('', "Can't find the right home?", "Tell us the estate, budget and number of rooms. We'll send you matching homes, including ones not listed here.")}
"""
page("listings.html", "HDB & Private Homes for Sale in Singapore | FindSGProperties.com",
     "Resale HDB flats, condos and landed homes for sale in Singapore, with photos, 360° virtual tours, nearby schools and MRT.",
     lst, "listings.html")

# ---------------------------------------------------------------- find a home (requirements form)
finder = f"""
<section class="page-head"><div class="wrap"><h1>Tell us what you're looking for</h1><p>Fill in as much as you can, from budget and size to how far you'll walk to the MRT. We'll search the market for homes that fit, then call you to arrange viewings. Everything is optional except your name and number.</p></div></section>
<section class="section tight">
  <div class="wrap finder-wrap">
    <form id="finder" class="finder" novalidate>
      <p class="prefill-note" hidden>We have filled in what you searched for. Add anything else that matters, then send it to us.</p>
      <fieldset data-h="Looking for"><legend>What you're looking for</legend>
        <div class="q"><span class="ql">I want to</span><div class="chips"><label class="chip"><input type="radio" name="goal" value="Buy" checked><span>Buy</span></label><label class="chip"><input type="radio" name="goal" value="Rent"><span>Rent</span></label></div></div>
        <div class="q"><span class="ql">Property type</span><div class="chips"><label class="chip"><input type="checkbox" name="ptype" value="HDB"><span>HDB</span></label><label class="chip"><input type="checkbox" name="ptype" value="Condo"><span>Condo</span></label><label class="chip"><input type="checkbox" name="ptype" value="EC"><span>EC</span></label><label class="chip"><input type="checkbox" name="ptype" value="Landed"><span>Landed</span></label></div></div>
        <div class="q"><span class="ql">HDB flat type</span><div class="chips"><label class="chip"><input type="checkbox" name="flat" value="2-room"><span>2-room</span></label><label class="chip"><input type="checkbox" name="flat" value="3-room"><span>3-room</span></label><label class="chip"><input type="checkbox" name="flat" value="4-room"><span>4-room</span></label><label class="chip"><input type="checkbox" name="flat" value="5-room"><span>5-room</span></label><label class="chip"><input type="checkbox" name="flat" value="Executive"><span>Executive</span></label><label class="chip"><input type="checkbox" name="flat" value="Jumbo"><span>Jumbo</span></label></div></div>
        <div class="q"><span class="ql">Bedrooms</span><div class="chips"><label class="chip"><input type="checkbox" name="beds" value="Studio"><span>Studio</span></label><label class="chip"><input type="checkbox" name="beds" value="1"><span>1</span></label><label class="chip"><input type="checkbox" name="beds" value="2"><span>2</span></label><label class="chip"><input type="checkbox" name="beds" value="3"><span>3</span></label><label class="chip"><input type="checkbox" name="beds" value="4"><span>4</span></label><label class="chip"><input type="checkbox" name="beds" value="5+"><span>5+</span></label></div></div>
      </fieldset>
      <fieldset><legend>Where</legend>
        <div class="q"><span class="ql">Regions</span><div class="chips"><label class="chip"><input type="checkbox" name="region" value="North"><span>North</span></label><label class="chip"><input type="checkbox" name="region" value="North-East"><span>North-East</span></label><label class="chip"><input type="checkbox" name="region" value="East"><span>East</span></label><label class="chip"><input type="checkbox" name="region" value="West"><span>West</span></label><label class="chip"><input type="checkbox" name="region" value="Central"><span>Central</span></label><label class="chip"><input type="checkbox" name="region" value="Anywhere"><span>Anywhere</span></label></div></div>
        <div class="field"><label for="f-towns">Preferred towns, districts or estates</label><input id="f-towns" name="towns" placeholder="e.g. Bukit Batok, Clementi, D21"></div>
        <div class="field"><label for="f-near">Near a place that matters to you</label><input id="f-near" name="near" placeholder="e.g. parents' home at Blk 123 Toa Payoh, my office at one-north"></div>
        <div class="q"><span class="ql">Walk to the MRT</span><div class="chips"><label class="chip"><input type="radio" name="mrt" value="Up to 5 min"><span>Up to 5 min</span></label><label class="chip"><input type="radio" name="mrt" value="Up to 10 min"><span>Up to 10 min</span></label><label class="chip"><input type="radio" name="mrt" value="Up to 15 min"><span>Up to 15 min</span></label><label class="chip"><input type="radio" name="mrt" value="Doesn't matter"><span>Doesn't matter</span></label></div></div>
        <div class="field"><label for="f-schools">Primary schools you want to be near</label><input id="f-schools" name="schools" placeholder="e.g. Nan Hua Primary (within 1 km)"></div>
      </fieldset>
      <fieldset><legend>Budget and size</legend>
        <div class="form-grid">
          <div class="field"><label for="f-bmin">Budget from (S$)</label><input id="f-bmin" name="bmin" inputmode="numeric" placeholder="e.g. 500,000"></div>
          <div class="field"><label for="f-bmax">Budget up to (S$)</label><input id="f-bmax" name="bmax" inputmode="numeric" placeholder="e.g. 650,000"></div>
        </div>
        <div class="form-grid">
          <div class="field"><label for="f-size">Minimum size (sqft)</label><input id="f-size" name="size" inputmode="numeric" placeholder="e.g. 1,000"></div>
          <div class="field"><label for="f-lease">Minimum remaining lease (years)</label><input id="f-lease" name="lease" inputmode="numeric" placeholder="e.g. 70"></div>
        </div>
        <div class="q"><span class="ql">Age of the building</span><div class="chips"><label class="chip"><input type="radio" name="age" value="Under 10 years"><span>Under 10 years</span></label><label class="chip"><input type="radio" name="age" value="Under 20 years"><span>Under 20 years</span></label><label class="chip"><input type="radio" name="age" value="Under 30 years"><span>Under 30 years</span></label><label class="chip"><input type="radio" name="age" value="Any age"><span>Any age</span></label></div></div>
        <div class="q"><span class="ql">Tenure (private homes)</span><div class="chips"><label class="chip"><input type="radio" name="tenure" value="Freehold or 999"><span>Freehold or 999</span></label><label class="chip"><input type="radio" name="tenure" value="99-year is fine"><span>99-year is fine</span></label><label class="chip"><input type="radio" name="tenure" value="Either"><span>Either</span></label></div></div>
        <div class="q"><span class="ql">Floor</span><div class="chips"><label class="chip"><input type="radio" name="floor" value="Low"><span>Low</span></label><label class="chip"><input type="radio" name="floor" value="Mid"><span>Mid</span></label><label class="chip"><input type="radio" name="floor" value="High"><span>High</span></label><label class="chip"><input type="radio" name="floor" value="Any"><span>Any</span></label></div></div>
      </fieldset>
      <fieldset><legend>Must-haves</legend>
        <div class="chips"><label class="chip"><input type="checkbox" name="must" value="No west sun"><span>No west sun</span></label><label class="chip"><input type="checkbox" name="must" value="Unblocked view"><span>Unblocked view</span></label><label class="chip"><input type="checkbox" name="must" value="Corner unit"><span>Corner unit</span></label><label class="chip"><input type="checkbox" name="must" value="Near a market or food centre"><span>Near a market or food centre</span></label><label class="chip"><input type="checkbox" name="must" value="Near a mall"><span>Near a mall</span></label><label class="chip"><input type="checkbox" name="must" value="Near a park"><span>Near a park</span></label><label class="chip"><input type="checkbox" name="must" value="Renovated, move-in ready"><span>Renovated, move-in ready</span></label><label class="chip"><input type="checkbox" name="must" value="Quiet, away from the main road"><span>Quiet, away from the main road</span></label><label class="chip"><input type="checkbox" name="must" value="Balcony"><span>Balcony</span></label><label class="chip"><input type="checkbox" name="must" value="Lift on my floor"><span>Lift on my floor</span></label><label class="chip"><input type="checkbox" name="must" value="Pet-friendly"><span>Pet-friendly</span></label><label class="chip"><input type="checkbox" name="must" value="Wheelchair-friendly"><span>Wheelchair-friendly</span></label></div>
        <div class="field" style="margin-top:14px"><label for="f-other">Anything else</label><textarea id="f-other" name="other" rows="3" placeholder="e.g. need a lift landing, space for a piano, a room for a helper"></textarea></div>
      </fieldset>
      <fieldset><legend>Timing and money</legend>
        <div class="q"><span class="ql">When do you need to move?</span><div class="chips"><label class="chip"><input type="radio" name="when" value="Within 3 months"><span>Within 3 months</span></label><label class="chip"><input type="radio" name="when" value="3 to 6 months"><span>3 to 6 months</span></label><label class="chip"><input type="radio" name="when" value="6 to 12 months"><span>6 to 12 months</span></label><label class="chip"><input type="radio" name="when" value="Just exploring"><span>Just exploring</span></label></div></div>
        <div class="q"><span class="ql">Sellers often ask to stay on for up to 3 months after completion while their next home is ready. Are you open to this?</span><div class="chips"><label class="chip"><input type="radio" name="extension" value="Yes"><span>Yes</span></label><label class="chip"><input type="radio" name="extension" value="Maybe, depends on the home"><span>Maybe, depends on the home</span></label><label class="chip"><input type="radio" name="extension" value="No, I need to move in at completion"><span>No, I need to move in at completion</span></label></div></div>
        <div class="q"><span class="ql">How you'll pay</span><div class="chips"><label class="chip"><input type="checkbox" name="pay" value="HDB loan"><span>HDB loan</span></label><label class="chip"><input type="checkbox" name="pay" value="Bank loan"><span>Bank loan</span></label><label class="chip"><input type="checkbox" name="pay" value="CPF"><span>CPF</span></label><label class="chip"><input type="checkbox" name="pay" value="Cash"><span>Cash</span></label></div></div>
        <div class="q"><span class="ql">Ready to go</span><div class="chips"><label class="chip"><input type="checkbox" name="ready" value="I have an HFE letter"><span>I have an HFE letter</span></label><label class="chip"><input type="checkbox" name="ready" value="I have a bank loan approval (IPA)"><span>I have a bank loan approval (IPA)</span></label><label class="chip"><input type="checkbox" name="ready" value="I need to sell my current home first"><span>I need to sell my current home first</span></label></div></div>
      </fieldset>
      <fieldset data-h="Contact"><legend>About you</legend>
        <div class="form-grid">
          <div class="field"><label for="f-name">Your name *</label><input id="f-name" name="name" required autocomplete="name"></div>
          <div class="field"><label for="f-phone">Mobile number *</label><input id="f-phone" name="phone" type="tel" required autocomplete="tel" inputmode="tel" placeholder="e.g. 9123 4567"></div>
        </div>
        <div class="q"><span class="ql">Best time to call</span><div class="chips"><label class="chip"><input type="radio" name="call" value="Weekday daytime"><span>Weekday daytime</span></label><label class="chip"><input type="radio" name="call" value="Weekday evening"><span>Weekday evening</span></label><label class="chip"><input type="radio" name="call" value="Weekend"><span>Weekend</span></label></div></div>
      </fieldset>
      <div class="finder-send">
        <button class="btn wa" type="submit">{ICONS['wa'].replace('<svg', '<svg width="20" height="20" style="fill:#fff"')} Let's Go!</button>
        <p class="small muted" style="margin:10px 0 0">Opens WhatsApp with everything filled in. Nothing is sent until you press send there. By sending, you agree to us contacting you about homes that match.</p>
      </div>
    </form>
    <aside class="finder-side">
      <div class="panel">
        <h3 style="font-size:1.15rem">What happens next</h3>
        <ol class="finder-steps">
          <li>We search resale and new homes across the market for ones that match.</li>
          <li>We call you to talk through the options and any trade-offs.</li>
          <li>We arrange viewings at times that suit you.</li>
        </ol>
        <p class="small muted" style="margin:0">No agent fees for buyers of new launches.</p>
      </div>
    </aside>
  </div>
</section>
"""
page("find-a-home.html", "Tell Us What Home You Need | FindSGProperties.com",
     "Tell us your budget, size, location, MRT and school needs, and we'll search the Singapore market for HDB flats, condos and landed homes that fit.",
     finder, "listings.html")

# ---------------------------------------------------------------- listing detail pages
for l in LISTINGS:
    root = "../"
    imgs = [ecom(i, 1400) for i in l["images"]]
    gallery_btns = ""
    for i, src in enumerate(imgs[:5]):
        more = f'<span class="more">+{len(imgs) - 5} photos</span>' if i == 4 and len(imgs) > 5 else ""
        w = 1100 if i == 0 else 500
        gallery_btns += f'<button type="button" data-lb="{i}" aria-label="Open photo {i + 1} of {len(imgs)}"><img src="{ecom(l["images"][i], w)}" alt="{e(l["title"])} photo {i + 1}" {"" if i == 0 else "loading=\"lazy\""}>{more}</button>'
    gallery_js = json.dumps([{"src": s, "alt": f"{l['title']} photo {i + 1}"} for i, s in enumerate(imgs)])

    facts = [("Type", l["type_label"]), ("District", f"{l['district']} {l['area']}")]
    if l.get("beds"): facts.append(("Bedrooms", str(l["beds"])))
    if l.get("baths"): facts.append(("Bathrooms", str(l["baths"])))
    if l.get("sqft"): facts.append(("Floor area" if l["type"] != "landed" else "Built-up area", f"{l['sqft']:,} sqft"))
    if l.get("land_sqft"): facts.append(("Land size", f"{l['land_sqft']:,} sqft"))
    if l.get("floor"): facts.append(("Floor", l["floor"]))
    if l.get("tenure"): facts.append(("Tenure", l["tenure"]))
    if l.get("sqft") and l.get("price"): facts.append(("Price psf", f"S${round(l['price'] / l['sqft']):,}"))
    keyfacts = "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in facts)

    nearby = ""
    if l["nearby"]:
        nearby = "<h2>What's nearby</h2><div class='nearby'>" + "".join(
            f"<div><h3>{e(k)}</h3><ul>{''.join(f'<li>{e(x)}</li>' for x in v)}</ul></div>" for k, v in l["nearby"].items()) + "</div>"
    media = ""
    if l.get("tour"):
        media += f'<h2>360° virtual tour</h2><p>Walk through every room in 3D.</p><p><a class="btn ghost" href="{KUULA.format(l["tour"])}" target="_blank" rel="noopener">Open the 360° tour</a></p>'
    if l.get("video"):
        media += f"<h2>Video walkthrough</h2>{yt(l['video'], l['title'] + ' video walkthrough')}"

    sales_html = ""
    if l.get("sales"):
        what = "in this block and street" if l["sales"]["kind"] == "hdb" else f"at {l['title']}"
        sales_html = (f'<section class="sales" data-sales=\'{json.dumps(l["sales"])}\' data-sqft="{l.get("sqft") or ""}">'
                      f'<h2>Recent sales {what}</h2><div class="sales-out"><p class="muted">Loading recent transactions…</p></div></section>')
    c = l.get("contact") or {"name": S["agent"], "phone": S["phone"], "wa": S["wa"], "reg": S["agent_reg"]}
    msg = f"Hi, I'm interested in this listing:\n{listing_brief(l)}\nIs it still available?\n{SENT_FROM}"
    initials = "".join(w[0] for w in c["name"].split()[:2])
    price_val = l.get("price") or ""
    lid = l["id"]
    mini = f"""<form class="panel" id="mini-mortgage" aria-label="Monthly instalment estimate">
        <h3 style="font-size:1.1rem">Estimate the monthly instalment</h3>
        <div class="field"><label for="mm-price">Price (S$)</label><input id="mm-price" name="price" inputmode="numeric" value="{price_val or (1000000 if l['type'] != 'hdb' else 600000)}"></div>
        <div class="form-grid">
          <div class="field"><label for="mm-ltv">Loan (%)</label><input id="mm-ltv" name="ltv" type="number" inputmode="decimal" min="0" max="100" step="0.5" value="75"></div>
          <div class="field"><label for="mm-years">Years</label><input id="mm-years" name="years" inputmode="numeric" value="{25 if l['type'] == 'hdb' else 30}"></div>
        </div>
        <div class="field"><label for="mm-rate">Interest rate (% a year)</label><input id="mm-rate" name="rate" inputmode="decimal" value="{2.6 if l['type'] == 'hdb' else 2.8}"></div>
        <p style="margin:0">About <strong id="mini-monthly" style="font-family:var(--display);font-size:1.5rem">–</strong> a month</p>
        <p class="small muted" style="margin:6px 0 0"><a href="../calculators.html">Full calculators</a> include stamp duty and your borrowing limit.</p>
      </form>"""
    body = f"""
<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a> / <a href="../listings.html">Buy</a> / {e(l['title'])}</nav>
  <div class="detail-head">
    <div>{plate(l['district'], True)}<h1>{e(l['title'])}</h1><p class="muted" style="margin:0">{e(l['type_label'])} in {e(l['area'])}</p></div>
    <div><div class="detail-price">{price_text(l)}</div>
      <div class="btn-row" style="justify-content:flex-end;margin-top:8px">
        <button class="heart" style="position:static" type="button" data-id="{lid}" data-name="{e(l['title'])}" aria-pressed="false" aria-label="Save to shortlist">{ICONS['heart']}</button>
      </div></div>
  </div>
  <div class="gallery">{gallery_btns}</div>
  <p class="small muted ad-note">Photos are of the actual home. This listing is advertised with the owner's consent and is not copied from any other source.</p>
  <div class="detail-body">
    <div class="prose">
      <dl class="keyfacts">{keyfacts}</dl>
      <p style="font-size:1.15rem">{e(l['summary'])}</p>
      {''.join(f'<p>{e(p)}</p>' for p in l['body'])}
      {FILI289 if lid == 'd23-289g-bukit-batok-st-25' else ''}
      {sales_html}
      {nearby}
      {(f'<p><a class="btn ghost" href="../hdb/{town_slug(l["sales"]["town"])}.html">{e(town_title(l["sales"]["town"]))} HDB prices and recent sales</a></p>' if l.get("sales", {}).get("kind") == "hdb" and l["sales"]["town"] in hdb_towns() else "")}
      {media}
    </div>
    <aside>
      <div class="sticky-card">
        <div class="panel">
          <div class="agent"><div class="avatar" aria-hidden="true">FS</div><div><strong>FindSGProperties.com</strong><small>Usually replies within the day</small></div></div>
          <div class="btn-row" style="margin-top:16px">
            <a class="btn wa" style="flex:1" href="{wa(msg, c['wa'])}" target="_blank" rel="noopener">WhatsApp us</a>
            <a class="btn ghost" href="tel:{c['phone'].replace(' ', '')}">Call</a>
          </div>
          <a class="btn ghost" style="width:100%;margin-top:10px" href="{wa('Hi, I would like to book a viewing for this listing:' + chr(10) + listing_brief(l) + chr(10) + SENT_FROM + chr(10) + 'My preferred dates are: ', c['wa'])}" target="_blank" rel="noopener">Book a viewing</a>
          <p class="cea" style="margin:14px 0 0">Salesperson: {e(c['name'])}, Salesperson Registration Number {c['reg']}. Estate Agent: {S['agency']}, Estate Agent Licence Number {S['agency_licence']}</p>
        </div>
        {mini}
      </div>
    </aside>
  </div>
</div>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Photo viewer">
  <button class="lb-close" type="button" aria-label="Close photos">×</button>
  <img src="" alt="">
  <div class="lb-bar"><button class="lb-prev" type="button" aria-label="Previous photo">‹</button><span class="lb-count"></span><button class="lb-next" type="button" aria-label="Next photo">›</button></div>
</div>
<script>window.GALLERY={gallery_js};</script>
"""
    schema = {"@context": "https://schema.org", "@type": "Residence" if l["type"] != "hdb" else "Apartment",
              "name": l["title"], "description": l["summary"], "image": imgs[:5],
              "address": {"@type": "PostalAddress", "addressLocality": l["area"], "addressCountry": "SG"}}
    if l.get("beds"): schema["numberOfRooms"] = l["beds"]
    if l.get("sqft"): schema["floorSize"] = {"@type": "QuantitativeValue", "value": l["sqft"], "unitCode": "FTK"}
    _loc = l['district'] if l['area'].lower().startswith("district") else f"{l['district']} {l['area']}"
    _what = l['title'] + (f", {l['type_label'].split(' (')[0]}" if l.get('type') == "hdb" and "hdb" not in l['title'].lower() else "")
    title = f"{_what} for Sale ({_loc})"
    if len(title) > 60:
        title = f"{_what} for Sale ({l['district']})"
    title += " | FindSGProperties.com"
    page(f"listings/{lid}.html", title, l["summary"], body, "listings.html", root, ecom(l["images"][0], 1200), schema)


# ---------------------------------------------------------------- new launches (from data/launches.json)
def slugify(t):
    import re
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-") or "project"

_LAUNCHES = None
def load_launches():
    global _LAUNCHES
    if _LAUNCHES is not None:
        return _LAUNCHES or None
    try:
        with open(os.path.join(OUT, "data", "launches.json"), encoding="utf-8") as f:
            _LAUNCHES = json.load(f)
    except (FileNotFoundError, ValueError):
        _LAUNCHES = {}
        return None
    import re as _re
    norm = lambda t: _re.sub(r"[^A-Z0-9]", "", t.upper())
    ec_names = {norm(n) for n in EC_NAMES}
    try:
        with open(os.path.join(OUT, "data", "ura", "ec.json"), encoding="utf-8") as f:
            ec_names |= {norm(n) for n in json.load(f).get("names", [])}
    except (FileNotFoundError, ValueError):
        pass
    used = set()
    for p in _LAUNCHES.get("projects", []):
        if norm(p["name"]) in ec_names or "executive condominium" in (p.get("description") or "").lower():
            p["type"] = "Executive Condominium"
        sl = slugify(p["name"])
        if sl in used:
            sl = f"{sl}-{p['id']}"
        used.add(sl)
        p["slug"] = sl
        p.update(LAUNCH_EDITS.get(p["name"], {}))
    return _LAUNCHES

def beds_text(b):
    if not b:
        return ""
    parts = [x.strip() for x in b.split(",") if x.strip()]
    nums = [x for x in parts if x.isdigit()]
    out = (["Studio"] if any(x.lower() == "studio" for x in parts) else []) + ([", ".join(nums) + "-bed"] if nums else [])
    return ", ".join(out)

def launch_card(p, this_year):
    status = "completed" if p.get("top_year") and p["top_year"] < this_year else "building"
    top = p.get("top") or ""
    top_txt = (f"Completed {p['top_year']}" if status == "completed" else top.replace(" of ", " ")) if top else ""
    facts = [x for x in [beds_text(p.get("beds")), p.get("tenure", ""), f"{p['units']:,} units" if p.get("units") else ""] if x]
    price = f'<div class="price">From S${p["price"]:,}</div>' if p.get("price") else '<div class="price ask">Price on request</div>'
    photo = f'<img src="{p["image"]}" alt="{e(p["name"])}" loading="lazy">' if p.get("image") else f'<span class="ph">{e(p["name"])}</span>'
    search = " ".join([p["name"], p.get("area", ""), p.get("address", ""), p.get("developer", ""), p.get("district", "")]).lower()
    msg = f"Hi, please send me the price list and floor plans for {p['name']}.\n{launch_brief(p)}\n{SENT_FROM}"
    dist = p.get("district", "")
    href = f"new-launches/{p['slug']}.html"
    if p.get("image"):
        photo = f'<a href="{href}" tabindex="-1" aria-hidden="true"><img src="{p["image"]}" alt="" loading="lazy"></a>'
    return f"""<article class="project launch" data-type="{e(p.get('type',''))}" data-district="{dist}" data-price="{p.get('price') or ''}" data-top="{p.get('top_year') or ''}" data-status="{status}" data-search="{e(search)}">
  <div class="photo">{photo}{f'<span class="plate">District {int(dist[1:])}</span>' if dist[1:].isdigit() else ''}{'<span class="ai-tag">For illustration only</span>' if p.get("image") and status != "completed" else ''}</div>
  <div class="body">
    <span class="type-chip">{e(p.get('type') or 'Project')}</span>
    <h3 style="margin:0"><a href="{href}">{e(p['name'])}</a></h3>
    <p class="small muted" style="margin:0">{e(p.get('address') or p.get('area',''))}{(' · ' + e(p['area'])) if p.get('address') and p.get('area') else ''}</p>
    <dl>{f"<dt>Developer</dt><dd>{e(p['developer'])}</dd>" if p.get('developer') else ''}{f"<dt>Completion</dt><dd>{e(top_txt)}</dd>" if top_txt else ''}</dl>
    <p class="small" style="margin:0">{e(' · '.join(facts))}</p>
    {f'<p class="small" style="margin:0"><a href="{href}#wynwood-grand-3d" style="font-weight:650">View in 3D</a></p>' if p.get("threed") else ''}
    {price}
    <div class="btn-row"><a class="btn small ghost" href="{href}">View details</a><a class="btn small wa" href="{wa(msg)}" target="_blank" rel="noopener">Get price list</a></div>
  </div>
</article>"""

def launches_html():
    data = load_launches()
    if not data or not data.get("projects"):
        return f'<div class="grid cols-3">{"".join(project_card(p) for p in PROJECTS)}</div>'
    this_year = date.today().year
    ps = data["projects"]
    types = sorted({p.get("type") for p in ps if p.get("type") and len(p.get("type")) < 30})
    dists = sorted({p.get("district") for p in ps if p.get("district")})
    cards = "".join(launch_card(p, this_year) for p in ps)
    return f"""
    <form class="filters launch-filters" id="lf" role="search" aria-label="Filter new launches">
      <div class="search"><label for="lf-q">Search</label><input id="lf-q" name="q" type="search" placeholder="Project, area or developer"></div>
      <div><label for="lf-type">Type</label><select id="lf-type" name="type"><option value="homes">Homes (condo and landed)</option><option value="">All types</option>{''.join(f'<option>{e(t)}</option>' for t in types)}</select></div>
      <div><label for="lf-dist">District</label><select id="lf-dist" name="district"><option value="">All districts</option>{''.join(f'<option value="{d}">District {int(d[1:])}</option>' for d in dists if d[1:].isdigit())}</select></div>
      <div><label for="lf-max">Budget up to</label><select id="lf-max" name="max"><option value="">Any budget</option><option value="1000000">S$1M</option><option value="1500000">S$1.5M</option><option value="2000000">S$2M</option><option value="3000000">S$3M</option><option value="5000000">S$5M</option></select></div>
      <div><label for="lf-status">Stage</label><select id="lf-status" name="status"><option value="building">Under construction</option><option value="">All</option><option value="completed">Completed</option></select></div>
      <div><label for="lf-sort">Sort by</label><select id="lf-sort" name="sort"><option value="">Featured</option><option value="price-asc">Price, low to high</option><option value="price-desc">Price, high to low</option><option value="top">Completing soonest</option><option value="name">Name A–Z</option></select></div>
    </form>
    <p class="result-count" id="lf-count" aria-live="polite"></p>
    <div class="grid cols-3" id="lf-results">{cards}</div>
    <div class="empty" id="lf-none" hidden><h3>No projects match these filters</h3><p class="muted">Try a bigger budget or another district, or tell us what you're looking for.</p></div>
    <p class="small muted" style="margin-top:20px">Prices are the lowest developer prices last listed and can change as units sell. Project list updated {e(data.get('updated',''))}.</p>"""

# ---------------------------------------------------------------- new launches (page)
def project_card(p):
    photo = f'<img src="{asset(p["img"], 700)}" alt="{e(p["name"])}" loading="lazy">' if p["img"] else f'<span class="ph">{e(p["name"])}</span>'
    units = f"<dt>Units</dt><dd>{p['units']:,}</dd>" if p.get("units") else ""
    note = f'<p class="small muted" style="margin:0">{e(p["note"])}</p>' if p.get("note") else ""
    return f"""<article class="project"><div class="photo">{photo}</div><div class="body">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px"><h3 style="margin:0">{e(p['name'])}</h3>{plate(p['district'])}</div>
      {note}<dl><dt>Developer</dt><dd>{e(p['dev'])}</dd>{units}<dt>Tenure</dt><dd>{p['tenure']}</dd></dl>
      <a class="btn small" href="{ERA.format(p['slug'])}" target="_blank" rel="noopener">Prices and floor plans</a></div></article>"""

nl = f"""
<section class="page-head nl-sky"><div class="wrap"><div><h1>New launches</h1><p>Buy direct at developer prices. As a buyer, you pay no agent fees, and we'll send you the latest price list, floor plans and showflat slots.</p><p style="margin-top:16px"><a class="btn red" href="upcoming-launches.html">See upcoming launch dates</a></p></div><svg class="nlsvg" id="nlsky" viewBox="0 0 600 340" role="img" aria-label="Your next chapter starts at sunrise. Shophouses and condominiums by a reservoir with hills behind, cars and joggers passing, at sunrise"></svg></div></section>
<section class="section tight">
  <div class="wrap">
    {launches_html()}
  </div>
</section>
<section class="section grey">
  <div class="wrap split">
    <div><img src="{asset('8-at-bt-showflat1-YNqrkXZqEVH131M0.jpeg', 900)}" alt="Inside the 8@BT showflat" loading="lazy"></div>
    <div><h2>Visit a showflat</h2><p>See actual room layouts, finishes and the site model before you decide. Showflats are open daily from 10am to 7pm. Book a slot and we'll meet you there with the price list and payment schemes.</p>
      <a class="btn wa" href="{wa('Hi, I would like to book a showflat viewing for: ')}" target="_blank" rel="noopener">Book a showflat viewing</a></div>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><div><h2>Price guides</h2><p>Price snapshots of recent launches. Prices change as units sell, so ask for the latest list.</p></div></div>
    <div class="grid cols-3">{''.join(f'<figure style="margin:0"><img src="{asset(f, 700)}" alt="{e(a)}" loading="lazy" style="border-radius:12px;border:1px solid var(--line)"><figcaption class="small muted" style="margin-top:6px">{e(a)}</figcaption></figure>' for f, a in SPOTLIGHT)}</div>
  </div>
</section>
<section class="section grey">
  <div class="wrap split">
    <div><h2>Most affordable new units</h2><p>A lower entry price means a smaller loan, a lower monthly instalment and, if you rent it out, a better yield. Browse the cheapest units currently available across new launches, sorted by price.</p>
      <a class="btn" href="https://app.singmap.com/share/index.html#/recommend?agentId=42ad7f7f3add4bce88db4ec97b5bf924&brokeId=c16b84966acc46c6ba69dc2a6291d711&keyword=rAzMZ3&VNK=ef2ef717" target="_blank" rel="noopener">Browse affordable units</a></div>
    <div><img src="{asset('dairy-farm-YZ9bJGDD5Rc94En5.png', 900)}" alt="" loading="lazy"></div>
  </div>
</section>
{contact_section('', 'Ask about a new launch', 'Which project are you looking at? We can send floor plans, the latest price list and the payment schedule.')}
"""
page("new-launches.html", "New Launch Condos in Singapore – Developer Prices, No Buyer Fees | FindSGProperties.com",
     "Latest new launch condominiums in Singapore with developer, units, district and tenure. No agent fees for buyers. Book a showflat viewing.",
     nl, "new-launches.html")


# ---------------------------------------------------------------- new launch project pages
def near_li(a, b):
    name = a.title() if a.isupper() else a
    return f'<li>{e(name)} <span class="muted">{e(b.replace("KM", " km"))}</span></li>'

_re_gls = re.compile(r"\bGls\b")
UP_BY = {u["name"].lower(): u for u in UPCOMING}

page("index.html", "Singapore HDB, Condo & Landed Homes for Sale | FindSGProperties.com",
     "Browse HDB, condo and landed homes for sale in Singapore, new launches with no buyer agent fees, and free stamp duty, mortgage and EC eligibility calculators.",
     home.replace("<!--HOME_LAUNCH-->", home_launch_band()), "index.html", schema=[AGENT_SCHEMA, {"@context": "https://schema.org", "@type": "WebSite", "name": "FindSGProperties.com", "url": S["url"] + "/"}])
PRIVATE_TYPES = ("Condominium", "Apartment")

def ura_district_stats(dnum, ec):
    """Last 12 months of private sales in a district from URA's caveat records (data/ura/t, written nightly)."""
    try:
        with open(os.path.join(OUT, "data", "ura", "t", f"{dnum:02d}.json"), encoding="utf-8") as fh:
            rows = json.load(fh)["rows"]
    except (FileNotFoundError, ValueError, KeyError):
        return None
    if not rows:
        return None
    last = max(r[0] for r in rows)
    y, m = int(last[:4]) - 1, int(last[5:7]) + 1
    if m > 12:
        y, m = y + 1, 1
    start = f"{y}-{m:02d}"
    types = ("Executive Condominium",) if ec else PRIVATE_TYPES
    rs = [r for r in rows if r[0] >= start and r[4] in types and r[10] == 1 and r[8] > 0]
    def med(a):
        a = sorted(a)
        return a[len(a) // 2] if a else None
    psf = lambda r: r[9] / (r[8] * 10.7639)
    out = {"start": start, "end": last}
    for key, code in (("new", "1"), ("resale", "3")):
        sub = [r for r in rs if str(r[5]) == code]
        out[key] = (len(sub), med([psf(r) for r in sub]), med([r[9] for r in sub]))
    proj = defaultdict(list)
    for r in rs:
        if str(r[5]) == "1":
            proj[r[1]].append(psf(r))
    out["projects"] = sorted(((k, len(v), med(v)) for k, v in proj.items() if len(v) >= 5), key=lambda x: -x[1])[:6]
    return out

def month_label(m):
    return date(int(m[:4]), int(m[5:7]), 1).strftime("%b %Y")

def map_html(p, name):
    """Location map: the map loads only when the visitor asks for it, so Google isn't contacted on every page view."""
    q = p.get("map_q")
    if not q:
        return ""
    qs = urllib.parse.quote(q)
    return f"""<h2>Location</h2>
      <p>{e(p.get("map_note") or q)}</p>
      <div class="mapbox" data-src="https://maps.google.com/maps?q={qs}&amp;z=15&amp;output=embed" data-title="Map of {e(name)}">
        <button type="button" class="btn ghost" onclick="var b=this.parentNode,f=document.createElement('iframe');f.src=b.dataset.src;f.title=b.dataset.title;f.loading='lazy';b.innerHTML='';b.appendChild(f)">Show map</button>
        <a class="btn ghost" href="https://www.google.com/maps/search/?api=1&amp;query={qs}" target="_blank" rel="noopener">Open in Google Maps</a>
      </div>"""

def ura_project_sales(dnum, project):
    """New sales of one project from URA's caveat records: first month and since launch."""
    try:
        with open(os.path.join(OUT, "data", "ura", "t", f"{dnum:02d}.json"), encoding="utf-8") as fh:
            rows = json.load(fh)["rows"]
    except (FileNotFoundError, ValueError, KeyError):
        return None
    rs = [r for r in rows if r[1].upper() == project.upper() and str(r[5]) == "1" and r[10] == 1 and r[8] > 0]
    if not rs:
        return None
    def med(a):
        a = sorted(a)
        return a[len(a) // 2] if a else None
    psf = lambda r: r[9] / (r[8] * 10.7639)
    first = min(r[0] for r in rs)
    fm = [r for r in rs if r[0] == first]
    last = max(r[0] for r in rows)
    y, m = int(last[:4]) - 1, int(last[5:7]) + 1
    if m > 12:
        y, m = y + 1, 1
    recent = [r for r in rs if r[0] >= f"{y}-{m:02d}"]
    return {"first": first, "first_n": len(fm), "first_psf": med([psf(r) for r in fm]), "first_price": med([r[9] for r in fm]),
            "all_n": len(rs), "all_psf": med([psf(r) for r in rs]), "recent_n": len(recent), "recent_psf": med([psf(r) for r in recent]),
            "low": min(psf(r) for r in rs), "high": max(psf(r) for r in rs), "end": last}

def sister_html(p, name):
    sis = p.get("sister")
    if not sis:
        return ""
    st = ura_project_sales(sis["district"], sis["name"])
    if not st:
        return ""
    lab = e(sis["label"])
    rows = [(f"Launch month ({month_label(st['first'])})", st["first_n"], st["first_psf"], st["first_price"]),
            (f"All new sales to {month_label(st['end'])}", st["all_n"], st["all_psf"], None)]
    if st["recent_n"]:
        rows.append(("Last 12 months", st["recent_n"], st["recent_psf"], None))
    body = "".join(f'<tr><td>{a}</td><td class="num">{n:,}</td><td class="num">S${round(v):,}</td><td class="num">{"S$" + format(round(pr), ",") if pr else "-"}</td></tr>' for a, n, v, pr in rows)
    return f"""<h2>How {lab} has sold</h2>
      <p>{e(sis["why"])}</p>
      <div class="tx-tablewrap"><table class="val-comps"><thead><tr><th></th><th class="num">Units sold</th><th class="num">Median psf</th><th class="num">Median price</th></tr></thead><tbody>{body}</tbody></table></div>
      <p class="small">Its new sales have ranged from S${round(st["low"]):,} to S${round(st["high"]):,} psf, depending on size, floor and facing. {e(name)} is a different site and its prices will be set by the developer at launch.</p>
      <p class="small muted">{e(SRC_URA)}</p>"""

def flythrough_html(p, name, root):
    """A scroll-controlled fly-through, kept inside the page column (not full width).
    p["flythrough"] = {"dir": images/flythrough/<slug>, "sheets": n, "frames": n, "fw": w, "fh": h, "caps": [(from, to, label, title, text)]}"""
    f = p.get("flythrough")
    if not f:
        return ""
    caps = "".join(f'<div class="fly-cap" data-a="{a}" data-b="{b}"><small>{e(lab)}</small><strong>{e(t)}</strong><span>{e(x)}</span></div>'
                   for a, b, lab, t, x in f["caps"])
    cfg = json.dumps({"dir": root + f["dir"], "sheets": f["sheets"], "frames": f["frames"], "fw": f["fw"], "fh": f["fh"]})
    return f"""<h2>Fly through {e(name)}</h2>
      <p class="small muted" style="margin-top:-6px">Scroll slowly to fly over the site and its neighbourhood.</p>
      <div class="fly" id="fly" aria-label="Scroll-controlled fly-through of {e(name)}">
        <div class="fly-stage">
          <canvas aria-hidden="true"></canvas>
          <div class="fly-scrim"></div>
          {caps}
          <div class="fly-rail" aria-hidden="true"><i></i></div>
          <div class="fly-load" role="status">Loading the fly-through…</div>
        </div>
      </div>
      <p class="small muted ad-note">Illustration only, not the actual design. Rendered from a simplified 3D model based on the developer's published site plan; not to scale. Map data © OpenStreetMap contributors.</p>
<style>
.fly{{position:relative;height:230vh;margin:8px 0 6px}}
.fly-stage{{position:sticky;top:96px;aspect-ratio:16/9;max-height:calc(100vh - 120px);width:100%;border-radius:14px;overflow:hidden;background:#dfe6ea}}
.fly-stage canvas{{display:block;width:100%;height:100%}}
.fly-scrim{{position:absolute;inset:0;background:linear-gradient(180deg,#0000 50%,#0008 100%);pointer-events:none}}
.fly-cap{{position:absolute;left:18px;right:18px;bottom:16px;color:#fff;opacity:0;transform:translateY(8px);transition:opacity .3s,transform .3s;pointer-events:none;text-shadow:0 1px 6px #0009}}
.fly-cap.on{{opacity:1;transform:none}}
.fly-cap small{{display:block;font-size:.78rem;font-weight:600;letter-spacing:.02em;opacity:.9}}
.fly-cap strong{{display:block;font-family:var(--display);font-size:clamp(1.15rem,2.6vw,1.6rem);line-height:1.15;margin:2px 0 4px}}
.fly-cap span{{display:block;font-size:.95rem;max-width:46ch}}
.fly-rail{{position:absolute;right:10px;top:14%;height:72%;width:3px;background:#ffffff55;border-radius:2px}}
.fly-rail i{{position:absolute;left:0;top:0;width:100%;height:0;background:#fff;border-radius:2px}}
.fly-load{{position:absolute;inset:0;display:grid;place-items:center;color:#2b3640;font-size:.95rem;background:#dfe6ea;transition:opacity .4s}}
@media(max-width:600px){{.fly{{height:170vh}}.fly-stage{{aspect-ratio:4/5;top:84px}}.fly-cap{{left:14px;right:14px;bottom:12px}}.fly-cap span{{font-size:.85rem}}.fly-rail{{display:none}}}}
@media(prefers-reduced-motion:reduce){{.fly-cap{{transition:none}}}}
</style>
<script>
(function(){{
const C={cfg},box=document.getElementById('fly'),st=box.querySelector('.fly-stage'),cv=st.querySelector('canvas'),ctx=cv.getContext('2d');
const caps=[...st.querySelectorAll('.fly-cap')],bar=st.querySelector('.fly-rail i'),ld=st.querySelector('.fly-load'),PER=16,sh=new Array(C.sheets);let cur=-1,started=false;
const has=i=>i>=0&&i<C.frames&&sh[Math.floor(i/PER)];
function near(i){{for(let d=0;d<C.frames;d++){{if(has(i-d))return i-d;if(has(i+d))return i+d}}return -1}}
function prog(){{const r=box.getBoundingClientRect(),run=box.offsetHeight-st.offsetHeight;const T=parseFloat(getComputedStyle(st).top)||96;return run>0?Math.min(1,Math.max(0,(T-r.top)/run)):0}}
function draw(force){{const p=prog(),i=Math.round(p*(C.frames-1));bar.style.height=(p*100)+'%';
  for(const c of caps)c.classList.toggle('on',p>=+c.dataset.a&&p<+c.dataset.b);
  if(i===cur&&!force)return;const f=near(i);if(f<0)return;cur=f===i?i:-1;
  const im=sh[Math.floor(f/PER)],k=f%PER,W=cv.width,H=cv.height,s=Math.max(W/C.fw,H/C.fh),w=C.fw*s,h=C.fh*s;
  ctx.drawImage(im,(k%4)*C.fw,Math.floor(k/4)*C.fh,C.fw,C.fh,(W-w)/2,(H-h)/2,w,h)}}
function size(){{const r=Math.min(devicePixelRatio||1,2);cv.width=Math.round(cv.clientWidth*r);cv.height=Math.round(cv.clientHeight*r);draw(true)}}
const order=[];for(let a=0,b=C.sheets-1;a<=b;a++,b--){{order.push(a);if(b>a)order.push(b)}}
let q=0;function next(){{if(q>=order.length)return;const k=order[q++],im=new Image();im.decoding='async';
  im.onload=()=>{{sh[k]=im;if(ld){{ld.style.opacity=0;setTimeout(()=>ld.remove(),400)}}draw(true);next()}};im.onerror=next;im.src=C.dir+'/s'+String(k).padStart(2,'0')+'.jpg'}}
function start(){{if(started)return;started=true;next();next()}}
if('IntersectionObserver' in window){{new IntersectionObserver((es,o)=>{{if(es.some(x=>x.isIntersecting)){{start();o.disconnect()}}}},{{rootMargin:'600px 0px'}}).observe(box)}}else start();
let t=false;addEventListener('scroll',()=>{{if(!t){{t=true;requestAnimationFrame(()=>{{t=false;draw(false)}})}}}},{{passive:true}});
new ResizeObserver(size).observe(cv);
}})();
</script>"""


def threed_html(p, name):
    """A contained 3D box with tabs (3D model, 3D story, fly-through, video). p["threed"] = folder next to the page."""
    d = p.get("threed")
    if not d:
        return ""
    tabs = [("3D story", f"{d}/index.html", "", "Scroll inside the box to move through the story."),
            ("3D model", f"{d}/model.html", "", "Drag to rotate, scroll or pinch to zoom."),
            ("Fly-through", f"{d}/flythrough.html", "", "Scroll inside the box to fly over the site."),
            ("Video", "", f"{d}/videos/wynwood-grand-video-1080p.mp4", "63-second video tour.")]
    btns = "".join(f'<button type="button" role="tab" id="wg3d-t{i}" aria-controls="wg3d-box" aria-selected="{"true" if i == 0 else "false"}" tabindex="{0 if i == 0 else -1}" data-src="{src}" data-video="{vid}" data-hint="{e(h)}">{e(t)}</button>'
                   for i, (t, src, vid, h) in enumerate(tabs))
    return f"""<section class="wg3d" id="wynwood-grand-3d" aria-labelledby="wg3d-title">
<style>
.wg3d{{max-width:960px;margin:8px auto 40px}}
.wg3d h2{{font-family:var(--display);font-size:clamp(1.4rem,2.6vw,1.9rem);margin:0 0 4px}}
.wg3d-lead{{margin:0 0 14px;color:var(--muted);max-width:62ch}}
.wg3d-tabs{{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px}}
.wg3d-tabs button{{font:inherit;font-weight:650;font-size:.95rem;min-height:44px;padding:0 18px;border-radius:999px;border:2px solid var(--ink);background:#fff;color:var(--ink);cursor:pointer}}
.wg3d-tabs button[aria-selected=true]{{background:var(--ink);color:#fff}}
.wg3d-tabs button:focus-visible{{outline:3px solid var(--red);outline-offset:2px}}
.wg3d-box{{position:relative;width:100%;aspect-ratio:16/10;border-radius:14px;overflow:hidden;background:#e6eef2;border:1px solid var(--line)}}
.wg3d-box iframe,.wg3d-box video{{position:absolute;inset:0;width:100%;height:100%;border:0;background:#e6eef2}}
.wg3d-box video{{background:#000;object-fit:contain}}
.wg3d-hint{{margin:8px 0 0;font-size:.9rem;color:var(--muted)}}
.wg3d .ad-note{{margin:8px 0 0}}
@media(max-width:640px){{.wg3d-box{{aspect-ratio:2/3}}.wg3d-tabs button{{font-size:.88rem;padding:0 13px}}}}
</style>
<h2 id="wg3d-title">{e(name)} in 3D</h2>
<p class="wg3d-lead">See the blocks, where each unit type sits, sun and shadows through the day, and the Woodlands neighbourhood around the site.</p>
<div class="wg3d-tabs" role="tablist" aria-label="3D views">{btns}</div>
<div class="wg3d-box" id="wg3d-box" role="tabpanel" aria-labelledby="wg3d-t0">
<iframe src="{d}/index.html" title="3D story of {e(name)}" loading="lazy" allow="fullscreen"></iframe>
</div>
<p class="wg3d-hint" id="wg3d-hint">Scroll inside the box to move through the story.</p>
<p class="small muted ad-note">Artist's impression. Indicative 3D model based on the developer's published site plan and unit schematic; shapes, positions and distances are approximate and not to scale. Surroundings © OpenStreetMap contributors. Please refer to the developer's latest sales materials.</p>
<script>
(function(){{
var box=document.getElementById('wg3d-box'),hint=document.getElementById('wg3d-hint'),tabs=[].slice.call(document.querySelectorAll('#wynwood-grand-3d [role=tab]'));
function pick(t){{tabs.forEach(function(o){{var on=o===t;o.setAttribute('aria-selected',on);o.tabIndex=on?0:-1}});
box.setAttribute('aria-labelledby',t.id);box.innerHTML='';
if(t.dataset.video){{var v=document.createElement('video');v.controls=true;v.playsInline=true;v.preload='metadata';v.poster='{d}/videos/video-poster.jpg';v.src=t.dataset.video;box.appendChild(v)}}
else{{var f=document.createElement('iframe');f.src=t.dataset.src;f.title=t.textContent+' of {e(name)}';f.setAttribute('allow','fullscreen');box.appendChild(f)}}
hint.textContent=t.dataset.hint}}
tabs.forEach(function(t,i){{t.addEventListener('click',function(){{pick(t)}});t.addEventListener('keydown',function(ev){{var k=ev.key==='ArrowRight'?1:ev.key==='ArrowLeft'?-1:0;if(!k)return;ev.preventDefault();var n=tabs[(i+k+tabs.length)%tabs.length];n.focus();pick(n)}})}});
}})();
</script>
</section>"""


def launch_page(p):
    root = "../"
    name, dist = _re_gls.sub("GLS", p["name"]), p.get("district", "")
    dnum = int(dist[1:]) if dist[1:].isdigit() else None
    this_year = date.today().year
    done = bool(p.get("top_year") and p["top_year"] < this_year)
    top = p.get("top") or ""
    top_txt = (f"Completed {p['top_year']}" if done else top.replace(" of ", " ")) if top else ""
    photos = [x for x in [p.get("image")] + (p.get("gallery") or []) if x]
    slides = [{"src": root + x, "alt": f"{name} image {i + 1}"} for i, x in enumerate(photos)]
    if p.get("plan"):
        slides.append({"src": root + p["plan"], "alt": f"{name} site plan"})
    shown = photos[:5]
    lazy = ' loading="lazy"'
    gal = ""
    if shown:
        for i, src in enumerate(shown):
            more = f'<span class="more">+{len(slides) - 5} more</span>' if i == 4 and len(slides) > 5 else ""
            gal += f'<button type="button" data-lb="{i}" aria-label="Open image {i + 1} of {len(slides)}"><img src="{root}{src}" alt="{e(name)} image {i + 1}"{lazy if i else ""}>{more}</button>'
        gal = f'<div class="gallery g{len(shown)}">{gal}</div>' + ('<p class="small muted ad-note">Images are artist&#8217;s impressions and plans from the developer, for reference only.</p>' if not done else '<p class="small muted ad-note">Images from the developer, for reference only.</p>')
    brief = launch_brief(p)
    facts = [("Developer", p.get("developer")), ("Tenure", p.get("tenure")), ("Total units", f"{p['units']:,}" if p.get("units") else ""),
             ("Completion", top_txt), ("District", f"District {dnum}" if dnum else ""), ("Bedrooms", beds_text(p.get("beds"))),
             ("Address", p.get("address_full") or p.get("address"))]
    facts[3:3] = list(p.get("facts") or [])
    keyfacts = "".join(f"<div><dt>{a}</dt><dd>{e(str(b))}</dd></div>" for a, b in facts if b)
    um = p.get("unit_mix") or []
    units_html = ""
    ask = '<span class="muted">Ask us</span>'
    if um:
        rows = "".join(f"<tr><td>{e(u['type'])}</td><td>{e(u.get('size',''))}</td><td>{e(u['price']) if u.get('price') else ask}</td></tr>" for u in um)
        units_html = f"""<h2>Unit types and prices</h2>
      <div class="scroll"><table class="sales-table unit-table"><thead><tr><th scope="col">Unit type</th><th scope="col">Size</th><th scope="col">Price range</th></tr></thead><tbody>{rows}</tbody></table></div>
      <p class="small muted">Developer prices as last listed. They change as units sell, so <a href="{wa(f'Hi, please send me the latest price list for {name}.' + chr(10) + brief + chr(10) + SENT_FROM)}" target="_blank" rel="noopener">ask us for the latest price list</a>.</p>"""
    desc = (p.get("description") or "").strip()
    about = ""
    if p.get("about"):
        about = "<h2>About the project</h2>" + "".join(f"<p>{e(x)}</p>" for x in p["about"])
    elif desc:
        paras = [x.strip() for x in desc.split("\n") if x.strip()]
        about = "<h2>About the project</h2>" + "".join(f"<p>{e(x)}</p>" for x in paras)
    plan = ""
    if p.get("plan"):
        n = p.get("plans_count") or 0
        plan = f"""<h2>Site plan</h2>
      <button type="button" class="plan" data-lb="{len(slides) - 1}" aria-label="Enlarge the site plan"><img src="{root}{p['plan']}" alt="{e(name)} site plan" loading="lazy"></button>
      <p class="small muted">{f'We have {n} site and floor plans for this project. ' if n > 1 else ''}<a href="{wa(f'Hi, please send me the floor plans for {name}.' + chr(10) + brief + chr(10) + SENT_FROM)}" target="_blank" rel="noopener">Ask us for the floor plans</a> of the unit types you're considering.</p>"""
    import re
    nb = {}
    for k, v in (p.get("nearby") or {}).items():
        seen, keep = set(), []
        for a, b in v:
            key = re.sub(r"\(.*?\)", "", a).strip().lower()
            if key not in seen:
                seen.add(key); keep.append((a, b))
        nb[k] = keep
    nearby = ""
    if nb:
        nearby = "<h2>What's nearby</h2><div class='nearby'>" + "".join(
            f"<div><h3>{e(k)}</h3><ul>{''.join(near_li(a, b) for a, b in v)}</ul></div>" for k, v in nb.items()) + "</div>"
    up = UP_BY.get(name.lower())
    is_ec = bool(up and up.get("ec")) or "executive" in (p.get("type") or "").lower()
    keydates = ""
    if up:
        rows_ = [("Target preview", up.get("preview")), ("Target booking day" if up.get("preview") else "Target launch", up.get("booking"))]
        keydates = ('<div class="keydates"><h2>Key dates</h2><dl>' + "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in rows_ if b) +
                    f'</dl><p class="small muted">Target dates are the developer\'s plans as reported in launch calendars (checked {UPCOMING_CHECKED}) and can change. '
                    f'Register with us and we\'ll confirm the dates and send the price list as soon as it\'s out.</p>' +
                    (f'<p class="small">This is an executive condominium (EC). <a href="{root}executive-condominiums.html">Check if you can buy one</a>.</p>' if is_ec else "") + "</div>")
    past = ""
    if dnum and p.get("type") in ("Condo", "Landed", "Residential", "Executive Condominium", "EC", "Apartment"):
        st = ura_district_stats(dnum, is_ec)
        kind = "executive condos" if is_ec else "condos and apartments"
        table = ""
        if st and (st["new"][0] or st["resale"][0]):
            def cell(t):
                return f'<td class="num">{t[0]:,}</td><td class="num">{"S$" + format(round(t[2]), ",") if t[2] else "-"}</td><td class="num">{"S$" + format(round(t[1]), ",") if t[1] else "-"}</td>'
            table = (f'<p>Sales of {kind} in District {dnum} from {month_label(st["start"])} to {month_label(st["end"])}, one unit per sale:</p>'
                     '<div class="tx-tablewrap"><table class="val-comps"><thead><tr><th></th><th class="num">Sales</th><th class="num">Median price</th><th class="num">Median psf</th></tr></thead><tbody>'
                     f'<tr><td>New launches (from developers)</td>{cell(st["new"])}</tr><tr><td>Resales</td>{cell(st["resale"])}</tr></tbody></table></div>')
            if st["projects"]:
                table += ('<p style="margin-top:18px">Busiest new launches in District ' + str(dnum) + ' over the same 12 months:</p>'
                          '<div class="tx-tablewrap"><table class="val-comps"><thead><tr><th>Project</th><th class="num">Units sold</th><th class="num">Median psf</th></tr></thead><tbody>' +
                          "".join(f'<tr><td>{e(k.title())}</td><td class="num">{n:,}</td><td class="num">S${round(v):,}</td></tr>' for k, n, v in st["projects"]) + "</tbody></table></div>")
            if p.get("psf_from") and st["new"][1]:
                table += f'<p class="small">{e(name)} starts from S${p["psf_from"]:,} psf, against a median of S${round(st["new"][1]):,} psf for new launches in District {dnum}. Larger units and higher floors usually cost more per sq ft.</p>'
            table += f'<p class="small muted">{e(SRC_URA)}</p>'
        past = f"""<h2>What nearby homes sold for</h2>
      {table or '<p>See what private homes nearby have sold for, month by month, from URA\'s caveat records.</p>'}
      <p><a class="btn ghost" href="{root}transactions.html?market=pte&amp;district={dnum:02d}">District {dnum} sales, last 5 years</a></p>"""
    price = f"From S${p['price']:,}" if p.get("price") else "Price on request"
    psf = f'<p class="small muted" style="margin:4px 0 0;text-align:right">from S${p["psf_from"]:,} psf</p>' if p.get("psf_from") and p.get("price") else ""
    sub = " in ".join(x for x in [p.get("type") or "", p.get("area", "")] if x)
    msg_pl = f"Hi, please send me the price list and floor plans for {name}.\n{brief}\n{SENT_FROM}"
    mini = f"""<form class="panel" id="mini-mortgage" aria-label="Monthly instalment estimate">
        <h3 style="font-size:1.1rem">Estimate the monthly instalment</h3>
        <div class="field"><label for="mm-price">Price (S$)</label><input id="mm-price" name="price" inputmode="numeric" value="{p.get('price') or 1500000}"></div>
        <div class="form-grid">
          <div class="field"><label for="mm-ltv">Loan (%)</label><input id="mm-ltv" name="ltv" type="number" inputmode="decimal" min="0" max="100" step="0.5" value="75"></div>
          <div class="field"><label for="mm-years">Years</label><input id="mm-years" name="years" inputmode="numeric" value="30"></div>
        </div>
        <div class="field"><label for="mm-rate">Interest rate (% a year)</label><input id="mm-rate" name="rate" inputmode="decimal" value="2.8"></div>
        <p style="margin:0">About <strong id="mini-monthly" style="font-family:var(--display);font-size:1.5rem">–</strong> a month</p>
        <p class="small muted" style="margin:6px 0 0"><a href="{root}calculators.html">Full calculators</a> include stamp duty and your borrowing limit.</p>
      </form>"""
    body = f"""
<div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="{root}index.html">Home</a> / <a href="{root}new-launches.html">New launches</a> / {e(name)}</nav>
  <div class="detail-head">
    <div>{plate(dist, True) if dnum else ''}<h1>{e(name)}</h1><p class="muted" style="margin:0">{e(sub)}</p></div>
    <div><div class="detail-price">{price}</div>{psf}</div>
  </div>
  {gal}
  {threed_html(p, name)}
  <div class="detail-body">
    <div class="prose">
      {flythrough_html(p, name, root)}
      {keydates}
      {f'<div class="note launch-offer"><p style="margin:0">{e(p["offer"])}</p><p style="margin:10px 0 0"><a class="btn red" href="{wa(f"Hi, I would like to register for {name}." + chr(10) + brief + chr(10) + SENT_FROM)}" target="_blank" rel="noopener">Register on WhatsApp</a></p></div>' if p.get("offer") else ""}
      <dl class="keyfacts">{keyfacts}</dl>
      {units_html}
      {about}
      {area_gallery(p, name, root)}
      {RO3D if p["slug"] == "the-river-opus" else ""}
      {sister_html(p, name)}
      {('<h2>' + e(name) + ': common questions</h2><div class="faq">' + "".join(f'<details class="faq-item"><summary>{e(q)}</summary><p>{e(x)}</p></details>' for q, x in p["faq"]) + '</div>' + (f'<p class="small"><a href="{root}{p["guide"]}">Read our full guide to {e(name)}</a></p>' if p.get("guide") else "")) if p.get("faq") else ""}
      {plan}
      {OC3D if p["slug"] == "one-chuan-grove" else ""}
      {map_html(p, name)}
      {nearby}
      {past}
    </div>
    <aside>
      <div class="sticky-card">
        <div class="panel">
          <div class="agent"><div class="avatar" aria-hidden="true">FS</div><div><strong>FindSGProperties.com</strong><small>Usually replies within the day</small></div></div>
          <p class="small" style="margin:14px 0 0">No agent fees for buyers. We'll send the latest price list, floor plans and payment schedule.</p>
          {f'<a class="btn red" style="width:100%;margin-top:12px" href="{wa(f"Hi, please register me for the {name} preview and send me the price list when it is out." + chr(10) + brief + chr(10) + SENT_FROM)}" target="_blank" rel="noopener">Register for the preview</a>' if up else ''}
          <a class="btn wa" style="width:100%;margin-top:12px" href="{wa(msg_pl)}" target="_blank" rel="noopener">Get price list and floor plans</a>
          <a class="btn ghost" style="width:100%;margin-top:10px" href="{wa(f'Hi, I would like to book a showflat viewing for {name}.' + chr(10) + brief + chr(10) + SENT_FROM + chr(10) + 'My preferred dates are: ')}" target="_blank" rel="noopener">Book a showflat viewing</a>
          <a class="btn ghost" style="width:100%;margin-top:10px" href="tel:{S['phone'].replace(' ', '')}">Call {S['phone']}</a>
          <p class="cea" style="margin:14px 0 0">{e(cea_line())}</p>
        </div>
        {mini}
      </div>
    </aside>
  </div>
</div>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Image viewer">
  <button class="lb-close" type="button" aria-label="Close">×</button>
  <img src="" alt="">
  <div class="lb-bar"><button class="lb-prev" type="button" aria-label="Previous image">‹</button><span class="lb-count"></span><button class="lb-next" type="button" aria-label="Next image">›</button></div>
</div>
<script>window.GALLERY={json.dumps(slides)};</script>
"""
    desc_meta = f"{name}: {sub}" + (f", from S${p['price']:,}" if p.get("price") else "") + (f", by {p['developer']}" if p.get("developer") else "") + (f", completing {top_txt}" if top_txt and not done else "") + ". Unit types, prices, site plan and what's nearby. No agent fees for buyers."
    schema = {"@context": "https://schema.org", "@type": "ApartmentComplex" if p.get("type") != "Landed" else "Residence", "name": name,
              "address": {"@type": "PostalAddress", "streetAddress": p.get("address_full") or p.get("address", ""), "addressLocality": p.get("area", ""), "addressCountry": "SG"}}
    if photos:
        schema["image"] = [S["url"] + "/" + x for x in photos[:5]]
    if p.get("units"):
        schema["numberOfAccommodationUnits"] = p["units"]
    if p.get("faq"):
        schema = [schema, {"@context": "https://schema.org", "@type": "FAQPage",
                           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in p["faq"]]}]
    page(f"new-launches/{p['slug']}.html", p.get("seo_title") or f"{name}{f' (D{dnum})' if dnum else ''} – Prices & Site Plan | FindSGProperties.com",
         (p.get("seo_desc") or desc_meta)[:300], body, "new-launches.html", root, (S["url"] + "/" + photos[0]) if photos else None, schema)

_ld = load_launches()
LAUNCH_PAGES = []
if _ld:
    for _p in _ld.get("projects", []):
        launch_page(_p)
        LAUNCH_PAGES.append(f"new-launches/{_p['slug']}")

# ---------------------------------------------------------------- upcoming launches calendar
def upcoming_page():
    by_name = {_re_gls.sub("GLS", x["name"]).lower(): x for x in (_ld or {}).get("projects", [])}
    groups, order = {}, []
    for u in sorted(UPCOMING, key=lambda u: u["when"]):
        head = date(int(u["when"][:4]), int(u["when"][5:7]), 1).strftime("%B %Y") if u.get("preview") else u["booking"]
        if head not in groups:
            groups[head] = []; order.append(head)
        groups[head].append(u)
    def card(u):
        pr = by_name.get(u["name"].lower(), {})
        link = f"new-launches/{pr['slug']}.html" if pr.get("slug") else ""
        dist = pr.get("district", "")
        bits = [f"District {int(dist[1:])}" if dist[1:].isdigit() else "", "Executive condo (EC)" if u.get("ec") else "Condo",
                f"{pr['units']:,} units" if pr.get("units") else "", pr.get("developer", "")]
        img = f'<img src="{pr["image"]}" alt="" loading="lazy">' if pr.get("image") else '<div class="up-noimg" aria-hidden="true"></div>'
        dates = "".join(f"<div><dt>{a}</dt><dd>{e(b)}</dd></div>" for a, b in
                        [("Target preview", u.get("preview")), ("Target booking day" if u.get("preview") else "Target launch", u.get("booking"))] if b)
        msg = f"Hi, please register me for the {u['name']} preview and send me the price list when it is out.\n{SENT_FROM}"
        name_html = f'<a href="{link}">{e(u["name"])}</a>' if link else e(u["name"])
        return (f'<article class="up-card">{img}<div><h3>{name_html}</h3><p class="small muted">{e(" · ".join(b for b in bits if b))}</p>'
                f'<dl class="up-dates">{dates}</dl><p class="up-actions"><a class="btn red" href="{wa(msg)}" target="_blank" rel="noopener">Register for the preview</a>'
                + (f' <a class="btn ghost" href="{link}">Project details</a>' if link else "") + "</p></div></article>")
    cal = "".join(f'<h2 class="up-month">{e(h)}</h2><div class="up-list">{"".join(card(u) for u in groups[h])}</div>' for h in order)
    body = f"""
<section class="page-head"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / <a href="new-launches.html">New launches</a> / Upcoming</p><h1>Upcoming new launches</h1><p>Condos and executive condos expected to open for preview in the coming months, with their target preview and booking dates. Register and we'll confirm the dates and send you the price list as soon as it's out. As a buyer, you pay no agent fees.</p></div></section>
<section class="section tight"><div class="wrap">
  <p class="notice small" role="note">All dates are targets: the developers' plans as reported in launch calendars, checked on {UPCOMING_CHECKED}. They can change until the developer confirms them.</p>
  {cal}
</div></section>
{contact_section('', 'Ask about an upcoming launch', 'Tell us which launch you are watching, your budget and the unit size you need. We will send the price list and floor plans as soon as they are released.')}
"""
    page("upcoming-launches.html", "Upcoming New Launch Condos & ECs in Singapore: Target Preview Dates | FindSGProperties.com",
         "Upcoming new launch condos and executive condos in Singapore, with target preview and booking dates. Register for previews and get price lists first. No agent fees for buyers.",
         body, "new-launches.html")
if _ld:
    upcoming_page()

def proceeds_html(heading_tag="h2"):
    return f"""<{heading_tag} id="proceeds-calc">How much cash will I get from selling?</{heading_tag}>
    <p class="muted" style="max-width:70ch">Your sale price first pays off your housing loan, then goes back into your CPF account, and the rest comes to you in cash. Get your exact loan and CPF figures from your bank and from my cpf (Home Ownership dashboard).</p>
    <form class="calc" id="proceeds" style="margin-bottom:56px">
      <div class="inputs">
        <div class="field"><label for="pr-price">Expected selling price (S$)</label><input id="pr-price" name="price" inputmode="numeric" value="600000"></div>
        <div class="field"><label for="pr-loan">Outstanding housing loan (S$)</label><input id="pr-loan" name="loan" inputmode="numeric" value="150000"></div>
        <div class="form-grid">
          <div class="field"><label for="pr-cpf">CPF used for this home (S$)</label><input id="pr-cpf" name="cpf" inputmode="numeric" value="120000"><span class="hint">Principal only</span></div>
          <div class="field"><label for="pr-int">Accrued interest (S$)</label><input id="pr-int" name="interest" inputmode="numeric" placeholder="Leave blank to estimate"><span class="hint">On your CPF statement</span></div>
        </div>
        <div class="field" id="pr-years-f"><label for="pr-years">Years since you started using CPF for this home</label><input id="pr-years" name="years" inputmode="numeric" value="10"><span class="hint">Used only to estimate the interest, at 2.5% a year</span></div>
        <div class="form-grid">
          <div class="field"><label for="pr-comm">Agent fee (% of price)</label><input id="pr-comm" name="comm" inputmode="decimal" value="2"><label class="inline-check"><input type="checkbox" name="gst" checked> Add 9% GST</label></div>
          <div class="field"><label for="pr-legal">Legal and other fees (S$)</label><input id="pr-legal" name="legal" inputmode="numeric" value="3000"><span class="hint">Conveyancing, loan redemption, etc.</span></div>
        </div>
        <label class="inline-check"><input type="checkbox" name="pte" id="pr-pte"> It's a private home (condo or landed) and I may sell within 4 years of buying</label>
        <div class="form-grid" id="pr-ssd-f" hidden>
          <div class="field"><label for="pr-buy">Date you bought</label><input id="pr-buy" name="buy" type="date"><span class="hint">When you exercised the Option, or signed the S&amp;P for a new launch</span></div>
          <div class="field"><label for="pr-sell">Date you'll sell</label><input id="pr-sell" name="sell" type="date"><span class="hint">When your buyer exercises your Option</span></div>
        </div>
      </div>
      <div class="output" aria-live="polite">
        <div id="pr-label">Estimated cash to you</div><div class="big" id="pr-cash">–</div>
        <table>
          <tr><td>Selling price</td><td id="pr-o-price"></td></tr>
          <tr><td>Pays off your loan</td><td id="pr-o-loan"></td></tr>
          <tr><td>Back to your CPF account</td><td id="pr-o-cpf"></td></tr>
          <tr><td id="pr-o-int-l">of which accrued interest</td><td id="pr-o-int"></td></tr>
          <tr><td>Agent fee</td><td id="pr-o-comm"></td></tr>
          <tr><td>Legal and other fees</td><td id="pr-o-legal"></td></tr>
          <tr id="pr-o-ssd-r" hidden><td id="pr-o-ssd-l">Seller's Stamp Duty</td><td id="pr-o-ssd"></td></tr>
        </table>
        <p class="note" id="pr-ssd-note" hidden></p>
        <p class="note">An estimate only. The CPF refund isn't lost: it goes back into your Ordinary Account for your next home. If the sale price doesn't cover the full refund, CPF generally limits the refund to what's left after the loan when the flat is sold at market value. Check your exact figures with CPF and your bank. HDB flats and ECs aren't affected by Seller's Stamp Duty in practice, because their minimum occupation period is longer than the SSD holding period.</p>
      </div>
    </form>"""

def ec_launches_html():
    data = load_launches()
    ps = [p for p in (data or {}).get("projects", []) if p.get("type") == "Executive Condominium"]
    if not ps:
        return '<p class="muted">No ECs are on our launch list right now. <a href="' + wa("Hi, please let me know about upcoming EC launches.") + '" target="_blank" rel="noopener">Ask us about upcoming ECs</a>.</p>'
    this_year = date.today().year
    ps.sort(key=lambda p: (p.get("top_year") or 9999) < this_year)
    return '<div class="grid cols-3">' + "".join(launch_card(p, this_year) for p in ps) + "</div>"

# ---------------------------------------------------------------- ECs
yn = lambda name, q: f"""<div class="q"><p id="{name}-l">{q}</p><div class="radio-row" role="radiogroup" aria-labelledby="{name}-l">
  <label><input type="radio" name="{name}" value="yes"> Yes</label><label><input type="radio" name="{name}" value="no"> No</label></div></div>"""
ec = f"""
<section class="page-head"><div class="wrap"><h1>Executive condominiums</h1><p>Condo living at a lower entry price, for Singaporean households who qualify. Check your eligibility, then see what's launching.</p></div></section>
<section class="section tight">
  <div class="wrap split">
    <div>
      <h2>What is an EC?</h2>
      <p>An executive condominium is a condo built and sold by a private developer, but only to eligible Singaporean households. There are eligibility conditions and ownership restrictions: you must live in it for at least 5 years, or 10 years for ECs on land sold from 8 May 2026, after which an EC gradually opens up to a wider pool of buyers.</p>
      <p>New ECs are typically priced around 15% to 20% below comparable new condos.</p>
    </div>
    <img src="{asset('lumina-grand---hero-perspective-with-ai-mnl9rMR9jKhMNx1g.jpg', 900)}" alt="Artist's impression of Lumina Grand EC" loading="lazy">
  </div>
</section>
<section class="section grey" id="ec-checker">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2>Can I buy a new EC?</h2>
      <p>Answer six questions for a quick check. It's a guide, not an HDB decision.</p>
      <p class="notice">Income ceiling: <strong>$16,000</strong> a month for ECs on land sold before 24 August 2026, and <strong>$18,000</strong> for EC sites whose tender closed on or after that date. Most ECs launching now are still on $16,000.</p>
    </div>
    <form class="panel checker" id="ec-check" novalidate>
      {yn('cit', 'Is at least one buyer a Singapore Citizen, with the other a Citizen or PR?')}
      {yn('fam', 'Are you buying as a family (spouse, fiancé(e), children or parents), or as singles all aged 35 or above?')}
      {yn('inc', 'Is your average gross monthly household income within the ceiling for that EC?')}
      {yn('prop', 'Has everyone in the application not owned or sold private property in the last 30 months?')}
      {yn('subs', 'Have you bought fewer than two subsidised flats (HDB, EC or DBSS) before?')}
      {yn('mop', 'If you own an HDB flat, has it finished its 5-year Minimum Occupation Period? (Choose yes if you don\'t own one.)')}
      <button class="btn red" type="submit" style="margin-top:16px">Check my eligibility</button>
      <div class="verdict" id="ec-verdict" tabindex="-1" aria-live="polite"></div>
    </form>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><div><h2>Why HDB upgraders pick ECs</h2></div></div>
    <div class="why">
      <div><h3>No ABSD for HDB owners</h3><p>If you own an HDB flat, you don't pay 20% ABSD upfront and then claim it back, as you would when buying a private condo.</p></div>
      <div><h3>Keep your flat until the EC is ready</h3><p>You can stay in your HDB flat after signing for the EC, and sell it within 6 months after the EC gets its TOP.</p></div>
      <div><h3>CPF housing grants</h3><p>First-time buyers may get CPF housing grants of up to $30,000, depending on household income and citizenship.</p></div>
      <div><h3>Deferred payment</h3><p>Where the developer offers the Deferred Payment Scheme, you pay the 5% and 15% down payment first, then the rest when the EC gets its TOP. Nothing in between. The scheme isn't available for ECs on land sold from 8 May 2026.</p></div>
      <div><h3>Lower entry price</h3><p>New ECs usually cost 15% to 20% less than similar new condos nearby.</p></div>
      <div><h3>Bank loan without second-loan limits</h3><p>Bank loans for a new EC aren't counted as a second housing loan, even if you still have an HDB mortgage, so you may borrow up to 75%.</p></div>
    </div>
    <p class="small muted" style="margin-top:24px">Rules change. Check the latest conditions on <a href="https://www.hdb.gov.sg/residential/buying-a-flat/executive-condominium/eligibility" target="_blank" rel="noopener">HDB's EC page</a> before you commit.</p>
  </div>
</section>
<section class="section grey">
  <div class="wrap">
    <div class="section-head"><div><h2>Executive condominiums now selling</h2><p>ECs from our new launch list, with prices, unit types and site plans. This list updates every night.</p></div></div>
    {ec_launches_html()}
  </div>
</section>
<section class="section" id="resale-ec">
  <div class="wrap">
    <div class="section-head"><div><h2>Resale ECs: how prices have moved</h2><p>Once an EC is past its 5-year MOP, Singaporeans and PRs can buy it on the resale market without the income ceiling. Pick a district or project to see resale prices over time and how much each project has gained.</p></div></div>
    <form class="filters ec-filters" id="ec-f" aria-label="Resale EC filters">
      <div><label for="ec-dist">District</label><select id="ec-dist" name="district"><option value="">All districts</option></select></div>
      <div><label for="ec-proj">Project</label><select id="ec-proj" name="project"><option value="">All EC projects</option></select></div>
      <div><label for="ec-years">Compare with</label><select id="ec-years" name="years"><option value="4" selected>About 4 years ago</option><option value="3">3 years ago</option><option value="2">2 years ago</option><option value="1">1 year ago</option></select></div>
    </form>
    <div class="tx-stats" id="ec-stats" aria-live="polite"></div>
    <div class="ec-grid">
      <div class="tx-card"><h3 id="ec-gain-title">Price gain by project</h3><p class="small muted" id="ec-gain-note"></p><div class="ec-gain-wrap"><canvas id="ec-gain" role="img" aria-label="Price gain by EC project"></canvas></div></div>
      <div class="tx-card"><h3>Median resale price per sqft</h3><p class="small muted">Each month's middle price, across the ECs you picked.</p><div class="tx-chart"><canvas id="ec-trend" role="img" aria-label="Resale EC price trend"></canvas></div></div>
    </div>
    <div class="tx-card" style="margin-top:20px"><h3>Latest resale EC transactions</h3><div class="scroll" id="ec-table"></div></div>
    <div class="notice" role="note" style="margin-top:16px"><p class="small" style="margin:0"><strong>How to read the gains.</strong> URA's records go back 5 years, so they don't include the launch prices most resale EC owners paid. The gain shown compares each project's median resale price psf in the 12 months before the date you pick with its median in the last 12 months. It's a guide to how prices have moved, not the actual profit on any unit. Projects need at least 5 resales in both periods to be shown.</p></div>
  </div>
</section>
<section class="section grey">
  <div class="wrap">
    <div class="section-head"><div><h2>EC videos</h2></div></div>
    <div class="videos">{''.join(yt(v, t) for v, t in VIDEOS['ec'])}</div>
  </div>
</section>
{contact_section('', 'Talk to us about ECs', "We'll check your eligibility in detail and walk you through the grants and payment schemes.")}
"""
page("executive-condominiums.html", "Singapore ECs: New Launches & Eligibility Checker | FindSGProperties.com",
     "Check if you can buy an executive condominium in 6 questions. EC income ceiling, grants, deferred payment and the latest EC launches in Singapore.",
     ec, "executive-condominiums.html", extra_js='<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"></script><script src="assets/ec.js?v='+V_EC+'"></script>')

# ---------------------------------------------------------------- calculators
calc = f"""
<section class="page-head calc-hero"><span class="hero-credit">Photo: Joshua Ang / Unsplash</span><div class="wrap"><h1>Property calculators</h1><p>Work out stamp duty, your monthly instalment and how much you can borrow. Estimates only: your bank and lawyer will confirm the final figures.</p></div></section>
<section class="section tight">
  <div class="wrap">
    <nav class="calc-nav" aria-label="Calculators"><a href="#stamp-duty-calc">Stamp duty</a><a href="#mortgage-calc">Monthly instalment</a><a href="#afford-calc">Borrowing limit</a><a href="#proceeds-calc">Cash from selling</a><a href="#prices">Recent sale prices</a><a href="#valuation">Property valuation</a></nav>

    <h2 id="stamp-duty-calc">Stamp duty</h2>
    <form class="calc" id="stamp-duty" style="margin-bottom:56px">
      <div class="inputs">
        <div class="field"><label for="sd-price">Purchase price or valuation, whichever is higher (S$)</label><input id="sd-price" name="price" inputmode="numeric" value="1500000"></div>
        <div class="field"><label>Buyer</label><div class="radio-row">
          <label><input type="radio" name="buyer" value="sc" checked> Singapore Citizen</label>
          <label><input type="radio" name="buyer" value="pr"> PR</label>
          <label><input type="radio" name="buyer" value="fr"> Foreigner</label>
          <label><input type="radio" name="buyer" value="en"> Company</label></div></div>
        <div class="field" id="sd-count"><label for="sd-n">This will be my</label><select id="sd-n" name="count"><option value="0">1st residential property</option><option value="1">2nd residential property</option><option value="2">3rd or more</option></select></div>
      </div>
      <div class="output" aria-live="polite">
        <div>Total stamp duty</div><div class="big" id="sd-total">–</div>
        <table><tr><td>Buyer's Stamp Duty (BSD)</td><td id="sd-bsd"></td></tr><tr><td>Additional Buyer's Stamp Duty (ABSD)</td><td id="sd-absd"></td></tr></table>
        <p class="note">Uses residential BSD rates from 15 Feb 2023 and ABSD rates from 27 Apr 2023 (IRAS). Joint buyers pay the highest rate among them. HDB owners buying an EC, and married couples who sell their first home within 6 months, may get ABSD back.</p>
      </div>
    </form>

    <h2 id="mortgage-calc">Monthly instalment</h2>
    <form class="calc" id="mortgage" style="margin-bottom:56px">
      <div class="inputs">
        <div class="field"><label for="mg-price">Property price (S$)</label><input id="mg-price" name="price" inputmode="numeric" value="1200000"></div>
        <div class="form-grid">
          <div class="field"><label for="mg-ltv">Loan-to-value (%)</label><input id="mg-ltv" name="ltv" type="number" inputmode="decimal" min="0" max="100" step="0.5" value="75">
            <div class="ltv-chips" role="group" aria-label="Common loan-to-value limits"><button type="button" data-ltv="75" title="First housing loan">75%</button><button type="button" data-ltv="55" title="Tenure past age 65 or a long loan">55%</button><button type="button" data-ltv="45" title="Second housing loan">45%</button><button type="button" data-ltv="35" title="Third housing loan">35%</button></div></div>
          <div class="field"><label for="mg-years">Loan tenure (years)</label><input id="mg-years" name="years" inputmode="numeric" value="30"></div>
        </div>
        <div class="field"><label for="mg-rate">Interest rate (% a year)</label><input id="mg-rate" name="rate" inputmode="decimal" value="2.8"><span class="hint">HDB concessionary loans are 2.6%. Use your bank's quote for bank loans.</span></div>
      </div>
      <div class="output" aria-live="polite">
        <div>Monthly instalment</div><div class="big" id="mg-monthly">–</div>
        <table><tr><td>Loan amount</td><td id="mg-loan"></td></tr><tr><td>Down payment</td><td id="mg-down"></td></tr><tr><td>Of which minimum in cash (<span id="mg-cash-pct">5</span>%, bank loan)</td><td id="mg-cash"></td></tr><tr><td>Total interest over the loan</td><td id="mg-interest"></td></tr></table>
        <p class="note">For bank loans, part of the down payment must be in cash: 5% of the price at 75% loan-to-value, 10% at 55%, and 25% for second and later loans (45% or less). The rest can come from CPF. Loan limits are lower for older buyers and longer tenures.</p>
      </div>
    </form>

    {proceeds_html()}

    <h2 id="afford-calc">How much can I borrow?</h2>
    <form class="calc" id="afford" style="margin-bottom:56px">
      <div class="inputs">
        <div class="field"><label for="af-inc">Gross monthly household income (S$)</label><input id="af-inc" name="income" inputmode="numeric" value="12000"></div>
        <div class="field"><label for="af-debt">Existing monthly loan repayments (S$)</label><input id="af-debt" name="debts" inputmode="numeric" value="0"><span class="hint">Car loans, other mortgages, personal loans, card minimums</span></div>
        <div class="form-grid">
          <div class="field"><label for="af-type">Buying</label><select id="af-type" name="ptype"><option value="private">Private condo or landed</option><option value="hdbec">HDB flat or new EC</option></select></div>
          <div class="field"><label for="af-years">Loan tenure (years)</label><input id="af-years" name="years" inputmode="numeric" value="30"></div>
        </div>
      </div>
      <div class="output" aria-live="polite">
        <div>Estimated maximum loan</div><div class="big" id="af-loan">–</div>
        <table><tr><td>Maximum monthly instalment</td><td id="af-monthly"></td></tr><tr><td>Price at 75% loan</td><td id="af-price"></td></tr><tr><td>Rule applied</td><td id="af-rule"></td></tr></table>
        <p class="note">Banks test affordability at a 4% interest rate (MAS medium-term rate floor), not your actual rate. Variable income such as bonuses is usually discounted by 30%.</p>
      </div>
    </form>


    <h2 id="prices">Recent sale prices</h2>
    <p class="muted" style="max-width:60ch">Look up what homes actually sold for. HDB prices come from HDB's resale records on data.gov.sg; condo prices come from URA's caveat records.</p>
    <div class="split" style="align-items:start;margin-bottom:56px">
      <form class="panel" id="hdb-lookup">
        <h3>HDB resale prices</h3>
        <div class="form-grid">
          <div class="field"><label for="hl-town">Town</label><select id="hl-town" name="town"><option value="ANG MO KIO">Ang Mo Kio</option><option value="BEDOK">Bedok</option><option value="BISHAN">Bishan</option><option value="BUKIT BATOK">Bukit Batok</option><option value="BUKIT MERAH">Bukit Merah</option><option value="BUKIT PANJANG">Bukit Panjang</option><option value="BUKIT TIMAH">Bukit Timah</option><option value="CENTRAL AREA">Central Area</option><option value="CHOA CHU KANG">Choa Chu Kang</option><option value="CLEMENTI">Clementi</option><option value="GEYLANG">Geylang</option><option value="HOUGANG">Hougang</option><option value="JURONG EAST">Jurong East</option><option value="JURONG WEST">Jurong West</option><option value="KALLANG/WHAMPOA">Kallang/Whampoa</option><option value="MARINE PARADE">Marine Parade</option><option value="PASIR RIS">Pasir Ris</option><option value="PUNGGOL">Punggol</option><option value="QUEENSTOWN">Queenstown</option><option value="SEMBAWANG">Sembawang</option><option value="SENGKANG">Sengkang</option><option value="SERANGOON">Serangoon</option><option value="TAMPINES">Tampines</option><option value="TOA PAYOH">Toa Payoh</option><option value="WOODLANDS">Woodlands</option><option value="YISHUN">Yishun</option></select></div>
          <div class="field"><label for="hl-type">Flat type</label><select id="hl-type" name="flat_type"><option value="">Any</option><option>2 ROOM</option><option>3 ROOM</option><option selected>4 ROOM</option><option>5 ROOM</option><option>EXECUTIVE</option></select></div>
        </div>
        <div class="field"><label for="hl-street">Street <span class="hint">optional, e.g. Punggol Field</span></label><input id="hl-street" name="street" autocomplete="off"></div>
        <button class="btn red" type="submit">Show recent sales</button>
        <div class="sales-out" style="margin-top:18px"></div>
      </form>
      <form class="panel" id="ura-lookup">
        <h3>Condo and EC prices</h3>
        <div class="field"><label for="ul-proj">Project name</label><input id="ul-proj" name="project" placeholder="e.g. Clavon" autocomplete="off" required></div>
        <button class="btn red" type="submit">Show recent sales</button>
        <div class="sales-out" style="margin-top:18px"></div>
      </form>
    </div>
    <div id="valuation" class="valuation-block">
      <div><h2>What is my home worth?</h2>
        <p>Get a free price review from recent transactions in your block or development. We'll send you comparable sale prices, a likely price range and a printed report.</p>
        <p>Prefer to check yourself first? Try the <a href="https://www.srx.com.sg/xvalue-pricing" target="_blank" rel="noopener">SRX X-Value estimate</a> or HDB's <a href="https://homes.hdb.gov.sg/home/calculator/sale-proceeds" target="_blank" rel="noopener">sale proceeds calculator</a>.</p>
      </div>
      <form class="panel" data-wa="Hi, I'd like a free price review of my home.">
        <h3>Request a free price review</h3>
        <div class="field"><label for="v-addr">Address or project name</label><input id="v-addr" name="addr" data-label="Address" required placeholder="e.g. 269B Punggol Field"></div>
        <div class="form-grid">
          <div class="field"><label for="v-type">Type</label><select id="v-type" name="type" data-label="Type"><option>HDB</option><option>Condo / EC</option><option>Landed</option></select></div>
          <div class="field"><label for="v-size">Size or flat type</label><input id="v-size" name="size" data-label="Size" placeholder="e.g. 4-room, 1,000 sqft"></div>
        </div>
        <div class="field"><label for="v-floor">Floor level</label><select id="v-floor" name="floor" data-label="Floor"><option>Low</option><option>Mid</option><option>High</option></select></div>
        <div class="form-grid"><div class="field"><label for="v-name">Your name</label><input id="v-name" name="name" data-label="Name" required autocomplete="name"></div><div class="field"><label for="v-phone">Mobile number</label><input id="v-phone" name="phone" data-label="Mobile" type="tel" autocomplete="tel" inputmode="tel"></div></div>
        <button class="btn wa" type="submit">Send request on WhatsApp</button>
        <p class="small muted" style="margin:10px 0 0">We only use your details to prepare and send your price review. It's an estimate from recent sales nearby, not a formal valuation. For a valuation report, you need a licensed valuer or your bank.</p>
      </form>
    </div>
  </div>
</section>
<section class="section grey">
  <div class="wrap narrow">
    <h2>Thinking of refinancing?</h2>
    <p>If your lock-in period has ended, refinancing to a lower rate can cut your monthly instalment and total interest. It can also free up equity for renovation. Send us your current rate and outstanding loan and we'll compare packages from several banks for you.</p>
    <a class="btn wa" href="{wa('Hi, I would like to compare refinancing packages. My outstanding loan is: ')}" target="_blank" rel="noopener">Compare refinancing rates</a>
    <div style="margin-top:28px">{yt(*VIDEOS['finance'][0])}</div>
  </div>
</section>
"""
page("calculators.html", "Stamp Duty, Mortgage & Affordability Calculators Singapore | FindSGProperties.com",
     "Free Singapore property calculators: BSD and ABSD stamp duty, monthly mortgage instalment, TDSR and MSR borrowing limit, plus a free home valuation.",
     calc, "calculators.html")

# ---------------------------------------------------------------- sell
steps = [
    ("Check you can sell", "Your flat must have finished its Minimum Occupation Period. Register an Intent to Sell on the HDB Flat Portal at least 7 days before you grant an Option to Purchase. HDB will also show you the ethnic and PR quota for your block and recent prices nearby."),
    ("Plan your next home first", "Sort out where you'll live next before you put your flat on the market, so your family isn't left without a home."),
    ("Set your asking price", "Check recent transacted prices on HDB's map services and resale statistics. Work out your net proceeds after repaying the loan, refunding CPF with interest, and clearing property tax and conservancy charges."),
    ("Advertise your flat", "List it on the HDB Flat Portal, property portals or with us. Include the block and street, flat type, floor level, size, asking price, photos, and what makes it stand out: facing, renovation, and distance to MRT, schools and amenities."),
    ("Negotiate and grant the OTP", "Agree a price with the buyer, collect the option fee and issue the Option to Purchase. The buyer then requests an HDB valuation and exercises the OTP by paying the exercise fee."),
    ("Submit the resale application", "Both sides submit their parts of the resale application on the HDB portal within 7 days of each other. HDB will ask both to accept within 28 working days and may inspect the flat within a week."),
    ("Endorse the documents", "HDB checks the documents and the buyer's finances, usually in about 3 weeks, then asks both parties to endorse them online within 6 days. Pay your conservancy charges and the year's property tax."),
    ("Complete and hand over the keys", "HDB confirms the completion date. Both parties sign at HDB (lawyers can attend for you), you hand over the keys, and the buyer pays you the pro-rated property tax."),
]
sell = f"""
<section class="page-head sell-sky"><div class="wrap"><div><h1>Sell your home</h1><p>HDB flat, condo or landed: sell on your own with our step-by-step guides, or let us handle it. Start with a free price review either way.</p><p class="btn-row" style="margin-top:20px"><a class="btn red" href="#hdb-guide">Selling an HDB flat</a><a class="btn ghost" href="#private-guide">Selling a condo or landed home</a></p><p style="margin-top:14px"><a href="#why-sell-with-us">See how we market your home &darr;</a></p></div><svg class="nlsvg" id="sellsky" viewBox="0 0 600 340" role="img" aria-label="A house with a garden and letterbox by the road, and an agent in a suit walking past holding a FOR SALE banner"></svg></div></section>
<section class="section sell-why" id="why-sell-with-us" aria-labelledby="why-title">
  <div class="wrap">
    <h2 id="why-title">Why sell with us</h2>
    <p class="why-lead muted">We handle the whole sale, from pricing to completion, and show buyers your home in ways most listings can't.</p>
    <ul class="why-grid">
      <li><h3>A free price review based on real sales</h3><p>Within a day, we send you an indicative price using recent HDB and URA transactions in your block or street. No obligation to sell through us.</p></li>
      <li class="new"><span class="why-tag">New</span><h3>3D walkthrough of your home</h3><p>We turn your floor plan into a 3D model buyers can walk through room by room online, with a map showing where they are.</p></li>
      <li class="new"><span class="why-tag">New</span><h3>Sun analysis</h3><p>We show buyers when the sun comes in, for any month and time of day, so they get facts about morning or afternoon sun.</p></li>
      <li><h3>Photos, 360&deg; tours and videos</h3><p>Your home presented properly, so buyers can shortlist it from their phone before booking a viewing.</p></li>
      <li><h3>Seen by more buyers</h3><p>Listed on the major property portals and shared with our agency's network of agents and their buyers.</p></li>
      <li><h3>Viewings and paperwork handled</h3><p>We arrange viewings and take you through the Option to Purchase, the HDB resale steps and completion.</p></li>
    </ul>
    <div class="pr-wrap" id="sell-photoreal" style="margin-top:8px">
      <p class="pr-kicker">What buyers see</p>
      <h3 class="pr-h">Your home, presented in photoreal 3D</h3>
      <figure class="pr-fig"><img src="/photoreal-renders/home-in-3d-dollhouse.jpg" width="1600" height="900" loading="lazy"
        alt="Artist's impression of a 5-room HDB flat shown as a 3D dollhouse with every room visible"></figure>
      <div class="pr-grid3">
        <figure><img src="/photoreal-renders/interior-living-room.jpg" width="1600" height="900" loading="lazy" alt="Artist's impression of the living room"><figcaption>Living room</figcaption></figure>
        <figure><img src="/photoreal-renders/interior-master-bedroom.jpg" width="1600" height="900" loading="lazy" alt="Artist's impression of the master bedroom"><figcaption>Master bedroom</figcaption></figure>
        <figure><img src="/photoreal-renders/interior-kitchen.jpg" width="1600" height="900" loading="lazy" alt="Artist's impression of the kitchen"><figcaption>Kitchen</figcaption></figure>
      </div>
      <p class="pr-cap">Artist's impression of an HDB 5-room Model A layout. Furniture, finishes and window views are illustrative.</p>
    </div>
    <div class="why-demo">
      <h3>Try it: a 3D walkthrough with sun analysis</h3>
      <p class="muted">This is a demo of a 5-room point-block flat. Press <b>Walk through</b> to go room by room, or move the <b>Sun</b> sliders to see when sunlight reaches each window.</p>
      <div class="why-box"><iframe src="home-3d-demo/index.html?embed&amp;sun" title="Demo: 3D walkthrough and sun analysis of a 5-room flat" loading="lazy"></iframe></div>
      <p class="why-hint">Drag to turn the model. Scroll or pinch to zoom.</p>
      <p class="why-note"><b>Demo for illustration only.</b> The 3D model is drawn from a floor plan and its scale is estimated. Sun positions are calculated for Singapore and do not account for shade from nearby blocks or trees.</p>
    </div>
    <p class="btn-row" style="margin-top:22px"><a class="btn red" href="#price-review">What's my home worth?</a><a class="btn wa" href="{wa("Hi, I'd like to know more about selling my home with you.")}" target="_blank" rel="noopener">Ask us on WhatsApp</a></p>
  </div>
</section>
<section class="section tight" id="hdb-guide">
  <div class="wrap split" style="align-items:start">
    <div>
      <h2>The HDB resale process, step by step</h2>
      <p class="muted">From registering your Intent to Sell to handing over the keys, it usually takes around 3 to 4 months.</p>
      <ol class="steps" style="margin-top:28px">{''.join(f'<li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in steps)}</ol>
      <p class="small muted">Based on HDB's guide to <a href="https://www.hdb.gov.sg/residential/selling-a-flat/overview/managing-the-sale-of-your-flat" target="_blank" rel="noopener">managing the sale of your flat</a>. Check there for the latest rules.</p>
    </div>
    <div class="sticky-card">
      <form class="panel review-form" id="price-review" data-wa="Hi, I'd like a free price review of my home." novalidate>
        <h3>Get a free price review</h3>
        <p class="small muted">Tell us about your home and we'll send you a price report within a day: recent sales in your block and street, a likely price range, and how prices in your estate have moved. It's free, with no obligation to sell through us.</p>
        <div class="field"><label for="s-addr">Block and street (or condo name)</label><input id="s-addr" name="addr" data-label="Address" required placeholder="e.g. Blk 679 Choa Chu Kang Crescent"></div>
        <div class="form-grid">
          <div class="field"><label for="s-type">Home type</label><select id="s-type" name="type" data-label="Home type"><option>2-room flat</option><option>3-room flat</option><option selected>4-room flat</option><option>5-room flat</option><option>Executive flat</option><option>Condo or EC</option><option>Landed</option></select></div>
          <div class="field"><label for="s-floor">Floor</label><select id="s-floor" name="floor" data-label="Floor"><option>Low (1 to 5)</option><option selected>Mid (6 to 12)</option><option>High (13 and up)</option></select></div>
        </div>
        <div class="form-grid">
          <div class="field"><label for="s-size">Size (optional)</label><input id="s-size" name="size" data-label="Size" placeholder="e.g. 93 sqm or 1,000 sqft"></div>
          <div class="field"><label for="s-when">Planning to sell</label><select id="s-when" name="when" data-label="Timeline"><option>Within 3 months</option><option>3 to 6 months</option><option>6 to 12 months</option><option>Just exploring</option></select></div>
        </div>
        <div class="form-grid">
          <div class="field"><label for="s-name">Your name</label><input id="s-name" name="name" data-label="Name" autocomplete="name" required></div>
          <div class="field"><label for="s-phone">Mobile number</label><input id="s-phone" name="phone" data-label="Mobile" type="tel" autocomplete="tel" inputmode="tel"></div>
        </div>
        <button class="btn wa" type="submit" style="width:100%">Send on WhatsApp</button>
        <p class="small muted" style="margin:10px 0 0">Opens WhatsApp with your details filled in. Nothing is sent until you press send there. We only use your details to prepare and send your price review. The review is an estimate from recent sales, not a formal valuation by a licensed valuer.</p>
        <p class="small" style="margin:12px 0 0"><a href="transactions.html#block-search">See what your neighbours sold for</a> · <a href="#proceeds-calc">Work out your cash from selling</a></p>
      </form>
      <div class="panel">
        <h3>Buyers may ask you for</h3>
        <ul class="ticks" style="margin:0"><li>Proof you've met the Minimum Occupation Period (from My HDBPage)</li><li>Property tax statement</li><li>Town council statement</li><li>Title deed</li></ul>
      </div>
    </div>
  </div>
</section>
<section class="section" style="padding-top:0">
  <div class="wrap">
    {proceeds_html()}
    <p style="margin-top:-28px"><a class="btn ghost" href="transactions.html#block-search">See what your neighbours sold for</a></p>
  </div>
</section>
<section class="section grey">
  <div class="wrap">
    <div class="section-head"><div><h2>Selling your HDB flat: how it works</h2><p>From registering your Intent to Sell to handing over the keys usually takes about three months. Here is what happens at each stage and what you need to do.</p></div></div>

    <h3 class="tl-title">Before you grant the Option to Purchase</h3>
    <div class="prep">
      <article class="prep-card"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#E6F5EE"/><ellipse cx="80" cy="92" rx="46" ry="5" fill="#C9E8D8"/>
  <rect x="34" y="34" width="62" height="40" rx="6" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="65" cy="54" r="9" fill="#BFE5D1" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M42 42h8M80 66h8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <ellipse cx="114" cy="78" rx="16" ry="5" fill="#FFE29A" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M98 78v-8M130 78v-8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="114" cy="70" rx="16" ry="5" fill="#FFE9B3" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M98 70v-8M130 70v-8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="114" cy="62" rx="16" ry="5" fill="#FFF1CC" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h4>The deposit</h4><p>The buyer pays an Option Fee of S$1 to S$1,000 when you grant the OTP, then an Option Exercise Fee when they exercise it. Together they can't exceed S$5,000, both go towards the price, and neither can be zero.</p></article>
      <article class="prep-card"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#E8F0FB"/><ellipse cx="80" cy="94" rx="46" ry="5" fill="#C8DAF2"/>
  <rect x="38" y="20" width="56" height="70" rx="6" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M48 34h30M48 44h36M48 54h24" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <rect x="88" y="40" width="40" height="40" rx="6" fill="#CFE0F7" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M88 52h40M98 36v8M118 36v8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M100 64l6 6 12-12" stroke="#2F7D5B" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h4>When the application goes in</h4><p>The OTP states how many days after it's exercised you'll both submit the resale application to HDB. It's part of the contract, so it changes only if you both agree. Submitting early leaves less room for surprises.</p></article>
      <article class="prep-card"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#FDEEE6"/><ellipse cx="80" cy="94" rx="50" ry="5" fill="#F6CDBB"/>
  <path d="M36 60l28-24 28 24" fill="none" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><rect x="42" y="56" width="44" height="34" rx="3" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><rect x="58" y="70" width="12" height="20" fill="#FBD5C4" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="114" cy="54" r="22" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M114 42v12l8 6" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M104 28l-4-6M124 28l4-6" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h4>Staying on after the sale</h4><p>Need more time to move into a completed home? You can ask the buyer to let you stay up to 3 months after completion. It's the buyer's choice, so agree on it before you grant the OTP.</p></article>
      <article class="prep-card"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#F1ECFA"/><ellipse cx="80" cy="94" rx="54" ry="5" fill="#DCCFF2"/>
  <path d="M22 62l18-15 18 15" fill="none" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><rect x="27" y="59" width="26" height="30" rx="3" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M102 62l18-15 18 15" fill="none" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><rect x="107" y="59" width="26" height="30" rx="3" fill="#E7DCF8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M64 56c10-12 22-12 32 0" fill="none" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M90 50l6 6-8 2" fill="none" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="80" cy="74" r="8" fill="#FFE29A" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M80 70v8" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h4>Selling and buying at once</h4><p>HDB's Enhanced Contra Facility lets you put the money from this sale towards your next resale flat and complete both together. If you use it, your buyer and your next flat's seller can't use it for their deals.</p></article>
      <article class="prep-card"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#FFF8E4"/><ellipse cx="80" cy="94" rx="50" ry="5" fill="#F3DFA0"/>
  <rect x="30" y="58" width="64" height="22" rx="8" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><rect x="36" y="46" width="52" height="16" rx="6" fill="#FFF4D2" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M38 80v10M86 80v10" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M120 30v52M110 90h20" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M108 30h24l-6 16h-12z" fill="#FFE29A" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></div><h4>What stays in the flat</h4><p>Leaving furniture, appliances or fittings for the buyer? List them in the inventory in the OTP, so everyone knows what's included at handover.</p></article>
      <article class="prep-card ask"><div class="ill"><svg viewBox="0 0 160 110" aria-hidden="true" focusable="false"><rect width="160" height="110" rx="14" fill="#E6F5EE"/><ellipse cx="80" cy="94" rx="46" ry="5" fill="#C9E8D8"/>
  <path d="M30 26h66a8 8 0 018 8v26a8 8 0 01-8 8H58l-14 12V68H30a8 8 0 01-8-8V34a8 8 0 018-8z" fill="#fff" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><path d="M38 40h50M38 52h34" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M114 46h22a6 6 0 016 6v18a6 6 0 01-6 6h-4v10l-10-10h-8a6 6 0 01-6-6V52a6 6 0 016-6z" fill="#BFE5D1" stroke="#2B3640" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="117" cy="61" r="2" fill="#2B3640"/><circle cx="125" cy="61" r="2" fill="#2B3640"/><circle cx="133" cy="61" r="2" fill="#2B3640"/></svg></div><h4>Not sure how this applies to you?</h4><p>Tell us your situation and we'll work out the dates and the order of steps with you.</p><a class="btn wa small" href="{wa('Hi, I am planning to sell my HDB flat and have some questions about the process.')}" target="_blank" rel="noopener">Ask us on WhatsApp</a></article>
    </div>

    <h3 class="tl-title">The Option to Purchase, step by step</h3>
    <ol class="steps-tl">
      <li><span class="when">At least 7 days before</span><h4>Register your Intent to Sell</h4><p>Do this on the HDB Flat Portal. You can grant an OTP only once 7 days have passed. Your buyer needs a valid HDB Flat Eligibility (HFE) letter.</p></li>
      <li><span class="when">Day 0</span><h4>Grant the OTP</h4><p>Once you agree on a price, sign the HDB OTP and give it to the buyer, who pays the Option Fee. From now until the OTP expires, you can't offer the flat to anyone else.</p></li>
      <li><span class="when">By the next working day</span><h4>The buyer asks HDB for a value</h4><p>If the buyer is using CPF or a loan, they submit a Request for Value with page 1 of the OTP and pay HDB S$120. If HDB sends a valuer, you must let them in to inspect within 3 working days of being told.</p></li>
      <li><span class="when">Within 21 days, by 4pm</span><h4>The buyer exercises the OTP</h4><p>The buyer signs, returns the OTP and pays the Option Exercise Fee. Buyers taking a bank loan need the bank's Letter of Offer first. The 21 days include weekends and public holidays. If the buyer doesn't exercise in time, the OTP lapses and you keep the Option Fee.</p></li>
      <li><span class="when">Within the days agreed in the OTP</span><h4>Both sides submit the resale application</h4><p>You and the buyer each submit your part of the application to HDB.</p></li>
    </ol>

    <h3 class="tl-title">After HDB accepts the application: about 8 weeks</h3>
    <ol class="steps-tl">
      <li><span class="when">Start of the 8 weeks</span><h4>HDB accepts the application</h4><p>Once all documents are in, HDB tells both sides by SMS or email. Its acceptance letter gives the earliest completion date. You can agree a later date with the buyer.</p></li>
      <li><span class="when">During the 8 weeks</span><h4>Endorse documents and pay fees</h4><p>HDB prepares the documents for you to endorse online in My Flat Dashboard, and you pay any fees there.</p></li>
      <li><span class="when">After endorsement</span><h4>HDB approves the sale</h4><p>Before completion, settle any outstanding service and conservancy charges with your town council and any property tax with IRAS, and fix anything HDB flags at its final check.</p></li>
      <li><span class="when">Completion</span><h4>Complete the sale and hand over the keys</h4><p>HDB confirms the completion appointment. Your sale proceeds are paid out after deducting any outstanding loan and refunding your CPF.</p></li>
    </ol>
    <div class="panel tl-plan" id="tl-plan">
      <h3 class="tl-title" style="margin-top:0">Plan your dates</h3>
      <p>Enter the date the OTP is granted. Each step's date is worked out from the one before it, using typical timings. Change any number of days to match your own case. For example, if the buyer exercises after 10 days instead of 21, type 10.</p>
      <div class="tl-start"><label for="tl-otp">OTP granted on</label><input type="date" id="tl-otp"></div>
      <div class="scroll"><table class="tl-table">
        <thead><tr><th scope="col">Step</th><th scope="col">Days</th><th scope="col">Counted from</th><th scope="col">Date</th></tr></thead>
        <tbody id="tl-rows"></tbody>
      </table></div>
      <div class="tl-ext"><input type="checkbox" id="tl-ext"><label for="tl-ext" style="margin:0;font-weight:500">Show a 3-month extension of stay after completion</label></div>
      <div class="tl-chart" id="tl-chart" aria-hidden="true"></div>
      <p class="small muted" style="margin:12px 0 0">Days are calendar days, including weekends and public holidays. The OTP lasts 21 days. The other timings are typical of recent cases, not HDB deadlines: HDB's own letters give the actual dates.</p>
    </div>
    <p class="small muted" style="margin-top:18px">A simplified guide based on HDB's resale procedures as at December 2026. Rules can change, so check the latest on hdb.gov.sg or ask us. Timings vary from case to case.</p>
  </div>
</section>
<section class="section" id="private-guide">
  <div class="wrap">
    <div class="section-head"><div><h2>Selling a condo, EC or landed home</h2><p>Private homes don't go through HDB. You, the buyer and your lawyers handle the sale under the Option to Purchase, and it usually takes about 3 to 4 months from first offer to completion.</p></div></div>

    <h3 class="tl-title">Before you list</h3>
    <div class="grid cols-3">
      <div class="panel"><h3>Seller's Stamp Duty</h3><p>If you sell within the holding period, you pay SSD on the higher of the price or market value. Homes bought on or after 4 July 2025 have a 4-year holding period. Check yours with the calculator below.</p></div>
      <div class="panel"><h3>Your home loan</h3><p>Ask your bank for the redemption amount and whether a lock-in period or prepayment penalty applies. Banks usually want written notice of about 1 to 3 months before you redeem.</p></div>
      <div class="panel"><h3>Your CPF</h3><p>The CPF used for the home, plus accrued interest, goes back to your CPF account from the sale. Check the figure in my cpf (Home Ownership dashboard).</p></div>
      <div class="panel"><h3>Your price</h3><p>Look at recent sales in your development and nearby ones, by size, floor and facing. <a href="transactions.html?market=pte">Browse private sales</a> or ask us for a free price review.</p></div>
      <div class="panel"><h3>A conveyancing lawyer</h3><p>You'll need a lawyer to act on the sale: checking the OTP, receiving the deposit, redeeming your loan and refunding CPF at completion.</p></div>
      <div class="panel"><h3>Your next home</h3><p>Since 28 July 2026 there's no 15-month wait to buy a non-subsidised HDB resale flat without an HDB loan. A 30-month wait still applies for a BTO, a new EC, housing grants or an HDB loan.</p></div>
    </div>

    <h3 class="tl-title">The Option to Purchase and completion</h3>
    <ol class="steps-tl">
      <li><span class="when">Day 0</span><h4>Grant the OTP</h4><p>Once you agree on a price, you sign the OTP and the buyer pays the Option Fee, usually 1% of the price. While the OTP is valid you can't sell to anyone else.</p></li>
      <li><span class="when">Usually within 14 days</span><h4>The buyer exercises the OTP</h4><p>The buyer signs and pays the Option Exercise Fee, usually 4%, making a 5% deposit. The OTP then becomes a binding contract. If the buyer doesn't exercise, you keep the Option Fee.</p></li>
      <li><span class="when">Within 14 days of exercise</span><h4>The buyer pays stamp duty</h4><p>Buyer's Stamp Duty is the buyer's to pay. If SSD applies to you, your lawyer arranges payment to IRAS.</p></li>
      <li><span class="when">Usually 8 to 12 weeks after exercise</span><h4>Completion</h4><p>The buyer pays the balance. Your lawyer pays off your loan, refunds your CPF with accrued interest, and pays the rest to you. You hand over the keys.</p></li>
    </ol>

    <div class="panel tl-plan" id="ssd-calc">
      <h3 class="tl-title" style="margin-top:0">Do I pay Seller's Stamp Duty?</h3>
      <form class="calc" id="ssd" style="margin:0">
        <div class="inputs">
          <div class="form-grid">
            <div class="field"><label for="ssd-buy">Date you bought (OTP exercised)</label><input type="date" id="ssd-buy" name="buy"></div>
            <div class="field"><label for="ssd-sell">Expected date you sell</label><input type="date" id="ssd-sell" name="sell"></div>
          </div>
          <div class="field"><label for="ssd-price">Expected selling price (S$)</label><input id="ssd-price" name="price" inputmode="numeric" value="1800000"></div>
        </div>
        <div class="output" aria-live="polite"><div id="ssd-label">Seller's Stamp Duty</div><div class="big" id="ssd-out">–</div><p class="note" id="ssd-note"></p></div>
      </form>
      <p class="small muted" style="margin:12px 0 0">Rates from IRAS. Bought on or after 4 July 2025: 16%, 12%, 8% or 4% if sold within 1, 2, 3 or 4 years. Bought from 11 March 2017 to 3 July 2025: 12%, 8% or 4% within 1, 2 or 3 years. Some situations count the holding period differently, such as inherited homes. Check <a href="https://www.iras.gov.sg/taxes/stamp-duty/for-property/selling-or-disposing-property/seller's-stamp-duty-(ssd)-for-residential-property" target="_blank" rel="noopener">IRAS</a> or ask your lawyer.</p>
    </div>
    <p class="small muted" style="margin-top:18px">A simplified guide as at December 2026. Rules can change, and every sale is different. Timings and fees are typical, not fixed.</p>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <div class="section-head"><div><h2>Selling videos</h2></div></div>
    <div class="videos">{''.join(yt(v, t) for v, t in VIDEOS['sell'])}</div>
  </div>
</section>
{contact_section('', 'Rather have us sell it for you?', "We handle pricing, photos, 360° tours, advertising, viewings and the paperwork, for HDB flats, condos and landed homes.")}
"""
page("sell.html", "Sell Your Home in Singapore: HDB, Condo & Landed Guide, Free Price Review | FindSGProperties.com",
     "How to sell your HDB flat, condo or landed home: OTP, timeline, Seller's Stamp Duty, loan and CPF refund, and your cash from selling. Get a free price review.",
     sell, "sell.html")


# ---------------------------------------------------------------- privacy
privacy = f"""<section class="page-head"><div class="wrap"><h1>Privacy</h1><p>What this website collects, and what it doesn't.</p></div></section>
<section class="section tight"><div class="wrap" style="max-width:72ch">
<h2>Your enquiries</h2>
<p>Our forms don't send anything to us by themselves. They prepare a WhatsApp message for you to read and send. Once you send it, we use your name, number and the details you gave only to reply and to help with that enquiry. Ask us any time to see, correct or delete your details.</p>
<h2>Your shortlist and calculator entries</h2>
<p>Homes you shortlist and some calculator dates are saved in your own browser so they're there when you come back. They never leave your device, and clearing your browser data removes them.</p>
""" + ("""<h2>Visitor counts</h2>
<p>We use Google Analytics to count visits: how many people visit, which pages they view, roughly where they are, what kind of device they use, and how many WhatsApp enquiries are started. It uses cookies to tell new visits from returning ones. We see totals only, never who you are, and we don't use it for advertising. You can block it with your browser's privacy settings or Google's <a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">opt-out add-on</a>.</p>
""" if S.get("ga_id") else "") + f"""<h2>Maps and videos</h2>
<p>Maps open from Google and videos play from YouTube only when you choose to open them. Video preview pictures and our fonts load from Google. Google's own privacy policy applies to these.</p>
<h2>Contact</h2>
<p>For any question about your personal data, email <a href="mailto:{S['email']}">{S['email']}</a> or WhatsApp us on {S['phone']}.</p>
</div></section>"""
page("privacy.html", "Privacy | FindSGProperties.com", "How FindSGProperties.com handles your enquiries, your shortlist and visitor counts.", privacy, "privacy.html")
# ---------------------------------------------------------------- news
from datetime import datetime
import re as _re2
def news_topic(t):
    t = t.lower()
    for k, rx in [("school", r"school|phase 2c|\bp1\b|primary"), ("land", r"\bgls\b|land sales?|land supply|tender|site"),
                  ("record", r"record|million|sells for|sold for"), ("town", r"\btowns?\b|estate|rank"),
                  ("condo", r"condo|new launch|executive condo|\bec\b|developer"), ("money", r"loan|rate|mortgage|absd|stamp|cpf|grant|tax"),
                  ("hdb", r"hdb|jumbo|bto|flat")]:
        if _re2.search(rx, t):
            return k
    return "general"

NEWS_PHOTOS = {"hdb": ("hdb", "Galen Crout"), "record": ("record", "Amos Lee"), "town": ("town", "Kelvin Zyteng"), "school": ("school", "Bing Hui Yau"),
               "land": ("land", "Chris Mok"), "condo": ("condo", "Eduard Galitskiy"), "money": ("money", "Joshua Ang"), "general": ("general", "Tareq Ismail")}
def news_thumb(t):
    f, who = NEWS_PHOTOS[news_topic(t)]
    return (f'<figure class="news-photo"><img src="images/news/{f}.jpg" alt="" width="900" height="560" loading="lazy">'
            f'<figcaption>Photo: {who} / Unsplash</figcaption></figure>')

news_items = "".join(f"""<article class="news-item">
  <div>{news_thumb(n['title'])}<time datetime="{n['date']}">{datetime.fromisoformat(n['date']).strftime('%-d %b %Y')}</time><span class="src">{e(n['source'])}</span></div>
  <div><h2>{e(n['title'])}</h2>{''.join(f'<p>{e(p)}</p>' for p in n['summary'])}
  {f'<p class="notice"><strong>What it means for you:</strong> {e(n["take"])}</p>' if n.get('take') else ''}
  <a href="{n['url']}" target="_blank" rel="noopener">Read the full article on {e(n['source'])}</a></div></article>""" for n in NEWS)
def load_news(name):
    try:
        with open(os.path.join(OUT, "data", "news", name), encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, ValueError):
        return None

def fmt_day(d):
    return datetime.fromisoformat(d).strftime('%-d %b %Y')

latest_items = "".join(f"""<article class="news-item">
  <div>{news_thumb(n['title'])}<time datetime="{n['date']}">{fmt_day(n['date'])}</time><span class="src">{e(n['source'])}</span></div>
  <div><h2>{e(n['title'])}</h2>{f'<p>{e(n["summary"])}</p>' if n.get('summary') else ''}
  <p class="small" style="margin:6px 0 0">Reference: <a href="{e(n['url'])}" target="_blank" rel="noopener">{e(n['source'])}</a></p></div></article>""" for n in (load_news("published.json") or []))
def kb_tabs(active, root):
    t = [("news.html", "Articles"), ("market-update.html", "Market updates"), ("knowledge.html", "Knowledge")]
    return ('<nav class="kb-tabs" aria-label="News sections">' + "".join(
        f'<a href="{root}{h}"{" aria-current=\"page\"" if h == active else ""}>{x}</a>' for h, x in t) + '</nav>')

news_items = latest_items + news_items
news = f"""
<section class="page-head news-hero"><div class="wrap"><h1>Property news</h1><p>Short summaries of Singapore property news, with links to the full articles.</p></div><span class="hero-credit">Photo: Unsplash</span></section>
<section class="section tight"><div class="wrap narrow" style="max-width:960px">{kb_tabs("news.html", "")}{news_items}</div></section>
{contact_section('', 'Want news like this on WhatsApp?', "Message us and we'll send you short market updates when something affects buyers or sellers.")}
"""
page("news.html", "Singapore Property News & Market Updates | FindSGProperties.com",
     "Short summaries of Singapore property market news on HDB resale prices, new launches, ABSD and foreign buying, with links to the full articles.",
     news, "news.html")

# ---------------------------------------------------------------- monthly market updates (from official HDB and URA data)
def _rd(path):
    try:
        with open(os.path.join(OUT, "data", path), encoding="utf-8") as fh:
            return json.load(fh)
    except (FileNotFoundError, ValueError):
        return None

def _mshift(m, k):
    y, mo = int(m[:4]), int(m[5:7]) + k
    while mo < 1:
        y, mo = y - 1, mo + 12
    while mo > 12:
        y, mo = y + 1, mo - 12
    return f"{y}-{mo:02d}"

def _mname(m):
    return date(int(m[:4]), int(m[5:7]), 1).strftime("%B %Y")

def _chg(a, b):
    if not a or not b:
        return None
    return a / b - 1

def _pct(x, plain=False):
    if x is None:
        return "-"
    v = round(x * 100, 1)
    return ("+" if v > 0 else "") + f"{v:g}%" if not plain else f"{abs(v):g}%"

def _updown(x, what):
    if x is None:
        return ""
    if abs(x) < 0.005:
        return f"{what} was about the same"
    return f"{what} was {'up' if x > 0 else 'down'} {_pct(x, True)}"

def market_updates():
    allh = _rd("hdb/ALL.json")
    if not allh:
        return []
    months = allh["months"]
    today_m = date.today().strftime("%Y-%m")
    complete = [m for m in months if m < today_m]
    if not complete:
        return []
    report_months = complete[-12:]
    ser = allh["series"]
    def hdb(ft, m):
        i = months.index(m) if m in months else -1
        return ser.get(ft, [])[i] if i >= 0 else [0, 0]
    towns = {}
    for t in (_rd("hdb/index.json") or {}).get("towns", []):
        v = _rd(f"hdb/val/{t.replace('/', '-').replace(' ', '_')}.json")
        b = _rd(f"hdb/bands/{t.replace('/', '-').replace(' ', '_')}.json")
        towns[t] = (v, b)
    ura = _rd("ura/d/ALL.json")
    pages_ = []
    for m in report_months:
        prev, ly = _mshift(m, -1), _mshift(m, -12)
        n, avg = hdb("ALL", m); n_p, avg_p = hdb("ALL", prev); n_y, avg_y = hdb("ALL", ly)
        # million-dollar flats (S$1m and above)
        mil = sum(sum(c for k, c in (b["months"].get(m, {}).get("ALL", {}) or {}).items() if int(k) >= 20) for v, b in towns.values() if b)
        ytd = sum(sum(sum(c for k, c in (b["months"].get(mm, {}).get("ALL", {}) or {}).items() if int(k) >= 20) for mm in b["months"] if mm[:4] == m[:4] and mm <= m) for v, b in towns.values() if b)
        # flat types
        ft_rows = ""
        for ft in ("2 ROOM", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE"):
            c, a = hdb(ft, m); c_y, a_y = hdb(ft, ly)
            if c:
                ft_rows += f'<tr><td>{ft.title()}</td><td class="num">{c:,}</td><td class="num">S${a:,}</td><td class="num">{_pct(_chg(a, a_y))}</td></tr>'
        # towns: sales and 4-room / 5-room medians
        trows = []
        for t, (v, b) in towns.items():
            if not v or m not in v.get("trend_months", []):
                continue
            i = v["trend_months"].index(m)
            a = (v["trend"].get("ALL") or [[0]])[i] if v["trend"].get("ALL") else [0]
            f4 = (v["trend"].get("4 ROOM") or [])[i] if v["trend"].get("4 ROOM") else [0, None, None]
            f5 = (v["trend"].get("5 ROOM") or [])[i] if v["trend"].get("5 ROOM") else [0, None, None]
            trows.append((a[0], t, f4, f5))
        trows.sort(key=lambda x: -x[0])
        def mp(x):
            return f"S${x[1]:,}" if x and x[0] and x[1] else "-"
        def mpsf(x):
            return f"S${x[2]:,}" if x and x[0] and x[2] else "-"
        town_html = "".join(f'<tr><td><a href="hdb/{town_slug(t)}.html">{e(t.title())}</a></td><td class="num">{c:,}</td><td class="num">{mp(f4)}</td><td class="num">{mpsf(f4)}</td><td class="num">{mp(f5)}</td></tr>' for c, t, f4, f5 in trows if c)
        busiest = ", ".join(t.title() for c, t, _, _ in trows[:3])
        # private (URA caveats)
        priv_html, priv_line = "", ""
        if ura and m in ura.get("months", []):
            j = ura["months"].index(m); jy = ura["months"].index(ly) if ly in ura["months"] else None
            def us(combo, k):
                x = ura["series"].get(combo)
                return x[k] if x and k is not None else [0, 0, 0]
            rows_ = []
            for seg, label in (("ALL", "All private homes"), ("CCR", "Core Central Region (CCR)"), ("RCR", "Rest of Central Region (RCR)"), ("OCR", "Outside Central Region (OCR)")):
                nw, rs = us(f"{seg}|ALL|1", j), us(f"{seg}|ALL|3", j)
                rows_.append(f'<tr><td>{label}</td><td class="num">{nw[0]:,}</td><td class="num">{"S$" + format(nw[2], ",") if nw[0] else "-"}</td><td class="num">{rs[0]:,}</td><td class="num">{"S$" + format(rs[2], ",") if rs[0] else "-"}</td></tr>')
            nw, rs = us("ALL|ALL|1", j), us("ALL|ALL|3", j)
            rs_y = us("ALL|ALL|3", jy)
            priv_line = (f"<li>Private homes: {nw[0]:,} new units were sold by developers at a median of S${nw[2]:,} psf, and {rs[0]:,} resales went through at a median of S${rs[2]:,} psf"
                         + (f" ({_updown(_chg(rs[2], rs_y[2]), 'it').replace('it was ', '')} on a year earlier)" if rs_y and rs_y[0] else "") + ".</li>") if (nw[0] or rs[0]) else ""
            priv_html = f"""<h2>Private homes</h2>
<p>Sales by contract date, one unit per sale. Private sales are recorded when a caveat is lodged, which can take a few weeks, so the latest month is usually revised upwards later.</p>
<div class="tx-tablewrap"><table class="val-comps"><thead><tr><th>Region</th><th class="num">New sales</th><th class="num">New sale median psf</th><th class="num">Resales</th><th class="num">Resale median psf</th></tr></thead><tbody>{''.join(rows_)}</tbody></table></div>
<p class="small muted">{e(SRC_URA)}</p>"""
        title = f"Singapore Property Market Update: {_mname(m)}"
        intro = [f"<li>HDB resales: {n:,} flats changed hands in {_mname(m)}" + (f". {_updown(_chg(n, n_p), 'That')} on {_mname(prev)}" if n_p else "") + (f", and {_updown(_chg(n, n_y), 'it').replace('it was ', '')} on {_mname(ly)}" if n_y else "") + ".</li>",
                 f"<li>The average HDB resale price was S${avg:,}" + (f", {_updown(_chg(avg, avg_y), 'it').replace('it was ', '')} on a year earlier" if avg_y else "") + ". Changes in the mix of flats sold also move the average, so compare the same flat type below.</li>",
                 f"<li>{mil:,} HDB flat{'s' if mil != 1 else ''} resold for S$1 million or more ({ytd:,} so far in {m[:4]}).</li>",
                 f"<li>The busiest estates were {busiest}.</li>" if busiest else "",
                 priv_line]
        body = f"""
<section class="page-head"><div class="wrap"><p class="crumbs"><a href="index.html">Home</a> / <a href="news.html">News</a> / <a href="market-update.html">Market updates</a> / {_mname(m)}</p><h1>Property market update: {_mname(m)}</h1><p>What happened in Singapore's HDB resale and private home markets in {_mname(m)}, worked out from official HDB and URA records.</p></div></section>
<section class="section tight"><div class="wrap narrow" style="max-width:960px">
<h2>The month in brief</h2>
<ul class="mu-brief">{''.join(intro)}</ul>
<h2>HDB resale prices by flat type</h2>
<p>Average price of flats sold in {_mname(m)}, counted by the month the resale was registered.</p>
<div class="tx-tablewrap"><table class="val-comps"><thead><tr><th>Flat type</th><th class="num">Resales</th><th class="num">Average price</th><th class="num">vs {_mname(ly)}</th></tr></thead><tbody>{ft_rows}</tbody></table></div>
<h2>HDB resales by estate</h2>
<p>Median prices for the two most common large flat types. Click an estate for its full price history.</p>
<div class="tx-tablewrap"><table class="val-comps"><thead><tr><th>Estate</th><th class="num">Resales</th><th class="num">4-room median</th><th class="num">4-room median psf</th><th class="num">5-room median</th></tr></thead><tbody>{town_html}</tbody></table></div>
<p class="small muted">{e(SRC_HDB)}</p>
{priv_html}
<div class="notice" style="margin-top:28px"><p style="margin:0"><strong>Selling soon?</strong> We'll send you a free price review with recent sales in your own block and street. <a href="sell.html#price-review">Get a free price review</a>.</p></div>
<p class="small muted" style="margin-top:18px">Figures are worked out by computer from official records and published as they are. Past prices do not guarantee future values. More months: <a href="market-update.html">all market updates</a>.</p>
</div></section>
{contact_section('', 'Questions about the market?', 'Ask us how these numbers affect your plans to buy or sell. We usually reply on WhatsApp within the day.')}
"""
        desc = f"Singapore property market in {_mname(m)}: {n:,} HDB resales at an average of S${avg:,}, {mil:,} million-dollar flats, prices by flat type and estate, and private home sales."
        page(f"market-update/{m}.html", title + " | FindSGProperties.com", desc, body.replace('href="index.html"', 'href="../index.html"').replace('href="news.html"', 'href="../news.html"').replace('href="market-update.html"', 'href="../market-update.html"').replace('href="sell.html', 'href="../sell.html').replace('href="hdb/', 'href="../hdb/'), "news.html", "../")
        pages_.append((m, n, avg, mil))
    # index page
    lst = "".join(f'<li><a href="market-update/{m}.html"><strong>{_mname(m)}</strong></a><span class="muted"> · {n:,} HDB resales, average S${avg:,}, {mil:,} million-dollar flats</span></li>' for m, n, avg, mil in reversed(pages_))
    idx = f"""
<section class="page-head"><div class="wrap"><h1>Monthly market updates</h1><p>A plain summary of Singapore's HDB resale and private home markets each month, worked out from official HDB and URA records. A new month is added after it ends.</p></div></section>
<section class="section tight"><div class="wrap narrow" style="max-width:960px">{kb_tabs("market-update.html", "")}<ul class="mu-list">{lst}</ul>
<p class="small muted">{e(SRC_BOTH)}</p></div></section>
{contact_section('', 'Get the update on WhatsApp', "Message us and we'll send you the monthly update when it's out.")}
"""
    page("market-update.html", "Singapore Property Market Updates, Month by Month | FindSGProperties.com",
         "Monthly summaries of Singapore HDB resale and private home prices from official HDB and URA records: sales, prices by flat type and estate, and million-dollar flats.", idx, "news.html")
    return [f"market-update/{m}" for m, *_ in pages_]

MARKET_PAGES = market_updates()

# ---------------------------------------------------------------- knowledge guides
import knowledge as KB
KB_ICONS = {
 "check": '<path d="M5 12.5l4.2 4.2L19 7"/>',
 "steps": '<path d="M4 18h5v-5h5V8h6"/><path d="M4 18v2M20 8V6"/>',
 "scale": '<path d="M12 4v16M5 20h14M6 8h12"/><path d="M6 8l-3 6a3 3 0 006 0zM18 8l-3 6a3 3 0 006 0z"/>',
 "receipt": '<path d="M6 3h12v18l-3-2-3 2-3-2-3 2z"/><path d="M9 8h6M9 12h6M9 16h3"/>',
 "cash": '<rect x="3" y="6" width="18" height="12" rx="2"/><circle cx="12" cy="12" r="2.6"/><path d="M6.5 9.5v5M17.5 9.5v5"/>',
 "key": '<circle cx="8" cy="15" r="4"/><path d="M11 12l9-9M16 7l3 3M14 9l2 2"/>',
 "bank": '<path d="M3 9l9-5 9 5M4 9h16M5 9v8M9.5 9v8M14.5 9v8M19 9v8M3 20h18"/>',
 "chart": '<path d="M4 19V5M4 19h16"/><path d="M7 15l4-4 3 3 5-6"/>',
 "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
 "home": '<path d="M4 11l8-7 8 7v9H4z"/><path d="M10 20v-6h4v6"/>',
 "family": '<circle cx="8" cy="7" r="2.6"/><circle cx="16" cy="7" r="2.6"/><path d="M3.5 20v-3.5A4.5 4.5 0 018 12a4.5 4.5 0 014.5 4.5V20M11.5 20v-3.5A4.5 4.5 0 0116 12a4.5 4.5 0 014.5 4.5V20"/>',
}
def kb_icon(k):
    return f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{KB_ICONS[k]}</svg>'


def kb_grid(root, current=None, compact=False):
    out = []
    for gid, gname in KB.GROUPS:
        items = [g for g in KB.GUIDES if g["group"] == gid]
        btns = "".join(
            f'<a class="kb-btn{" is-current" if g["slug"] == current else ""}" href="{root}knowledge/{g["slug"]}.html"'
            f'{" aria-current=\"page\"" if g["slug"] == current else ""}>{kb_icon(g["icon"])}<span>{e(g["short"])}</span></a>'
            for g in items)
        out.append(f'<div class="kb-group kb-{gid}"><h2 class="kb-gh">{e(gname)}</h2><div class="kb-btns">{btns}</div></div>')
    return f'<div class="kb-grid{" compact" if compact else ""}">' + "".join(out) + "</div>"

kb_hub = f"""
<section class="page-head news-hero kb-hero"><div class="wrap"><h1>Property knowledge</h1><p>Plain-English guides to buying and selling homes in Singapore, from HDB flats to ECs, condos and new launches: stamp duties, loans, the resale process, and what to expect at each step. Pick a topic.</p></div><span class="hero-credit">Photo: Unsplash</span></section>
<section class="section tight"><div class="wrap">{kb_tabs("knowledge.html", "")}{kb_grid("")}
<p class="small muted" style="margin-top:28px">Each guide is written in our own words from HDB, IRAS, CPF Board, MAS, URA and developer sources, which are linked at the end of each guide. Rules change, so each guide shows the date we last checked it. This is general information, not legal or financial advice.</p></div></section>
{contact_section('', 'Have a question about your own case?', "Tell us your situation on WhatsApp and we'll walk you through it.")}
"""
page("knowledge.html", "Property Knowledge: HDB, EC & Condo Buying Guides | FindSGProperties.com",
     "Plain-English guides to buying and selling homes in Singapore: stamp duties (BSD, ABSD, SSD), loan limits, who can buy an EC, buying a new launch, HDB resale fees, HDB loans and more.",
     kb_hub, "news.html")

KB_PAGES = ["knowledge"]
for g in KB.GUIDES:
    srcs = "".join(f'<li><a href="{KB.SRC[k][1]}" target="_blank" rel="noopener">{e(KB.SRC[k][0])}</a></li>' for k in g["sources"])
    gname = dict(KB.GROUPS)[g["group"]]
    msg = f"Hi, I read your guide \"{g['title']}\" on findsgproperties.com and have a question:"
    body = f"""
<section class="page-head kb-head"><div class="wrap narrow">
  <nav class="crumbs" aria-label="Breadcrumb" style="padding:0 0 10px"><a href="../news.html">News</a> / <a href="../knowledge.html">Knowledge</a> / {e(gname)}</nav>
  <h1>{e(g['title'])}</h1>
  <p class="kb-meta">Last checked {g.get("checked", KB.CHECKED)}</p>
</div></section>
<section class="section tight"><div class="wrap narrow kb-article">
  <div class="kb-short"><b>In short</b><p>{e(g['summary'])}</p></div>
  {re.sub(r"\{\{FIG:([^|}]+)\|([^}]+)\}\}", lambda mm: area_fig(mm.group(1), mm.group(2), "../") if mm.group(1) in AREA else "", g['body'].replace("{{SISTER}}", sister_html(LAUNCH_EDITS.get("The River Opus", {}), "The River Opus").replace("<h2>", "<h3>").replace("</h2>", "</h3>")) if "{{SISTER}}" in g["body"] else g['body'])}
  <div class="kb-ask"><p><b>Not sure how this applies to you?</b> Tell us your situation and we'll go through it with you.</p>
  <a class="btn wa" href="{wa(msg)}" target="_blank" rel="noopener">Ask us on WhatsApp</a></div>
  <h2 class="kb-src-h">Sources</h2><ul class="kb-src">{srcs}</ul>
  <p class="small muted">Written in our own words from the sources above, last checked {g.get("checked", KB.CHECKED)}. Rules and fees change, so check the official pages before you act. This is general information, not legal or financial advice.</p>
</div></section>
<section class="section grey"><div class="wrap"><h2 style="margin-top:0">More topics</h2>{kb_grid("../", current=g["slug"], compact=True)}</div></section>
"""
    page(f"knowledge/{g['slug']}.html", f"{g['title']} | FindSGProperties.com", g["summary"][:155], body, "news.html", root="../")
    KB_PAGES.append(f"knowledge/{g['slug']}")

# ---------------------------------------------------------------- news drafts (private review page, not indexed)
_dr = load_news("drafts.json") or {"items": []}
def draft_row(n):
    summ = f'<p>{e(n["summary"])}</p>' if n.get("summary") else ('<p class="muted small">Not enough detail in the feed to summarise accurately. Publish as a headline link, or skip.</p>' if n.get("no_summary") else '<p class="muted small">No summary yet. Summaries are written automatically once the AI key is added, or publish it as a headline link.</p>')
    return f"""<article class="draft"><div class="dn">{n['n']}</div><div><h3>{e(n['title'])}</h3>
  <p class="small muted" style="margin:0 0 6px">{e(n['source'])} · {fmt_day(n['date'])} · <a href="{e(n['link'])}" target="_blank" rel="noopener">Read the original</a></p>{summ}</div></article>"""
drafts_body = f"""
<section class="page-head"><div class="wrap"><h1>News drafts</h1><p>Property stories collected overnight{(' on ' + fmt_day(_dr['updated'])) if _dr.get('updated') else ''}. Nothing here is public until you approve it. This page isn't listed on the site or shown to search engines.</p></div></section>
<section class="section tight"><div class="wrap narrow" style="max-width:960px">
  <div class="notice" role="note"><p style="margin:0"><strong>To publish:</strong> note the numbers you want, then on GitHub open <em>Actions</em>, choose <em>Publish news</em>, press <em>Run workflow</em>, type the numbers (for example <code>3, 7</code>) and run it. They appear on the News page within about 10 minutes. Check each summary against the original first.</p></div>
  {''.join(draft_row(n) for n in _dr['items']) or '<p class="muted">No drafts yet. New stories are collected every night.</p>'}
</div></section>
"""
page("news-drafts.html", "News drafts | FindSGProperties.com", "Private review page for news drafts.", drafts_body)
_f = os.path.join(OUT, "news-drafts.html")
with open(_f, encoding="utf-8") as fh:
    _h = fh.read()
with open(_f, "w", encoding="utf-8") as fh:
    fh.write(_h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow">', 1))

# ---------------------------------------------------------------- FEO
def feo_card(x):
    price = (f'<p class="feo-price"><span>From about</span> S${x["from"]:,}</p>' if x.get("from")
             else f'<p class="feo-price ask">{x.get("soon") or "Ask us for the latest prices"}</p>')
    slug = slugify(x["name"])
    facts = [f"{x['district']}, {x['area']}", x["type"]] + ([x["tenure"]] if x.get("tenure") else [])
    price_line = f'From about S${x["from"]:,}' if x.get("from") else (x.get("soon") or "Price: please advise")
    msg = (f'Hi, I am interested in {x["name"]} (Far East Organization).\n'
           f'- {", ".join(facts)}\n'
           f'- {x["beds"]}, {x["size"]}\n'
           f'- {price_line}\n'
           f'Please send me the available units and prices.\n'
           '(Sent from findsgproperties.com, Far East Organization page)')
    slug = slugify(x["name"])
    if os.path.exists(os.path.join(OUT, "images", "feo", slug + ".jpg")):
        src = f"images/feo/{slug}.jpg"
    else:
        src = x.get("photo") or FEO_PHOTOS.get(x["name"])
    tag = '<span class="ai-tag">Artist&#8217;s impression</span>' if x["group"] == "launch" else ''
    pic = (f'<div class="feo-photo p-{slug}"><img src="{src}" alt="{x["name"]}" loading="lazy" width="900" height="600">{tag}</div>' if src
           else f'<div class="feo-photo none"><span>{x["name"]}</span></div>')
    return (f'<article class="feo-card" id="{slug}" data-group="{x["group"]}">{pic}<div class="feo-body">'
            f'<h3>{x["name"]}</h3><p class="feo-meta">{" | ".join(facts)}</p>'
            f'<dl><div><dt>Homes</dt><dd>{x["beds"]}</dd></div><div><dt>Size</dt><dd>{x["size"]}</dd></div></dl>'
            f'<ul>{"".join(f"<li>{p}</li>" for p in x["points"])}</ul>{price}'
            f'<a class="btn wa" href="{wa(msg)}" target="_blank" rel="noopener">Ask about {x["name"]}</a></div></article>')

FEO_GROUPS = [("launch", "New launches", "Brand new projects, sold by the developer."),
              ("ready", "Completed condos", "Ready homes. Some are vacant, others come with an existing tenancy."),
              ("landed", "Landed, cluster homes and townhouses", "Strata landed and landed homes. Most landed homes need a Singapore citizen buyer or LDAU approval for PRs, unless stated.")]
feo_sections = "".join(
    f'<section class="section{" grey" if i % 2 else ""}" id="{g}"><div class="wrap"><div class="section-head"><div><h2>{t}</h2><p>{d}</p></div></div>'
    f'<div class="feo-grid">{"".join(feo_card(x) for x in FEO if x["group"] == g)}</div></div></section>'
    for i, (g, t, d) in enumerate(FEO_GROUPS))
feo = f"""
<section class="page-head"><div class="wrap"><h1>Far East Organization homes for sale</h1>
<p>{len(FEO)} Far East Organization residential projects with homes available now, from new launches to ready condos and landed homes. Checked {FEO_UPDATED}.</p>
<div class="chips feo-jump">{''.join(f'<a class="chip" href="#{g}">{t} ({sum(1 for x in FEO if x["group"] == g)})</a>' for g, t, _ in FEO_GROUPS)}</div></div></section>
{feo_sections}
<section class="section tight"><div class="wrap narrow">
  <p class="small muted">Prices shown are the lowest guide prices we have, after the developer's current discount where one applies. They change often and units sell quickly, so please check with us before deciding. Discounts, payment schemes and availability are set by the developer and need its approval. Pictures and details are for reference only.</p>
  <h2>About Far East Organization</h2>
  <p>Far East Organization is Singapore's largest private property developer. It was founded in 1960 by the late Ng Teng Fong and has completed more than 780 developments across homes, offices, hotels, retail, healthcare and industrial property.</p>
</div></section>
{contact_section('', heading="Want the full price list?", intro="Tell us which project you like. We'll send the available units, floor plans and payment schemes, and arrange a viewing where one is possible.")}
"""
page("feo-deals.html", "Far East Organization Homes for Sale | FindSGProperties.com",
     "Far East Organization new launches, ready condos and landed homes for sale in Singapore, with guide prices, unit types and sizes.",
     feo, "feo-deals.html")


# ---------------------------------------------------------------- past transactions
HDB_TOWNS = ["ANG MO KIO","BEDOK","BISHAN","BUKIT BATOK","BUKIT MERAH","BUKIT PANJANG","BUKIT TIMAH","CENTRAL AREA","CHOA CHU KANG","CLEMENTI","GEYLANG","HOUGANG","JURONG EAST","JURONG WEST","KALLANG/WHAMPOA","MARINE PARADE","PASIR RIS","PUNGGOL","QUEENSTOWN","SEMBAWANG","SENGKANG","SERANGOON","TAMPINES","TOA PAYOH","WOODLANDS","YISHUN"]
DISTRICTS = [('01', 'Raffles Place, Marina'), ('02', 'Tanjong Pagar, Chinatown'), ('03', 'Tiong Bahru, Queenstown'), ('04', 'Telok Blangah, HarbourFront'), ('05', 'Pasir Panjang, Clementi'), ('06', 'City Hall, Clarke Quay'), ('07', 'Beach Road, Bugis'), ('08', 'Farrer Park, Little India'), ('09', 'Orchard, River Valley'), ('10', 'Bukit Timah, Holland'), ('11', 'Novena, Newton'), ('12', 'Balestier, Toa Payoh'), ('13', 'Macpherson, Potong Pasir'), ('14', 'Geylang, Eunos'), ('15', 'Katong, Marine Parade'), ('16', 'Bedok, Upper East Coast'), ('17', 'Changi, Loyang'), ('18', 'Tampines, Pasir Ris'), ('19', 'Serangoon, Hougang, Punggol'), ('20', 'Bishan, Ang Mo Kio'), ('21', 'Upper Bukit Timah, Clementi Park'), ('22', 'Jurong, Boon Lay'), ('23', 'Bukit Batok, Bukit Panjang'), ('24', 'Lim Chu Kang, Tengah'), ('25', 'Kranji, Woodlands'), ('26', 'Upper Thomson, Springleaf'), ('27', 'Yishun, Sembawang'), ('28', 'Seletar, Yio Chu Kang')]
def town_links_html():
    ts = hdb_towns()
    if not ts:
        return '<p class="muted">Town pages are being prepared.</p>'
    return "".join(f'<a href="hdb/{town_slug(t)}.html">{e(town_title(t))} <small>avg {"S$" + format(round(v["types"]["ALL"]["avg"] / 1000), ",") + "k"}</small></a>' for t, v in sorted(ts.items()))

tx_towns = "".join(f'<option value="{t}">{t.title()}</option>' for t in HDB_TOWNS)
bands_section = ('<section class="section" id="price-bands">\n  <div class="wrap">\n    <div class="section-head"><div><h2>How many HDB flats sold in a price range?</h2><p>Count resale flats sold within any price range, for any year since 2015. Try the million-dollar flats.</p></div></div>\n    <form class="panel bands-form" id="bands-form" aria-label="Price range filters">\n      <div class="bands-grid">\n        <div class="field"><label for="bd-year">Year</label><select id="bd-year" name="year"></select></div>\n        <div class="field"><label for="bd-town">Town</label><select id="bd-town" name="town"><option value="">All towns</option>{tx_towns}</select></div>\n        <div class="field"><label for="bd-type">Flat type</label><select id="bd-type" name="flat_type"><option value="">All flat types</option><option>2 ROOM</option><option>3 ROOM</option><option>4 ROOM</option><option>5 ROOM</option><option>EXECUTIVE</option></select></div>\n        <div class="field"><label for="bd-min">From</label><select id="bd-min" name="min">{pfrom}</select></div>\n        <div class="field"><label for="bd-max">To</label><select id="bd-max" name="max">{pto}<option value="" selected>No limit</option></select></div>\n      </div>\n      <div class="bands-presets" role="group" aria-label="Quick ranges">\n        <button type="button" class="chip on" data-min="1000000" data-max="">S$1M and above</button>\n        <button type="button" class="chip" data-min="1500000" data-max="">S$1.5M and above</button>\n        <button type="button" class="chip" data-min="500000" data-max="1000000">S$500k to S$1M</button>\n        <button type="button" class="chip" data-min="0" data-max="500000">Under S$500k</button>\n      </div>\n    </form>\n    <div class="bands-out" id="bands-out" aria-live="polite"><p class="muted">Loading sales by price...</p></div>\n    <div class="tx-grid bands-charts" id="bands-charts" hidden>\n      <div class="tx-card"><h3 id="bd-month-title">Sales each month</h3><div class="tx-chart"><canvas id="bd-month" role="img" aria-label="Sales in the price range each month"></canvas></div></div>\n      <div class="tx-card" id="bd-towns-card"><h3 id="bd-towns-title">Top towns</h3><div class="tx-chart" style="height:320px"><canvas id="bd-towns" role="img" aria-label="Towns with the most sales in the price range"></canvas></div></div>\n    </div>\n    <p class="small muted">Counted by the month of registration. Prices are grouped in steps of S$50,000. ' + e(SRC_HDB) + '</p>\n  </div>\n</section>\n').replace("{tx_towns}", tx_towns).replace("{pfrom}", '<option value="0">S$0</option><option value="50000">S$50k</option><option value="100000">S$100k</option><option value="150000">S$150k</option><option value="200000">S$200k</option><option value="250000">S$250k</option><option value="300000">S$300k</option><option value="350000">S$350k</option><option value="400000">S$400k</option><option value="450000">S$450k</option><option value="500000">S$500k</option><option value="550000">S$550k</option><option value="600000">S$600k</option><option value="650000">S$650k</option><option value="700000">S$700k</option><option value="750000">S$750k</option><option value="800000">S$800k</option><option value="850000">S$850k</option><option value="900000">S$900k</option><option value="950000">S$950k</option><option value="1000000">S$1M</option><option value="1050000">S$1.05M</option><option value="1100000">S$1.1M</option><option value="1150000">S$1.15M</option><option value="1200000">S$1.2M</option><option value="1250000">S$1.25M</option><option value="1300000">S$1.3M</option><option value="1350000">S$1.35M</option><option value="1400000">S$1.4M</option><option value="1450000">S$1.45M</option><option value="1500000">S$1.5M</option><option value="1550000">S$1.55M</option><option value="1600000">S$1.6M</option><option value="1650000">S$1.65M</option><option value="1700000">S$1.7M</option><option value="1750000">S$1.75M</option><option value="1800000">S$1.8M</option><option value="1850000">S$1.85M</option><option value="1900000">S$1.9M</option><option value="1950000">S$1.95M</option><option value="2000000">S$2M</option>').replace("{pto}", '<option value="50000">S$50k</option><option value="100000">S$100k</option><option value="150000">S$150k</option><option value="200000">S$200k</option><option value="250000">S$250k</option><option value="300000">S$300k</option><option value="350000">S$350k</option><option value="400000">S$400k</option><option value="450000">S$450k</option><option value="500000">S$500k</option><option value="550000">S$550k</option><option value="600000">S$600k</option><option value="650000">S$650k</option><option value="700000">S$700k</option><option value="750000">S$750k</option><option value="800000">S$800k</option><option value="850000">S$850k</option><option value="900000">S$900k</option><option value="950000">S$950k</option><option value="1000000">S$1M</option><option value="1050000">S$1.05M</option><option value="1100000">S$1.1M</option><option value="1150000">S$1.15M</option><option value="1200000">S$1.2M</option><option value="1250000">S$1.25M</option><option value="1300000">S$1.3M</option><option value="1350000">S$1.35M</option><option value="1400000">S$1.4M</option><option value="1450000">S$1.45M</option><option value="1500000">S$1.5M</option><option value="1550000">S$1.55M</option><option value="1600000">S$1.6M</option><option value="1650000">S$1.65M</option><option value="1700000">S$1.7M</option><option value="1750000">S$1.75M</option><option value="1800000">S$1.8M</option><option value="1850000">S$1.85M</option><option value="1900000">S$1.9M</option><option value="1950000">S$1.95M</option><option value="2000000">S$2M</option>')
tx_dists = "".join(f'<option value="{c}">D{c} {n}</option>' for c, n in DISTRICTS)
tx = f"""
<section class="page-head"><div class="wrap"><h1>Past transactions</h1><p>See what HDB flats and private homes have actually sold for. Pick an area and home type to chart prices and sales over time.</p></div></section>
<section class="section tight">
  <div class="wrap">
    <div class="tx-tabs" role="tablist" aria-label="Market">
      <button type="button" role="tab" id="tab-hdb" aria-selected="true" aria-controls="tx-panel" data-market="hdb">HDB resale</button>
      <button type="button" role="tab" id="tab-pte" aria-selected="false" aria-controls="tx-panel" data-market="pte">Private homes</button>
    </div>
    <div id="tx-panel" role="tabpanel" aria-labelledby="tab-hdb">
      <form class="filters tx-filters" id="tx-hdb" aria-label="HDB filters">
        <div><label for="th-town">Town</label><select id="th-town" name="town"><option value="">All towns</option>{tx_towns}</select></div>
        <div><label for="th-type">Flat type</label><select id="th-type" name="flat_type"><option value="">All flat types</option><option>2 ROOM</option><option>3 ROOM</option><option>4 ROOM</option><option>5 ROOM</option><option>EXECUTIVE</option></select></div>
        <div><label for="th-years">Period</label><select id="th-years" name="years"><option value="1">Last 1 year</option><option value="3">Last 3 years</option><option value="5" selected>Last 5 years</option><option value="10">Last 10 years</option><option value="20">Last 20 years</option></select></div>
      </form>
      <form class="filters tx-filters" id="tx-pte" aria-label="Private home filters" hidden>
        <div><label for="tp-dist">District</label><select id="tp-dist" name="district"><option value="">All districts</option>{tx_dists}</select></div>
        <div><label for="tp-seg">Region</label><select id="tp-seg" name="marketSegment"><option value="">All regions</option><option value="CCR">Core Central (CCR)</option><option value="RCR">Rest of Central (RCR)</option><option value="OCR">Outside Central (OCR)</option></select></div>
        <div><label for="tp-type">Property type</label><select id="tp-type" name="propertyType"><option value="">All types</option><option>Apartment</option><option>Condominium</option><option>Executive Condominium</option><option>Terrace</option><option>Semi-detached</option><option>Detached</option><option>Strata Terrace</option><option>Strata Semi-detached</option></select></div>
        <div><label for="tp-sale">Sale type</label><select id="tp-sale" name="typeOfSale"><option value="">All sales</option><option value="1">New sale</option><option value="2">Sub-sale</option><option value="3">Resale</option></select></div>
        <div><label for="tp-years">Period</label><select id="tp-years" name="years"><option value="1">Last 1 year</option><option value="3">Last 3 years</option><option value="5" selected>Last 5 years</option></select></div>
        <p class="tx-older">Showing the last 5 years. For older transactions, <a href="{wa("Hi, I'd like to see older transactions for: ")}" target="_blank" rel="noopener">contact us</a>.</p>
      </form>

      <div class="tx-stats" id="tx-stats" aria-live="polite"></div>

      <div class="tx-card">
        <div class="tx-card-head"><h2 id="tx-price-title">Average resale price</h2>
          <div class="seg" id="tx-measure" hidden role="group" aria-label="Price measure"><button type="button" aria-pressed="true" data-m="psf">Per sqft</button><button type="button" aria-pressed="false" data-m="price">Total price</button></div></div>
        <div class="tx-chart"><canvas id="tx-price" aria-label="Price trend chart" role="img"></canvas></div>
        <h3 class="tx-sub">Number of sales each month</h3>
        <div class="tx-chart short"><canvas id="tx-vol" aria-label="Monthly sales chart" role="img"></canvas></div>
        <p class="small muted" id="tx-note"></p>
      </div>

      <div class="tx-card"><h2 id="tx-break-title">By flat type</h2><div class="tx-chart" style="height:260px"><canvas id="tx-break" aria-label="Breakdown chart" role="img"></canvas></div></div>
      <div class="tx-card" id="tx-list">
        <div class="tx-card-head"><h2>All transactions</h2>
          <div class="tx-tools"><div class="tx-find"><label for="tx-q" class="sr-only">Filter by block, street or project</label><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input type="search" id="tx-q" placeholder="Filter: block, street or project" autocomplete="off"></div>
          <div class="tx-sort"><label for="tx-sort">Sort by</label><select id="tx-sort"><option value="new">Newest first</option><option value="high">Highest price</option><option value="low">Lowest price</option></select></div></div></div>
        <div class="scroll" id="tx-table"></div>
        <div class="tx-pager"><span id="tx-count" aria-live="polite"></span>
          <div class="btn-row"><button type="button" class="btn ghost small" id="tx-prev">Previous</button><button type="button" class="btn ghost small" id="tx-next">Next</button></div></div>
      </div>
      <p class="small muted">{e(SRC_HDB)}</p><p class="small muted">{e(SRC_URA)} Past prices do not guarantee future values.</p>
    </div>
  </div>
</section>
{bands_section}
<section class="section grey" id="block-search">
  <div class="wrap">
    <div class="section-head"><div><h2>What did my neighbours sell for?</h2><p>Look up every recent HDB resale on your street. Add your block number to highlight the sales in your own block.</p></div></div>
    <form class="panel block-form" id="blk-form">
      <div class="block-grid">
        <div class="field"><label for="bk-town">Town</label><select id="bk-town" name="town" required><option value="">Choose a town</option>{tx_towns}</select></div>
        <div class="field"><label for="bk-street">Street</label><input id="bk-street" name="street" list="bk-streets" required placeholder="Choose a town first" autocomplete="off"><datalist id="bk-streets"></datalist></div>
        <div class="field"><label for="bk-block">Block (optional)</label><input id="bk-block" name="block" placeholder="e.g. 289G" autocomplete="off"></div>
        <div class="field"><label for="bk-type">Flat type</label><select id="bk-type" name="flat_type"><option value="">All</option><option>2 ROOM</option><option>3 ROOM</option><option>4 ROOM</option><option>5 ROOM</option><option>EXECUTIVE</option></select></div>
        <div class="field bk-go"><button class="btn" type="submit">Show sales</button></div>
      </div>
      <div class="sales-out" style="margin-top:18px"></div>
    </form>
  </div>
</section>
<section class="section" id="towns">
  <div class="wrap">
    <div class="section-head"><div><h2>HDB prices by town</h2><p>Average resale prices, the past year's change and recent sales for each HDB town, updated every night.</p></div></div>
    <div class="town-links">{town_links_html()}</div>
  </div>
</section>
{contact_section('', 'Want a price report for your home?', "Tell us the address and we'll send you recent comparable sales and a suggested price range.")}
"""

# ---------------------------------------------------------------- HDB estimated value (public)
_val_towns = "".join(f'<option value="{e(t)}">{e(t.title())}</option>' for t in json.load(open(os.path.join(OUT, "data", "hdb", "index.json")))["towns"]) if os.path.exists(os.path.join(OUT, "data", "hdb", "index.json")) else ""
val_body = f"""<div class="val-print-head" aria-hidden="true"><div class="vp-brand"><img src="{LOGO}" alt="" width="52" height="52"><div><strong>FindSG<b>Properties</b>.com</strong><span>HDB flat value estimate</span></div></div><div><span id="vp-for"></span><span id="vp-date"></span></div></div>
<section class="page-head val-hero"><div class="wrap">
  <p class="crumbs"><a href="admin.html">Team tools</a> / HDB flat estimator</p>
  <h1>What's my HDB flat worth?</h1>
  <p>A free estimate from recent resale prices in your block, street and town, adjusted for today's market, your storey, size, remaining lease and flat model.</p>
  <p class="val-factors">How it's worked out: we use HDB resale records from the last 3 years to measure what each factor adds to or takes off a flat's price. The factors are town, block and street, flat type, floor area, storey, remaining lease and flat model. We then adjust for this month's market level and recent price trend in your town. Condition, view, corner unit and noise are optional, and you choose them.</p>
</div></section>
<section class="section tight"><div class="wrap val-grid">
  <form class="panel val-form" id="val-form" autocomplete="off" data-wanum="{S['wa']}">
    <h2>Your flat</h2>
    <div class="field"><label for="v-town">Town</label><select id="v-town" required><option value="">Choose a town</option>{_val_towns}</select></div>
    <div class="field"><label for="v-street">Street</label><select id="v-street" required disabled><option value="">Choose a town first</option></select></div>
    <div class="field"><label for="v-block">Block</label><select id="v-block" required disabled><option value="">Choose a street first</option></select></div>
    <div class="field"><label for="v-type">Flat type</label><select id="v-type" required disabled><option value="">Choose a block first</option></select></div>
    <div class="val-two">
      <div class="field"><label for="v-storey">Storey</label><select id="v-storey" required disabled></select></div>
      <div class="field"><label for="v-area">Floor area (sqm)</label><input id="v-area" type="number" min="25" max="300" step="1" required disabled><small id="v-sqft" class="muted"></small></div>
    </div>
    <div class="field"><label for="v-model">Flat model</label><select id="v-model" disabled></select><small id="v-lease" class="muted"></small></div>
    <h3>About the unit</h3>
    <p class="small muted">Optional. These can't be seen in the sales records, so they're small adjustments you choose.</p>
    <div class="val-two">
      <div class="field"><label for="v-cond">Condition</label><select id="v-cond"><option value="-0.03">Original, needs work</option><option value="0" selected>Average</option><option value="0.015">Well kept or partly renovated</option><option value="0.03">Recently fully renovated</option></select></div>
      <div class="field"><label for="v-view">View and facing</label><select id="v-view"><option value="-0.02">Facing another block closely</option><option value="0" selected>Normal</option><option value="0.015">Unblocked view</option><option value="0.03">Park, water or city view</option></select></div>
    </div>
    <div class="val-checks">
      <label><input type="checkbox" id="v-corner" value="0.01"> Corner unit</label>
      <label><input type="checkbox" id="v-noise" value="-0.02"> Next to a highway, MRT track or busy road</label>
    </div>
    <div class="field"><label for="v-ask">Asking or offered price (optional)</label><input id="v-ask" type="number" min="0" step="1000" placeholder="e.g. 650000"><small class="muted">We'll show how it compares with the estimate.</small></div>
    <button class="btn" type="submit">Estimate my flat</button>
  </form>
  <div class="val-out" id="val-out" aria-live="polite">
    <div class="panel val-intro"><h2>How it works</h2>
      <ol class="val-steps"><li><strong>Recent sales.</strong> We start from resale prices over the last 3 years in your town, giving extra weight to your own block's sales.</li>
      <li><strong>Today's market.</strong> Each sale is brought up to today's prices using a monthly price index, including your town's recent direction.</li>
      <li><strong>Your flat.</strong> We adjust for storey, floor area, remaining lease and flat model, then for the details you choose.</li></ol>
      <p class="small muted" id="val-acc-intro"></p></div>
  </div>
</div></section>
<section class="section grey" id="val-more" hidden><div class="wrap">
  <div class="tx-card val-estate"><h3 id="val-trend-title">Estate trend</h3><p class="small muted" id="val-trend-note"></p>
    <div class="val-legend"><span><i class="bar"></i>Median transaction price (left axis)</span><span><i class="line"></i>Median price per sq ft (right axis)</span></div>
    <div class="val-estate-chart"><canvas id="val-trend" role="img" aria-label="Monthly median resale price and price per square foot over the last 5 years"></canvas></div></div>
  <div id="val-block-slot"></div>
</div></section>
<section class="section tight"><div class="wrap"><p class="small muted val-disclaimer">This is an estimate for guidance only, worked out by computer from HDB's resale records, retrieved from data.gov.sg, the Singapore Government's official open data portal. It is not a valuation. The value used for your HDB loan and CPF comes from the HDB-assigned valuer after the Option to Purchase is granted, and it can differ from this estimate. Interior condition, exact facing and view, and current buyer demand can all move the final price.</p><p class="small muted val-print-cea">{e(cea_line())}</p></div></section>"""
page("transactions.html", "Past HDB & Private Property Transactions in Singapore | FindSGProperties.com",
     "Chart past HDB resale and private property transaction prices in Singapore by town, district, flat type and property type.",
     tx, "transactions.html", extra_js='<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"></script><script src="assets/transactions.js?v='+V_TX+'"></script><script src="assets/bands.js?v='+_ver("assets/bands.js")+'"></script>')

# ---------------------------------------------------------------- 404
page("404.html", "Page not found | FindSGProperties.com", "This page doesn't exist.",
     f"""<section class="section"><div class="wrap narrow"><h1>This page has moved or doesn't exist</h1>
     <p>The listing may have been sold. Browse what's available now, or tell us what you're looking for.</p>
     <div class="btn-row"><a class="btn" href="/listings.html">See current listings</a><a class="btn wa" href="{wa()}">WhatsApp us</a></div></div></section>""")


# ---------------------------------------------------------------- HDB town pages
TOWN_PAGES = []
COLORS = {"ALL": "#17202A", "3 ROOM": "#1A8A7A", "4 ROOM": "#0B4F94", "5 ROOM": "#C2410C", "EXECUTIVE": "#7B3FA0"}
for _t, _v in hdb_towns().items():
    root = "../"
    name = town_title(_t)
    ty = _v["types"]
    allv = ty["ALL"]
    order = ["2 ROOM", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE", "MULTI-GENERATION", "1 ROOM"]
    rows = ""
    for ft in order:
        x = ty.get(ft)
        if not x or not x["n"]:
            continue
        chg = "–" if x["chg"] is None else f'{"+" if x["chg"] >= 0 else ""}{x["chg"]:.1f}%'
        rows += f'<tr><td>{e(ft.title())}</td><td class="num">{x["n"]:,}</td><td class="num">S${round(x["avg"]):,}</td><td class="num">{chg}</td></tr>'
    period = f'{month_name(_v["from"])} to {month_name(_v["to"])}'
    busiest = max((ft for ft in order if ty.get(ft, {}).get("n")), key=lambda ft: ty[ft]["n"])
    b = ty[busiest]
    lead = (f'From {period}, {allv["n"]:,} HDB flats were resold in {name}, at an average of S${round(allv["avg"]):,}. '
            f'{busiest.title()} flats changed hands most often, {b["n"]:,} of them, averaging S${round(b["avg"]):,}')
    if b["chg"] is not None:
        lead += f', {"up" if b["chg"] >= 0 else "down"} {abs(b["chg"]):.1f}% on the 12 months before.'
    else:
        lead += "."
    ds = [{"label": ("All flats" if ft == "ALL" else ft.title()), "data": pts, "borderColor": COLORS[ft], "backgroundColor": COLORS[ft],
           "borderWidth": 2 if ft != "ALL" else 3, "pointRadius": 0, "spanGaps": True, "tension": 0.25, "borderDash": [6, 4] if ft == "ALL" else []}
          for ft, pts in _v["q"].items() if any(pts)]
    chart_js = f"""<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"></script>
<script>(function(){{if(!window.Chart)return;Chart.defaults.font.family='"Hanken Grotesk", system-ui, sans-serif';Chart.defaults.color='#5B6670';
new Chart(document.getElementById('town-chart'),{{type:'line',data:{{labels:{json.dumps(_v["labels"])},datasets:{json.dumps(ds)}}},
options:{{maintainAspectRatio:false,animation:false,interaction:{{mode:'index',intersect:false}},plugins:{{legend:{{position:'bottom',labels:{{usePointStyle:true,boxWidth:8}}}},tooltip:{{callbacks:{{label:function(c){{return c.dataset.label+': S$'+Math.round(c.parsed.y).toLocaleString('en-SG')}}}}}}}},
scales:{{x:{{grid:{{display:false}},ticks:{{maxTicksLimit:8}}}},y:{{grid:{{color:'#E6E9EB'}},ticks:{{callback:function(v){{return 'S$'+Math.round(v/1000)+'k'}}}}}}}}}}}});}})();</script>"""
    mine = [l for l in LISTINGS if l.get("sales", {}).get("town") == _t]
    mine_html = ""
    if mine:
        mine_html = f'<section class="section grey"><div class="wrap"><div class="section-head"><div><h2>Our homes for sale in {e(name)}</h2></div></div><div class="grid cols-3">{"".join(listing_card(l, root, i) for i, l in enumerate(mine))}</div></div></section>'
    body = f"""
<section class="page-head"><div class="wrap"><nav class="crumbs" aria-label="Breadcrumb" style="padding:0 0 10px"><a href="{root}index.html">Home</a> / <a href="{root}transactions.html#towns">HDB prices by town</a> / {e(name)}</nav>
<h1>{e(name)} HDB resale prices</h1><p>{e(lead)}</p>
<div class="btn-row" style="margin-top:14px"><a class="btn wa finder-cta" href="{root}find-a-home.html">Tell us what you need</a><a class="btn ghost" href="{root}sell.html">Selling in {e(name)}? Get an estimate</a></div></div></section>
<section class="section tight">
  <div class="wrap">
    <div class="tx-stats"><div><span>Resales, last 12 months</span><strong>{allv["n"]:,}</strong></div><div><span>Average price, last 12 months</span><strong>S${round(allv["avg"]):,}</strong></div><div><span>Change on the year before</span><strong>{"–" if allv["chg"] is None else ("+" if allv["chg"] >= 0 else "") + format(allv["chg"], ".1f") + "%"}</strong></div><div><span>Busiest flat type</span><strong>{e(busiest.title())}</strong></div></div>
    <div class="ec-grid">
      <div class="tx-card"><h2 style="font-size:1.2rem">Average price by flat type</h2><p class="small muted">{period}, compared with the 12 months before.</p>
        <div class="scroll"><table class="sales-table" style="min-width:0"><thead><tr><th>Flat type</th><th class="num">Resales</th><th class="num">Average price</th><th class="num">Change</th></tr></thead><tbody>{rows}</tbody></table></div></div>
      <div class="tx-card"><h2 style="font-size:1.2rem">Prices over the last 5 years</h2><p class="small muted">Average resale price each quarter.</p><div class="tx-chart"><canvas id="town-chart" role="img" aria-label="{e(name)} HDB resale prices by quarter"></canvas></div></div>
    </div>
    <section class="sales tx-card" data-sales='{json.dumps({"kind": "hdb", "town": _t})}'><h2 style="font-size:1.2rem">Latest resales in {e(name)}</h2><div class="sales-out"><p class="muted">Loading recent transactions…</p></div></section>
    <p class="small muted">Averages mix flats of different sizes, floors and ages, so they're a guide to the town, not the value of a particular flat. <a href="{root}transactions.html#block-search">Look up your own block</a> or <a href="{root}transactions.html?town={_t.replace(' ', '%20').replace('/', '%2F')}">chart {e(name)} in detail</a>.</p><p class="small muted">{e(SRC_HDB)}</p>
  </div>
</section>
{mine_html}
{contact_section(root, f"Buying or selling in {name}?", "Tell us what you're looking for, or the address of the flat you're selling, and we'll send you comparable sales.")}
"""
    # ---- questions and answers (plain facts AI tools and search engines can quote)
    faq = []
    yr = int(_v["to"][:4])
    try:
        _bd = json.load(open(os.path.join(OUT, "data", "hdb", "bands", _t.replace("/", "-").replace(" ", "_") + ".json"), encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        _bd = None
    def _band_counts(ft):
        c = {}
        if not _bd:
            return c
        for m, v in _bd["months"].items():
            if _v["from"] <= m <= _v["to"]:
                for k, n in v.get(ft, {}).items():
                    c[int(k)] = c.get(int(k), 0) + n
        return c
    def _pct(c, q):
        tot = sum(c.values()); run = 0
        for k in sorted(c):
            run += c[k]
            if run >= q * tot:
                return k
    def _k(v):
        return f"S${v / 1000:g} million" if v >= 1000 else f"S${v:,}k"
    _between = period.replace(" to ", " and ")
    for ft in ("3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE"):
        x = ty.get(ft)
        if not x or x["n"] < 10:
            continue
        ftl = ft.lower().replace(" room", "-room")
        art = "an" if ftl[0] in "aeiou" else "a"
        a = f"The average {ftl} HDB resale price in {name} was S${round(x['avg']):,} between {_between}, across {x['n']:,} sales."
        bc = _band_counts(ft)
        if sum(bc.values()) >= 10:
            lo, hi = _pct(bc, 0.1), _pct(bc, 0.9)
            a += f" Most sold for between {_k(lo * 50)} and {_k((hi + 1) * 50)}, depending on size, storey and remaining lease."
        if x["chg"] is not None:
            a += f" That's {'up' if x['chg'] >= 0 else 'down'} {abs(x['chg']):.1f}% on the 12 months before."
        faq.append((f"How much is {art} {ftl} HDB flat in {name} in {yr}?", a))
    if allv["chg"] is not None:
        faq.append((f"Are HDB resale prices in {name} going up?",
                    f"Between {_between}, the average HDB resale price in {name} was S${round(allv['avg']):,}, "
                    f"{'up' if allv['chg'] >= 0 else 'down'} {abs(allv['chg']):.1f}% on the 12 months before. "
                    "Part of that change can come from a different mix of flat sizes being sold, so compare the same flat type."))
    mil = _band_counts("ALL")
    if mil:
        nm = sum(n for k, n in mil.items() if k >= 20)
        faq.append((f"How many million-dollar HDB flats were sold in {name}?",
                    f"{nm:,} HDB flat{'s' if nm != 1 else ''} in {name} resold for S$1 million or more between {_between}." if nm else
                    f"None. No HDB flat in {name} resold for S$1 million or more between {_between}."))
    faq.append((f"What is my HDB flat in {name} worth?",
                f"It depends mostly on recent sales in your own block and street, your storey, floor area and remaining lease. "
                f"Look up your block's past sales on our past transactions page, or send us your address and we'll send you comparable sales and a price range."))
    faq_html = "".join(f'<details class="faq-item"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faq)
    faq_schema = {"@context": "https://schema.org", "@type": "FAQPage",
                  "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]}
    body = body.replace(contact_section(root, f"Buying or selling in {name}?", "Tell us what you're looking for, or the address of the flat you're selling, and we'll send you comparable sales."),
                        f'<section class="section"><div class="wrap narrow"><h2>{e(name)} HDB prices: common questions</h2><div class="faq">{faq_html}</div>'
                        f'<p class="small muted">{e(SRC_HDB)}</p></div></section>' +
                        contact_section(root, f"Buying or selling in {name}?", "Tell us what you're looking for, or the address of the flat you're selling, and we'll send you comparable sales."), 1)
    slug = town_slug(_t)
    page(f"hdb/{slug}.html", f"{name} HDB Resale Prices {date.today().year}: Latest Sales and Trends | FindSGProperties.com",
         f"{name} HDB resale prices: {allv['n']:,} resales in the last 12 months, averaging S${round(allv['avg']):,}. Prices by flat type, 5-year trend and the latest sales.",
         body, "transactions.html", root, schema=faq_schema, extra_js=chart_js)
    TOWN_PAGES.append(f"hdb/{slug}")

# ---------------------------------------------------------------- admin (team only, not linked or indexed)
ADMIN_GROUPS = [
    ("Our tools", "Private to us: these open in Claude and need our own sign-in.", [
        ("Team desk", "Log enquiries from the website and track each HDB deal against its deadlines.", "https://claude.ai/artifact/53mS3ZBudH9yp7YzK8aXsf", True),
        ("Private home prices since 2006", "Our full private sale history, 2006 to now: every district and project, with 5- and 10-year changes. Print a one-project client report from here.", "https://claude.ai/artifact/TQ5PzLPXukaKFBNhvPYUri", True),
        ("Launch day planner", "Indicative prices for every unit of an upcoming launch, each client's ranked unit shortlist for ballot day, and live sold units for the team. Opens in Claude.", "https://claude.ai/artifact/HADajPr6uBG9b1ipmhu7PJ", True),
        ("HDB flat estimator", "Work out a flat's value for a client, then print it or save it as a PDF report. Includes block sales, the estate's 5-year trend and comparable sales.", "hdb-valuation.html", True),
        ("News drafts", "Review draft articles before they go on the News page.", "news-drafts.html"),
        ("Website files on GitHub", "Where the site lives. Changes publish automatically.", "https://github.com/yizhi-bazi/findsgproperties-website"),
    ]),
    ("Agent links", "Official sites we use on every deal.", [
        ("HDB", "Resale portal, flat eligibility and HDB loan checks.", "https://www.hdb.gov.sg/"),
        ("IRAS stamp duty", "BSD, ABSD and SSD rates, and paying stamp duty.", "https://www.iras.gov.sg/taxes/stamp-duty"),
        ("CEA", "Public register of salespersons and the advertising guidelines.", "https://www.cea.gov.sg/"),
        ("URA property market", "Private property prices, rentals and supply.", "https://www.ura.gov.sg/Corporate/Property"),
        ("Developer sales portal", "Residential sales from the agent portal.", "https://agentportal.linkbio.co/"),
    ]),
    ("On our website", "Public pages, handy to open with a client.", [
        ("Past transactions (public)", "What visitors see: HDB resale prices since 1990 and private home sales for the last 5 years only. For private sales since 2006, use Private home prices since 2006 above.", "transactions.html"),
        ("Calculators", "Stamp duty, monthly instalment and how much a client can borrow.", "calculators.html"),
        ("Tell us what you need", "The buyer's requirements form.", "find-a-home.html"),
        ("Sell your home", "HDB, condo or landed: valuation and the selling timeline.", "sell.html"),
        ("Property knowledge", "Guides on fees, loans, valuation and the resale process.", "knowledge.html"),
        ("Buy", "Our listings.", "listings.html"),
    ]),
]
ADMIN_ICONS = [
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7"/><path d="M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"/></svg>',
    '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></svg>',
]
_LOCK = '<svg viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>'
def _admin_card(t, d, u, secret=False):
    ext = ' target="_blank" rel="noopener"' if u.startswith("http") else ""
    if secret:
        return f'<a class="admin-card secret" href="{u}"{ext}><span class="admin-conf">{_LOCK} Confidential</span><h3>{e(t)}<span class="admin-go" aria-hidden="true">↗</span></h3><p>{e(d)}</p></a>'
    return f'<a class="admin-card" href="{u}"{ext}><h3>{e(t)}<span class="admin-go" aria-hidden="true">{"↗" if ext else "›"}</span></h3><p>{e(d)}</p></a>'

def stats_html():
    """Visitor dashboard for the team page, from data/stats.json (fetched nightly, never committed)."""
    try:
        st = json.load(open(os.environ.get("STATS_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "stats.json")))
    except Exception:
        st = None
    head_ = '<div class="admin-group st"><h2>Website visitors</h2>'
    if not st or (not st.get("ga") and not st.get("sc")):
        msg = "Visitor numbers will show here once Google Analytics and Search Console are connected."
        if st and st.get("errors"):
            msg += " Last try: " + "; ".join(st["errors"])
        return head_ + f'<p class="small muted">{e(msg)}</p></div>'
    n = lambda v: f"{int(v):,}"
    out = [head_, f'<p class="small muted">Updated every night. Last update: {e(st.get("updated",""))}.</p>']
    def bars(rows, key, label, val="visitors"):
        if not rows:
            return ""
        mx = max(r[val] for r in rows) or 1
        return (f'<div class="st-card"><h3>{e(label)}</h3>' + "".join(
            f'<div class="st-bar"><span class="st-bl">{e(str(r[key]))}</span><span class="st-bt"><i style="width:{max(2, r[val] / mx * 100):.0f}%"></i></span><span class="st-bv">{n(r[val])}</span></div>'
            for r in rows) + '</div>')
    def nice(path):
        path = path.split("?")[0]
        if path in ("/", "/index", "/index.html"):
            return "Home page"
        return path.strip("/").replace(".html", "").replace("-", " ").replace("/", " › ")
    ga = st.get("ga")
    if ga:
        t = ga["totals"]; ev = ga.get("events", {})
        wa7 = sum(v.get("d7", 0) for v in ev.values()); wa30 = sum(v.get("d30", 0) for v in ev.values())
        tiles = [("Yesterday", t["yesterday"]), ("Last 7 days", t["d7"]), ("Last 30 days", t["d30"])]
        out.append('<div class="st-tiles">' + "".join(
            f'<div class="st-tile"><span class="st-k">{k}</span><span class="st-v">{n(v["visitors"])}</span><span class="st-s">visitors · {n(v["views"])} page views</span></div>' for k, v in tiles)
            + f'<div class="st-tile wa"><span class="st-k">WhatsApp enquiries started</span><span class="st-v">{n(wa30)}</span><span class="st-s">last 30 days · {n(wa7)} in the last 7 days</span></div></div>')
        d = ga.get("daily", [])
        if d:
            mx = max([x["visitors"] for x in d] + [1]); W, H, bw = 1000, 170, 1000 / len(d)
            rects = "".join(
                f'<g class="st-col"><rect x="{i*bw:.1f}" y="0" width="{bw:.1f}" height="{H}" fill="transparent"/><rect x="{i*bw+1.5:.1f}" y="{H - x["visitors"]/mx*(H-8):.1f}" width="{bw-3:.1f}" height="{x["visitors"]/mx*(H-8):.1f}" rx="2" fill="#1b2433"/>'
                f'<title>{datetime.strptime(x["date"], "%Y-%m-%d").strftime("%a %d %b")}: {n(x["visitors"])} visitors, {n(x["views"])} page views</title></g>'
                for i, x in enumerate(d))
            first = datetime.strptime(d[0]["date"], "%Y-%m-%d").strftime("%d %b"); last = datetime.strptime(d[-1]["date"], "%Y-%m-%d").strftime("%d %b")
            out.append(f'<div class="st-card"><h3>Visitors per day, last 30 days</h3><svg class="st-chart" viewBox="0 0 {W} {H+18}" role="img" aria-label="Visitors per day for the last 30 days">'
                       f'<line x1="0" y1="{H}" x2="{W}" y2="{H}" stroke="#dfe4ea"/>{rects}<text x="0" y="{H+15}" font-size="13" fill="#5b6672">{first}</text><text x="{W}" y="{H+15}" font-size="13" fill="#5b6672" text-anchor="end">{last}</text>'
                       f'<text x="2" y="13" font-size="13" fill="#5b6672">busiest day: {n(mx)}</text></svg><p class="small muted" style="margin:6px 0 0">Point at a bar to see that day.</p></div>')
        pages = ga.get("pages", [])
        if pages:
            out.append('<div class="st-card"><h3>Most-viewed pages, last 30 days</h3><div class="scroll"><table class="st-table"><thead><tr><th>Page</th><th>Views</th><th>Visitors</th></tr></thead><tbody>'
                       + "".join(f'<tr><td><a href="{e(p["page"].lstrip("/") or "index.html")}">{e(nice(p["page"]))}</a></td><td>{n(p["views"])}</td><td>{n(p["visitors"])}</td></tr>' for p in pages)
                       + '</tbody></table></div></div>')
        out.append('<div class="st-grid">'
                   + bars(ga.get("sources", []), "name", "How visitors found us")
                   + bars([{"name": {"(direct)": "Typed in or bookmarked", "(not set)": "Unknown"}.get(x["name"], x["name"]), "visitors": x["visitors"]} for x in ga.get("referrers", [])], "name", "Top websites and apps sending visitors")
                   + bars(ga.get("devices", []), "name", "Phone or computer")
                   + bars(ga.get("places", []), "name", "Where visitors are")
                   + bars([{"name": nice(x["page"]), "clicks": x["clicks"]} for x in ga.get("wa_pages", [])], "name", "Pages where WhatsApp enquiries start", "clicks")
                   + '</div>')
    sc = st.get("sc")
    if sc:
        out.append(f'<h3 class="st-sub">Google search, {e(sc["from"])} to {e(sc["to"])}</h3><div class="st-tiles">'
                   f'<div class="st-tile"><span class="st-k">Shown in Google</span><span class="st-v">{n(sc["impressions"])}</span><span class="st-s">times our pages appeared in results</span></div>'
                   f'<div class="st-tile"><span class="st-k">Clicks from Google</span><span class="st-v">{n(sc["clicks"])}</span><span class="st-s">{sc["ctr"]*100:.1f}% of the times shown</span></div>'
                   f'<div class="st-tile"><span class="st-k">Average position</span><span class="st-v">{sc["position"]:.1f}</span><span class="st-s">1 is the top result</span></div></div>')
        if sc.get("queries"):
            out.append('<div class="st-card"><h3>What people searched to find us</h3><div class="scroll"><table class="st-table"><thead><tr><th>Search words</th><th>Clicks</th><th>Shown</th><th>Position</th></tr></thead><tbody>'
                       + "".join(f'<tr><td>{e(q["q"])}</td><td>{n(q["clicks"])}</td><td>{n(q["impressions"])}</td><td>{q["position"]:.1f}</td></tr>' for q in sc["queries"])
                       + '</tbody></table></div></div>')
        if sc.get("pages"):
            out.append('<div class="st-card"><h3>Pages people reach from Google</h3><div class="scroll"><table class="st-table"><thead><tr><th>Page</th><th>Clicks</th><th>Shown</th></tr></thead><tbody>'
                       + "".join(f'<tr><td>{e(nice(p["page"]))}</td><td>{n(p["clicks"])}</td><td>{n(p["impressions"])}</td></tr>' for p in sc["pages"])
                       + '</tbody></table></div></div>')
    if st.get("errors"):
        out.append('<p class="small muted">Not available: ' + e("; ".join(st["errors"])) + '</p>')
    out.append('<p class="small muted">Counts only, from Google Analytics and Google Search Console. Visitors are not identified.</p></div>')
    return "".join(out)

admin_body = ('<section class="page-head admin-hero"><div class="wrap"><p class="admin-kicker">FindSGProperties.com · team only</p><h1>Team tools</h1><p>Shortcuts for our team. This page isn\'t linked from the site or shown in search results, and our tools need our own sign-in.</p></div></section><section class="section tight"><div class="wrap">'
    + stats_html()
    + "".join(f'<div class="admin-group g{gi}"><h2><span class="admin-ico" aria-hidden="true">{ADMIN_ICONS[gi]}</span>{e(g)}</h2><p class="small muted">{e(gd)}</p><div class="admin-grid">' + "".join(_admin_card(*x) for x in items) + '</div></div>' for gi, (g, gd, items) in enumerate(ADMIN_GROUPS))
    + '<p class="small muted" style="margin-top:18px">The 2006 to 2026 sale history comes from agency exports, so it stays in Claude for our own research and is never put on this website.</p></div></section>')
# The tools list is encrypted with the team password (PBKDF2 + AES-GCM), so it isn't in the page source.
# The password comes from the ADMIN_PASSWORD GitHub secret (or env var); without it the committed src/admin_enc.json is reused.
_enc_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin_enc.json")
if os.environ.get("ADMIN_PASSWORD"):
    import base64 as _b64, secrets as _sec
    from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC as _KDF
    from cryptography.hazmat.primitives import hashes as _hashes
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM as _GCM
    _salt, _iv = _hl.sha256(b'findsgproperties-team-login').digest()[:16], _sec.token_bytes(12)  # fixed salt: a remembered device stays signed in until the password changes
    _key = _KDF(algorithm=_hashes.SHA256(), length=32, salt=_salt, iterations=310000).derive(os.environ["ADMIN_PASSWORD"].encode())
    _ct = _GCM(_key).encrypt(_iv, admin_body.encode(), None)
    with open(_enc_path, "w") as fh:
        json.dump({"salt": _b64.b64encode(_salt).decode(), "iv": _b64.b64encode(_iv).decode(), "ct": _b64.b64encode(_ct).decode(), "iter": 310000}, fh)
with open(_enc_path) as fh:
    _enc = fh.read().strip()
admin_login = ('<section class="page-head admin-hero"><div class="wrap"><p class="admin-kicker">FindSGProperties.com · team only</p><h1>Team login</h1><p>Sign in to open our team tools.</p></div></section>'
    '<section class="section tight"><div class="wrap"><form class="admin-login" id="admin-login" autocomplete="on">'
    '<input type="text" name="username" value="team" autocomplete="username" hidden>'
    '<label for="admin-pw">Password</label><input id="admin-pw" type="password" name="password" autocomplete="current-password" required>'
    '<label class="admin-remember"><input type="checkbox" id="admin-remember"> Keep me signed in on this device</label>'
    '<button class="btn" type="submit">Sign in</button><p class="admin-err" id="admin-err" role="alert" hidden>That password isn\'t right. Please try again.</p></form>'
    '<div id="admin-content" hidden></div><p class="small muted" id="admin-out-wrap" hidden><button type="button" class="linklike" id="admin-out">Sign out</button></p></div></section>'
    f'<script type="application/json" id="admin-enc">{_enc}</script>'
    """<script>
(function(){
  const enc = JSON.parse(document.getElementById('admin-enc').textContent);
  const b = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const KEY = 'fsgp-admin-key';
  async function keyFrom(pw){
    const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
    return crypto.subtle.deriveKey({name:'PBKDF2', salt:b(enc.salt), iterations:enc.iter, hash:'SHA-256'}, base, {name:'AES-GCM', length:256}, true, ['decrypt']);
  }
  async function open(key, remember){
    const pt = await crypto.subtle.decrypt({name:'AES-GCM', iv:b(enc.iv)}, key, b(enc.ct));
    const box = document.getElementById('admin-content');
    box.innerHTML = new TextDecoder().decode(pt); box.hidden = false;
    document.querySelector('.admin-hero').hidden = true;
    document.getElementById('admin-login').hidden = true;
    document.getElementById('admin-out-wrap').hidden = false;
    const raw = await crypto.subtle.exportKey('raw', key);
    const s = btoa(String.fromCharCode(...new Uint8Array(raw)));
    try { sessionStorage.setItem(KEY, s); if (remember) localStorage.setItem(KEY, s); } catch(e){}
  }
  async function stored(){
    let s = null; try { s = sessionStorage.getItem(KEY) || localStorage.getItem(KEY); } catch(e){}
    if (!s) return;
    try { const k = await crypto.subtle.importKey('raw', b(s), 'AES-GCM', true, ['decrypt']); await open(k, false); } catch(e){ try{sessionStorage.removeItem(KEY);localStorage.removeItem(KEY);}catch(_){} }
  }
  document.getElementById('admin-login').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const err = document.getElementById('admin-err'); err.hidden = true;
    const btn = ev.target.querySelector('button'); btn.disabled = true; btn.textContent = 'Signing in...';
    try { await open(await keyFrom(document.getElementById('admin-pw').value), document.getElementById('admin-remember').checked); }
    catch(e){ err.hidden = false; }
    btn.disabled = false; btn.textContent = 'Sign in';
  });
  document.getElementById('admin-out').addEventListener('click', () => { try{sessionStorage.removeItem(KEY);localStorage.removeItem(KEY);}catch(e){} location.reload(); });
  stored();
})();
</script>""")
page("admin.html", "Team login | FindSGProperties.com", "Team login.", admin_login)
_f = os.path.join(OUT, "admin.html")
with open(_f, encoding="utf-8") as fh:
    _h = fh.read()
with open(_f, "w", encoding="utf-8") as fh:
    fh.write(_h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow">', 1))

# ---------------------------------------------------------------- HDB estimator (team only: opens with the admin password)
val_gate = ('<section class="page-head admin-hero" id="val-gate-hero"><div class="wrap"><p class="admin-kicker">FindSGProperties.com · team only</p><h1>HDB flat estimator</h1><p>Sign in with the team password to use the estimator.</p></div></section>'
    '<section class="section tight" id="val-gate"><div class="wrap"><form class="admin-login" id="val-login" autocomplete="on">'
    '<input type="text" name="username" value="team" autocomplete="username" hidden>'
    '<label for="val-pw">Password</label><input id="val-pw" type="password" name="password" autocomplete="current-password" required>'
    '<label class="admin-remember"><input type="checkbox" id="val-remember"> Keep me signed in on this device</label>'
    '<button class="btn" type="submit">Sign in</button><p class="admin-err" id="val-err" role="alert" hidden>That password isn\'t right. Please try again.</p></form></div></section>'
    f'<div id="val-app" hidden>{val_body}</div>'
    f'<script type="application/json" id="admin-enc">{_enc}</script>'
    """<script>
(function(){
  const enc = JSON.parse(document.getElementById('admin-enc').textContent);
  const b = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const KEY = 'fsgp-admin-key';
  async function check(key, remember){
    await crypto.subtle.decrypt({name:'AES-GCM', iv:b(enc.iv)}, key, b(enc.ct));
    const raw = await crypto.subtle.exportKey('raw', key), s = btoa(String.fromCharCode(...new Uint8Array(raw)));
    try { sessionStorage.setItem(KEY, s); if (remember) localStorage.setItem(KEY, s); } catch(e){}
    document.getElementById('val-gate').remove(); document.getElementById('val-gate-hero').remove();
    document.getElementById('val-app').hidden = false;
    const sc = document.createElement('script'); sc.src = 'assets/valuation.js?v=__VALVER__'; document.body.appendChild(sc);
  }
  (async function(){
    let s = null; try { s = sessionStorage.getItem(KEY) || localStorage.getItem(KEY); } catch(e){}
    if (s) { try { await check(await crypto.subtle.importKey('raw', b(s), 'AES-GCM', true, ['decrypt']), false); return; } catch(e){} }
  })();
  document.getElementById('val-login').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const err = document.getElementById('val-err'); err.hidden = true;
    const btn = ev.target.querySelector('button'); btn.disabled = true; btn.textContent = 'Signing in...';
    try {
      const pw = document.getElementById('val-pw').value;
      const base = await crypto.subtle.importKey('raw', new TextEncoder().encode(pw), 'PBKDF2', false, ['deriveKey']);
      const key = await crypto.subtle.deriveKey({name:'PBKDF2', salt:b(enc.salt), iterations:enc.iter, hash:'SHA-256'}, base, {name:'AES-GCM', length:256}, true, ['decrypt']);
      await check(key, document.getElementById('val-remember').checked);
    } catch(e){ err.hidden = false; btn.disabled = false; btn.textContent = 'Sign in'; }
  });
})();
</script>""".replace("__VALVER__", _ver("assets/valuation.js")))
page("hdb-valuation.html", "HDB flat estimator (team) | FindSGProperties.com", "Team tool.", val_gate, "sell.html",
     extra_js='<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.1/dist/chart.umd.js"></script>')
_f = os.path.join(OUT, "hdb-valuation.html")
with open(_f, encoding="utf-8") as fh:
    _h = fh.read()
with open(_f, "w", encoding="utf-8") as fh:
    fh.write(_h.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow">', 1))

# ---------------------------------------------------------------- sitemap, robots, redirects
pages = ["", "home-value", "feature", "find-a-home", "listings", "transactions", "new-launches", "executive-condominiums", "calculators", "sell", "news", "feo-deals"] + (["upcoming-launches"] if _ld else []) + (["market-update"] + MARKET_PAGES if MARKET_PAGES else []) + [f"listings/{l['id']}" for l in LISTINGS] + LAUNCH_PAGES + TOWN_PAGES + KB_PAGES
with open(os.path.join(OUT, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            "".join(f"  <url><loc>{S['url']}/{p}</loc><lastmod>{TODAY}</lastmod></url>\n" for p in pages) + "</urlset>\n")
with open(os.path.join(OUT, "robots.txt"), "w") as f:
    f.write(f"User-agent: *\nAllow: /\nDisallow: /news-drafts.html\nDisallow: /admin.html\nDisallow: /hdb-valuation.html\n\nSitemap: {S['url']}/sitemap.xml\n")

redirects = {
    "new-properties": "new-launches", "project-spotlight": "new-launches", "resale-listings": "listings",
    "valuation-financial-calculation": "calculators", "diy-sellers": "sell", "hdb-resale-timeline": "sell",
}
for l in LISTINGS:
    redirects[l.get("old_slug") or l["id"]] = f"listings/{l['id']}"
# launch pages for projects that have left the data feed: send visitors to the launches list
for _x in os.listdir(os.path.join(OUT, "new-launches")):
    if _x.endswith(".html") and f"new-launches/{_x[:-5]}" not in LAUNCH_PAGES:
        redirects[f"new-launches/{_x[:-5]}"] = "new-launches"
with open(os.path.join(OUT, ".htaccess"), "w") as f:
    f.write("# Apache / Hostinger: clean URLs and redirects from the old site's addresses\nRewriteEngine On\n\n")
    for old, new in redirects.items():
        f.write(f"Redirect 301 /{old} /{new}\n")
    f.write("\n# Serve /page as /page.html\nRewriteCond %{REQUEST_FILENAME} !-f\nRewriteCond %{REQUEST_FILENAME} !-d\n"
            "RewriteCond %{REQUEST_FILENAME}.html -f\nRewriteRule ^(.+?)/?$ $1.html [L]\n\nErrorDocument 404 /404.html\n")
# Redirect pages for the old site's addresses (GitHub Pages has no .htaccess)
for old, new in redirects.items():
    target = f"{S['url']}/{new}"
    with open(os.path.join(OUT, old + ".html"), "w") as f:
        f.write(f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Moved</title>
<link rel="canonical" href="{S['url']}/{new}"><meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}"></head>
<body><p>This page has moved to <a href="{target}">{S['url']}/{new}</a>.</p></body></html>""")
# ---------------------------------------------------------------- llms.txt (a plain summary of the site for AI tools)
def _meta(path):
    try:
        h = open(os.path.join(OUT, path), encoding="utf-8").read()
    except FileNotFoundError:
        return None, None
    t = re.search(r"<title>(.*?)</title>", h, re.S); d = re.search(r'<meta name="description" content="(.*?)">', h, re.S)
    un = lambda x: html.unescape(x.group(1)).replace(BRAND_SUFFIX, "").strip() if x else ""
    return un(t), un(d)
def _lines(paths):
    out = []
    for pth in paths:
        t, d = _meta(pth)
        if t:
            out.append(f"- [{t}]({S['url']}/{'' if pth == 'index.html' else pth.replace('.html', '')}): {d}")
    return "\n".join(out)
_kb = sorted(f"knowledge/{x}" for x in os.listdir(os.path.join(OUT, "knowledge")) if x.endswith(".html"))
with open(os.path.join(OUT, "llms.txt"), "w", encoding="utf-8") as f:
    f.write(f"""# FindSGProperties.com

> A Singapore property website run by a team of CEA-registered property salespeople with more than 20 years of experience in residential, commercial and industrial property. It lists HDB flats, condos and landed homes for sale, tracks new launch condos (no agent fees for buyers), and publishes HDB and private home transaction data, updated nightly from official sources (HDB resale records on data.gov.sg and URA).

Prices are in Singapore dollars (S$). HDB town figures cover the latest 12 complete months of resales. Private home transactions on the public site cover the last 5 years. For a price review of a specific home, contact the team on WhatsApp at {S['phone']} or by email at {S['email']}.

## Main pages
{_lines(["index.html", "listings.html", "find-a-home.html", "new-launches.html", "upcoming-launches.html", "market-update.html", "executive-condominiums.html", "transactions.html", "sell.html", "calculators.html", "knowledge.html"])}

## HDB resale prices by town
{_lines([p + ".html" for p in TOWN_PAGES])}

## Guides
{_lines(_kb)}

## Homes for sale
{_lines([p + ".html" for p in LISTING_PAGES] if "LISTING_PAGES" in globals() else [f"listings/{l['id']}.html" for l in LISTINGS])}

## Optional
- [New launch projects]({S['url']}/new-launches): {len(LAUNCH_PAGES)} project pages with prices, unit types and site plans.
- [Sitemap]({S['url']}/sitemap.xml)
""")

# ---------------- Feature of the month
def feature_page():
    P = next((x for x in ((load_launches() or {}).get("projects", [])) if x.get("name") == "Belgravia Ace"), None)
    if not P:
        return
    root = ""
    name = "Belgravia Ace"
    photos = [x for x in [P.get("image")] + (P.get("gallery") or []) if x]
    slides = [{"src": x, "alt": f"{name}, artist's impression {i + 1}"} for i, x in enumerate(photos)]
    D = "images/feature/belgravia-ace/"
    slides.append({"src": D + "site-plan.jpg", "alt": f"{name} site plan"})
    PLANS = [("A", "3,929 sq ft", "3 storeys plus attic, car porch at street level", "type-a.jpg"),
             ("B", "4,370 sq ft", "3 storeys plus basement car porch and roof terrace", "type-b.jpg"),
             ("C", "4,058 sq ft", "3 storeys plus basement car porch and roof terrace", "type-c.jpg")]
    plan0 = len(slides)
    for t, *_rest, f in PLANS:
        slides.append({"src": D + f, "alt": f"{name} Type {t} semi-detached floor plan"})
    plan_cards = "".join(f'<li><button type="button" data-lb="{plan0 + i}" aria-label="Open the Type {t} floor plan"><img src="{D}thumb-{f}" alt="Type {t} floor plan" loading="lazy"><span><b>Type {t}</b> · {sz}<br><small>{lay}</small></span></button></li>' for i, (t, sz, lay, f) in enumerate(PLANS))
    gal = "".join(f'<button type="button" data-lb="{i}" aria-label="Open image {i + 1} of {len(slides)}"><img src="{x["src"]}" alt="{e(x["alt"])}"{" loading=\"lazy\"" if i else ""}></button>' for i, x in enumerate(slides[:5]))
    wa_msg = wa("Hi, I saw Belgravia Ace on FindSGProperties.com. Could I have the latest price list and arrange a viewing?")
    facts = [("Freehold", "Tenure"), ("107", "homes: 104 semi-detached, 3 terrace"), ("3,649–4,370", "sq ft per house"),
             ("5", "bedrooms, with a private lift"), ("TOP", "obtained in 2026: ready to move in")]
    nearby = P.get("nearby") or {}
    def near(k):
        return "".join(f"<li><span>{e(n.title() if n.isupper() else n)}{' · under construction' if '(CR' in n else ''}</span><b>{e(d.lower())}</b></li>" for n, d in nearby.get(k, [])[:3])
    body = f"""
<section class="feat-hero">
  <div class="wrap fh-in">
    <div class="fh-txt">
      <p class="fh-eye">Feature of the month · January 2027</p>
      <h1>Belgravia Ace</h1>
      <p class="fh-sub">Freehold strata semi-detached homes in the Seletar Hills landed estate. Completed, so you can view the actual house before you buy.</p>
      <p class="fh-left"><b>13 semi-detached houses left</b> · from $5,190,000</p>
      <p class="btn-row"><a class="btn wa" href="{wa_msg}" target="_blank" rel="noopener">Ask for the price list</a><a class="btn ghost" href="#what-is-it">What is strata landed?</a></p>
    </div>
    <button type="button" class="fh-img" data-lb="1" aria-label="Enlarge image"><img src="{photos[1] if len(photos) > 1 else photos[0]}" alt="Belgravia Ace, artist's impression of the lap pool between the houses"></button>
  </div>
  <div class="wrap"><ul class="fh-facts">{"".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in facts)}</ul></div>
</section>

<section class="section feat-body">
  <div class="wrap feat-cols">
    <div class="feat-main">
      <h2 id="what-is-it">What is it?</h2>
      <p>Belgravia Ace is a gated estate of 107 three-storey houses on Belgravia Drive, off Ang Mo Kio Avenue 5, in District 28. It is the third and final phase of the Belgravia collection by Fairview Developments, part of Tong Eng Group. The first two phases, Belgravia Villas and Belgravia Green, are fully sold.</p>
      <p>The houses are <b>strata landed</b>, built to a three-storey envelope with a roof terrace and, for most types, a basement car porch. You own your own house, with its own front door, car porch and private lift, but the estate is managed like a condo: owners share the land, the facilities and the maintenance, through a management corporation (MCST). It is landed living with a 50 m pool and clubhouse at your doorstep.</p>

      <h2>Why it stands out</h2>
      <ul class="feat-why">
        <li><h3>Freehold</h3><p>No lease running down. Freehold land holds its appeal for the next generation, and it is uncommon for new landed homes this close to the city.</p></li>
        <li><h3>Ready now</h3><p>The project is completed. Walk through the actual house, check the finishes and the facing, and move in without waiting years for construction.</p></li>
        <li><h3>Space that condos rarely offer</h3><p>From 3,649 to 4,370 sq ft over three storeys plus a basement, attic or roof terrace, with 5 bedrooms plus a study, and 4.5 m ceilings in the living and dining areas.</p></li>
        <li><h3>Private lift and car porch</h3><p>Every house has its own home lift and a private car porch for two to three cars, with an EV charger. Most porches are in the basement; 18 houses have them at street level, like a conventional semi-D.</p></li>
        <li><h3>Landed privacy, condo facilities</h3><p>A 50 m lap pool, family pool and jacuzzi, a clubhouse with gym, BBQ pavilions, a playground and themed gardens, with a guardhouse at the gate.</p></li>
        <li><h3>Low density, rare supply</h3><p>107 homes on a site of about 290,500 sq ft, with around a quarter of it given to greenery. Since 2014, rules require a much bigger share of each strata landed site to be kept for shared facilities and greenery, so new projects of this size are rare.</p></li>
      </ul>

      <h2>The houses</h2>
      <div class="table-wrap"><table class="feat-table">
        <thead><tr><th>Type</th><th>Houses</th><th>Size</th><th>Layout</th></tr></thead>
        <tbody>
          <tr><td>Semi-detached</td><td>104</td><td>3,929 to 4,370 sq ft</td><td>3 storeys plus basement and roof terrace, or plus attic; 5 bedrooms</td></tr>
          <tr><td>Terrace</td><td>3</td><td>3,649 to 4,058 sq ft</td><td>Fully sold</td></tr>
        </tbody></table></div>
      <p class="small muted">Sizes are strata areas from the developer's floor plans.</p>

      <h2 id="floor-plans">Floor plans</h2>
      <p>The houses still available are semi-detached, in three main layouts. Tap a plan to see it full size; ask us which houses are available in each type.</p>
      <ul class="feat-plans">{plan_cards}</ul>
      <p class="small muted">Plans from the developer's sales materials, not to scale and subject to change. (M) types are mirror images of the same layout.</p>
      <p><button type="button" class="btn ghost" data-lb="{plan0 - 1}">View the site plan</button></p>

      <h2 id="virtual-tour">Virtual tours</h2>
      <p>360&deg; photos of the completed houses, room by room.</p>
      <div class="feat-tour-tabs" role="tablist" aria-label="Choose a tour">
        <button type="button" role="tab" aria-selected="true" data-tour="https://www.theasys.io/viewer/MVLtIzoHTo9X06zEKBonWc9kA237SM/">Type A house</button>
        <button type="button" role="tab" aria-selected="false" data-tour="https://www.theasys.io/viewer/RXaomqqiK6TfEh7MJgY87upYG1H0UF/">Type B house</button>
        <button type="button" role="tab" aria-selected="false" data-tour="https://www.theasys.io/viewer/RbjPjnKH3LYpJmRyX1rRkEpEu7TyVJ/">Type C house</button>
      </div>
      <div class="feat-tour"><iframe id="feat-tour-frame" src="https://www.theasys.io/viewer/MVLtIzoHTo9X06zEKBonWc9kA237SM/" title="Belgravia Ace virtual tour" loading="lazy" allow="fullscreen; xr-spatial-tracking; gyroscope; accelerometer" allowfullscreen></iframe></div>
      <p class="small muted" style="margin-top:8px"><a id="feat-tour-open" href="https://www.theasys.io/viewer/MVLtIzoHTo9X06zEKBonWc9kA237SM/" target="_blank" rel="noopener">Open this tour full screen</a></p>
      <script>(function(){{var f=document.getElementById("feat-tour-frame"),o=document.getElementById("feat-tour-open"),bs=document.querySelectorAll(".feat-tour-tabs button");bs.forEach(function(b){{b.addEventListener("click",function(){{bs.forEach(function(x){{x.setAttribute("aria-selected",x===b)}});f.src=b.dataset.tour;o.href=b.dataset.tour;}});}});}})();</script>
      <p class="small muted">Tours of completed houses, as handed over.</p>

      <h2>Facilities</h2>
      <ul class="feat-tags"><li>50 m lap pool with hydrotherapy jets</li><li>Family pool and jacuzzi</li><li>Water play area</li><li>Clubhouse with function room</li><li>Gym and fitness corner</li><li>BBQ and grand pavilions</li><li>Party lawn</li><li>Children's playground</li><li>Putting green</li><li>Reading pods and hammock lawn</li><li>Maze garden and Whispering Pond</li><li>Eight themed garden zones</li><li>100 m tree-lined entrance boulevard</li><li>Guardhouse at the entrance</li></ul>

      <h2>Location</h2>
      <p>Belgravia Drive sits inside Seletar Hills, one of Singapore's established landed estates, with Greenwich V, The Seletar Mall, AMK Hub and Chomp Chomp Food Centre a short drive away. The CTE, TPE and SLE are close by, and the North-South Corridor will add another route to the city. Tavistock station on the upcoming Cross Island Line will be the nearest MRT.</p>
      <div class="feat-near">
        <div><h3>MRT stations</h3><ul>{near("MRT / LRT")}</ul></div>
        <div><h3>Supermarkets</h3><ul>{near("Supermarkets")}</ul></div>
        <div><h3>Preschools</h3><ul>{near("Schools")}</ul></div>
      </div>
      <p class="small muted">Straight-line distances.</p>
      <div class="feat-near feat-near2">
        <div><h3>Schools nearby</h3><p>Rosyth, Hougang Primary, Anderson Secondary, Nan Chiau High, Anderson Serangoon JC, Nanyang JC, Nanyang Polytechnic, ITE College Central</p></div>
        <div><h3>Shopping and food</h3><p>Greenwich V, The Seletar Mall, AMK Hub, Hougang 1, NEX, Jalan Kayu, Chomp Chomp, MyVillage at Serangoon Garden</p></div>
        <div><h3>Parks</h3><p>Hampstead Wetlands Park, Lower Seletar Reservoir, Sengkang Riverside Park, Seletar Country Club, Bishan Park</p></div>
      </div>
      <p class="small muted">For primary school places, check the distance to each school on MOE's school finder; ask us for the home's exact address.</p>

      <h2>Good to know before you buy</h2>
      <ul class="feat-know">
        <li><b>Maintenance fees.</b> As a strata development, owners pay monthly fees for the shared facilities, security and upkeep.</li>
        <li><b>Who can buy.</b> Singapore citizens can buy. Permanent residents and foreigners generally need approval from the Singapore Land Authority to buy landed homes; ask us before you commit.</li>
        <li><b>Getting around.</b> The nearest MRT stations are over a kilometre away, so most residents drive. Tavistock station will help once the Cross Island Line opens.</li>
        <li><b>Stamp duties.</b> Buyer's and additional buyer's stamp duty apply as for any private home. Our <a href="calculators.html">calculators</a> work them out.</li>
      </ul>
    </div>
    <aside class="feat-side">
      <div class="panel sticky-card">
        <h3>13 houses left</h3>
        <p class="feat-price">From <b>$5,190,000</b></p>
        <p class="small muted">Semi-detached, 3,929 to 4,370 sq ft. Developer availability as at 27 Dec 2026. Ask us for the latest list and a viewing of a completed home.</p>
        <a class="btn wa" style="width:100%" href="{wa_msg}" target="_blank" rel="noopener">Ask us on WhatsApp</a>
        <a class="btn ghost" style="width:100%;margin-top:10px" href="new-launches/belgravia-ace.html">Project page and site plan</a>
        <dl class="feat-dl"><dt>Developer</dt><dd>Fairview Developments (Tong Eng Group)</dd><dt>Address</dt><dd>Belgravia Drive, District 28</dd><dt>Tenure</dt><dd>Freehold</dd><dt>Site area</dt><dd>About 290,500 sq ft</dd><dt>Architect</dt><dd>JGP Architecture</dd></dl>
      </div>
    </aside>
  </div>
</section>

<section class="section tight feat-3d-sec"><div class="wrap">
      <h2 id="explore-3d">Explore in 3D</h2>
      <p>Turn the whole estate and 1 km of Seletar Hills around it. Or open the Type C house: look inside level by level, walk through it room by room at eye level, and use the sun feature to see which rooms get sunlight at any date and time.</p>
      <div class="feat-tour-tabs" role="tablist" aria-label="Choose a 3D model">
        <button type="button" role="tab" aria-selected="true" data-m3="new-launches/belgravia-ace-3d/model.html">Estate and surroundings</button>
        <button type="button" role="tab" aria-selected="false" data-m3="new-launches/belgravia-ace-3d/house-c.html?embed">Type C house: walk-through and sun</button>
      </div>
      <div class="feat-tour feat-3d"><iframe id="feat-3d-frame" src="new-launches/belgravia-ace-3d/model.html" title="Belgravia Ace 3D model" loading="lazy" allow="fullscreen" allowfullscreen></iframe></div>
      <p class="small muted" style="margin-top:8px"><a id="feat-3d-open" href="new-launches/belgravia-ace-3d/model.html" target="_blank" rel="noopener">Open full screen</a></p>
      <p class="small muted"><b>3D illustration, not the actual design.</b> Indicative models: house outlines and surroundings from &copy; OpenStreetMap contributors, house types and layouts from the developer's floor plans. Heights, scale and finishes are approximate, and furniture is not included in the sale.</p>
      <script>(function(){{var f=document.getElementById("feat-3d-frame"),o=document.getElementById("feat-3d-open"),bs=document.querySelectorAll("[data-m3]");bs.forEach(function(b){{b.addEventListener("click",function(){{bs.forEach(function(x){{x.setAttribute("aria-selected",x===b)}});f.src=b.dataset.m3;o.href=b.dataset.m3.replace("?embed","");}});}});}})();</script>
</div></section>

<section class="section tight"><div class="wrap">
  <h2>Gallery</h2>
  <div class="gallery g5">{gal}</div>
  <p class="small muted ad-note">Images are artist&#8217;s impressions and plans from the developer, for reference only.</p>
  <p class="small muted" style="margin-top:18px">Information compiled from the developer's materials and public sources as at December 2026, for reference only. Availability and prices change; please check the latest details with us.</p>
  <p class="cea small">{e(cea_line())}</p>
</div></section>
<script>window.GALLERY={json.dumps(slides)};</script>
"""
    page("feature.html", "Feature of the month: Belgravia Ace, freehold strata landed in Seletar Hills | FindSGProperties.com",
         "January 2027 feature: Belgravia Ace, 107 freehold strata semi-detached homes on Belgravia Drive, completed and ready to view. 13 houses left, from $5,190,000.",
         body, None, root, image=photos[0])

feature_page()

print("built", len(pages), "pages")
