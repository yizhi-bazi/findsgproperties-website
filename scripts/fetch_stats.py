"""Fetch website visitor numbers for the team page.

Reads Google Analytics (GA4 Data API) and Google Search Console with a read-only
service account. The key comes from the GOOGLE_SA_JSON secret. The result goes to
$STATS_PATH (outside the published folder in CI; data/stats.json locally, git-ignored).
The numbers are only ever shown inside the encrypted team page.
"""
import json, os, sys, datetime as dt
from urllib.parse import quote

OUT = os.environ.get("STATS_PATH") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "stats.json")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
from data import SITE as S  # noqa: E402

key = os.environ.get("GOOGLE_SA_JSON", "").strip()
if not key:
    print("GOOGLE_SA_JSON not set; skipping stats")
    sys.exit(0)

from google.oauth2 import service_account  # noqa: E402
from google.auth.transport.requests import AuthorizedSession  # noqa: E402

creds = service_account.Credentials.from_service_account_info(json.loads(key), scopes=[
    "https://www.googleapis.com/auth/analytics.readonly",
    "https://www.googleapis.com/auth/webmasters.readonly",
])
http = AuthorizedSession(creds)
out = {"updated": dt.datetime.now(dt.timezone(dt.timedelta(hours=8))).strftime("%d %b %Y, %I:%M %p").lstrip("0"), "errors": []}

# ---------------- Google Analytics
prop = str(os.environ.get("GA_PROPERTY_ID") or S.get("ga_property") or "").strip()
def ga(body):
    r = http.post(f"https://analyticsdata.googleapis.com/v1beta/properties/{prop}:runReport", json=body, timeout=60)
    r.raise_for_status()
    j = r.json()
    rows = []
    for row in j.get("rows", []):
        rows.append([d["value"] for d in row.get("dimensionValues", [])] + [float(m["value"]) for m in row.get("metricValues", [])])
    return rows

if prop:
    try:
        ga_out = {}
        # totals: yesterday, today, last 7 and 30 days
        rng = [("today", "today", "today"), ("yesterday", "yesterday", "yesterday"), ("d7", "7daysAgo", "today"), ("d30", "30daysAgo", "today")]
        tot = {}
        for name, a, b in rng:
            r = ga({"dateRanges": [{"startDate": a, "endDate": b}], "metrics": [{"name": "activeUsers"}, {"name": "screenPageViews"}, {"name": "sessions"}]})
            tot[name] = {"visitors": int(r[0][0]) if r else 0, "views": int(r[0][1]) if r else 0, "sessions": int(r[0][2]) if r else 0}
        ga_out["totals"] = tot
        daily = ga({"dateRanges": [{"startDate": "29daysAgo", "endDate": "today"}], "dimensions": [{"name": "date"}],
                    "metrics": [{"name": "activeUsers"}, {"name": "screenPageViews"}], "orderBys": [{"dimension": {"dimensionName": "date"}}]})
        have = {r[0]: r for r in daily}
        today = dt.date.today()
        ga_out["daily"] = []
        for i in range(29, -1, -1):
            d = today - dt.timedelta(days=i); k = d.strftime("%Y%m%d")
            r = have.get(k)
            ga_out["daily"].append({"date": d.isoformat(), "visitors": int(r[1]) if r else 0, "views": int(r[2]) if r else 0})
        last30 = [{"startDate": "30daysAgo", "endDate": "today"}]
        def top(dim, metric="activeUsers", n=10, extra=None):
            body = {"dateRanges": last30, "dimensions": [{"name": dim}], "metrics": [{"name": metric}] + (extra or []),
                    "orderBys": [{"metric": {"metricName": metric}, "desc": True}], "limit": n}
            return ga(body)
        ga_out["pages"] = [{"page": r[0], "views": int(r[1]), "visitors": int(r[2])} for r in top("pagePath", "screenPageViews", 12, [{"name": "activeUsers"}])]
        ga_out["sources"] = [{"name": r[0], "visitors": int(r[1])} for r in top("sessionDefaultChannelGroup", "activeUsers", 8)]
        ga_out["referrers"] = [{"name": r[0], "visitors": int(r[1])} for r in top("sessionSource", "activeUsers", 8)]
        ga_out["devices"] = [{"name": r[0], "visitors": int(r[1])} for r in top("deviceCategory", "activeUsers", 4)]
        ga_out["places"] = [{"name": f"{r[0]}" if r[0] != "(not set)" else "Unknown", "visitors": int(r[1])} for r in top("city", "activeUsers", 8)]
        ev = ga({"dateRanges": [{"startDate": "6daysAgo", "endDate": "today"}, {"startDate": "29daysAgo", "endDate": "today"}],
                 "dimensions": [{"name": "eventName"}], "metrics": [{"name": "eventCount"}],
                 "dimensionFilter": {"filter": {"fieldName": "eventName", "inListFilter": {"values": ["whatsapp_click", "whatsapp_form"]}}}})
        evs = {}
        for r in ev:  # with two date ranges GA adds a dateRange dimension
            name, rngname, cnt = r[0], r[1], int(r[2])
            evs.setdefault(name, {})["d7" if rngname == "date_range_0" else "d30"] = cnt
        ga_out["events"] = evs
        ev_pages = ga({"dateRanges": last30, "dimensions": [{"name": "pagePath"}], "metrics": [{"name": "eventCount"}],
                       "dimensionFilter": {"filter": {"fieldName": "eventName", "inListFilter": {"values": ["whatsapp_click", "whatsapp_form"]}}},
                       "orderBys": [{"metric": {"metricName": "eventCount"}, "desc": True}], "limit": 8})
        ga_out["wa_pages"] = [{"page": r[0], "clicks": int(r[1])} for r in ev_pages]
        out["ga"] = ga_out
        print("GA ok:", tot["d30"])
    except Exception as ex:  # keep the nightly build going
        out["errors"].append(f"Google Analytics: {ex}"[:300]); print("GA failed:", ex)
