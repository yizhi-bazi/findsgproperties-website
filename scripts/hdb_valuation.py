"""Estimated value model for HDB resale flats (runs nightly after the HDB update).

Method (a sales-comparison model, the same idea valuers and automated tools use):
  log(price) = flat-type base + town + month (market index) + size + storey + remaining lease
               + flat model + block premium (from that block's own sales) + town's recent drift
Fitted separately for each flat type on the last 36 months of resales. Before the final fit we
back-test: fit on the 36 months before the latest 3, predict those 3 months' real sales, and publish
the error, so the page can say honestly how close the estimates usually are.

Writes data/hdb/val/model.json (coefficients, market index, accuracy) and
data/hdb/val/<town>.json (town premium, recent drift, block premiums, recent comparable sales).
"""
import math
from collections import Counter, defaultdict

import numpy as np

FTS = ["2 ROOM", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE"]
KNOTS = [50, 60, 70, 80, 90]          # remaining-lease hinge points (years)
TRAIN_MONTHS = 36
TEST_MONTHS = 3
BLOCK_K = 6        # shrinkage: a block needs ~6 sales before its own premium counts in full
STREET_K = 15      # shrinkage for a street's premium over the town (blocks with few sales lean on their street)
DRIFT_K = 40       # shrinkage for a town's recent drift
DRIFT_MONTHS = 6
COMPS_MONTHS = 24
CURRENT_FROM = "2017-01"   # nightly fetch from the current HDB dataset (Jan 2017 onwards)
HIST_FROM = "2007-01"      # older years come from the cached summary (data/hdb/val/hist.json)
RIDGE = 1e-3


def month_list(latest, n):
    y, m = int(latest[:4]), int(latest[5:7])
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return sorted(out)


def storey_mid(s):
    try:
        a, b = s.upper().split(" TO ")
        return (int(a) + int(b)) / 2
    except Exception:
        return None


def remaining_lease(lcd, month):
    return 99 - (int(month[:4]) + (int(month[5:7]) - 0.5) / 12 - int(lcd))


def clean(records):
    rows = []
    for r in records:
        try:
            ft = r["flat_type"].upper()
            if ft not in FTS:
                continue
            s = storey_mid(r["storey_range"])
            a = float(r["floor_area_sqm"])
            p = float(r["resale_price"])
            lcd = int(r["lease_commence_date"])
            if s is None or a <= 20 or p <= 50000:
                continue
            rows.append({"month": r["month"], "town": r["town"], "ft": ft, "block": r["block"].upper().strip(),
                         "street": r["street_name"].upper().strip(), "storey": r["storey_range"], "s": s, "area": a,
                         "model": r["flat_model"].strip().title(), "lcd": lcd, "price": p})
        except (KeyError, ValueError, TypeError, AttributeError):
            continue
    return rows


def features(row, rem):
    s = row["s"] / 10.0
    x = [math.log(row["area"]), s, s * s, rem / 10.0] + [max(0.0, rem - k) / 10.0 for k in KNOTS]
    return x


NUM = ["log_area", "storey", "storey_sq", "lease"] + [f"lease_over_{k}" for k in KNOTS]


def fit_ft(rows, months):
    """Least squares with town, month and flat-model dummies. Returns a dict model."""
    towns = sorted({r["town"] for r in rows})
    mc = Counter(r["model"] for r in rows)
    models = sorted(m for m, c in mc.items() if c >= 30)
    base_model = mc.most_common(1)[0][0]
    models = [m for m in models if m != base_model]
    base_town, base_month = towns[0], months[0]
    cols = NUM + [f"t:{t}" for t in towns[1:]] + [f"m:{m}" for m in months[1:]] + [f"f:{m}" for m in models]
    idx = {c: i for i, c in enumerate(cols)}
    X = np.zeros((len(rows), len(cols) + 1))
    y = np.zeros(len(rows))
    for i, r in enumerate(rows):
        X[i, 0] = 1.0
        for j, v in enumerate(features(r, remaining_lease(r["lcd"], r["month"]))):
            X[i, 1 + j] = v
        if r["town"] != base_town:
            X[i, 1 + idx["t:" + r["town"]]] = 1
        if r["month"] != base_month and "m:" + r["month"] in idx:
            X[i, 1 + idx["m:" + r["month"]]] = 1
        if "f:" + r["model"] in idx:
            X[i, 1 + idx["f:" + r["model"]]] = 1
        y[i] = math.log(r["price"])
    A = X.T @ X + RIDGE * np.eye(X.shape[1])
    A[0, 0] -= RIDGE
    beta = np.linalg.solve(A, X.T @ y)
    resid = y - X @ beta
    coef = dict(zip(["intercept"] + cols, beta.tolist()))
    month_eff = {base_month: 0.0}
    month_eff.update({m: coef.get("m:" + m, 0.0) for m in months[1:]})
    # monthly counts, to make the "now" level a count-weighted average of the last 3 months
    cnt = Counter(r["month"] for r in rows)
    last3 = months[-3:]
    w = [cnt[m] for m in last3]
    level = sum(month_eff[m] * c for m, c in zip(last3, w)) / max(1, sum(w))
    # market momentum: slope of the monthly index over the last 12 months (per month), damped by half
    last12 = months[-12:]
    xs = list(range(len(last12))); ys = [month_eff[m] for m in last12]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    slope = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / max(1e-9, sum((a - mx) ** 2 for a in xs))
    slope *= 0.5
    return {
        "intercept": coef["intercept"],
        "num": [coef[c] for c in NUM],
        "town": {t: (coef.get("t:" + t, 0.0)) for t in towns},
        "model": {m: coef.get("f:" + m, 0.0) for m in models},
        "base_model": base_model,
        "month": month_eff,
        "level": level,
        "slope": slope,
        "n": len(rows),
    }, resid


def predict_log(m, row, rem, block_eff=0.0, drift=0.0, level=None):
    x = features(row, rem)
    v = m["intercept"] + sum(b * xi for b, xi in zip(m["num"], x))
    v += m["town"].get(row["town"], 0.0) + m["model"].get(row["model"], 0.0)
    v += m["level"] if level is None else level
    return v + block_eff + drift


def block_and_drift(rows_by_ft, models, resid_by_ft, months):
    """Block premium = shrunk mean residual of that block's sales (all flat types).
    Town drift = shrunk mean residual (after block premium) over the last few months, per flat type."""
    acc, sacc = defaultdict(list), defaultdict(list)
    for ft, rows in rows_by_ft.items():
        for r, e in zip(rows, resid_by_ft[ft]):
            acc[(r["town"], r["block"], r["street"])].append(e)
            sacc[(r["town"], r["street"])].append(e)
    street = {k: sum(v) / (len(v) + STREET_K) for k, v in sacc.items()}
    # block premium = street premium + the block's own difference from its street (each shrunk towards zero)
    blocks = {}
    for k, v in acc.items():
        s0 = street[(k[0], k[2])]
        blocks[k] = (s0 + sum(e - s0 for e in v) / (len(v) + BLOCK_K), len(v))
    recent = set(months[-DRIFT_MONTHS:])
    dacc = defaultdict(list)
    for ft, rows in rows_by_ft.items():
        for r, e in zip(rows, resid_by_ft[ft]):
            if r["month"] in recent:
                dacc[(r["town"], ft)].append(e - blocks[(r["town"], r["block"], r["street"])][0])
    drift = {k: sum(v) / (len(v) + DRIFT_K) for k, v in dacc.items()}
    return blocks, drift


def fit_all(rows, months):
    by_ft = defaultdict(list)
    for r in rows:
        if r["month"] in months:
            by_ft[r["ft"]].append(r)
    models, resid = {}, {}
    for ft in FTS:
        if len(by_ft[ft]) >= 200:
            models[ft], resid[ft] = fit_ft(by_ft[ft], months)
        else:
            by_ft.pop(ft, None)
    blocks, drift = block_and_drift(by_ft, models, resid, months)
    return models, blocks, drift, by_ft


def backtest(rows, latest):
    allm = month_list(latest, TRAIN_MONTHS + TEST_MONTHS)
    train_m, test_m = allm[:TRAIN_MONTHS], set(allm[TRAIN_MONTHS:])
    models, blocks, drift, _ = fit_all(rows, train_m)
    errs = defaultdict(list)
    as_of = train_m[-1]
    for r in rows:
        if r["month"] not in test_m or r["ft"] not in models:
            continue
        m = models[r["ft"]]
        if r["town"] not in m["town"]:
            continue
        be = blocks.get((r["town"], r["block"], r["street"]), (0.0, 0))[0]
        dr = drift.get((r["town"], r["ft"]), 0.0)
        # value "as of" the last training month, as if valuing before the sale happened
        ahead = 1 + sorted(test_m).index(r["month"]) + 1   # level is centred ~1 month before the last train month
        est = math.exp(predict_log(m, r, remaining_lease(r["lcd"], as_of), be, dr, level=m["level"] + m["slope"] * ahead))
        errs[r["ft"]].append(est / r["price"] - 1)
    def stats(e):
        a = sorted(abs(x) for x in e)
        if not a:
            return None
        q = lambda p: a[min(len(a) - 1, int(p * len(a)))]
        return {"n": len(a), "median_abs_pct": round(q(0.5) * 100, 1), "p80_abs_pct": round(q(0.8) * 100, 1),
                "within_5_pct": round(sum(x <= 0.05 for x in a) / len(a) * 100, 1),
                "within_10_pct": round(sum(x <= 0.10 for x in a) / len(a) * 100, 1),
                "bias_pct": round(sorted(e)[len(e) // 2] * 100, 1)}
    out = {ft: stats(e) for ft, e in errs.items()}
    out["ALL"] = stats([x for e in errs.values() for x in e])
    out["tested_months"] = sorted(test_m)
    return out


# ---------------------------------------------------------------- chart aggregates (monthly trend + yearly groups)
def _med(a):
    a = sorted(a)
    return a[len(a) // 2] if a else None


def _decade(lcd):
    return f"{(int(lcd) // 10) * 10}s"


def aggregate(rows, trend_months):
    """Monthly medians per town and flat type, and yearly medians per town/flat type for the whole town,
    each completion decade and each street, plus Singapore-wide groups. Rows outside trend_months are ignored."""
    tm_set = set(trend_months)
    years = sorted({int(m[:4]) for m in trend_months})
    def stat(rs):
        return [len(rs), round(_med([r["price"] for r in rs])), round(_med([r["price"] / (r["area"] * 10.7639) for r in rs]))]
    def yearly(rs):
        by = defaultdict(list)
        for r in rs:
            by[int(r["month"][:4])].append(r)
        return [stat(by[y]) if by.get(y) else [0, None, None] for y in years]
    def groups(trs, with_street):
        g = defaultdict(lambda: defaultdict(list))
        for r in trs:
            g[r["ft"]]["all"].append(r)
            g[r["ft"]]["dec:" + _decade(r["lcd"])].append(r)
            if with_street:
                g[r["ft"]]["st:" + r["street"]].append(r)
        out = {}
        for ft, kk in g.items():
            o = {"all": yearly(kk["all"]), "dec": {}}
            if with_street:
                o["street"] = {}
            for key, rs in kk.items():
                if key.startswith("dec:"):
                    o["dec"][key[4:]] = yearly(rs)
                elif key.startswith("st:"):
                    o["street"][key[3:]] = yearly(rs)
            out[ft] = o
        return out
    rows = [r for r in rows if r["month"] in tm_set]
    by_town = defaultdict(list)
    for r in rows:
        by_town[r["town"]].append(r)
    towns = {}
    for town, trs in by_town.items():
        mm = defaultdict(lambda: defaultdict(list))
        for r in trs:
            mm[r["ft"]][r["month"]].append(r); mm["ALL"][r["month"]].append(r)
        trend = {f: [stat(d[m]) if d.get(m) else [0, None, None] for m in trend_months] for f, d in mm.items()}
        towns[town] = {"trend": trend, "groups": groups(trs, True)}
    return {"months": list(trend_months), "years": years, "towns": towns, "sg": groups(rows, False)}


def merge_hist(old, cur):
    """Put older aggregates (whole years before cur) in front of the current ones."""
    om = [m for m in old["months"] if m < cur["months"][0]]
    oy = [y for y in old["years"] if y < cur["years"][0]]
    ki, kj = len(om), len(oy)
    zm, zy = [[0, None, None]] * ki, [[0, None, None]] * kj
    def cat_years(o_arr, c_arr):
        return (o_arr[:kj] if o_arr else zy) + (c_arr if c_arr is not None else [[0, None, None]] * len(cur["years"]))
    def cat_groups(og, cg, with_street):
        out = {}
        for ft in set(og) | set(cg):
            o, c = og.get(ft, {}), cg.get(ft, {})
            g = {"all": cat_years(o.get("all"), c.get("all")), "dec": {}}
            for d in set(o.get("dec", {})) | set(c.get("dec", {})):
                g["dec"][d] = cat_years(o.get("dec", {}).get(d), c.get("dec", {}).get(d))
            if with_street:
                g["street"] = {}
                for st_ in set(o.get("street", {})) | set(c.get("street", {})):
                    g["street"][st_] = cat_years(o.get("street", {}).get(st_), c.get("street", {}).get(st_))
            out[ft] = g
        return out
    towns = {}
    for town in set(old["towns"]) | set(cur["towns"]):
        o, c = old["towns"].get(town, {}), cur["towns"].get(town, {})
        tr = {}
        for f in set(o.get("trend", {})) | set(c.get("trend", {})):
            tr[f] = (o.get("trend", {}).get(f, zm)[:ki] if f in o.get("trend", {}) else zm) + c.get("trend", {}).get(f, [[0, None, None]] * len(cur["months"]))
        towns[town] = {"trend": tr, "groups": cat_groups(o.get("groups", {}), c.get("groups", {}), True)}
    return {"months": om + cur["months"], "years": oy + cur["years"], "towns": towns,
            "sg": cat_groups(old.get("sg", {}), cur["sg"], False)}


def build(records, write, log, town_key, hist=None):
    rows = clean(records)
    if not rows:
        log("HDB valuation: no rows")
        return
    latest = max(r["month"] for r in rows)
    acc = backtest(rows, latest)
    log(f"HDB valuation back-test on {acc['tested_months']}: {acc['ALL']}")
    months = month_list(latest, TRAIN_MONTHS)
    models, blocks, drift, by_ft = fit_all(rows, months)
    write("hdb/val/model.json", {
        "asof": latest, "months": months, "knots": KNOTS, "features": NUM,
        "fts": {ft: {k: m[k] for k in ("intercept", "num", "model", "base_model", "month", "level", "slope", "n")} for ft, m in models.items()},
        "accuracy": acc,
    })
    comp_months = set(month_list(latest, COMPS_MONTHS))
    by_town = defaultdict(list)
    for r in rows:
        by_town[r["town"]].append(r)
    first = min(r["month"] for r in rows)
    n_months = (int(latest[:4]) - int(first[:4])) * 12 + int(latest[5:7]) - int(first[5:7]) + 1
    trend_months = month_list(latest, max(n_months, 1))
    cur = aggregate(rows, trend_months)
    if hist and hist.get("months"):
        cur = merge_hist(hist, cur)
    trend_months, years = cur["months"], cur["years"]
    write("hdb/val/SG.json", {"asof": latest, "years": years, "fields": ["sales", "median_price", "median_psf"],
                              "groups": cur["sg"]})
    for town, trs in by_town.items():
        info = defaultdict(lambda: {"lcd": Counter(), "ft": defaultdict(lambda: {"area": [], "model": Counter(), "storeys": Counter()})})
        for r in trs:
            b = info[(r["block"], r["street"])]
            b["lcd"][r["lcd"]] += 1
            f = b["ft"][r["ft"]]
            f["area"].append(r["area"]); f["model"][r["model"]] += 1; f["storeys"][r["storey"]] += 1
        blk = {}
        for (bk, st), b in info.items():
            eff, n = blocks.get((town, bk, st), (0.0, 0))
            blk[f"{bk}|{st}"] = {"eff": round(eff, 4), "n": n, "lcd": b["lcd"].most_common(1)[0][0],
                                 "ft": {ft: {"area": sorted(v["area"])[len(v["area"]) // 2], "model": v["model"].most_common(1)[0][0],
                                             "storeys": sorted(v["storeys"])} for ft, v in b["ft"].items()}}
        # CEA: floor levels of transacted flats are not published, so the storey is left blank
        comps = sorted(([r["month"], r["block"], r["street"], r["ft"], "", r["area"], r["model"], r["lcd"], int(r["price"])]
                        for r in trs if r["month"] in comp_months), key=lambda x: x[0], reverse=True)
        write(f"hdb/val/{town_key(town)}.json", {
            "town": town, "asof": latest,
            "town_eff": {ft: round(m["town"].get(town, 0.0), 4) for ft, m in models.items() if town in m["town"]},
            "drift": {ft: round(drift.get((town, ft), 0.0), 4) for ft in models},
            "blocks": blk,
            "trend_months": trend_months,
            "trend_fields": ["sales", "median_price", "median_psf"],
            "trend": cur["towns"].get(town, {}).get("trend", {}),
            "years": years,
            "groups": cur["towns"].get(town, {}).get("groups", {}),
            "comp_fields": ["month", "block", "street", "flat_type", "-", "area_sqm", "flat_model", "lease_start", "price"],
            "comps": comps,
        })
    log(f"HDB valuation: wrote model and {len(by_town)} town files (as of {latest})")
