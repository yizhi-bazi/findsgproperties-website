/* HDB estimated value. Model and comparable sales are built nightly by scripts/hdb_valuation.py. */
(function () {
  document.body.classList.add("val-page");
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
    if (a) $("val-acc-intro").textContent = "How close is it? We tested this on " + a.n.toLocaleString("en-SG") + " recent HDB sales. Half of our estimates were within " +
      Math.round(a.median_abs_pct) + "% of the actual price, and about " + Math.round(a.within_10_pct / 10) + " in 10 were within 10%.";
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
      ["Your block and street", Math.exp(blockEff) - 1, b.n ? "Based on " + b.n + " resales in your block and recent sales along your street" : "Based on recent sales along your street"],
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
      '<a class="btn val-wa" href="https://wa.me/' + form.getAttribute("data-wanum") + "?text=" + encodeURIComponent(waText) + '" target="_blank" rel="noopener">Ask us for a proper price review</a>' +
      '<div class="val-printbar"><label for="vp-name">Prepared for (optional)</label><div><input id="vp-name" type="text" placeholder="Client\'s name"><button type="button" class="btn ghost" id="vp-print">Print or save as PDF</button></div></div></div>';
    out.insertAdjacentHTML("beforeend", '<div class="panel val-compsbox"><h2>Recent sales used for comparison</h2><div class="tx-tablewrap"><table class="tx-table val-comps"><thead><tr><th>Month</th><th>Block</th><th class="num">Size (sqm)</th><th class="num">Sold for</th><th class="num">At today\'s prices</th></tr></thead><tbody id="val-comps"></tbody></table></div><p class="small muted">"At today\'s prices" adjusts each sale for how the market has moved since.</p></div>');
    $("val-block-slot").innerHTML = ('<div class="panel val-block" id="val-block"><h2>Past sales in Block ' + esc(blockAddr[0]) + " " + esc(title(blockAddr[1])) + '</h2>' +
      '<p class="small muted" id="vb-sub">Loading past resales in this block...</p>' +
      '<div class="vb-compare" id="vb-compare" hidden><label for="vb-cmp">Compare this block with</label><select id="vb-cmp"></select><p class="small muted" id="vb-cmpnote"></p></div>' +
      '<div class="vb-legend" id="vb-legend" hidden><span><i class="dot sel"></i>' + esc(title(ft)) + ' sales in this block</span><span><i class="line"></i>Block yearly median</span><span id="vb-cmpleg" hidden><i class="line cmp"></i><span id="vb-cmpname"></span></span></div>' +
      '<h3 class="vb-h">Sale prices</h3><div class="vb-chart"><canvas id="vb-canvas" role="img" aria-label="Resale prices in this block"></canvas></div>' +
      '<h3 class="vb-h">Price per sq ft</h3><p class="small muted vb-psfnote" id="vb-psfnote"></p><div class="vb-chart"><canvas id="vb-psf" role="img" aria-label="Price per square foot of each resale in this block, with the yearly median"></canvas></div>' +
      '<div class="vb-streets" id="vb-streets" hidden><h3 class="vb-h" id="vb-streets-title"></h3><p class="small muted">Median price and price per sq ft of the same flat type on each street with 3 or more sales. Click a street to draw it on the charts above.</p>' +
      '<div class="tx-tablewrap"><table class="val-comps vb-st-table"><thead><tr><th>Street</th><th class="num">Sales</th><th class="num">Median price</th><th class="num">Median psf</th><th class="num">vs estate</th></tr></thead><tbody id="vb-streets-rows"></tbody></table></div></div>' +
      '<div class="tx-tablewrap vb-tablewrap"><table class="tx-table vb-table"><thead><tr><th>Month</th><th>Flat type</th><th>Storey</th><th>Size</th><th>Model</th><th>Price</th><th>psf</th></tr></thead><tbody id="vb-rows"></tbody></table></div></div>');
    blockHistory(town.town, blockAddr[0], blockAddr[1], ft);
    drawMore(ft, b, storey, area, levelNow);
    $("vp-print").addEventListener("click", function () {
      var n = $("vp-name").value.trim();
      $("vp-for").textContent = n ? "Prepared for " + n : "";
      $("vp-date").textContent = new Date().toLocaleDateString("en-SG", { day: "numeric", month: "long", year: "numeric" });
      window.print();
    });
    if (window.innerWidth < 880) out.scrollIntoView({ behavior: "smooth", block: "start" });
  });

  var DGS = "https://data.gov.sg/api/action/datastore_search?resource_id=" + ((window.FSP && window.FSP.hdb) || "d_8b84c4ee58e3cfc0ece0d773c8ca6abc");
  var bchart = null, YEARS = 5, blockData = null, estateFt = null;
  function yearsLabel(n) { return n === 1 ? "12 months" : n + " years"; }
  function windowStart() {   // first month shown, e.g. "2022-01" for 5 years to Dec 2026
    var y = parseInt(model.asof.slice(0, 4), 10) - YEARS, m = parseInt(model.asof.slice(5, 7), 10) + 1;
    if (m > 12) { m = 1; y++; }
    return y + "-" + (m < 10 ? "0" : "") + m;
  }
  function blockHistory(townName, blk, street, ft) {
    var f = { town: townName, block: blk, street_name: street };
    fetch(DGS + "&limit=1000&sort=" + encodeURIComponent("month desc") + "&filters=" + encodeURIComponent(JSON.stringify(f)))
      .then(function (r) { return r.json(); }).then(function (j) {
        if (!j.success) throw new Error("data.gov.sg");
        blockData = { rows: j.result.records, ft: ft, blk: blk, street: street, f: f, old: false };
        renderBlock();
      }).catch(function () { var sub = $("vb-sub"); if (sub) sub.textContent = "Past sales couldn't load just now. Please try again in a moment."; });
  }
  // older HDB datasets on data.gov.sg (fetched only when a range before 2017 is picked)
  var HDB_OLD = ["d_ea9ed51da2787afaf8e51f827c304208", "d_2d5ff9ea31397b66239f245f57751537", "d_43f493c6c50d54243cc1eab0df142d6a"];
  function loadOldBlock() {
    var bd = blockData; bd.old = "loading";
    var sub = $("vb-sub"); if (sub) sub.textContent = "Loading older resales in this block...";
    Promise.all(HDB_OLD.map(function (res) {
      return fetch("https://data.gov.sg/api/action/datastore_search?resource_id=" + res + "&limit=1000&filters=" + encodeURIComponent(JSON.stringify(bd.f)))
        .then(function (r) { return r.json(); }).then(function (j) { return j.success ? j.result.records : []; }).catch(function () { return []; });
    })).then(function (parts) {
      if (blockData !== bd) return;
      parts.forEach(function (p) { bd.rows = bd.rows.concat(p); });
      bd.rows.sort(function (a, b) { return a.month < b.month ? 1 : a.month > b.month ? -1 : 0; });
      bd.old = true; renderBlock();
    });
  }
  function renderBlock() {
    if (!blockData) return;
    if (windowStart() < "2017-01" && !blockData.old) return loadOldBlock();
    if (blockData.old === "loading") return;
    var ft = blockData.ft, blk = blockData.blk, street = blockData.street;
    var from = windowStart();
    var firstX = +from.slice(0, 4) + (+from.slice(5, 7) - 1) / 12;
        var rows = blockData.rows.filter(function (r) { return r.month >= from; });
        var sub = $("vb-sub"); if (!sub) return;
        $("val-block").classList.remove("vb-empty");
        if (!rows.length) { sub.textContent = "No resales recorded in this block in the last " + yearsLabel(YEARS) + ". Try a longer range."; ["vb-legend", "vb-compare", "vb-streets"].forEach(function (id) { if ($(id)) $(id).hidden = true; }); if (bchart) { bchart.destroy(); bchart = null; } if (window._vbPsf) { window._vbPsf.destroy(); window._vbPsf = null; } $("vb-rows").innerHTML = ""; $("vb-psfnote").textContent = ""; return; }
        var sel = rows.filter(function (r) { return r.flat_type === ft; });
        var med = function (a) { a = a.slice().sort(function (x, y) { return x - y; }); return a.length ? a[Math.floor(a.length / 2)] : null; };
        var firstY = +from.slice(0, 4), lastY = +model.asof.slice(0, 4);
        var midX = function (y) { return Math.max(y + 0.5, (firstX + y + 1) / 2); };
        var yearly = [];
        for (var y = firstY; y <= lastY; y++) { var v = med(sel.filter(function (r) { return +r.month.slice(0, 4) === y; }).map(function (r) { return +r.resale_price; })); if (v) yearly.push({ x: midX(y), y: v }); }
        var chg = yearly.length > 1 ? yearly[yearly.length - 1].y / yearly[0].y - 1 : null;
        sub.textContent = (from < "2012-03" ? "Before March 2012, HDB's records use the month a resale was approved, not registered. " : "") + rows.length + " resale" + (rows.length === 1 ? "" : "s") + " in the last " + yearsLabel(YEARS) + " (since " + monthName(from) + "), " + sel.length + " of them " + title(ft) + " flats." +
          (chg != null ? " The yearly median " + title(ft) + " price moved " + pct(chg) + " from " + Math.floor(yearly[0].x) + " to " + Math.floor(yearly[yearly.length - 1].x) + "." : "");
        $("vb-legend").hidden = false;
        var pt = function (r) { var m = r.month; return { x: +m.slice(0, 4) + (+m.slice(5, 7) - 0.5) / 12, y: +r.resale_price, r: r }; };
        if (bchart) bchart.destroy();
        bchart = new Chart($("vb-canvas"), { type: "scatter", data: { datasets: [
            { label: title(ft) + " yearly median", type: "line", data: yearly, borderColor: INK, backgroundColor: INK, borderWidth: 2, pointRadius: 3, tension: 0, order: 0 },
            { label: title(ft), data: sel.map(pt), backgroundColor: RED, pointRadius: 4.5, pointHoverRadius: 6, order: 1 }] },
          options: { responsive: true, maintainAspectRatio: false, animation: false, plugins: { legend: { display: false },
              tooltip: { backgroundColor: INK, displayColors: false, callbacks: { label: function (c) { var r = c.raw.r; if (c.raw.g) return c.raw.g + ": median " + money(c.parsed.y) + " (" + c.raw.n + " sales)"; if (!r) return "Block median " + money(c.parsed.y); return [monthName(r.month) + ": " + money(+r.resale_price), title(r.flat_type) + ", storey " + parseInt(r.storey_range, 10) + " to " + parseInt(r.storey_range.split(" TO ")[1], 10) + ", " + r.floor_area_sqm + " sqm"]; } } } },
            scales: { x: { type: "linear", min: firstX, max: lastY + 1, grid: { color: GRID }, ticks: { stepSize: 1, callback: function (v) { return Number.isInteger(v) ? v : ""; } } },
              y: { grid: { color: GRID }, ticks: { callback: function (v) { return "S$" + Math.round(v / 1000) + "k"; } } } } } });
        var psfOf = function (r) { return +r.resale_price / (+r.floor_area_sqm * 10.7639); };
        var psfYear = [];
        for (var yy = firstY; yy <= lastY; yy++) { var pv = med(sel.filter(function (r) { return +r.month.slice(0, 4) === yy; }).map(psfOf)); if (pv) psfYear.push({ x: midX(yy), y: pv }); }
        var pchg = psfYear.length > 1 ? psfYear[psfYear.length - 1].y / psfYear[0].y - 1 : null;
        $("vb-psfnote").textContent = title(ft) + " sales in this block. Price per sq ft lets you compare flats of different sizes." + (pchg != null ? " The yearly median moved from " + money(psfYear[0].y) + " psf in " + Math.floor(psfYear[0].x) + " to " + money(psfYear[psfYear.length - 1].y) + " psf in " + Math.floor(psfYear[psfYear.length - 1].x) + " (" + pct(pchg) + ")." : "");
        var ppt = function (r) { var m = r.month; return { x: +m.slice(0, 4) + (+m.slice(5, 7) - 0.5) / 12, y: psfOf(r), r: r }; };
        if (window._vbPsf) window._vbPsf.destroy();
        window._vbPsf = new Chart($("vb-psf"), { type: "scatter", data: { datasets: [
            { label: "Yearly median psf", type: "line", data: psfYear, borderColor: INK, backgroundColor: INK, borderWidth: 2.5, pointRadius: 3, tension: 0, order: 0 },
            { label: title(ft), data: sel.map(ppt), backgroundColor: RED, pointRadius: 4.5, pointHoverRadius: 6, order: 1 }] },
          options: { responsive: true, maintainAspectRatio: false, animation: false, plugins: { legend: { display: false },
              tooltip: { backgroundColor: INK, displayColors: false, callbacks: { label: function (c) { var r = c.raw.r; if (c.raw.g) return c.raw.g + ": median " + money(c.parsed.y) + " psf (" + c.raw.n + " sales)"; if (!r) return "Block median " + money(c.parsed.y) + " psf"; return [monthName(r.month) + ": " + money(c.parsed.y) + " psf", title(r.flat_type) + ", " + money(+r.resale_price)]; } } } },
            scales: { x: { type: "linear", min: firstX, max: lastY + 1, grid: { color: GRID }, ticks: { stepSize: 1, callback: function (v) { return Number.isInteger(v) ? v : ""; } } },
              y: { grid: { color: GRID }, ticks: { callback: function (v) { return "S$" + Math.round(v); } } } } } });
        cmpState = { ft: ft, blk: blk, street: street, lcd: (block() || {}).lcd, yearly: yearly, psfYear: psfYear, firstY: firstY, firstX: firstX, midX: midX };
        setupCompare();
        $("vb-rows").innerHTML = rows.map(function (r) {
          var psf = +r.resale_price / (+r.floor_area_sqm * 10.7639);
          return '<tr class="' + (r.flat_type === ft ? "sel" : "") + '"><td>' + monthName(r.month) + "</td><td>" + esc(title(r.flat_type)) + "</td><td>" + parseInt(r.storey_range, 10) + " to " + parseInt(r.storey_range.split(" TO ")[1], 10) + "</td><td>" + esc(r.floor_area_sqm) + " sqm</td><td>" + esc(r.flat_model) + "</td><td>" + money(+r.resale_price) + "</td><td>" + money(psf) + "</td></tr>";
        }).join("");
  }

  // ---- compare the block with another group of flats (same flat type)
  var cmpState = null, groupCache = {};
  var BLUE = "#2F6DB5";
  function decadeOf(y) { return Math.floor(y / 10) * 10 + "s"; }
  function getJSON(name) {
    if (!groupCache[name]) groupCache[name] = fetch(ROOT + name + ".json").then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); });
    return groupCache[name];
  }
  function setupCompare() {
    var st = cmpState, g = town.groups && town.groups[st.ft], box = $("vb-compare");
    if (!g || !box) return;
    var T = title(town.town), dec = st.lcd ? decadeOf(st.lcd) : null, opts = [];
    var o = function (v, t) { return '<option value="' + esc(v) + '">' + esc(t) + "</option>"; };
    opts.push(o("", "Nothing, just this block"));
    opts.push('<optgroup label="Suggested">' + o("town", "All of " + T) + o("street", "All blocks on " + title(st.street)) +
      (dec ? o("dec:" + dec, T + " flats completed in the " + dec + " (same era as this block)") + o("sgdec:" + dec, "Flats across Singapore completed in the " + dec) : "") + "</optgroup>");
    var decs = Object.keys(g.dec || {}).sort();
    if (decs.length) opts.push('<optgroup label="By completion year, in ' + esc(T) + '">' + decs.map(function (d) { return o("dec:" + d, "Completed in the " + d); }).join("") + "</optgroup>");
    var streets = Object.keys(g.street || {}).filter(function (k) { return k !== st.street && g.street[k].some(function (a) { return a[0] >= 3; }); }).sort();
    if (streets.length) opts.push('<optgroup label="Other streets in ' + esc(T) + '">' + streets.map(function (k) { return o("st:" + k, "All blocks on " + title(k)); }).join("") + "</optgroup>");
    var towns = Array.prototype.slice.call($("v-town").options).filter(function (x) { return x.value && x.value !== town.town; });
    opts.push('<optgroup label="Other estates">' + o("sg", "All of Singapore") + towns.map(function (x) { return o("t:" + x.value, x.textContent); }).join("") + "</optgroup>");
    var sel = $("vb-cmp"), prev = sel.value; sel.innerHTML = opts.join(""); sel.value = "town";
    if (prev && sel.querySelector('option[value="' + prev.replace(/"/g, "") + '"]')) sel.value = prev;
    box.hidden = false;
    sel.onchange = applyCompare; applyCompare();
    streetTable(g, T);
  }
  function streetTable(g, T) {
    var box = $("vb-streets"); if (!box || !g.street) return;
    var yrs = town.years, k = yrs.length - 1;
    // latest year with enough sales across the estate
    while (k > 0 && Object.keys(g.street).reduce(function (n, s) { return n + ((g.street[s][k] || [0])[0] || 0); }, 0) < 20) k--;
    var rows = Object.keys(g.street).map(function (s) { var a = g.street[s][k] || [0]; return { s: s, n: a[0], p: a[1], psf: a[2] }; })
      .filter(function (r) { return r.n >= 3 || r.s === cmpState.street; })
      .sort(function (a, b) { return (b.psf || 0) - (a.psf || 0); });
    if (!rows.length) { box.hidden = true; return; }
    var all = g.all[k] || [0];
    box.hidden = false;
    $("vb-streets-title").textContent = "Compare streets in " + T + ", " + title(cmpState.ft) + " flats sold in " + yrs[k];
    $("vb-streets-rows").innerHTML = rows.map(function (r) {
      var d = all[2] && r.psf ? r.psf / all[2] - 1 : null;
      return '<tr class="' + (r.s === cmpState.street ? "sel" : "") + '" data-st="' + esc(r.s) + '"><td>' + esc(title(r.s)) + (r.s === cmpState.street ? " <small>(this block's street)</small>" : "") + '</td><td class="num">' + r.n + '</td><td class="num">' + (r.p ? money(r.p) : "-") + '</td><td class="num">' + (r.psf ? money(r.psf) : "-") + '</td><td class="num">' + (d == null ? "-" : (d >= 0 ? "+" : "") + Math.round(d * 100) + "%") + "</td></tr>";
    }).join("") + '<tr class="tot"><td>All of ' + esc(T) + '</td><td class="num">' + all[0] + '</td><td class="num">' + (all[1] ? money(all[1]) : "-") + '</td><td class="num">' + (all[2] ? money(all[2]) : "-") + '</td><td class="num">-</td></tr>';
    Array.prototype.forEach.call($("vb-streets-rows").querySelectorAll("tr[data-st]"), function (tr) {
      tr.addEventListener("click", function () { var sv = tr.getAttribute("data-st"); $("vb-cmp").value = sv === cmpState.street ? "street" : "st:" + sv; applyCompare(); $("vb-compare").scrollIntoView({ behavior: "smooth", block: "center" }); });
    });
  }
  function applyCompare() {
    var st = cmpState, v = $("vb-cmp").value, FT = title(st.ft), T = title(town.town);
    var done = function (years, arr, name) {
      [bchart, window._vbPsf].forEach(function (ch, i) {
        if (!ch) return;
        ch.data.datasets = ch.data.datasets.filter(function (d) { return !d.cmp; });
        if (arr) {
          var pts = [];
          years.forEach(function (y, k) { var a = arr[k]; if (y >= st.firstY && a && a[0] >= 3) pts.push({ x: st.midX(y), y: a[i ? 2 : 1], g: name, n: a[0] }); });
          ch.data.datasets.push({ cmp: true, label: name, type: "line", data: pts, borderColor: BLUE, backgroundColor: BLUE, borderWidth: 2, borderDash: [6, 4], pointRadius: 3, tension: 0, order: -1 });
        }
        ch.update();
      });
      $("vb-cmpleg").hidden = !arr; $("vb-cmpname").textContent = arr ? name + ", " + FT + " median" : "";
      var note = "";
      if (arr) {
        var mine = st.psfYear, i = mine.length - 1;
        for (; i >= 0; i--) { var y = Math.floor(mine[i].x), k = years.indexOf(y); if (k >= 0 && arr[k] && arr[k][0] >= 3) break; }
        if (i >= 0) {
          var yy = Math.floor(mine[i].x), other = arr[years.indexOf(yy)][2], d = mine[i].y / other - 1;
          note = "In " + yy + ", " + FT + " flats in this block sold for a median of " + money(mine[i].y) + " psf, against " + money(other) + " psf for " + (/^(All|Flats) /.test(name) ? name.charAt(0).toLowerCase() + name.slice(1) : name) + ": " + (Math.abs(d) < 0.02 ? "about the same." : Math.round(Math.abs(d) * 100) + "% " + (d > 0 ? "higher." : "lower."));
        } else note = "Not enough sales in the same years to compare.";
      }
      if (arr) {
        var tot = 0, last = 0, ly = years[years.length - 1], fy = null;
        arr.forEach(function (a, i) { if (years[i] < st.firstY) return; if (fy == null) fy = years[i]; var c = (a && a[0]) || 0; tot += c; if (i === years.length - 1) last = c; });
        note = "Compared with " + tot.toLocaleString("en-SG") + " " + FT + " sale" + (tot === 1 ? "" : "s") + " in " + (/^(All|Flats) /.test(name) ? name.charAt(0).toLowerCase() + name.slice(1) : name) +
          (fy != null && fy < ly ? " from " + fy + " to " + ly + " (" + last.toLocaleString("en-SG") + " in " + ly + "). " : " in " + ly + ". ") + note;
      }
      $("vb-cmpnote").textContent = note;
    };
    if (!v) return done(null, null, "");
    var g = town.groups[st.ft];
    if (v === "town") return done(town.years, g.all, "All of " + T);
    if (v === "street") return done(town.years, (g.street || {})[st.street], "All blocks on " + title(st.street));
    if (v.indexOf("st:") === 0) return done(town.years, (g.street || {})[v.slice(3)], "All blocks on " + title(v.slice(3)));
    if (v.indexOf("dec:") === 0) return done(town.years, g.dec[v.slice(4)], T + " flats completed in the " + v.slice(4));
    var label = v === "sg" ? "All of Singapore" : v.indexOf("sgdec:") === 0 ? "Flats across Singapore completed in the " + v.slice(6) : title(v.slice(2));
    $("vb-cmpnote").textContent = "Loading...";
    var p = v.indexOf("t:") === 0 ? getJSON(key(v.slice(2))) : getJSON("SG");
    p.then(function (j) {
      if ($("vb-cmp").value !== v) return;
      var gg = j.groups && j.groups[st.ft];
      if (!gg) return done(j.years, null, label), ($("vb-cmpnote").textContent = "No " + FT + " sales to compare with.");
      done(j.years, v.indexOf("sgdec:") === 0 ? (gg.dec || {})[v.slice(6)] : gg.all, label);
    }).catch(function () { $("vb-cmpnote").textContent = "This comparison couldn't load just now."; });
  }

  function drawMore(ft, b, storey, area, levelNow) {
    var m = model.fts[ft], months = model.months, sec = $("val-more");
    sec.hidden = false;
    estateFt = ft;
    if (!$("val-range")) {
      $("val-more").querySelector(".wrap").insertAdjacentHTML("afterbegin", '<div class="val-range" id="val-range" role="group" aria-label="Years shown on the charts"><span>Charts show the last</span>' +
        [1, 3, 5, 10, 15, 20].map(function (n) { return '<button type="button" class="chip' + (n === YEARS ? " on" : "") + '" data-y="' + n + '">' + yearsLabel(n) + "</button>"; }).join("") + "</div>");
      Array.prototype.forEach.call($("val-range").querySelectorAll("button"), function (bt) {
        bt.addEventListener("click", function () {
          YEARS = +bt.getAttribute("data-y");
          Array.prototype.forEach.call($("val-range").querySelectorAll("button"), function (x) { x.classList.toggle("on", x === bt); });
          renderEstate(); renderBlock();
        });
      });
    }
    renderEstate();
    compsTable(ft, area, levelNow);
  }
  function renderEstate() {
    var ft = estateFt;
    var trAll = (town.trend && (town.trend[ft] || town.trend.ALL)) || [], tmAll = town.trend_months || [];
    var cut = Math.max(0, tmAll.length - YEARS * 12), tr = trAll.slice(cut), tm = tmAll.slice(cut);
    var shown = tm.length >= YEARS * 12 ? yearsLabel(YEARS) : (tm.length >= 12 ? Math.round(tm.length / 12) + " years (all we have)" : tm.length + " months");
    $("val-trend-title").textContent = title(town.town) + ", " + title(ft) + " flats: monthly resale prices, last " + shown;
    var prices = tr.map(function (x) { return x[1]; }), psfs = tr.map(function (x) { return x[2]; });
    var psfAll = trAll.map(function (x) { return x[2]; });
    var firstI = psfs.findIndex(function (v) { return v; }), lastI = psfs.length - 1 - psfs.slice().reverse().findIndex(function (v) { return v; });
    var yoy = null;
    if (tmAll.length >= 24) { var avg = function (a) { a = a.filter(function (v) { return v; }); return a.length ? a.reduce(function (p, c) { return p + c; }, 0) / a.length : null; };
      var nowA = avg(psfAll.slice(-6)), thenA = avg(psfAll.slice(-18, -12)); if (nowA && thenA) yoy = nowA / thenA - 1; }
    $("val-trend-note").textContent = "Each bar is the median price of " + title(ft) + " flats sold in " + title(town.town) + " that month; the line is their median price per sq ft." +
      (yoy != null ? " Over the last 6 months the median psf is " + pct(yoy) + " on the same period a year earlier." : "");
    if (chart) chart.destroy();
    chart = new Chart($("val-trend"), {
      data: { labels: tm.map(function (x) { return new Date(x + "-01T00:00:00").toLocaleDateString("en-SG", { month: "short", year: "2-digit" }); }),
        datasets: [
          { type: "line", label: "Median psf", data: psfs, yAxisID: "y1", borderColor: RED, backgroundColor: RED, borderWidth: 2.5, pointRadius: 0, pointHoverRadius: 4, spanGaps: true, tension: 0, order: 0 },
          { type: "bar", label: "Median price", data: prices, yAxisID: "y", backgroundColor: "rgba(27,36,51,.28)", hoverBackgroundColor: "rgba(27,36,51,.5)", borderRadius: 2, categoryPercentage: 0.9, barPercentage: 0.95, order: 1 }] },
      options: { responsive: true, maintainAspectRatio: false, animation: false, interaction: { mode: "index", intersect: false },
        plugins: { legend: { display: false }, tooltip: { backgroundColor: INK, displayColors: false, callbacks: {
          title: function (c) { return monthName(tm[c[0].dataIndex]); },
          label: function (c) { return c.dataset.type === "bar" ? "Median price " + (c.parsed.y ? money(c.parsed.y) : "no sales") : "Median psf " + (c.parsed.y ? money(c.parsed.y) : "-"); },
          afterBody: function (c) { var n = tr[c[0].dataIndex] && tr[c[0].dataIndex][0]; return n ? n + " sale" + (n === 1 ? "" : "s") : ""; } } } },
        scales: { x: { grid: { display: false }, ticks: { maxTicksLimit: 12, autoSkip: true } },
          y: { position: "left", grid: { color: GRID }, title: { display: true, text: "Median price" }, ticks: { callback: function (v) { return "S$" + Math.round(v / 1000) + "k"; } } },
          y1: { position: "right", grid: { drawOnChartArea: false }, title: { display: true, text: "Median psf" }, ticks: { callback: function (v) { return "S$" + Math.round(v); } } } } } });
  }
  function compsTable(ft, area, levelNow) {
    var m = model.fts[ft], months = model.months;
    var parts = $("v-block").value.split("|");
    var comps = town.comps.filter(function (c) { return c[3] === ft; }).map(function (c) {
      var score = (c[1] === parts[0] && c[2] === parts[1] ? 0 : c[2] === parts[1] ? 40 : 100) + Math.abs(c[5] - area) * 0.8 + (months.length - months.indexOf(c[0])) * 1.2;
      return { c: c, score: score };
    }).sort(function (a, b) { return a.score - b.score; }).slice(0, 10).map(function (o) { return o.c; });
    $("val-comps").innerHTML = comps.length ? comps.map(function (c) {
      var me = m.month[c[0]]; var adj = me == null ? c[8] : c[8] * Math.exp(levelNow - me);
      return "<tr><td>" + monthName(c[0]) + "</td><td><strong>" + esc(c[1]) + "</strong><small>" + esc(title(c[2])) + "</small></td><td class=\"num\">" + c[5] + '</td><td class="num">' + money(c[8]) + '</td><td class="num"><strong>' + money(adj) + "</strong></td></tr>";
    }).join("") : '<tr><td colspan="5">No recent sales of this flat type nearby.</td></tr>';
  }
})();
