"""
Nightly data update for FindSGProperties.com (runs in GitHub Actions).

HDB  - resale prices from data.gov.sg (no key needed).
       First run downloads everything since 1990 (~15 min); later runs refresh
       only the last few months, which is where new sales are added.
URA  - private residential transactions (last 5 years) from the URA Data
       Service. Needs the URA_ACCESS_KEY secret. If URA can't be reached, the
       previous files are kept and the website falls back to the live feed.

Output (all JSON, read directly by the website):
  data/hdb/<TOWN>.json        monthly sales count + average price, per flat type
  data/ura/d/<DD|ALL>.json    monthly count, median price, median psf per filter combo
  data/ura/t/<DD|ALL>.json    transaction lists (ALL = latest 3,000)
  data/ura/projects.json      project name -> district
  data/meta.json              when each source was last updated
"""
import json, os, sys, time, statistics, datetime, urllib.request, urllib.parse, urllib.error
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(ROOT, "data")
UA = "Mozilla/5.0 (FindSGProperties data updater; +https://findsgproperties.com)"
SQM = 10.7639

HDB_DATASETS = [  # verified resource IDs (1990 to now)
    "d_ebc5ab87086db484f88045b47411ebc5",  # 1990-1999
    "d_43f493c6c50d54243cc1eab0df142d6a",  # 2000-Feb 2012
    "d_2d5ff9ea31397b66239f245f57751537",  # Mar 2012-2014
    "d_ea9ed51da2787afaf8e51f827c304208",  # 2015-2016
    "d_8b84c4ee58e3cfc0ece0d773c8ca6abc",  # 2017 onwards
]
HDB_LATEST = HDB_DATASETS[-1]
REFRESH_MONTHS = 6


def log(*a):
    print(*a, flush=True)


def get_json(url, headers=None, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
            try:
                text = raw.decode("utf-8")
            except UnicodeDecodeError:  # URA occasionally sends accented names in Windows-1252
                text = raw.decode("cp1252", errors="replace")
            return json.loads(text)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                wait = 2 ** (i + 1)
                log(f"  HTTP {e.code}, waiting {wait}s")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, TimeoutError) as e:
            log(f"  network error {e}, retrying")
            time.sleep(2 ** (i + 1))
    raise RuntimeError(f"giving up on {url}")


def write(path, obj):
    path = os.path.join(DATA, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)


def read(path, default=None):
    try:
        with open(os.path.join(DATA, path), encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def month_list(start, end):
    y, m = map(int, start.split("-"))
    ey, em = map(int, end.split("-"))
    out = []
    while (y, m) <= (ey, em):
        out.append(f"{y}-{m:02d}")
        m += 1
        if m > 12:
            m, y = 1, y + 1
    return out


def this_month():
    t = datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=8)  # Singapore time
    return f"{t.year}-{t.month:02d}"


def months_ago(n):
    y, m = map(int, this_month().split("-"))
    m -= n
    while m <= 0:
        m += 12
        y -= 1
    return f"{y}-{m:02d}"


def town_key(t):
    return t.replace("/", "-").replace(" ", "_")


# --------------------------------------------------------------------------- HDB
def dgs_fetch(resource, filters=None):
    base = f"https://data.gov.sg/api/action/datastore_search?resource_id={resource}&limit=5000"
    if filters:
        base += "&filters=" + urllib.parse.quote(json.dumps(filters))
    out, offset, total = [], 0, None
    while total is None or offset < total:
        j = get_json(f"{base}&offset={offset}")
        if not j.get("success"):
            raise RuntimeError(f"data.gov.sg error: {str(j)[:200]}")
        res = j["result"]
        total = res["total"]
        out.extend(res["records"])
        offset += 5000
        if not res["records"]:
            break
        time.sleep(0.4)  # stay under data.gov.sg rate limits
    return out


BAND = 50000          # price bands of S$50,000
BAND_MAX = 40         # band 40 = S$2,000,000 and above
BAND_FROM = 2015      # price-band history starts in 2015


