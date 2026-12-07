"""
Nightly news drafts for FindSGProperties.com.

1. Reads headline feeds (Google News searches for Singapore property topics, plus any
   direct feeds that answer) and keeps property stories from the last 10 days.
2. If the ANTHROPIC_API_KEY secret is set, writes a short summary of each new story in the
   site's voice, using only the headline and the feed's short description.
3. Saves everything to data/news/drafts.json with a number for each story.

Nothing is published here. To publish, run the "Publish news" workflow on the Actions tab
with the numbers you approve (scripts/publish_news.py).
"""
import email.utils, functools, hashlib, html, json, os, re, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

print = functools.partial(print, flush=True)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DRAFTS = os.path.join(ROOT, "data", "news", "drafts.json")
UA = "Mozilla/5.0 (compatible; FindSGPropertiesBot/1.0; +https://findsgproperties.com)"
KEEP_DAYS = 10
MAX_DRAFTS = 80
MODEL = "claude-haiku-5-5"

GN = "https://news.google.com/rss/search?hl=en-SG&gl=SG&ceid=SG:en&q="
FEEDS = [
    GN + urllib.parse.quote('HDB resale when:7d'),
    GN + urllib.parse.quote('Singapore private home prices URA when:7d'),
    GN + urllib.parse.quote('Singapore new launch condo when:7d'),
    GN + urllib.parse.quote('Singapore property cooling measures OR ABSD when:7d'),
    GN + urllib.parse.quote('BTO launch HDB when:7d'),
    GN + urllib.parse.quote('executive condominium Singapore when:7d'),
    "https://www.businesstimes.com.sg/rss/property",
]
TOPIC = re.compile(r"\b(hdb|bto|resale|condo|condominium|property|properties|housing|home loan|mortgage|absd|stamp duty|ura|landlord|rent|rental|new launch|en bloc|executive condo|ec\b|cpf housing|mop|developer)", re.I)


def get(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def clean(t):
    t = html.unescape(re.sub(r"<[^>]+>", " ", t or ""))
    return re.sub(r"\s+", " ", t).strip()


def parse(xml_bytes):
    root = ET.fromstring(xml_bytes)
    for it in root.iter("item"):
        title = clean(it.findtext("title"))
        link = (it.findtext("link") or "").strip()
        src_el = it.find("source")
        source = clean(src_el.text) if src_el is not None and src_el.text else ""
        if not source and " - " in title:
            title, source = title.rsplit(" - ", 1)
        elif source and title.endswith(" - " + source):
            title = title[: -len(source) - 3]
        desc = clean(it.findtext("description"))
        if desc.startswith(title):
            desc = ""
        try:
            ts = email.utils.parsedate_to_datetime(it.findtext("pubDate")).timestamp()
        except Exception:
            ts = time.time()
        if title and link:
            yield {"title": title.strip(), "link": link, "source": source or urllib.parse.urlparse(link).netloc, "ts": ts, "desc": desc[:600]}


def key(title):
    return re.sub(r"[^a-z0-9]", "", title.lower())[:80]


def summarise(item, api_key):
    prompt = (
        "You write for FindSGProperties.com, a Singapore property website for home buyers and sellers. "
        "Write a 2 to 3 sentence summary of this news story for the site's News page, in plain British English, "
        "in your own words. Use only the facts in the headline and description below. Do not add numbers, dates, "
        "names or rules that aren't there. If they don't give enough to summarise accurately, reply with exactly SKIP.\n\n"
        f"Headline: {item['title']}\nSource: {item['source']}\nDescription: {item.get('desc') or '(none)'}"
    )
    body = json.dumps({"model": MODEL, "max_tokens": 300, "messages": [{"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request("https://api.anthropic.com/v1/messages", data=body, headers={
        "x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        j = json.loads(r.read())
    text = "".join(b.get("text", "") for b in j.get("content", []) if b.get("type") == "text").strip()
    return "" if not text or text.upper().startswith("SKIP") else text


def main():
    try:
        with open(DRAFTS, encoding="utf-8") as f:
            data = json.load(f)
    except (FileNotFoundError, ValueError):
        data = {"next": 1, "items": []}
    items = data["items"]
    seen = {key(i["title"]) for i in items}
    cutoff = time.time() - KEEP_DAYS * 86400
    new = 0
    for url in FEEDS:
        try:
            found = list(parse(get(url)))
        except Exception as e:
            print(f"  feed failed: {url[:90]} ({e})")
            continue
        print(f"  {len(found)} items from {url[:90]}")
        for it in found:
            k = key(it["title"])
            if k in seen or it["ts"] < cutoff or not TOPIC.search(it["title"] + " " + it["desc"]):
                continue
            seen.add(k)
            it.update({"n": data["next"], "id": hashlib.sha1(it["link"].encode()).hexdigest()[:10],
                       "date": time.strftime("%Y-%m-%d", time.gmtime(it["ts"])), "summary": "", "status": "draft"})
            data["next"] += 1
            items.append(it)
            new += 1
        time.sleep(1)

    api_key = os.environ.get("ANTHROPIC_API_KEY", "").strip()
    if api_key:
        done = 0
        for it in items:
            if it["status"] == "draft" and not it.get("summary") and not it.get("no_summary"):
                try:
                    it["summary"] = summarise(it, api_key)
                    if not it["summary"]:
                        it["no_summary"] = True
                    done += 1
                except Exception as e:
                    print(f"  summary failed for #{it['n']} ({e})")
                    break
                time.sleep(1)
        print(f"News: {done} summaries written")
    else:
        print("News: ANTHROPIC_API_KEY not set, drafts saved without summaries")

    # keep recent drafts, newest first (published ones move to published.json)
    items = sorted((i for i in items if i["ts"] >= cutoff), key=lambda i: i["ts"], reverse=True)
    drafts = items[:MAX_DRAFTS]
    data["items"] = drafts
    data["updated"] = time.strftime("%Y-%m-%d")
    os.makedirs(os.path.dirname(DRAFTS), exist_ok=True)
    with open(DRAFTS, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"News: {new} new drafts, {len(drafts)} waiting for review")


if __name__ == "__main__":
    main()