else:
    out["errors"].append("Google Analytics: no property ID set yet")

# ---------------- Search Console
try:
    sites = [s["siteUrl"] for s in http.get("https://www.googleapis.com/webmasters/v3/sites", timeout=60).json().get("siteEntry", [])]
    site = next((s for s in sites if "findsgproperties.com" in s), None)
    if not site:
        raise RuntimeError("the robot account can't see findsgproperties.com yet (add it as a user in Search Console)")
    end = dt.date.today() - dt.timedelta(days=2)  # Search Console lags about 2 days
    start = end - dt.timedelta(days=27)
    def sc(body):
        r = http.post(f"https://www.googleapis.com/webmasters/v3/sites/{quote(site, safe='')}/searchAnalytics/query",
                      json={"startDate": start.isoformat(), "endDate": end.isoformat(), **body}, timeout=60)
        r.raise_for_status()
        return r.json().get("rows", [])
    t = sc({})
    t = t[0] if t else {"clicks": 0, "impressions": 0, "ctr": 0, "position": 0}
    sc_out = {"from": start.strftime("%d %b"), "to": end.strftime("%d %b %Y"),
              "clicks": int(t["clicks"]), "impressions": int(t["impressions"]), "ctr": t["ctr"], "position": t["position"]}
    sc_out["daily"] = [{"date": r["keys"][0], "clicks": int(r["clicks"]), "impressions": int(r["impressions"])} for r in sc({"dimensions": ["date"]})]
    sc_out["queries"] = [{"q": r["keys"][0], "clicks": int(r["clicks"]), "impressions": int(r["impressions"]), "position": r["position"]}
                         for r in sc({"dimensions": ["query"], "rowLimit": 15})]
    sc_out["pages"] = [{"page": r["keys"][0].replace("https://findsgproperties.com", "") or "/", "clicks": int(r["clicks"]), "impressions": int(r["impressions"])}
                       for r in sc({"dimensions": ["page"], "rowLimit": 10})]
    out["sc"] = sc_out
    print("Search Console ok:", sc_out["clicks"], "clicks")
except Exception as ex:
    out["errors"].append(f"Search Console: {ex}"[:300]); print("Search Console failed:", ex)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w") as f:
    json.dump(out, f)
print("wrote", OUT)
