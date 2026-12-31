/* What's my home worth? Option 2: instant estate report.
   The last 10 sales are free to see. Charts, search, comparison and the full list are shown locked,
   with a WhatsApp button that asks us for the full report. */
(function () {
  var form = document.getElementById("hv-estate"), out = document.getElementById("hv-out");
  if (!form || !out) return;
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var DATA = (document.documentElement.getAttribute("data-root") || "") + "data/";
  var FSP = window.FSP || {};
  var DGS = "https://data.gov.sg/api/action/datastore_search?resource_id=" + (FSP.hdb || "d_8b84c4ee58e3cfc0ece0d773c8ca6abc");
  var WA = out.getAttribute("data-wa-number") || "6596666653";
  var DISTRICTS = JSON.parse(out.getAttribute("data-districts") || "[]");
  var SQM = 10.7639, YEARS = 3, FREE = 10;
  var money = function (n) { return "S$" + Math.round(n).toLocaleString("en-SG"); };
  var short = function (n) { return n >= 1e6 ? "S$" + (n / 1e6).toFixed(2).replace(/\.?0+$/, "") + "M" : "S$" + Math.round(n / 1000) + "k"; };
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var title = function (s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); };
  var getJson = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }); };
  function monthLabel(m) { var p = String(m).split("-"); return new Date(+p[0], +p[1] - 1, 1).toLocaleDateString("en-SG", { month: "short", year: "numeric" }); }
  function cutoff() { var d = new Date(); d.setMonth(d.getMonth() - YEARS * 12); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0"); }
  var track = function (n, x) { try { if (window.gtag) window.gtag("event", n, x || {}); } catch (e) {} };

  var HDB_TYPE = { "2-room flat": "2 ROOM", "3-room flat": "3 ROOM", "4-room flat": "4 ROOM", "5-room flat": "5 ROOM", "Executive flat": "EXECUTIVE", "Multi-generation flat": "MULTI-GENERATION" };
  var PTE_TYPE = {
    "Condo or apartment": ["Condominium", "Apartment"], "Executive condo (EC)": ["Executive Condominium"],
    "Terrace house": ["Terrace", "Strata Terrace"], "Semi-detached house": ["Semi-detached", "Strata Semi-detached"],
    "Detached house (bungalow)": ["Detached", "Strata Detached"], "Strata landed (cluster house)": ["Strata Terrace", "Strata Semi-detached", "Strata Detached"]
  };
  var SALE = { "1": "New sale", "2": "Sub-sale", "3": "Resale" };

  /* ---------- HDB ---------- */
  function hdb(town, typeLabel) {
    var ft = HDB_TYPE[typeLabel], T = town.toUpperCase(), key = T.replace(/\//g, "-").replace(/ /g, "_");
    var filters = { town: T, flat_type: ft };
    var list = getJson(DGS + "&limit=40&sort=" + encodeURIComponent("month desc") + "&filters=" + encodeURIComponent(JSON.stringify(filters)))
      .then(function (j) { if (!j.success) throw new Error("data.gov.sg"); return j.result.records; });
    var trend = Promise.all([getJson(DATA + "hdb/" + key + ".json"), getJson(DATA + "hdb/ALL.json").catch(function () { return null; })]);
    return Promise.all([list, trend]).then(function (r) {
      var recs = r[0], town = r[1][0], all = r[1][1], from = cutoff();
      var pick = function (file) {
        if (!file) return [];
        var rows = file.series[ft] || file.series.ALL || [];
        return file.months.map(function (m, i) { var x = rows[i] || [0, 0]; return { m: m, n: x[0], v: x[1] }; }).filter(function (x) { return x.n && x.m >= from; });
      };
      var mine = pick(town), sg = pick(all), total = mine.reduce(function (s, x) { return s + x.n; }, 0);
      return {
        heading: "Recent sales: " + typeLabel.replace(" flat", "") + " HDB flats in " + title(town.town || T),
        source: "Latest resales from HDB's records on data.gov.sg.",
        cols: ["Month", "Address", "Floor", "Size", "Lease left", "Price"],
        rows: recs.map(function (x) {
          var sqft = parseFloat(x.floor_area_sqm) * SQM;
          return [monthLabel(x.month), "Blk " + x.block + " " + title(x.street_name), String(x.storey_range).replace(" TO ", " to "), Math.round(sqft).toLocaleString("en-SG") + " sqft", String(x.remaining_lease || "").replace(/ years?/, "y").replace(/ months?/, "m"), money(parseFloat(x.resale_price))];
        }),
        total: total, trend: mine, trendLabel: "Average price", cmp: sg, cmpLabel: "All of Singapore", cmpTitle: "Compared with all of Singapore",
        searchHint: "Search by block or street", estate: title(T), typeLabel: typeLabel
      };
    });
  }

  /* ---------- Private ---------- */
  var words = function (s) { return String(s).toLowerCase().replace(/[^a-z0-9 ]/g, " ").split(/\s+/).filter(Boolean); };
  function pte(estate, typeLabel) {
    var ws = words(estate), types = PTE_TYPE[typeLabel] || [];
    return getJson(DATA + "ura/projects.json").catch(function () { return {}; }).then(function (projects) {
      var names = Object.keys(projects).filter(function (p) { var h = p.toLowerCase(); return ws.length && ws.every(function (w) { return h.indexOf(w) > -1; }); });
      var mode = "project", dists = [];
      if (names.length) { names.forEach(function (n) { if (dists.indexOf(projects[n]) < 0) dists.push(projects[n]); }); dists = dists.slice(0, 3); }
      else {
        mode = "district";
        DISTRICTS.forEach(function (d) { var h = d[1].toLowerCase(); if (ws.some(function (w) { return w.length > 2 && h.indexOf(w) > -1; })) dists.push(d[0]); });
        dists = dists.slice(0, 2);
      }
      if (!dists.length) throw { notFound: true };
      return Promise.all(dists.map(function (d) {
        return Promise.all([getJson(DATA + "ura/t/" + d + ".json"), getJson(DATA + "ura/d/" + d + ".json").catch(function () { return null; })]).then(function (r) { return { d: d, t: r[0], s: r[1] }; });
      })).then(function (files) {
        var rows = [];
        files.forEach(function (f) { f.t.rows.forEach(function (r) {
          var hay = (r[1] + " " + r[2]).toLowerCase();
          if (mode === "project" && names.indexOf(r[1]) < 0) return;
          rows.push({ m: r[0], project: r[1], street: r[2], type: r[4], sale: r[5], tenure: r[7], sqm: r[8], price: r[9], units: r[10] || 1, d: f.d, hay: hay });
        }); });
        var typed = rows.filter(function (r) { return types.indexOf(r.type) > -1; });
        if (typed.length) rows = typed;
        if (!rows.length) throw { notFound: true };
        rows.sort(function (a, b) { return a.m < b.m ? 1 : a.m > b.m ? -1 : 0; });
        var from = cutoff(), recent = rows.filter(function (r) { return r.m >= from && r.units === 1; });
        var by = {};
        recent.forEach(function (r) { var q = r.m.slice(0, 4) + " Q" + Math.ceil(+r.m.slice(5, 7) / 3); (by[q] = by[q] || []).push(r.price / (r.sqm * SQM)); });
        var trend = Object.keys(by).sort().map(function (q) { var a = by[q]; return { m: q, n: a.length, v: a.reduce(function (s, x) { return s + x; }, 0) / a.length }; });
        var cmp = [];
        var s = files[0].s;
        if (s) {
          var rowsD = s.series["ALL|ALL|ALL"] || [], byQ = {};
          s.months.forEach(function (m, i) { var x = rowsD[i] || [0, 0, 0]; if (!x[0] || m < from) return; var q = m.slice(0, 4) + " Q" + Math.ceil(+m.slice(5, 7) / 3); (byQ[q] = byQ[q] || []).push(x[2]); });
          cmp = Object.keys(byQ).sort().map(function (q) { var a = byQ[q]; return { m: q, n: 1, v: a.reduce(function (t, x) { return t + x; }, 0) / a.length }; });
        }
        var place = mode === "project" ? (names.length === 1 ? title(names[0]) : title(estate)) : "District " + dists.map(function (d) { return +d; }).join(" and ");
        return {
          heading: "Recent sales: " + typeLabel.toLowerCase() + " in " + place,
          source: "Latest caveats lodged with URA. " + (mode === "district" ? "We matched \u201c" + esc(estate) + "\u201d to the postal district." : ""),
          cols: ["Month", "Project", "Street", "Type", "Sale", "Size", "Price"],
          rows: rows.map(function (r) { return [monthLabel(r.m), title(r.project) + (r.units > 1 ? " (" + r.units + " units)" : ""), title(r.street), r.type, SALE[r.sale] || "", Math.round(r.sqm * SQM).toLocaleString("en-SG") + " sqft", money(r.price)]; }),
          total: recent.length, trend: trend, trendLabel: "Average price per sqft", psf: true, cmp: cmp, cmpLabel: "District D" + dists[0], cmpTitle: "Compared with the rest of District " + (+dists[0]),
          searchHint: "Search by project or street", estate: place, typeLabel: typeLabel
        };
      });
    });
  }

  /* ---------- render ---------- */
  var charts = [];
  function lineChart(canvas, series, opts) {
    if (!window.Chart || !series.length) return;
    var ds = [{ label: opts.label, data: series.map(function (x) { return x.v; }), borderColor: "#C81E1E", backgroundColor: "#C81E1E", borderWidth: 2, pointRadius: 0, tension: .25 }];
    if (opts.cmp && opts.cmp.length) {
      var map = {}; opts.cmp.forEach(function (x) { map[x.m] = x.v; });
      ds.push({ label: opts.cmpLabel, data: series.map(function (x) { return map[x.m] == null ? null : map[x.m]; }), borderColor: "#6B7C8F", backgroundColor: "#6B7C8F", borderWidth: 2, pointRadius: 0, tension: .25, spanGaps: true });
    }
    charts.push(new Chart(canvas, {
      type: "line", data: { labels: series.map(function (x) { return /Q/.test(x.m) ? x.m : monthLabel(x.m); }), datasets: ds },
      options: { responsive: true, maintainAspectRatio: false, animation: false, plugins: { legend: { display: ds.length > 1, position: "bottom" }, tooltip: { enabled: false } },
        scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 6, maxRotation: 0 } }, y: { grid: { color: "#E6E9EB" }, ticks: { maxTicksLimit: 5, callback: function (v) { return opts.psf ? "S$" + Math.round(v).toLocaleString("en-SG") : short(v); } } } } }
    }));
  }
  function table(cols, rows) {
    return '<div class="table-wrap"><table class="tx-table hv-table"><thead><tr>' + cols.map(function (c, i) { return "<th" + (i === cols.length - 1 ? ' class="num"' : "") + ">" + esc(c) + "</th>"; }).join("") + "</tr></thead><tbody>" +
      rows.map(function (r) { return "<tr>" + r.map(function (c, i) { return "<td" + (i === r.length - 1 ? ' class="num"' : "") + ">" + esc(c) + "</td>"; }).join("") + "</tr>"; }).join("") + "</tbody></table></div>";
  }
  function waLink(rep) {
    var msg = "Hi, please send me the full sales report for " + rep.typeLabel.toLowerCase() + " in " + rep.estate + " for the last 3 years, with charts.";
    return "https://wa.me/" + WA + "?text=" + encodeURIComponent(msg);
  }
  function unlock(rep) {
    return '<div class="hv-unlock"><svg viewBox="0 0 24 24" width="34" height="34" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>' +
      "<h3>Want the full picture?</h3>" +
      "<p>Get the full 3-year report" + (rep.total ? " with all " + rep.total.toLocaleString("en-SG") + " sales" : "") + ", price charts, search by " + (rep.psf ? "project or street" : "block or street") + ", and how your estate compares. Free, sent to you on WhatsApp.</p>" +
      '<a class="btn wa" target="_blank" rel="noopener" href="' + waLink(rep) + '">Get the full report on WhatsApp</a>' +
      '<p class="small muted">Opens WhatsApp with your request written for you. Nothing is sent until you press send.</p></div>';
  }
  function show(rep) {
    charts.forEach(function (c) { c.destroy(); }); charts = [];
    var free = rep.rows.slice(0, FREE), more = rep.rows.slice(FREE, FREE + 12);
    var typeOpts = Object.keys(rep.psf ? PTE_TYPE : HDB_TYPE).map(function (t) { return "<option" + (t === rep.typeLabel ? " selected" : "") + ">" + esc(t) + "</option>"; }).join("");
    out.innerHTML = '<div class="wrap">' +
      '<div class="hv-rep-head"><span class="hv-free">Free preview</span><h2 tabindex="-1">' + esc(rep.heading) + '</h2><p class="muted small">Last ' + free.length + " sales. " + rep.source + "</p></div>" +
      table(rep.cols, free) +
      '<div class="hv-locked">' +
        '<div class="hv-locked-body" inert aria-hidden="true">' +
          '<div class="hv-tools"><label>Type of property<select disabled>' + typeOpts + '</select></label><label>Search<input disabled placeholder="' + esc(rep.searchHint) + '"></label><label>Period<select disabled><option>Last 3 years</option></select></label></div>' +
          '<div class="hv-charts"><div class="panel"><h3>' + esc(rep.trendLabel) + ', last 3 years<span class="hv-lock-tag">Locked</span></h3><div class="hv-cv"><canvas id="hv-c1"></canvas></div></div>' +
          '<div class="panel"><h3>' + esc(rep.cmpTitle) + '<span class="hv-lock-tag">Locked</span></h3><div class="hv-cv"><canvas id="hv-c2"></canvas></div></div></div>' +
          (more.length ? '<div class="panel"><h3>All sales in the last 3 years<span class="hv-lock-tag">Locked</span></h3>' + table(rep.cols, more) + "</div>" : "") +
        "</div>" + unlock(rep) +
      "</div></div>";
    out.hidden = false;
    lineChart($("#hv-c1", out), rep.trend, { label: rep.trendLabel, psf: rep.psf });
    lineChart($("#hv-c2", out), rep.trend, { label: rep.estate, psf: rep.psf, cmp: rep.cmp, cmpLabel: rep.cmpLabel });
    var h = $("h2", out); out.scrollIntoView({ behavior: "smooth", block: "start" }); try { h.focus({ preventScroll: true }); } catch (e) {}
  }
  function message(html) {
    out.innerHTML = '<div class="wrap"><div class="panel hv-msg">' + html + "</div></div>"; out.hidden = false;
    out.scrollIntoView({ behavior: "smooth", block: "start" });
  }

  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var kind = (form.querySelector("input[name=kind]:checked") || {}).value, type = form.elements.type.value;
    var field = form.querySelector("[name=estate]"), estate = field ? field.value.trim() : "";
    if (!estate) { field && field.focus(); field && field.setAttribute("aria-invalid", "true"); return; }
    field.removeAttribute("aria-invalid");
    var btn = form.querySelector("button[type=submit]"), label = btn.textContent;
    btn.disabled = true; btn.textContent = "Finding sales\u2026";
    track("estate_report", { property: kind, type: type });
    (kind === "HDB flat" ? hdb(estate, type) : pte(estate, type)).then(show).catch(function (err) {
      var rep = { typeLabel: type, estate: estate, total: 0, psf: kind !== "HDB flat" };
      if (err && err.notFound) message("<h2>We couldn't match \u201c" + esc(estate) + "\u201d</h2><p>Try the condo's name or the area, such as Bishan or Seletar Hills. Or ask us and we'll pull the sales for you.</p>" + unlock(rep));
      else { console.warn("[FSP] estate report", err); message("<h2>The sales couldn't load just now</h2><p>Please try again in a minute, or ask us and we'll send them to you.</p>" + unlock(rep)); }
    }).then(function () { btn.disabled = false; btn.textContent = label; });
  });
})();
