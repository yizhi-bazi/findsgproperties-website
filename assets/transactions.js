/* Past transactions page: HDB resale (via our data service) and URA private residential */
(function () {
  var API = (window.FSP && window.FSP.ura || "").replace("/ura/transactions", "");
  var $ = function (s) { return document.querySelector(s); };
  var money = function (n) { return "S$" + Math.round(n).toLocaleString("en-SG"); };
  var short = function (n) { return n >= 1e6 ? "S$" + (n / 1e6).toFixed(2).replace(/\.?0+$/, "") + "M" : "S$" + Math.round(n / 1000) + "k"; };
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var title = function (s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); };
  var SQM = 10.7639;
  var INK = "#17202A", MUTED = "#5B6670", GRID = "#E6E9EB", LINE = "#C81E1E", BAR = "#6B7C8F";
  var market = "hdb", measure = "psf", charts = {};
  var DATA = (document.documentElement.getAttribute("data-root") || "") + "data/", META = {};
  function updated(k) { return META[k] ? " Data updated " + META[k] + "." : ""; }

  if (!window.Chart) { $("#tx-stats").innerHTML = '<p class="notice">The charts need an internet connection to load. Please check your connection and refresh.</p>'; return; }
  Chart.defaults.font.family = '"Hanken Grotesk", system-ui, sans-serif';
  Chart.defaults.font.size = 13;
  Chart.defaults.color = MUTED;

  function getJson(url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
  }
  function monthLabel(m) { var p = m.split("-"); return new Date(+p[0], +p[1] - 1, 1).toLocaleDateString("en-SG", { month: "short", year: "numeric" }); }
  // HDB publishes each sale's floor as a band of 3 (e.g. "07 TO 09"), never the exact floor
  function floorRange(s) { return String(s || "").replace(" TO ", " to "); }
  function cutoff(years) { var d = new Date(); d.setMonth(d.getMonth() - years * 12); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0"); }
  function qs(o) { return Object.keys(o).filter(function (k) { return o[k]; }).map(function (k) { return k + "=" + encodeURIComponent(o[k]); }).join("&"); }

  // Drop a trailing month that is clearly still being reported (under half the usual volume).
  function trimPartial(rows) {
    if (rows.length < 7) return { rows: rows, dropped: null };
    var last = rows[rows.length - 1], prev = rows.slice(-7, -1).map(function (r) { return r.count; }).sort(function (a, b) { return a - b; });
    var med = (prev[2] + prev[3]) / 2;
    if (last.count < med * 0.5) return { rows: rows.slice(0, -1), dropped: last.month };
    return { rows: rows, dropped: null };
  }

  function draw(id, cfg) {
    if (charts[id]) charts[id].destroy();
    charts[id] = new Chart(document.getElementById(id), cfg);
  }
  function baseOpts(yFmt) {
    return {
      responsive: true, maintainAspectRatio: false, animation: false,
      interaction: { mode: "index", intersect: false },
      plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, titleFont: { weight: "600" } } },
      scales: {
        x: { grid: { display: false }, ticks: { maxRotation: 0, autoSkip: true, maxTicksLimit: 8 } },
        y: { grid: { color: GRID }, border: { display: false }, ticks: { callback: yFmt, maxTicksLimit: 6 } }
      }
    };
  }

  function render(series, opts) {
    var t = trimPartial(series), rows = t.rows;
    if (!rows.length) { $("#tx-stats").innerHTML = '<p class="notice">No sales match these filters. Try a wider area or longer period.</p>'; return; }
    var labels = rows.map(function (r) { return monthLabel(r.month); });
    var vals = rows.map(function (r) { return r.value; });

    // stats
    var total = rows.reduce(function (s, r) { return s + r.count; }, 0);
    var last = rows[rows.length - 1];
    var yearAgo = rows.filter(function (r) { return r.month <= cutoff(1).slice(0, 7); }).pop();
    var chg = yearAgo && yearAgo.value ? (last.value - yearAgo.value) / yearAgo.value * 100 : null;
    $("#tx-stats").innerHTML =
      '<div><span>' + esc(opts.valueLabel) + ', ' + esc(monthLabel(last.month)) + '</span><strong>' + (opts.isPsf ? money(last.value) + " psf" : money(last.value)) + '</strong></div>' +
      '<div><span>Change over 12 months</span><strong>' + (chg == null ? "–" : (chg >= 0 ? "+" : "") + chg.toFixed(1) + "%") + '</strong></div>' +
      '<div><span>Sales in the period</span><strong>' + total.toLocaleString("en-SG") + '</strong></div>' +
      '<div><span>Sales in ' + esc(monthLabel(last.month)) + '</span><strong>' + last.count.toLocaleString("en-SG") + '</strong></div>';

    $("#tx-price-title").textContent = opts.valueLabel + " by month";
    draw("tx-price", {
      type: "line",
      data: { labels: labels, datasets: [{ data: vals, borderColor: LINE, backgroundColor: LINE, borderWidth: 2, pointRadius: 0, pointHoverRadius: 5, tension: 0.25 }] },
      options: Object.assign(baseOpts(function (v) { return opts.isPsf ? "S$" + v.toLocaleString("en-SG") : short(v); }), {
        plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, callbacks: { label: function (c) { return opts.valueLabel + ": " + money(c.parsed.y) + (opts.isPsf ? " psf" : ""); } } } }
      })
    });
    draw("tx-vol", {
      type: "bar",
      data: { labels: labels, datasets: [{ data: rows.map(function (r) { return r.count; }), backgroundColor: BAR, borderRadius: 4, borderSkipped: "start", maxBarThickness: 18 }] },
      options: Object.assign(baseOpts(function (v) { return v.toLocaleString("en-SG"); }), {
        plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, callbacks: { label: function (c) { return c.parsed.y.toLocaleString("en-SG") + " sales"; } } } }
      })
    });
    $("#tx-note").textContent = (t.dropped ? monthLabel(t.dropped) + " is left out because its sales are still being reported. " : "") + opts.note;
  }

  function renderBreak(items, opts) {
    $("#tx-break-title").textContent = opts.title;
    draw("tx-break", {
      type: "bar",
      data: { labels: items.map(function (i) { return i.label; }), datasets: [{ data: items.map(function (i) { return i.value; }), backgroundColor: BAR, borderRadius: 4, borderSkipped: "start", maxBarThickness: 28 }] },
      options: {
        indexAxis: "y", responsive: true, maintainAspectRatio: false, animation: false,
        plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, callbacks: { label: function (c) { var i = items[c.dataIndex]; return opts.fmt(i.value) + (i.extra ? " · " + i.extra : ""); } } } },
        scales: { x: { grid: { color: GRID }, border: { display: false }, ticks: { callback: function (v) { return opts.fmtAxis(v); }, maxTicksLimit: 5 } }, y: { grid: { display: false } } }
      }
    });
  }

  function table(head, rows) {
    $("#tx-table").innerHTML = '<table class="sales-table"><thead><tr>' + head.map(function (h) { return '<th' + (h.num ? ' class="num"' : "") + '>' + h.t + '</th>'; }).join("") + '</tr></thead><tbody>' +
      rows.map(function (r) { return "<tr>" + r.map(function (c, i) { return '<td' + (head[i].num ? ' class="num"' : "") + '>' + esc(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table>";
  }

  function loading() {
    $("#tx-stats").innerHTML = '<p class="muted">Loading transactions…</p>';
  }
  function failed(err) {
    console.warn("[FSP] transactions failed", err);
    $("#tx-stats").innerHTML = '<p class="notice">The transaction data couldn\'t be loaded just now. Please try again in a minute.</p>';
  }

  /* ---------- HDB ---------- */
  var FLAT_TYPES = ["2 ROOM", "3 ROOM", "4 ROOM", "5 ROOM", "EXECUTIVE"];
  var DGS = "https://data.gov.sg/api/action/datastore_search?resource_id=" + ((window.FSP && window.FSP.hdb) || "d_8b84c4ee58e3cfc0ece0d773c8ca6abc");
  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function dgsGet(params, tries) {
    tries = tries || 3;
    return getJson(DGS + "&" + params).then(function (j) { if (!j.success) throw new Error("data.gov.sg error"); return j.result; })
      .catch(function (e) { if (tries <= 1) throw e; return wait(1500).then(function () { return dgsGet(params, tries - 1); }); });
  }
  function monthsFrom(m) {
    var out = [], p = m.split("-"), y = +p[0], mo = +p[1], now = new Date(), end = now.getFullYear() * 12 + now.getMonth() + 1;
    while (y * 12 + mo <= end) { out.push(y + "-" + String(mo).padStart(2, "0")); mo++; if (mo > 12) { mo = 1; y++; } }
    return out;
  }
  // All HDB resale records for the given months (and town), straight from data.gov.sg.
  function recentHdb(town, months) {
    var f = { month: months }; if (town) f.town = town;
    var q = "limit=5000&filters=" + encodeURIComponent(JSON.stringify(f));
    var all = [];
    function page(offset) {
      return dgsGet(q + "&offset=" + offset).then(function (r) {
        all = all.concat(r.records);
        if (all.length < r.total && r.records.length) return wait(400).then(function () { return page(offset + 5000); });
        return all;
      });
    }
    return page(0);
  }
  function aggregate(recs, ft) {
    var by = {};
    recs.forEach(function (r) {
      if (ft && r.flat_type !== ft) return;
      var b = by[r.month] || (by[r.month] = { n: 0, sum: 0 });
      b.n++; b.sum += parseFloat(r.resale_price);
    });
    return Object.keys(by).sort().map(function (m) { return { period: m, txnCount: by[m].n, avgPrice: by[m].sum / by[m].n }; });
  }
  // Replit history up to (not including) its last month, which is usually incomplete, then data.gov.sg from there on.
  function merge(hist, recent, startMonth) {
    if (!recent) return hist;
    return hist.filter(function (x) { return x.period < startMonth; }).concat(recent);
  }

  function loadHdb() {
    var f = $("#tx-hdb").elements, years = +f.years.value, from = cutoff(years);
    var base = { town: f.town.value, flat_type: f.flat_type.value };
    loading();
    listState = { kind: "hdb", base: base, page: 0 }; loadList();
    var key = (base.town || "ALL").replace(/\//g, "-").replace(/ /g, "_");
    getJson(DATA + "hdb/" + key + ".json").then(function (file) {
      var pick = function (ft) { var rows = file.series[ft || "ALL"] || []; return file.months.map(function (m, i) { return { period: m, txnCount: (rows[i] || [0])[0], avgPrice: (rows[i] || [0, 0])[1] }; }).filter(function (x) { return x.txnCount; }); };
      var series = pick(base.flat_type).filter(function (x) { return x.period >= from; }).map(function (x) { return { month: x.period, value: x.avgPrice, count: x.txnCount }; });
      render(series, { valueLabel: "Average resale price", isPsf: false, note: "Average of all resale prices in the month." + updated("hdb") });
      renderBreak(FLAT_TYPES.map(function (ft) {
        var rows = pick(ft).filter(function (x) { return x.period >= from; }), n = rows.reduce(function (s, x) { return s + x.txnCount; }, 0);
        return { label: title(ft), value: n ? rows.reduce(function (s, x) { return s + x.txnCount * x.avgPrice; }, 0) / n : 0, extra: n.toLocaleString("en-SG") + " sales" };
      }).filter(function (i) { return i.value; }), { title: "Average price by flat type", fmt: money, fmtAxis: short });
    }).catch(function (err) { console.warn("[FSP] stored HDB data unavailable, using live sources", err); loadHdbLive(base, from); });
  }
  function loadHdbLive(base, from) {
    var hist = getJson(API + "/hdb/trends?group_by=month&" + qs(base));
    var histTypes = Promise.all(FLAT_TYPES.map(function (ft) { return getJson(API + "/hdb/trends?group_by=month&" + qs({ town: base.town, flat_type: ft })); }));
    Promise.all([hist, histTypes]).then(function (res) {
      var h = res[0], last = h.length ? h[h.length - 1].period : cutoff(1);
      var months = monthsFrom(last);
      return recentHdb(base.town, months).then(function (recs) { return { h: h, ht: res[1], recs: recs, start: last }; })
        .catch(function (err) { console.warn("[FSP] data.gov.sg unavailable, showing stored data only", err); return { h: h, ht: res[1], recs: null, start: last }; });
    }).then(function (d) {
      var all = merge(d.h, d.recs && aggregate(d.recs, base.flat_type), d.start);
      var series = all.filter(function (x) { return x.period >= from; }).map(function (x) { return { month: x.period, value: x.avgPrice, count: x.txnCount }; });
      render(series, { valueLabel: "Average resale price", isPsf: false, note: "Average of all resale prices in the month." + (d.recs ? " Latest months come directly from HDB's data on data.gov.sg." : "") });
      var items = FLAT_TYPES.map(function (ft, i) {
        var rows = merge(d.ht[i], d.recs && aggregate(d.recs, ft), d.start).filter(function (x) { return x.period >= from; });
        var n = rows.reduce(function (s, x) { return s + x.txnCount; }, 0);
        return { label: title(ft), value: n ? rows.reduce(function (s, x) { return s + x.txnCount * x.avgPrice; }, 0) / n : 0, extra: n.toLocaleString("en-SG") + " sales" };
      });
      renderBreak(items.filter(function (i) { return i.value; }), { title: "Average price by flat type", fmt: money, fmtAxis: short });
    }).catch(failed);
  }

  /* ---------- Private ---------- */
  var SALE = { "1": "New sale", "2": "Sub-sale", "3": "Resale" };
  function loadPte() {
    var f = $("#tx-pte").elements, years = +f.years.value, from = cutoff(years);
    var base = { district: f.district.value, marketSegment: f.marketSegment.value, propertyType: f.propertyType.value, typeOfSale: f.typeOfSale.value };
    loading();
    listState = { kind: "pte", base: base, page: 0 }; loadList();
    getJson(DATA + "ura/d/" + (base.district || "ALL") + ".json").then(function (file) {
      var combo = function (t) { return (base.marketSegment || "ALL") + "|" + (base.propertyType || "ALL") + "|" + (t || "ALL"); };
      var pick = function (t) { var rows = file.series[combo(t)] || []; return file.months.map(function (m, i) { var r = rows[i] || [0, 0, 0]; return { month: m, count: r[0], price: r[1], psf: r[2] }; }).filter(function (x) { return x.count && x.month >= from; }); };
      var series = pick(base.typeOfSale).map(function (x) { return { month: x.month, value: measure === "psf" ? x.psf : x.price, count: x.count }; });
      render(series, { valueLabel: measure === "psf" ? "Median price per sqft" : "Median price", isPsf: measure === "psf", note: "Median of caveats lodged in the month, single-unit sales only. Private data covers the last 5 years." + updated("ura") });
      var items = ["1", "2", "3"].filter(function (t) { return !base.typeOfSale || t === base.typeOfSale; }).map(function (t) { return { label: SALE[t], value: pick(t).reduce(function (s, x) { return s + x.count; }, 0) }; });
      renderBreak(items, { title: "Number of sales by sale type", fmt: function (v) { return v.toLocaleString("en-SG") + " sales"; }, fmtAxis: function (v) { return v.toLocaleString("en-SG"); } });
    }).catch(function (err) { console.warn("[FSP] stored URA data unavailable, using live feed", err); loadPteLive(base, from); });
  }
  function loadPteLive(base, from) {
    var f = $("#tx-pte").elements, years = +f.years.value, from = cutoff(years);
    var base = { district: f.district.value, marketSegment: f.marketSegment.value, propertyType: f.propertyType.value, typeOfSale: f.typeOfSale.value };
    loading();
    var trend = getJson(API + "/ura/trends?" + qs(base));
    var bySale = Promise.all(["1", "2", "3"].map(function (t) {
      var q = Object.assign({}, base, { typeOfSale: t });
      return getJson(API + "/ura/trends?" + qs(q)).then(function (rows) {
        var n = rows.filter(function (x) { return x.month >= from; }).reduce(function (s, x) { return s + x.count; }, 0);
        return { label: SALE[t], value: n };
      });
    }));
    listState = { kind: "pte", base: base, page: 0 }; loadList();
    Promise.all([trend, bySale]).then(function (res) {
      var series = res[0].filter(function (x) { return x.month >= from; }).map(function (x) { return { month: x.month, value: measure === "psf" ? x.medianPsf : x.medianPrice, count: x.count }; });
      render(series, { valueLabel: measure === "psf" ? "Median price per sqft" : "Median price", isPsf: measure === "psf", note: "Median of caveats lodged in the month. Private data covers the last 5 years." });
      renderBreak(base.typeOfSale ? res[1].filter(function (i) { return i.label === SALE[base.typeOfSale]; }) : res[1],
        { title: "Number of sales by sale type", fmt: function (v) { return v.toLocaleString("en-SG") + " sales"; }, fmtAxis: function (v) { return v.toLocaleString("en-SG"); } });
    }).catch(failed);
  }


  /* ---------- word filter for the list ---------- */
  var ABBR = { bukit: "bt", avenue: "ave", street: "st", road: "rd", central: "ctrl", north: "nth", south: "sth", upper: "upp", jalan: "jln", lorong: "lor", crescent: "cres", drive: "dr", place: "pl", terrace: "ter", block: "", blk: "" };
  function listQuery() {
    var v = ($("#tx-q") && $("#tx-q").value || "").trim().toLowerCase();
    return v.split(/\s+/).map(function (w) { return ABBR.hasOwnProperty(w) ? ABBR[w] : w; }).filter(Boolean);
  }
  var streetsP = null;
  function hdbStreets() { return streetsP || (streetsP = getJson(DATA + "hdb/streets.json").catch(function () { streetsP = null; return {}; })); }
  // Turns typed words into exact data.gov.sg filters: matching street names and/or block numbers.
  function hdbWordFilter(town, words) {
    if (!words.length) return Promise.resolve({});
    return hdbStreets().then(function (byTown) {
      var all = town ? (byTown[town] || []) : [].concat.apply([], Object.keys(byTown).map(function (t) { return byTown[t]; }));
      var match = function (ws) { return all.filter(function (st) { var toks = st.toLowerCase().split(" "); return ws.every(function (w) { return toks.some(function (t) { return t === w || (isNaN(w) && t.indexOf(w) === 0); }); }); }); };
      var streets = match(words);
      if (streets.length) return { street_name: streets.slice(0, 60) };
      var firstWord = words.findIndex(function (w) { return /^[a-z]/.test(w); });
      var isBlk = function (w, i) { return /^\d{1,4}[a-z]$/.test(w) || (/^\d{1,4}$/.test(w) && (firstWord < 0 || i < firstWord)); };
      var blk = words.filter(isBlk), rest = words.filter(function (w, i) { return !isBlk(w, i); });
      var out = {};
      if (blk.length) out.block = [].concat.apply([], blk.map(function (b) { b = b.toUpperCase(); return /\d$/.test(b) ? [b].concat("ABCDEFGH".split("").map(function (c) { return b + c; })) : [b]; }));
      if (rest.length) { var st2 = match(rest); out.street_name = st2.length ? st2.slice(0, 60) : ["__none__"]; }
      if (!blk.length && !rest.length) out.street_name = ["__none__"];
      return out;
    });
  }
  /* ---------- paged transaction list ---------- */
  var listCache = {};
  function pteList(base) {
    var d = base.district || "ALL";
    var p = listCache[d] || (listCache[d] = getJson(DATA + "ura/t/" + d + ".json"));
    return p.then(function (file) {
      return file.rows.filter(function (r) {
        return (!base.marketSegment || r[3] === base.marketSegment) && (!base.propertyType || r[4] === base.propertyType) && (!base.typeOfSale || r[5] === base.typeOfSale);
      }).map(function (r) {
        return { contractMonth: r[0], project: r[1], street: r[2], marketSegment: r[3], propertyType: r[4], typeOfSale: r[5], floorRange: r[6], tenure: r[7], areaSqm: r[8], priceSgd: r[9], noOfUnits: r[10], district: r[11] || base.district, psfSgd: r[9] / (r[8] * SQM) };
      });
    }).catch(function (e) { delete listCache[d]; throw e; });
  }
  var PAGE = 25, listState = null, listSeq = 0;
  function loadList() {
    if (!listState) return;
    var st = listState, seq = ++listSeq, sort = $("#tx-sort").value;
    $("#tx-table").innerHTML = '<p class="muted">Loading…</p>';
    var req;
    if (st.kind === "hdb") {
      var f = {}; if (st.base.town) f.town = st.base.town; if (st.base.flat_type) f.flat_type = st.base.flat_type;
      var srt = sort === "new" ? "month desc" : "resale_price " + (sort === "high" ? "desc" : "asc");
      var words = listQuery();
      req = hdbWordFilter(st.base.town, words).then(function (wf) { Object.keys(wf).forEach(function (k) { f[k] = wf[k]; });
        return dgsGet("limit=" + PAGE + "&offset=" + st.page * PAGE + "&sort=" + encodeURIComponent(srt) + "&filters=" + encodeURIComponent(JSON.stringify(f))); })
        .then(function (r) { return { total: r.total, records: r.records.map(function (x) { return { month: x.month, block: x.block, streetName: x.street_name, flatType: x.flat_type, storeyRange: x.storey_range, flatModel: x.flat_model, remainingLease: x.remaining_lease, floorAreaSqm: parseFloat(x.floor_area_sqm), resalePrice: parseFloat(x.resale_price) }; }), since: "since Jan 2017" }; })
        .catch(function (err) {
          console.warn("[FSP] data.gov.sg list failed, using stored data", err);
          var sb = sort === "new" ? "sort_by=month&sort_dir=desc" : "sort_by=resale_price&sort_dir=" + (sort === "high" ? "desc" : "asc");
          return getJson(API + "/hdb/transactions?limit=" + PAGE + "&offset=" + st.page * PAGE + "&" + sb + "&" + qs(st.base) + (words.length ? "&q=" + encodeURIComponent(words.join(" ")) : ""));
        });
    } else {
      req = pteList(st.base).then(function (all) {
        var words = listQuery();
        var rows = words.length ? all.filter(function (r) { var hay = (r.project + " " + r.street + " d" + r.district).toLowerCase(); return words.every(function (w) { return hay.indexOf(w) > -1; }); }) : all.slice();
        if (sort !== "new") rows.sort(function (a, b) { return sort === "high" ? b.priceSgd - a.priceSgd : a.priceSgd - b.priceSgd; });
        return { total: rows.length, records: rows.slice(st.page * PAGE, (st.page + 1) * PAGE), since: st.base.district ? "" : "(latest 3,000 shown for all districts)" };
      }).catch(function (err) {
        console.warn("[FSP] stored URA list unavailable, using live feed", err);
        $("#tx-sort").value = "new";
        return getJson(API + "/ura/transactions?limit=" + PAGE + "&page=" + (st.page + 1) + "&" + qs(st.base));
      });
    }
    req.then(function (j) {
      if (seq !== listSeq) return;
      var total = j.total || 0, recs = j.records || [];
      if (st.kind === "hdb") {
        table([{ t: "Month" }, { t: "Address" }, { t: "Type" }, { t: "Floor" }, { t: "Model" }, { t: "Lease left" }, { t: "Size", num: true }, { t: "Price", num: true }, { t: "psf", num: true }],
          recs.map(function (r) { var sqft = r.floorAreaSqm * SQM; return [monthLabel(r.month), "Blk " + r.block + " " + title(r.streetName), title(r.flatType), floorRange(r.storeyRange), r.flatModel || "", String(r.remainingLease || "").replace(/ years?/, "y").replace(/ months?/, "m"), Math.round(sqft).toLocaleString("en-SG") + " sqft", money(r.resalePrice), money(r.resalePrice / sqft)]; }));
      } else {
        table([{ t: "Month" }, { t: "Project" }, { t: "Street" }, { t: "District" }, { t: "Type" }, { t: "Sale" }, { t: "Tenure" }, { t: "Size", num: true }, { t: "Price", num: true }, { t: "psf", num: true }],
          recs.map(function (r) { var many = (r.noOfUnits || 1) > 1; return [monthLabel(r.contractMonth), title(r.project) + (many ? " (" + r.noOfUnits + " units)" : ""), title(r.street), "D" + r.district, r.propertyType, SALE[r.typeOfSale] || "", String(r.tenure || "").replace(" lease commencing from", " from"), Math.round(r.areaSqm * SQM).toLocaleString("en-SG") + " sqft", money(r.priceSgd), many ? "–" : money(r.psfSgd)]; }));
      }
      var a = total ? st.page * PAGE + 1 : 0, b = Math.min(total, (st.page + 1) * PAGE);
      $("#tx-count").textContent = total ? "Showing " + a.toLocaleString("en-SG") + "–" + b.toLocaleString("en-SG") + " of " + total.toLocaleString("en-SG") + " transactions" + (j.since ? " " + j.since : "") : (listQuery().length ? "No transactions match \u201c" + $("#tx-q").value.trim() + "\u201d with these filters" : "No transactions match these filters");
      $("#tx-prev").disabled = st.page === 0;
      $("#tx-next").disabled = b >= total;
    }).catch(function (err) { if (seq === listSeq) { console.warn("[FSP] list failed", err); $("#tx-table").innerHTML = '<p class="notice">The list couldn\'t be loaded just now. Please try again.</p>'; } });
  }
  $("#tx-prev").addEventListener("click", function () { if (listState && listState.page > 0) { listState.page--; loadList(); $("#tx-list").scrollIntoView({ block: "start" }); } });
  $("#tx-next").addEventListener("click", function () { if (listState) { listState.page++; loadList(); $("#tx-list").scrollIntoView({ block: "start" }); } });
  $("#tx-sort").addEventListener("change", function () { if (listState) { listState.page = 0; loadList(); } });
  var qTimer;
  $("#tx-q").addEventListener("input", function () { clearTimeout(qTimer); qTimer = setTimeout(function () { if (listState) { listState.page = 0; loadList(); } }, 350); });

  function load() { (market === "hdb" ? loadHdb : loadPte)(); }

  // tabs
  Array.prototype.forEach.call(document.querySelectorAll(".tx-tabs [role=tab]"), function (b) {
    b.addEventListener("click", function () {
      market = b.dataset.market;
      Array.prototype.forEach.call(document.querySelectorAll(".tx-tabs [role=tab]"), function (x) { x.setAttribute("aria-selected", x === b ? "true" : "false"); });
      $("#tx-panel").setAttribute("aria-labelledby", b.id);
      $("#tx-hdb").hidden = market !== "hdb"; $("#tx-pte").hidden = market !== "pte"; $("#tx-measure").hidden = market !== "pte";
      load();
    });
  });
  Array.prototype.forEach.call(document.querySelectorAll("#tx-measure button"), function (b) {
    b.addEventListener("click", function () {
      measure = b.dataset.m;
      Array.prototype.forEach.call(document.querySelectorAll("#tx-measure button"), function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      load();
    });
  });
  $("#tx-hdb").addEventListener("change", load);
  $("#tx-pte").addEventListener("change", load);
  $("#tx-hdb").addEventListener("submit", function (e) { e.preventDefault(); });
  $("#tx-pte").addEventListener("submit", function (e) { e.preventDefault(); });
  // links like transactions.html?market=pte&district=20 open on that view
  (function () {
    var q = new URLSearchParams(location.search), m = q.get("market"), d = q.get("district"), tw = q.get("town");
    if (tw && $("#th-town option[value='" + tw.toUpperCase() + "']")) $("#th-town").value = tw.toUpperCase();
    if (m === "pte") {
      market = "pte";
      Array.prototype.forEach.call(document.querySelectorAll(".tx-tabs [role=tab]"), function (x) { x.setAttribute("aria-selected", x.dataset.market === "pte" ? "true" : "false"); });
      $("#tx-panel").setAttribute("aria-labelledby", "tab-pte");
      $("#tx-hdb").hidden = true; $("#tx-pte").hidden = false; $("#tx-measure").hidden = false;
      if (d) { d = ("0" + parseInt(d, 10)).slice(-2); if ($("#tp-dist option[value='" + d + "']")) $("#tp-dist").value = d; }
    }
  })();
  getJson(DATA + "meta.json").then(function (m) { META = m || {}; }).catch(function () {}).then(load);
})();
