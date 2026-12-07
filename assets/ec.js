/* EC page: resale EC price explorer, from URA caveat records (data/ura/ec.json, refreshed nightly) */
(function () {
  var $ = function (s) { return document.querySelector(s); };
  var form = $("#ec-f");
  if (!form) return;
  var money = function (n) { return "S$" + Math.round(n).toLocaleString("en-SG"); };
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var title = function (s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); };
  var BLUE = "#0B4F94", BLUE_SOFT = "#8DB3DD", RED = "#C81E1E", MUTED = "#5B6670", GRID = "#E6E9EB";
  var DATA = (document.documentElement.getAttribute("data-root") || "") + "data/ura/ec.json";
  var rows = [], charts = {};

  function median(a) { if (!a.length) return 0; var s = a.slice().sort(function (x, y) { return x - y; }), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; }
  function addMonths(m, k) { var p = m.split("-"), d = new Date(+p[0], +p[1] - 1 + k, 1); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0"); }
  function label(m) { var p = m.split("-"); return new Date(+p[0], +p[1] - 1, 1).toLocaleDateString("en-SG", { month: "short", year: "numeric" }); }
  function draw(id, cfg) { if (charts[id]) charts[id].destroy(); charts[id] = new Chart(document.getElementById(id), cfg); }

  if (!window.Chart) { $("#ec-stats").innerHTML = '<p class="notice">The charts need an internet connection to load. Please check your connection and refresh.</p>'; return; }
  Chart.defaults.font.family = '"Hanken Grotesk", system-ui, sans-serif';
  Chart.defaults.font.size = 13;
  Chart.defaults.color = MUTED;

  function fillProjects() {
    var d = form.elements.district.value, cur = form.elements.project.value;
    var names = {};
    rows.forEach(function (r) { if (!d || r.district === d) names[r.project] = 1; });
    var list = Object.keys(names).sort();
    form.elements.project.innerHTML = '<option value="">All EC projects</option>' + list.map(function (n) { return '<option value="' + esc(n) + '"' + (n === cur ? " selected" : "") + ">" + esc(title(n)) + "</option>"; }).join("");
  }

  function run() {
    var f = form.elements, d = f.district.value, proj = f.project.value, yrs = +f.years.value || 4;
    var inDist = rows.filter(function (r) { return !d || r.district === d; });
    var sel = inDist.filter(function (r) { return !proj || r.project === proj; });
    var last = rows.reduce(function (m, r) { return r.month > m ? r.month : m; }, "");
    var nowFrom = addMonths(last, -11), thenTo = addMonths(last, -12 * yrs), thenFrom = addMonths(thenTo, -11);
    var isNow = function (r) { return r.month >= nowFrom; }, isThen = function (r) { return r.month >= thenFrom && r.month <= thenTo; };
    var thenLabel = label(thenFrom) + " to " + label(thenTo), nowLabel = label(nowFrom) + " to " + label(last);

    // headline numbers
    var now = sel.filter(isNow), then = sel.filter(isThen);
    var mNow = median(now.map(function (r) { return r.psf; })), mThen = median(then.map(function (r) { return r.psf; }));
    var gain = now.length >= 5 && then.length >= 5 ? (mNow / mThen - 1) * 100 : null;
    var size = median(now.map(function (r) { return r.sqft; }));
    $("#ec-stats").innerHTML =
      '<div><span>Resales, last 12 months</span><strong>' + now.length.toLocaleString("en-SG") + "</strong></div>" +
      '<div><span>Median price psf, last 12 months</span><strong>' + (now.length ? money(mNow) : "–") + "</strong></div>" +
      '<div><span>Median price, last 12 months</span><strong>' + (now.length ? money(median(now.map(function (r) { return r.price; }))) : "–") + "</strong></div>" +
      '<div><span>Change in median psf since ' + label(thenTo) + '</span><strong>' + (gain == null ? "–" : (gain >= 0 ? "+" : "") + gain.toFixed(1) + "%") + "</strong></div>";

    // gain by project (within the district)
    var by = {};
    inDist.forEach(function (r) {
      var b = by[r.project] || (by[r.project] = { now: [], then: [], sqft: [] });
      if (isNow(r)) { b.now.push(r.psf); b.sqft.push(r.sqft); } else if (isThen(r)) b.then.push(r.psf);
    });
    var gains = Object.keys(by).map(function (p) {
      var b = by[p];
      if (b.now.length < 5 || b.then.length < 5) return null;
      var a = median(b.then), z = median(b.now), sq = median(b.sqft);
      return { p: p, pct: (z / a - 1) * 100, a: a, z: z, est: (z - a) * sq, sq: sq };
    }).filter(Boolean).sort(function (x, y) { return y.pct - x.pct; }).slice(0, 25);
    $("#ec-gain-title").textContent = "Price gain by project" + (d ? ", District " + (+d) : "");
    $("#ec-gain-note").textContent = "Change in median resale price psf: " + thenLabel + " compared with " + nowLabel + ".";
    var wrap = $(".ec-gain-wrap");
    if (!gains.length) {
      if (charts["ec-gain"]) { charts["ec-gain"].destroy(); delete charts["ec-gain"]; }
      wrap.style.height = "auto";
      wrap.querySelector("canvas").style.display = "none";
      if (!wrap.querySelector(".muted")) wrap.insertAdjacentHTML("beforeend", '<p class="muted">Not enough resales in both periods to compare. Try another district or a shorter comparison.</p>');
    } else {
      var msg = wrap.querySelector(".muted"); if (msg) msg.remove();
      wrap.querySelector("canvas").style.display = "";
      wrap.style.height = (gains.length * 30 + 50) + "px";
      draw("ec-gain", {
        type: "bar",
        data: { labels: gains.map(function (g) { return title(g.p); }),
          datasets: [{ data: gains.map(function (g) { return +g.pct.toFixed(1); }), borderRadius: 4, barPercentage: 0.7,
            backgroundColor: gains.map(function (g) { return g.pct < 0 ? RED : (!proj || g.p === proj ? BLUE : BLUE_SOFT); }) }] },
        options: { indexAxis: "y", maintainAspectRatio: false, animation: false,
          plugins: { legend: { display: false }, tooltip: { callbacks: { label: function (c) {
            var g = gains[c.dataIndex];
            return [(g.pct >= 0 ? "+" : "") + g.pct.toFixed(1) + "%: " + money(g.a) + " to " + money(g.z) + " psf",
              "About " + (g.est >= 0 ? "+" : "-") + money(Math.abs(g.est)) + " on a " + Math.round(g.sq).toLocaleString("en-SG") + " sqft unit"];
          } } } },
          scales: { x: { grid: { color: GRID }, ticks: { callback: function (v) { return v + "%"; } } }, y: { grid: { display: false } } } }
      });
    }

    // monthly trend
    var months = {};
    sel.forEach(function (r) { (months[r.month] = months[r.month] || []).push(r.psf); });
    var ms = Object.keys(months).sort();
    draw("ec-trend", {
      type: "line",
      data: { labels: ms.map(label), datasets: [{ data: ms.map(function (m) { return months[m].length >= 2 ? Math.round(median(months[m])) : null; }),
        borderColor: BLUE, backgroundColor: BLUE, borderWidth: 2, pointRadius: 0, pointHoverRadius: 5, spanGaps: true, tension: 0.25 }] },
      options: { maintainAspectRatio: false, animation: false, interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false }, tooltip: { callbacks: { label: function (c) { var m = ms[c.dataIndex]; return money(c.parsed.y) + " psf (" + months[m].length + " sales)"; } } } },
        scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 8 } }, y: { grid: { color: GRID }, ticks: { callback: function (v) { return "S$" + v.toLocaleString("en-SG"); } } } } }
    });

    // latest transactions
    var latest = sel.slice().sort(function (a, b) { return a.month < b.month ? 1 : -1; }).slice(0, 25);
    $("#ec-table").innerHTML = latest.length ? '<table class="sales-table"><thead><tr><th>Month</th><th>Project</th><th>District</th><th>Floor</th><th>Size</th><th>Price</th><th>psf</th></tr></thead><tbody>' +
      latest.map(function (r) { return "<tr><td>" + label(r.month) + "</td><td>" + esc(title(r.project)) + "</td><td>" + (+r.district) + "</td><td>" + esc(r.floor) + "</td><td>" + r.sqft.toLocaleString("en-SG") + " sqft</td><td>" + money(r.price) + "</td><td>" + money(r.psf) + "</td></tr>"; }).join("") +
      "</tbody></table>" : '<p class="muted">No resales found.</p>';
  }

  fetch(DATA).then(function (r) { if (!r.ok) throw new Error("HTTP " + r.status); return r.json(); }).then(function (j) {
    rows = j.rows.map(function (r) { return { month: r[0], project: r[1], district: r[2], floor: r[3], sqft: r[4], price: r[5], psf: r[4] ? r[5] / r[4] : 0 }; }).filter(function (r) { return r.psf > 0; });
    var ds = {}; rows.forEach(function (r) { ds[r.district] = 1; });
    form.elements.district.insertAdjacentHTML("beforeend", Object.keys(ds).sort().map(function (d) { return '<option value="' + d + '">District ' + (+d) + "</option>"; }).join(""));
    fillProjects();
    run();
  }).catch(function () {
    $("#ec-stats").innerHTML = '<p class="notice">Resale EC data isn\'t available just now. Please try again later.</p>';
  });
  form.addEventListener("change", function (e) { if (e.target.name === "district") fillProjects(); run(); });
  form.addEventListener("submit", function (e) { e.preventDefault(); });
})();