def band_of(price):
    return min(int(price // BAND), BAND_MAX)


def update_bands(records, refresh):
    """Sales counts by S$50k price band: per town, flat type and month (sparse).
    data/hdb/bands/<town>.json = {"band": 50000, "max": 40, "months": {month: {flat_type: {band: n}}}}
    A first run (no bands/ALL.json yet) downloads 2015 onwards; later runs redo only the refresh months."""
    first = read("hdb/bands/ALL.json") is None
    if first:
        log("HDB bands: first run, downloading 2015 onwards")
        records = []
        for rid in HDB_DATASETS[-2:]:
            part = dgs_fetch(rid)
            log(f"  {rid}: {len(part):,} records")
            records.extend(part)
        refresh = None
    counts = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(int))))  # town -> month -> ft -> band
    for r in records:
        try:
            price = float(r["resale_price"])
        except (KeyError, ValueError, TypeError):
            continue
        m = r.get("month", "")
        if m[:4] < str(BAND_FROM):
            continue
        ft = r["flat_type"].replace("MULTI GENERATION", "MULTI-GENERATION")
        b = str(band_of(price))
        for t in (r["town"], "ALL"):
            for f in (ft, "ALL"):
                counts[t][m][f][b] += 1
    towns = sorted(set(counts) | set((read("hdb/index.json") or {}).get("towns", [])) | {"ALL"})
    for town in towns:
        key = town_key(town)
        old = None if first else read(f"hdb/bands/{key}.json")
        months = {}
        if old:
            months = {m: v for m, v in old["months"].items() if refresh is None or m not in refresh}
        for m, fts in counts.get(town, {}).items():
            months[m] = {f: dict(sorted(bs.items(), key=lambda x: int(x[0]))) for f, bs in sorted(fts.items())}
        if months:
            write(f"hdb/bands/{key}.json", {"town": town, "band": BAND, "max": BAND_MAX, "months": dict(sorted(months.items()))})
    log(f"HDB bands: wrote {len(towns)} town files")


def update_hdb():
    existing = read("hdb/ALL.json")
    if existing:
        refresh = month_list(months_ago(REFRESH_MONTHS), this_month())
        log(f"HDB: refreshing {refresh[0]} to {refresh[-1]}")
        records = dgs_fetch(HDB_LATEST, {"month": refresh})
    else:
        log("HDB: first run, downloading full history since 1990")
        records, refresh = [], None
        for rid in HDB_DATASETS:
            part = dgs_fetch(rid)
            log(f"  {rid}: {len(part):,} records")
            records.extend(part)
    log(f"HDB: {len(records):,} records fetched")

    # sums[town][flat_type][month] = [count, total price]
    sums = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: [0, 0.0])))
    for r in records:
        try:
            price = float(r["resale_price"])
        except (KeyError, ValueError, TypeError):
            continue
        town, ft, m = r["town"], r["flat_type"].replace("MULTI GENERATION", "MULTI-GENERATION"), r["month"]
        for t in (town, "ALL"):
            for f in (ft, "ALL"):
                s = sums[t][f][m]
                s[0] += 1
                s[1] += price

    towns = sorted(set(sums) | set((read("hdb/index.json") or {}).get("towns", [])) | {"ALL"})
    for town in towns:
        key = town_key(town)
        old = read(f"hdb/{key}.json") if existing else None
        series = defaultdict(dict)
        if old:  # keep stored months outside the refresh window
            for ft, rows in old["series"].items():
                for m, (n, avg) in zip(old["months"], rows):
                    if n and (refresh is None or m not in refresh):
                        series[ft][m] = [n, avg]
        for ft, months in sums.get(town, {}).items():
            for m, (n, total) in months.items():
                series[ft][m] = [n, round(total / n)]
        all_months = sorted({m for s in series.values() for m in s})
        if not all_months:
            continue
        months = month_list(all_months[0], all_months[-1])
        write(f"hdb/{key}.json", {
            "town": town, "months": months,
            "series": {ft: [s.get(m, [0, 0]) for m in months] for ft, s in sorted(series.items())},
        })
    write("hdb/index.json", {"towns": [t for t in towns if t != "ALL"]})
    # street names per town, for the "search your block" box (kept and added to each night)
    streets = defaultdict(set)
    for t, lst in (read("hdb/streets.json") or {}).items():
        streets[t].update(lst)
    for r in records:
        if r.get("town") and r.get("street_name"):
            streets[r["town"]].add(r["street_name"])
    write("hdb/streets.json", {t: sorted(v) for t, v in sorted(streets.items())})
    log(f"HDB: wrote {len(towns)} town files")
    try:
        update_bands(records, refresh)
    except Exception as e:  # price bands are extra; never block the main update
        log(f"HDB bands: failed ({e})")
    try:
        update_valuation()
    except Exception as e:  # the estimator is extra; never block the main update
        log(f"HDB valuation: failed ({e})")


