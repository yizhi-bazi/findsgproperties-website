/* HDB resale sales counted by price range (data/hdb/bands/<town>.json, built nightly). */
(function () {
  var form = document.getElementById("bands-form"), out = document.getElementById("bands-out");
  if (!form || !out) return;
  var $ = function (s) { return document.querySelector(s); };
  var ROOT = (document.documentElement.getAttribute("data-root") || "") + "data/hdb/bands/";
  var INK = "#17202A", MUTED = "#5B6670", GRID = "#E6E9EB", RED = "#C81E1E", BAR = "#6B7C8F";
  var cache = {}, charts = {}, towns = null;
  var key = function (t) { return t.replace(/\//g, "-").replace(/ /g, "_"); };
  var title = function (s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); };
  var num = function (n) { return Math.round(n).toLocaleString("en-SG"); };
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  function money(v) {
    if (v >= 1e6) return "S$" + (v / 1e6).toFixed(2).replace(/\.?0+$/, "") + "M";
    return v ? "S$" + Math.round(v / 1000) + "k" : "S$0";
  }
  function load(town) {
    var k = key(town || "ALL");
    if (!cache[k]) cache[k] = fetch(ROOT + k + ".json").then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); });
    return cache[k];
  }
  // count sales in [min, max) for one month's flat-type record
  function inRange(rec, ft, lo, hi) {
    var b = rec && rec[ft || "ALL"]; if (!b) return [0, 0];
    var n = 0, all = 0;
    Object.keys(b).forEach(function (i) { var c = b[i]; i = +i; all += c; if (i >= lo && i < hi) n += c; });
    return [n, all];
  }
  function range(file) {
    var f = form.elements, step = file.band, lo = Math.floor(+f.min.value / step), hi = f.max.value === "" ? Infinity : Math.floor(+f.max.value / step);
    return [lo, hi];
  }
  function yearTotals(file, year, ft) {
    var r = range(file), months = [], n = 0, all = 0;
    for (var m = 1; m <= 12; m++) {
      var mk = year + "-" + String(m).padStart(2, "0"), rec = file.months[mk];
      if (!rec) continue;
      var c = inRange(rec, ft, r[0], r[1]); months.push({ m: mk, n: c[0] }); n += c[0]; all += c[1];
    }
    return { n: n, all: all, months: months };
  }
  function label() {
    var f = form.elements, lo = +f.min.value, hi = f.max.value;
    if (!hi) return lo ? money(lo) + " or more" : "any price";
    if (!lo) return "under " + money(+hi);
    return "between " + money(lo) + " and " + money(+hi);
  }
  function draw(id, cfg) { if (charts[id]) charts[id].destroy(); charts[id] = new Chart(document.getElementById(id), cfg); }
  function opts(fmtY) {
    return { responsive: true, maintainAspectRatio: false, animation: false,
      plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false } },
      scales: { x: { grid: { display: false }, border: { display: false } }, y: { beginAtZero: true, grid: { color: GRID }, border: { display: false }, ticks: { precision: 0, callback: fmtY } } } };
  }

  function run() {
    var f = form.elements, town = f.town.value, ft = f.flat_type.value, year = f.year.value;
    if (f.max.value !== "" && +f.max.value <= +f.min.value) { out.innerHTML = '<p class="notice">Pick a "To" price above the "From" price.</p>'; $("#bands-charts").hidden = true; return; }
    Array.prototype.forEach.call(form.querySelectorAll(".bands-presets .chip"), function (c) { c.classList.toggle("on", c.dataset.min === f.min.value && c.dataset.max === f.max.value); });
    load(town).then(function (file) {
      var t = yearTotals(file, year, ft), prev = yearTotals(file, String(+year - 1), ft);
      var where = (town ? title(town) : "all towns") + (ft ? ", " + title(ft) + " flats" : "");
      var share = t.all ? (t.n / t.all * 100) : 0;
      var partial = t.months.length && t.months.length < 12 && +year === new Date().getFullYear();
      var cmp = prev.all ? (t.n === prev.n ? "the same as " : (t.n > prev.n ? "up from " : "down from ")) + num(prev.n) + " in " + (+year - 1) + (partial ? " (full year)" : "") : "";
      out.innerHTML =
        '<div class="bands-stat"><strong>' + num(t.n) + '</strong><div><p class="bands-lead">HDB flat' + (t.n === 1 ? "" : "s") + ' sold for ' + esc(label()) + ' in ' + esc(year) + (partial ? " so far" : "") + ', ' + esc(where) + '.</p>' +
        '<p class="muted">That is ' + (share < 0.1 && t.n ? "under 0.1" : share.toFixed(1)) + '% of ' + num(t.all) + ' resales' + (cmp ? ", " + esc(cmp) : "") + '.</p></div></div>';
      $("#bands-charts").hidden = !t.all;
      $("#bd-month-title").textContent = "Sales " + label() + " each month, " + year;
      draw("bd-month", { type: "bar", data: { labels: t.months.map(function (x) { return new Date(x.m + "-01T00:00:00").toLocaleDateString("en-SG", { month: "short" }); }), datasets: [{ data: t.months.map(function (x) { return x.n; }), backgroundColor: RED, borderRadius: 4, maxBarThickness: 28 }] },
        options: Object.assign(opts(function (v) { return v.toLocaleString("en-SG"); }), { plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, callbacks: { label: function (c) { return c.parsed.y.toLocaleString("en-SG") + " sales"; } } } } }) });
      var card = $("#bd-towns-card");
      if (town) { card.hidden = true; return; }
      card.hidden = false; $("#bd-towns-title").textContent = "Towns with the most sales " + label() + ", " + year;
      return townList().then(function (list) {
        return Promise.all(list.map(function (tn) { return load(tn).then(function (tf) { return { t: tn, n: yearTotals(tf, year, ft).n }; }, function () { return { t: tn, n: 0 }; }); }));
      }).then(function (rows) {
        rows = rows.filter(function (r) { return r.n; }).sort(function (a, b) { return b.n - a.n; }).slice(0, 10);
        if (!rows.length) { card.hidden = true; return; }
        draw("bd-towns", { type: "bar", data: { labels: rows.map(function (r) { return title(r.t); }), datasets: [{ data: rows.map(function (r) { return r.n; }), backgroundColor: BAR, borderRadius: 4, maxBarThickness: 22 }] },
          options: { indexAxis: "y", responsive: true, maintainAspectRatio: false, animation: false,
            plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, padding: 10, displayColors: false, callbacks: { label: function (c) { return c.parsed.x.toLocaleString("en-SG") + " sales"; } } } },
            scales: { x: { beginAtZero: true, grid: { color: GRID }, border: { display: false }, ticks: { precision: 0 } }, y: { grid: { display: false } } } } });
      });
    }).catch(function (e) {
      console.warn("[FSP] price bands unavailable", e);
      out.innerHTML = '<p class="notice">Sales by price are being prepared and will appear after tonight\'s update.</p>'; $("#bands-charts").hidden = true;
    });
  }
  function townList() {
    if (!towns) towns = fetch((document.documentElement.getAttribute("data-root") || "") + "data/hdb/index.json").then(function (r) { return r.json(); }).then(function (j) { return j.towns || []; });
    return towns;
  }

  if (!window.Chart) { out.innerHTML = '<p class="notice">The charts need an internet connection to load. Please check your connection and refresh.</p>'; return; }
  // years available: from the ALL file
  load("").then(function (file) {
    var years = Array.from(new Set(Object.keys(file.months).map(function (m) { return m.slice(0, 4); }))).sort().reverse();
    var sel = form.elements.year; sel.innerHTML = years.map(function (y) { return '<option>' + y + "</option>"; }).join("");
    // default: the last full year
    var full = years.filter(function (y) { return Object.keys(file.months).filter(function (m) { return m.slice(0, 4) === y; }).length === 12; })[0];
    sel.value = full || years[0];
    form.elements.min.value = "1000000"; form.elements.max.value = "";
    run();
  }).catch(function () { out.innerHTML = '<p class="notice">Sales by price are being prepared and will appear after tonight\'s update.</p>'; });

  form.addEventListener("change", run);
  form.addEventListener("submit", function (e) { e.preventDefault(); run(); });
  Array.prototype.forEach.call(form.querySelectorAll(".bands-presets .chip"), function (c) {
    c.addEventListener("click", function () { form.elements.min.value = c.dataset.min; form.elements.max.value = c.dataset.max; run(); });
  });
})();
