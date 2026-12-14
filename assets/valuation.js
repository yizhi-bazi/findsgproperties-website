/* HDB estimated value. Model and comparable sales are built nightly by scripts/hdb_valuation.py. */
(function () {
  var form = document.getElementById("val-form"), out = document.getElementById("val-out");
  if (!form || !out) return;
  var ROOT = (document.documentElement.getAttribute("data-root") || "") + "data/hdb/val/";
  var $ = function (id) { return document.getElementById(id); };
  var INK = "#17202A", GRID = "#E6E9EB", RED = "#C81E1E";
  var model = null, town = null, chart = null;
  var key = function (t) { return t.replace(/\//g, "-").replace(/ /g, "_"); };
  var title = function (s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); };
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var money = function (v) { return "S$" + Math.round(v).toLocaleString("en-SG"); };
  var k = function (v) { return "S$" + (Math.round(v / 1000)).toLocaleString("en-SG") + "k"; };
  var pct = function (v, d) { return (v > 0 ? "+" : "") + (v * 100).toFixed(d == null ? 1 : d) + "%"; };
  var monthName = function (m) { return new Date(m + "-01T00:00:00").toLocaleDateString("en-SG", { month: "short", year: "numeric" }); };
  function setOpts(sel, list, placeholder) {
    sel.innerHTML = (placeholder ? '<option value="">' + esc(placeholder) + "</option>" : "") + list.map(function (o) { return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + "</option>"; }).join("");
    sel.disabled = !list.length;
  }
  function storeyMid(s) { var p = String(s).split(" TO "); return (parseInt(p[0], 10) + parseInt(p[1], 10)) / 2; }
  function remLease(lcd, month) { return 99 - (parseInt(month.slice(0, 4), 10) + (parseInt(month.slice(5, 7), 10) - 0.5) / 12 - lcd); }
  function feats(area, s, rem) {
    s = s / 10;
    return [Math.log(area), s, s * s, rem / 10].concat(model.knots.map(function (kn) { return Math.max(0, rem - kn) / 10; }));
  }
  function block() { var b = $("v-block").value; return b ? town.blocks[b] : null; }

  fetch(ROOT + "model.json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (m) {
    model = m;
    var a = m.accuracy && m.accuracy.ALL;
    if (a) $("val-acc-intro").textContent = "How close is it? Tested on " + a.n.toLocaleString("en-SG") + " real resales in " + m.accuracy.tested_months.map(monthName).join(", ") +
      ", using only data from before each sale: half were within " + a.median_abs_pct + "% of the estimate, and " + a.within_10_pct + "% were within 10%.";
  }).catch(function () { out.innerHTML = '<div class="panel"><p class="notice">The estimator is being prepared and will be ready after tonight\'s data update.</p></div>'; });

  $("v-town").addEventListener("change", function () {
    var t = this.value; town = null;
    ["v-street", "v-block", "v-type", "v-storey", "v-area", "v-model"].forEach(function (id) { $(id).disabled = true; });
    if (!t) return;
    fetch(ROOT + key(t) + ".json").then(function (r) { return r.json(); }).then(function (j) {
      town = j;
      var streets = Array.from(new Set(Object.keys(j.blocks).map(function (b) { return b.split("|")[1]; }))).sort();
      setOpts($("v-street"), streets.map(function (s) { return [s, title(s)]; }), "Choose a street");
    });
  });
  $("v-street").addEventListener("change", function () {
    var st = this.value;
    var bl = Object.keys(town.blocks).filter(function (b) { return b.split("|")[1] === st; })
      .sort(function (a, b) { return parseInt(a, 10) - parseInt(b, 10) || a.localeCompare(b); });
    setOpts($("v-block"), bl.map(function (b) { return [b, "Block " + b.split("|")[0]]; }), "Choose a block");
    ["v-type", "v-storey", "v-area", "v-model"].forEach(function (id) { $(id).disabled = true; });
  });
  $("v-block").addEventListener("change", function () {
    var b = block(); if (!b) return;
    var fts = Object.keys(b.ft).filter(function (f) { return model && model.fts[f]; }).sort();
    setOpts($("v-type"), fts.map(function (f) { return [f, title(f)]; }), fts.length > 1 ? "Choose a flat type" : null);
    $("v-lease").textContent = "Lease started " + b.lcd + ", about " + Math.max(0, Math.round(remLease(b.lcd, model.asof))) + " years left.";
    if (fts.length === 1) $("v-type").dispatchEvent(new Event("change"));
  });
  $("v-type").addEventListener("change", function () {
    var b = block(), ft = this.value; if (!b || !ft) return;
    var f = b.ft[ft], all = ["01 TO 03", "04 TO 06", "07 TO 09", "10 TO 12", "13 TO 15", "16 TO 18", "19 TO 21", "22 TO 24", "25 TO 27", "28 TO 30", "31 TO 33", "34 TO 36", "37 TO 39", "40 TO 42", "43 TO 45", "46 TO 48", "49 TO 51"];
    var top = Math.max.apply(null, f.storeys.map(storeyMid));
    var list = all.filter(function (s) { return storeyMid(s) <= top + 3; });
    setOpts($("v-storey"), list.map(function (s) { return [s, "Storey " + parseInt(s, 10) + " to " + parseInt(s.split(" TO ")[1], 10)]; }));
    $("v-storey").value = f.storeys[Math.floor(f.storeys.length / 2)];
    $("v-area").disabled = false; $("v-area").value = Math.round(f.area); showSqft();
    var models = [model.fts[ft].base_model].concat(Object.keys(model.fts[ft].model)).filter(function (v, i, a) { return a.indexOf(v) === i; }).sort();
    if (models.indexOf(f.model) < 0) models.push(f.model);
    setOpts($("v-model"), models.map(function (m) { return [m, m]; })); $("v-model").value = f.model;
  });
  function showSqft() { var a = +$("v-area").value; $("v-sqft").textContent = a ? "About " + Math.round(a * 10.7639).toLocaleString("en-SG") + " sqft" : ""; }
  $("v-area").addEventListener("input", showSqft);

  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var b = block(), ft = $("v-type").value;
    if (!model || !town || !b || !ft) return;
    var m = model.fts[ft], area = +$("v-area").value, storey = $("v-storey").value, fm = $("v-model").value;
    var s = storeyMid(storey), rem = remLease(b.lcd, model.asof);
    var x = feats(area, s, rem), base = m.intercept;
    m.num.forEach(function (c, i) { base += c * x[i]; });
    var townEff = town.town_eff[ft] || 0, modelEff = m.model[fm] || 0, blockEff = b.eff || 0, drift = town.drift[ft] || 0;
    var levelNow = m.level + m.slope * 2;   // the index is centred about a month before the latest data
    var logp = base + townEff + modelEff + blockEff + drift + levelNow;
    var model$ = Math.exp(logp);
    var userAdj = (+$("v-cond").value) + (+$("v-view").value) + ($("v-corner").checked ? +$("v-corner").value : 0) + ($("v-noise").checked ? +$("v-noise").value : 0);
    var est = model$ * (1 + userAdj);
    // storey and lease effects relative to a mid-floor flat with the block's typical lease, for the explanation
    var xMid = feats(area, 8, rem), midLog = m.intercept; m.num.forEach(function (c, i) { midLog += c * xMid[i]; });
    var storeyEff = Math.exp(base - midLog) - 1;
    var acc = model.accuracy[ft] || model.accuracy.ALL;
    // range: the back-tested 80th-percentile error, wider when the block has few sales of its own
    var halfW = (acc ? acc.p80_abs_pct / 100 : 0.08) * (b.n >= 10 ? 1 : b.n >= 3 ? 1.2 : 1.45);
    var lo = est * (1 - halfW), hi = est * (1 + halfW);
    var conf = b.n >= 10 ? ["High", "your block had " + b.n + " resales in the last 3 years"] : b.n >= 3 ? ["Medium", "your block had only " + b.n + " resales in the last 3 years"] : ["Lower", "your block had very few resales in the last 3 years, so the estimate leans on the rest of the town"];
    var months = model.months, last = months[months.length - 1];
    var yrAgo = months[months.length - 13];
    var trend12 = Math.exp(m.month[last] - m.month[yrAgo]) - 1;
    var ask = +$("v-ask").value || 0;
    var blockAddr = b ? $("v-block").value.split("|") : ["", ""];
    var label = "Block " + blockAddr[0] + " " + title(blockAddr[1]) + ", " + title(ft) + ", storey " + parseInt(storey, 10) + " to " + parseInt(storey.split(" TO ")[1], 10) + ", " + area + " sqm";
    var waText = "Hi, I used your HDB estimator for " + label + " (" + title(town.town) + "). It estimated about " + k(est) + " (" + k(lo) + " to " + k(hi) + "). I'd like a proper price review. (Sent from findsgproperties.com, HDB estimate page)";
    var rows = [
      ["Today's market, " + title(ft) + " in " + title(town.town), null, "Starting point from recent sales and the market index"],
      ["Your block's own sales", Math.exp(blockEff) - 1, b.n ? "Based on " + b.n + " resales in your block" : "No recent sales in your block"],
      ["Storey " + parseInt(storey, 10) + " to " + parseInt(storey.split(" TO ")[1], 10), storeyEff, "Compared with a mid-floor flat (storey 7 to 9)"],
      [title(town.town) + "'s recent direction", Math.exp(drift) - 1, "How the last 6 months compare with the wider market"],
      ["Your adjustments", userAdj, "Condition, view, corner unit and noise"]
    ];
    out.innerHTML =
      '<div class="panel val-result"><p class="val-for">' + esc(label) + "</p>" +
      '<p class="val-label">Estimated value</p><p class="val-big">' + k(est) + "</p>" +
      '<p class="val-range">Likely range <strong>' + k(lo) + " to " + k(hi) + "</strong> · about " + money(est / (area * 10.7639)) + " psf</p>" +
      '<p class="val-conf"><span class="val-badge c-' + conf[0].toLowerCase() + '">' + conf[0] + " confidence</span> " + esc(conf[1]) + ".</p>" +
      (ask ? '<p class="val-ask">' + (ask > hi ? "The price of " + money(ask) + " is <strong>above</strong> the likely range, by about " + k(ask - est) + " over the estimate. A buyer may need to pay that much in cash over valuation (COV) if HDB's valuer comes in near the estimate." : ask < lo ? "The price of " + money(ask) + " is <strong>below</strong> the likely range, about " + k(est - ask) + " under the estimate." : "The price of " + money(ask) + " is <strong>within</strong> the likely range.") + "</p>" : "") +
      '<table class="val-why"><tbody>' + rows.map(function (r) { return "<tr><td>" + esc(r[0]) + '<small>' + esc(r[2]) + "</small></td><td>" + (r[1] == null ? "" : '<span class="' + (r[1] >= 0 ? "up" : "down") + '">' + pct(r[1]) + "</span>") + "</td></tr>"; }).join("") + "</tbody></table>" +
      '<p class="small muted">Prices for ' + esc(title(ft)) + " flats have moved " + pct(trend12) + " over the 12 months to " + monthName(last) + ". Data up to " + monthName(last) + ".</p>" +
      '<a class="btn" href="https://wa.me/' + form.getAttribute("data-wanum") + "?text=" + encodeURIComponent(waText) + '" target="_blank" rel="noopener">Ask us for a proper price review</a></div>';
    drawMore(ft, b, storey, area, levelNow);
    if (window.innerWidth < 880) out.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  function drawMore(ft, b, storey, area, levelNow) {
    var m = model.fts[ft], months = model.months, sec = $("val-more");
    sec.hidden = false;
    $("val-trend-title").textContent = "Market trend, " + title(ft) + " flats (all towns)";
    var base = m.month[months[0]];
    if (chart) chart.destroy();
    chart = new Chart($("val-trend"), { type: "line",
      data: { labels: months.map(function (x) { return new Date(x + "-01T00:00:00").toLocaleDateString("en-SG", { month: "short", year: "2-digit" }); }),
        datasets: [{ data: months.map(function (x) { return +((Math.exp(m.month[x] - base) - 1) * 100).toFixed(1); }), borderColor: RED, backgroundColor: RED, pointRadius: 0, borderWidth: 2, tension: 0 }] },
      options: { responsive: true, maintainAspectRatio: false, animation: false, plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, displayColors: false, callbacks: { label: function (c) { return (c.parsed.y > 0 ? "+" : "") + c.parsed.y + "% since " + monthName(months[0]); } } } },
        scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 8 } }, y: { grid: { color: GRID }, ticks: { callback: function (v) { return (v > 0 ? "+" : "") + v + "%"; } } } } } });
    $("val-trend-note").textContent = "Same-quality flats compared month by month, so the line shows market movement, not a change in the mix of flats sold.";
    var parts = $("v-block").value.split("|"), s = storeyMid(storey);
    var comps = town.comps.filter(function (c) { return c[3] === ft; }).map(function (c) {
      var score = (c[1] === parts[0] && c[2] === parts[1] ? 0 : c[2] === parts[1] ? 40 : 100) + Math.abs(storeyMid(c[4]) - s) * 1.5 + Math.abs(c[5] - area) * 0.8 + (months.length - months.indexOf(c[0])) * 1.2;
      return { c: c, score: score };
    }).sort(function (a, b) { return a.score - b.score; }).slice(0, 10).map(function (o) { return o.c; });
    $("val-comps").innerHTML = comps.length ? comps.map(function (c) {
      var me = m.month[c[0]]; var adj = me == null ? c[8] : c[8] * Math.exp(levelNow - me);
      return "<tr><td>" + monthName(c[0]) + "</td><td>" + esc(c[1]) + " " + esc(title(c[2])) + "</td><td>" + parseInt(c[4], 10) + " to " + parseInt(c[4].split(" TO ")[1], 10) + "</td><td>" + c[5] + "</td><td>" + money(c[8]) + "</td><td>" + money(adj) + "</td></tr>";
    }).join("") : '<tr><td colspan="6">No recent sales of this flat type nearby.</td></tr>';
  }
})();