HDB_OLD = [  # older HDB resale datasets on data.gov.sg (same columns; before Mar 2012 the month is the approval date)
    ("2000-01", "2012-02", "d_43f493c6c50d54243cc1eab0df142d6a"),
    ("2012-03", "2014-12", "d_2d5ff9ea31397b66239f245f57751537"),
    ("2015-01", "2016-12", "d_ea9ed51da2787afaf8e51f827c304208"),
]


def months_between(a, b):
    out, y, m = [], int(a[:4]), int(a[5:7])
    while f"{y:04d}-{m:02d}" <= b:
        out.append(f"{y:04d}-{m:02d}")
        m += 1
        if m > 12:
            y, m = y + 1, 1
    return out


def hdb_history(hv):
    """Chart summaries for years before 2017. These never change, so they're built once and kept."""
    hist = read("hdb/val/hist.json")
    if hist and hist.get("months") and hist["months"][0] <= hv.HIST_FROM:
        return hist
    months = months_between(hv.HIST_FROM, "2016-12")
    records = []
    for lo, hi, res in HDB_OLD:
        want = [m for m in months if lo <= m <= hi]
        for i in range(0, len(want), 6):
            records.extend(dgs_fetch(res, {"month": want[i:i + 6]}))
    rows = hv.clean(records)
    log(f"HDB valuation: built history summary from {len(rows):,} older resales ({months[0]} to {months[-1]})")
    hist = hv.aggregate(rows, months)
    write("hdb/val/hist.json", hist)
    return hist


def update_valuation():
    """Fit the HDB estimated-value model on the last 39 months of resales (see hdb_valuation.py),
    and write chart data from Jan 2017 (plus the cached summary for the years before)."""
    import hdb_valuation as hv
    latest = (read("hdb/ALL.json") or {}).get("months", [""])[-1]
    if not latest:
        return
    months = months_between(min(hv.CURRENT_FROM, hv.month_list(latest, hv.TRAIN_MONTHS + hv.TEST_MONTHS)[0]), latest)
    records = []
    for i in range(0, len(months), 6):
        part = dgs_fetch(HDB_LATEST, {"month": months[i:i + 6]})
        records.extend(part)
    log(f"HDB valuation: {len(records):,} records for {months[0]} to {months[-1]}")
    try:
        hist = hdb_history(hv)
    except Exception as ex:  # charts just start at 2017 if the older data can't be fetched
        log(f"HDB valuation: history summary skipped ({ex})")
        hist = None
    hv.build(records, write, log, town_key, hist)


# --------------------------------------------------------------------------- URA
URA_BASE = "https://eservice.ura.gov.sg/uraDataService"


def contract_month(mmyy):
    mm, yy = mmyy[:2], mmyy[2:]
    return f"20{yy}-{mm}"


