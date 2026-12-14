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


# Sources we collect from (matched against the source name); listings sites and blogs are left out.
GOOD_SOURCES = re.compile(r"straits times|business ?times|businesstimes|\bcna\b|channel ?news ?asia|channelnewsasia|today|mothership|edgeprop|the edge singapore|"
                          r"stacked homes|housing (?:&|and) development|\bhdb\b|urban redevelopment|\bura\b|gov\.sg|ministry of national development|\bmnd\b|"
                          r"\biras\b|monetary authority|asiaone|yahoo news singapore|bloomberg|reuters|8world|zaobao|dollarsandsense", re.I)
SG = re.compile(r"singapore|\bsg\b|hdb|\bbto\b|\bura\b|\bcpf\b|\babsd\b|executive condo|\bec\b|en bloc|punggol|tampines|bishan|toa payoh|tengah|jurong|woodlands|sengkang|bedok|clementi|queenstown|yishun|bukit", re.I)
NAMES = {"www.businesstimes.com.sg": "The Business Times", "businesstimes.com.sg": "The Business Times"}
LISTING_TITLE = re.compile(r"\| (HDB )?Block Details|for sale|for rent|\d{6}\b.*\|", re.I)


# CEA: no unit addresses or floor levels of transacted properties, so stories about one specific sale are left out
ONE_SALE = re.compile(r"\b(?:blk|block)\s*\d+|#\d+-\d+|\b(?:high|low|mid|top|ground)[- ]floor\b|\b\d+(?:st|nd|rd|th)[- ](?:storey|floor)\b|\bpenthouse\b.*\bsold\b", re.I)

def wanted(it):
    text = it["title"] + " " + it.get("desc", "")
    return (GOOD_SOURCES.search(it["source"]) and SG.search(text) and TOPIC.search(text)
            and not LISTING_TITLE.search(it["title"]) and not ONE_SALE.search(text))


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
        "names or rules that aren't there. Never mention a block number, unit number or floor level of a flat or home that was sold. If they don't give enough to summarise accurately, reply with exactly SKIP.\n\n"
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
    for i in data["items"]:
        i["source"] = NAMES.get(i["source"], i["source"])
    items = [i for i in data["items"] if wanted(i)]  # re-apply the current filters to older drafts
    seen = {key(i["title"]) for i in data["items"]}
    try:  # don't collect stories again once they're published
        with open(os.path.join(os.path.dirname(DRAFTS), "published.json"), encoding="utf-8") as f:
            seen |= {key(p["title"]) for p in json.load(f)}
    except (FileNotFoundError, ValueError):
        pass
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
            it["source"] = NAMES.get(it["source"], it["source"])
            if k in seen or it["ts"] < cutoff or not wanted(it):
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