def fetch_ura():
    key = os.environ.get("URA_ACCESS_KEY", "").strip()
    if not key:
        raise RuntimeError("URA_ACCESS_KEY secret is not set")
    tok = get_json(f"{URA_BASE}/insertNewToken/v1", {"AccessKey": key})
    token = tok.get("Result")
    if not token:
        raise RuntimeError(f"URA token request failed: {str(tok)[:200]}")
    rows = []
    for batch in (1, 2, 3, 4):
        j = get_json(f"{URA_BASE}/invokeUraDS/v1?service=PMI_Resi_Transaction&batch={batch}", {"AccessKey": key, "Token": token})
        if j.get("Status") != "Success":
            raise RuntimeError(f"URA batch {batch} failed: {str(j)[:200]}")
        for p in j.get("Result", []):
            for t in p.get("transaction", []):
                try:
                    area, price = float(t["area"]), float(t["price"])
                except (KeyError, ValueError):
                    continue
                rows.append([
                    contract_month(t["contractDate"]), p.get("project", ""), p.get("street", ""), p.get("marketSegment", ""),
                    t.get("propertyType", ""), t.get("typeOfSale", ""), t.get("floorRange", ""), t.get("tenure", ""),
                    area, price, int(t.get("noOfUnits") or 1), t.get("district", "").zfill(2),
                ])
        log(f"  URA batch {batch}: {len(rows):,} transactions so far")
        time.sleep(1)
    return rows


def update_ura():
    try:
        rows = fetch_ura()
    except Exception as e:  # keep yesterday's files rather than publishing nothing
        log(f"URA: skipped ({e})")
        return False
    rows.sort(key=lambda r: r[0], reverse=True)
    # row: 0 month,1 project,2 street,3 segment,4 type,5 sale,6 floor,7 tenure,8 area sqm,9 price,10 units,11 district
    agg = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))  # district -> combo -> month -> [(price, psf)]
    for r in rows:
        if r[10] != 1 or r[8] <= 0:
            continue  # leave out whole-block / multi-unit deals
        psf = r[9] / (r[8] * SQM)
        for d in (r[11], "ALL"):
            for s in (r[3], "ALL"):
                for p in (r[4], "ALL"):
                    for t in (r[5], "ALL"):
                        agg[d][f"{s}|{p}|{t}"][r[0]].append((r[9], psf))
    for d, combos in agg.items():
        months = sorted({m for c in combos.values() for m in c})
        months = month_list(months[0], months[-1])
        series = {}
        for combo, by in combos.items():
            series[combo] = [
                [len(by[m]), round(statistics.median(x[0] for x in by[m])), round(statistics.median(x[1] for x in by[m]))] if m in by else [0, 0, 0]
                for m in months
            ]
        write(f"ura/d/{d}.json", {"district": d, "months": months, "series": series})
    # CEA: floor levels of transacted homes are not published, so the floor range is blanked in public files
    rows = [r[:6] + [""] + r[7:] for r in rows]
    by_d = defaultdict(list)
    for r in rows:
        by_d[r[11]].append(r[:11])
    for d, lst in by_d.items():
        write(f"ura/t/{d}.json", {"district": d, "fields": ["month", "project", "street", "segment", "type", "sale", "floor", "tenure", "areaSqm", "price", "units"], "rows": lst})
    write("ura/t/ALL.json", {"district": "ALL", "fields": ["month", "project", "street", "segment", "type", "sale", "floor", "tenure", "areaSqm", "price", "units", "district"], "rows": rows[:3000]})
    write("ura/projects.json", {r[1]: r[11] for r in reversed(rows)})
    # executive condominiums: every EC project name, plus single-unit resale deals for the EC page
    ec = [r for r in rows if "executive" in r[4].lower()]
    write("ura/ec.json", {
        "names": sorted({r[1] for r in ec}),
        "fields": ["month", "project", "district", "floor", "sqft", "price"],
        "rows": [[r[0], r[1], r[11], "", round(r[8] * SQM), round(r[9])] for r in ec if str(r[5]) == "3" and r[10] == 1 and r[8] > 0],
    })
    log(f"URA: {len(rows):,} transactions, {len(agg) - 1} districts")
    return True


def main():
    meta = read("meta.json", {})
    now = (datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None) + datetime.timedelta(hours=8)).strftime("%Y-%m-%d %H:%M SGT")
    ok = True
    try:
        update_hdb()
        meta["hdb"] = now
    except Exception as e:
        log(f"HDB: failed ({e})")
        ok = False
    if update_ura():
        meta["ura"] = now
    write("meta.json", meta)
    log("done", meta)
    if not ok and not read("hdb/ALL.json"):
        sys.exit(1)


if __name__ == "__main__":
    main()
