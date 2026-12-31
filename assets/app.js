/* FindSGProperties.com — site behaviour (no dependencies) */
(function () {
  var WA = "6596666653";
  var ROOT = document.documentElement.getAttribute("data-root") || "";
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };
  var money = function (n) { return "S$" + Math.round(n).toLocaleString("en-SG"); };
  var num = function (v) { return parseFloat(String(v).replace(/[^0-9.]/g, "")) || 0; };

  function toast(msg) {
    var t = $(".toast");
    if (!t) { t = document.createElement("div"); t.className = "toast"; t.setAttribute("role", "status"); document.body.appendChild(t); }
    t.textContent = msg; t.classList.add("show");
    clearTimeout(t._h); t._h = setTimeout(function () { t.classList.remove("show"); }, 2200);
  }
  /* ---------- count WhatsApp enquiries in Google Analytics (no message text or personal details are sent) ---------- */
  var track = function (name, extra) { try { if (window.gtag) window.gtag("event", name, extra || {}); } catch (err) {} };
  document.addEventListener("click", function (ev) {
    var a = ev.target.closest && ev.target.closest('a[href*="wa.me"]');
    if (a && !a.closest(".wa-out")) track("whatsapp_click", { link_place: a.closest("header,footer,.wa-float") ? "site button" : "page" });
    var c = ev.target.closest && ev.target.closest('a[href^="tel:"],a[href^="mailto:"]');
    if (c) track(c.getAttribute("href").indexOf("tel:") === 0 ? "phone_click" : "email_click", {});
  }, true);
  (function () {
    var open0 = window.open;
    window.open = function (u) {
      if (typeof u === "string" && u.indexOf("wa.me") > -1) track("whatsapp_form", {});
      return open0.apply(window, arguments);
    };
  })();
  function waLink(text) { return "https://wa.me/" + WA + "?text=" + encodeURIComponent(text); }

  /* hide images that fail to load, keeping their space */
  document.addEventListener("error", function (e) { if (e.target.tagName === "IMG") e.target.classList.add("noimg"); }, true);
  document.addEventListener("load", function (e) { if (e.target.tagName === "IMG") e.target.classList.remove("noimg"); }, true);
  $$("img").forEach(function (i) { if (i.complete && !i.naturalWidth) i.classList.add("noimg"); });

  /* ---------- mobile nav ---------- */
  var menuBtn = $(".menu-btn"), nav = $(".nav");
  if (menuBtn && nav) menuBtn.addEventListener("click", function () {
    var open = nav.classList.toggle("open");
    menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
  });

  /* ---------- shortlist (saved in this browser only) ---------- */
  var KEY = "fsp-shortlist";
  function getList() { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch (e) { return window.__sl || []; } }
  function setList(l) { window.__sl = l; try { localStorage.setItem(KEY, JSON.stringify(l)); } catch (e) {} }
  var LIST = window.LISTINGS || [];
  function byId(id) { for (var i = 0; i < LIST.length; i++) if (LIST[i].id === id) return LIST[i]; return null; }

  function renderShortlist() {
    var l = getList().filter(byId);
    $$(".shortlist-btn .count").forEach(function (c) { c.textContent = l.length; });
    $$(".heart").forEach(function (h) {
      var on = l.indexOf(h.dataset.id) > -1;
      h.setAttribute("aria-pressed", on ? "true" : "false");
      h.setAttribute("aria-label", (on ? "Remove " : "Save ") + h.dataset.name + (on ? " from" : " to") + " shortlist");
    });
    var box = $("#drawer-items");
    if (!box) return;
    if (!l.length) {
      box.innerHTML = '<p class="muted" style="padding:20px 0">Tap the heart on any listing to save it here. Your shortlist stays on this device.</p>';
      $("#send-shortlist").setAttribute("hidden", "");
      return;
    }
    $("#send-shortlist").removeAttribute("hidden");
    box.innerHTML = l.map(function (id) {
      var x = byId(id);
      return '<div class="item"><img src="' + (/^https?:/.test(x.thumb) ? x.thumb : ROOT + x.thumb) + '" alt=""><div><a href="' + ROOT + 'listings/' + x.id + '.html">' + x.title +
        '</a><div class="small muted">' + x.priceText + '</div></div><button type="button" data-remove="' + x.id + '" aria-label="Remove ' + x.title + '">×</button></div>';
    }).join("");
    $("#send-shortlist").href = waLink("Hi, I'd like to know more about these listings on FindSGProperties.com:\n" +
      l.map(function (id) { var x = byId(id); return "• " + x.title + " (" + location.origin + "/listings/" + x.id + ")"; }).join("\n"));
  }
  document.addEventListener("click", function (e) {
    var h = e.target.closest(".heart");
    if (h) {
      e.preventDefault();
      var l = getList(), i = l.indexOf(h.dataset.id);
      if (i > -1) { l.splice(i, 1); toast("Removed from shortlist"); } else { l.push(h.dataset.id); toast("Saved to shortlist"); }
      setList(l); renderShortlist(); return;
    }
    var r = e.target.closest("[data-remove]");
    if (r) { setList(getList().filter(function (x) { return x !== r.dataset.remove; })); renderShortlist(); return; }
    if (e.target.closest(".shortlist-btn")) { openDrawer(true); return; }
    if (e.target.closest("[data-close-drawer]") || e.target.classList.contains("scrim")) openDrawer(false);
  });
  function openDrawer(on) {
    var d = $(".drawer"), s = $(".scrim");
    if (!d) return;
    d.classList.toggle("open", on); s.classList.toggle("open", on);
    d.setAttribute("aria-hidden", on ? "false" : "true");
    if (on) $("[data-close-drawer]", d).focus();
  }
  document.addEventListener("keydown", function (e) { if (e.key === "Escape") { openDrawer(false); closeLb(); } });
  renderShortlist();

  /* ---------- search boxes that lead to the requirements form ---------- */
  function goFinder(form) {
    var p = new URLSearchParams(), el = form.elements;
    if (el.q && el.q.value.trim()) p.set("q", el.q.value.trim());
    if (el.type && el.type.value) p.set("type", el.type.value);
    if (el.district && el.district.value) p.set("district", el.district.options[el.district.selectedIndex].text);
    if (el.beds && el.beds.value) p.set("beds", el.beds.value);
    location.href = "find-a-home.html" + (p.toString() ? "?" + p.toString() : "");
  }
  var qsForm = $("#quick-search");
  if (qsForm && qsForm.dataset.decoy) qsForm.addEventListener("submit", function (e) { e.preventDefault(); goFinder(qsForm); });

  /* ---------- listing filters ---------- */
  var filters = $("#filters");
  if (filters) {
    var params = new URLSearchParams(location.search);
    ["q", "type", "district", "beds", "sort"].forEach(function (k) { if (params.get(k) && filters.elements[k]) filters.elements[k].value = params.get(k); });
    var run = function () {
      var f = filters.elements, q = f.q.value.trim().toLowerCase(), shown = 0;
      var cards = $$("#results .listing-card");
      cards.forEach(function (c) {
        var ok = (!q || c.dataset.search.indexOf(q) > -1) &&
          (!f.type.value || c.dataset.type === f.type.value) &&
          (!f.district.value || c.dataset.region === f.district.value) &&
          (!f.beds.value || num(c.dataset.beds) >= num(f.beds.value));
        c.hidden = !ok; if (ok) shown++;
      });
      var sort = f.sort.value, box = $("#results");
      cards.sort(function (a, b) {
        if (sort === "price-asc") return (num(a.dataset.price) || 9e12) - (num(b.dataset.price) || 9e12);
        if (sort === "price-desc") return num(b.dataset.price) - num(a.dataset.price);
        if (sort === "size") return num(b.dataset.size) - num(a.dataset.size);
        return num(a.dataset.order) - num(b.dataset.order);
      }).forEach(function (c) { box.appendChild(c); });
      $("#result-count").textContent = shown + (shown === 1 ? " home" : " homes") + (filters.dataset.decoy ? " for sale now" : " match");
      $("#no-results").hidden = shown > 0;
    };
    if (filters.dataset.decoy) {
      // For now the search sends people to the requirements form, carrying what they picked.
      ["q", "type", "district", "beds"].forEach(function (k) { if (filters.elements[k]) filters.elements[k].value = ""; });
      filters.elements.sort.addEventListener("change", run);
      filters.addEventListener("submit", function (e) { e.preventDefault(); goFinder(filters); });
    } else {
      filters.addEventListener("input", run);
      filters.addEventListener("submit", function (e) { e.preventDefault(); run(); });
    }
    $("#clear-filters") && $("#clear-filters").addEventListener("click", function () { filters.reset(); run(); });
    run();
  }

  /* ---------- gallery lightbox ---------- */
  var lb = $(".lightbox"), lbImgs = [], lbI = 0;
  function showLb() { $("img", lb).classList.remove("noimg"); $("img", lb).src = lbImgs[lbI].src; $("img", lb).alt = lbImgs[lbI].alt; $(".lb-count", lb).textContent = (lbI + 1) + " / " + lbImgs.length; }
  function closeLb() { if (lb && lb.classList.contains("open")) { lb.classList.remove("open"); if (lb._from) lb._from.focus(); } }
  if (lb) {
    lbImgs = (window.GALLERY || []);
    $$("[data-lb]").forEach(function (b) {
      b.addEventListener("click", function () { lbI = +b.dataset.lb; lb._from = b; showLb(); lb.classList.add("open"); $(".lb-close", lb).focus(); });
    });
    $(".lb-prev", lb).addEventListener("click", function () { lbI = (lbI - 1 + lbImgs.length) % lbImgs.length; showLb(); });
    $(".lb-next", lb).addEventListener("click", function () { lbI = (lbI + 1) % lbImgs.length; showLb(); });
    $(".lb-close", lb).addEventListener("click", closeLb);
    document.addEventListener("keydown", function (e) {
      if (!lb.classList.contains("open")) return;
      if (e.key === "ArrowLeft") $(".lb-prev", lb).click();
      if (e.key === "ArrowRight") $(".lb-next", lb).click();
    });
  }

  /* ---------- lightweight YouTube ---------- */
  $$(".yt").forEach(function (b) {
    b.addEventListener("click", function () {
      var f = document.createElement("iframe");
      f.src = "https://www.youtube-nocookie.com/embed/" + b.dataset.id + "?autoplay=1&rel=0";
      f.allow = "autoplay; encrypted-media; picture-in-picture"; f.allowFullscreen = true; f.title = b.getAttribute("aria-label");
      var w = document.createElement("div"); w.className = "yt-on"; w.appendChild(f);
      b.replaceWith(w);
    });
  });

  /* ---------- WhatsApp forms (no server needed) ---------- */
  $$("form[data-wa]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!form.reportValidity()) return;
      var lines = [form.dataset.wa];
      $$("input,select,textarea", form).forEach(function (el) {
        if (!el.name || !el.value || el.type === "submit") return;
        if ((el.type === "radio" || el.type === "checkbox") && !el.checked) return;
        lines.push(el.dataset.label + ": " + el.value);
      });
      var url = waLink(lines.join("\n")), out = form.querySelector(".wa-out");
      if (!out) { out = document.createElement("p"); out.className = "wa-out small"; form.appendChild(out); }
      out.innerHTML = 'Your message is ready. <a target="_blank" rel="noopener" href="' + url + '">Open WhatsApp to send it</a>';
      try { window.open(url, "_blank", "noopener"); } catch (err) {}
    });
  });

  /* ---------- stamp duty ---------- */
  // Residential BSD bands from 15 Feb 2023; ABSD rates from 27 Apr 2023 (IRAS).
  function bsd(p) {
    var bands = [[180000, .01], [180000, .02], [640000, .03], [500000, .04], [1500000, .05], [Infinity, .06]], left = p, t = 0;
    for (var i = 0; i < bands.length && left > 0; i++) { var a = Math.min(left, bands[i][0]); t += a * bands[i][1]; left -= a; }
    return Math.floor(t);
  }
  var ABSD = { sc: [0, .20, .30], pr: [.05, .30, .35], fr: [.60, .60, .60], en: [.65, .65, .65] };
  var sd = $("#stamp-duty");
  if (sd) {
    var calcSd = function () {
      var p = num(sd.elements.price.value), who = sd.elements.buyer.value, n = +sd.elements.count.value;
      var b = bsd(p), r = ABSD[who][Math.min(n, 2)], a = Math.floor(p * r);
      $("#sd-total").textContent = money(b + a);
      $("#sd-bsd").textContent = money(b);
      $("#sd-absd").textContent = money(a) + " (" + Math.round(r * 100) + "%)";
      $("#sd-count").hidden = who === "fr" || who === "en";
    };
    sd.addEventListener("input", calcSd); calcSd();
  }

  /* ---------- mortgage ---------- */
  function instalment(loan, ratePct, years) {
    var r = ratePct / 100 / 12, n = years * 12;
    if (!loan || !n) return 0;
    if (!r) return loan / n;
    return loan * r / (1 - Math.pow(1 + r, -n));
  }
  var mg = $("#mortgage");
  if (mg) {
    var calcMg = function () {
      var f = mg.elements, price = num(f.price.value), ltv = Math.min(100, Math.max(0, num(f.ltv.value))) / 100, rate = num(f.rate.value), yrs = num(f.years.value);
      var loan = price * ltv, m = instalment(loan, rate, yrs), down = price - loan;
      $("#mg-monthly").textContent = money(m);
      $("#mg-loan").textContent = money(loan);
      $("#mg-down").textContent = money(down);
      var cp = ltv >= 0.75 ? 0.05 : ltv > 0.45 ? 0.10 : 0.25;
      if ($("#mg-cash-pct")) $("#mg-cash-pct").textContent = Math.round(cp * 100);
      $("#mg-cash").textContent = money(Math.min(down, price * cp));
      $("#mg-interest").textContent = money(m * yrs * 12 - loan);
    };
    mg.addEventListener("input", calcMg); calcMg();
  }

  /* ---------- affordability ---------- */
  var af = $("#afford");
  if (af) {
    var calcAf = function () {
      var f = af.elements, inc = num(f.income.value), debt = num(f.debts.value), yrs = num(f.years.value), type = f.ptype.value;
      var stress = 4; // MAS medium-term interest rate floor used for TDSR / MSR checks (private/EC bank loans)
      var tdsrRoom = Math.max(0, inc * .55 - debt);
      var cap = type === "private" ? tdsrRoom : Math.min(tdsrRoom, inc * .30);
      var r = stress / 100 / 12, n = yrs * 12, loan = cap * (1 - Math.pow(1 + r, -n)) / r;
      var price = loan / .75;
      $("#af-loan").textContent = money(loan);
      $("#af-monthly").textContent = money(cap);
      $("#af-price").textContent = money(price);
      $("#af-rule").textContent = type === "private" ? "TDSR 55% of income, minus existing debts" : "Lower of MSR 30% and TDSR 55%";
    };
    af.addEventListener("input", calcAf); calcAf();
  }

  /* ---------- mini calculator on listing pages ---------- */
  var mini = $("#mini-mortgage");
  if (mini) {
    var calcMini = function () {
      var f = mini.elements, price = num(f.price.value), loan = price * Math.min(100, Math.max(0, num(f.ltv.value))) / 100;
      $("#mini-monthly").textContent = money(instalment(loan, num(f.rate.value), num(f.years.value)));
    };
    mini.addEventListener("input", calcMini); calcMini();
  }

  /* ---------- EC eligibility checker ---------- */
  var ec = $("#ec-check");
  if (ec) {
    ec.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = ec.elements, fails = [];
      var need = ["cit", "fam", "inc", "prop", "subs", "mop"];
      for (var i = 0; i < need.length; i++) if (!f[need[i]].value) { toast("Answer all six questions first"); return; }
      if (f.cit.value === "no") fails.push("At least one buyer must be a Singapore Citizen (the other can be a Citizen or PR).");
      if (f.fam.value === "no") fails.push("You need an eligible family nucleus, or to buy under the Joint Singles Scheme (all buyers single citizens aged 35+).");
      if (f.inc.value === "no") fails.push("Your household income is above the ceiling for the EC you're looking at.");
      if (f.prop.value === "no") fails.push("No one in the application can own or have sold private property in the 30 months before applying.");
      if (f.subs.value === "no") fails.push("Households who have already bought two subsidised flats (HDB, EC or DBSS) cannot buy a new EC.");
      if (f.mop.value === "no") fails.push("If you own an HDB flat, it must have finished its 5-year Minimum Occupation Period.");
      var v = $("#ec-verdict");
      v.className = "verdict show " + (fails.length ? "no" : "ok");
      v.innerHTML = fails.length
        ? "<h3>You may not qualify yet</h3><ul>" + fails.map(function (x) { return "<li>" + x + "</li>"; }).join("") + "</ul><p>Rules have exceptions. Message us and we'll check your case.</p>"
        : "<h3>You look eligible for a new EC</h3><p>This is a quick check, not an HDB decision. You'll still need an HDB Flat Eligibility (HFE) letter before booking.</p>";
      v.insertAdjacentHTML("beforeend", '<a class="btn wa small" target="_blank" rel="noopener" href="' + waLink("Hi, I used the EC eligibility checker on FindSGProperties.com and would like to talk about buying an EC.") + '">Ask us on WhatsApp</a>');
      v.focus();
    });
  }


  /* ---------- recent sale prices (HDB via data.gov.sg, condos via URA feed) ---------- */
  var CFG = window.FSP || {};
  var esc = function (v) { return String(v == null ? "" : v).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); };
  var SQM = 10.7639;
  function median(a) { if (!a.length) return 0; a = a.slice().sort(function (x, y) { return x - y; }); var m = a.length >> 1; return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; }
  function monthLabel(m) { var p = m.split("-"); return new Date(+p[0], +p[1] - 1, 1).toLocaleDateString("en-SG", { month: "short", year: "numeric" }); }
  function monthsAgo(n) { var d = new Date(); d.setMonth(d.getMonth() - n); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0"); }
  function fetchJson(url, tries) {
    tries = tries == null ? 3 : tries;
    var ctl = window.AbortController ? new AbortController() : null;
    var t = setTimeout(function () { ctl && ctl.abort(); }, 20000);
    return fetch(url, ctl ? { signal: ctl.signal } : {}).then(function (r) {
      clearTimeout(t);
      if (!r.ok) throw new Error("HTTP " + r.status);
      return r.json();
    }).catch(function (err) {
      clearTimeout(t);
      if (tries <= 1) throw err;
      console.warn("[FSP] retrying", url, err);
      return new Promise(function (res) { setTimeout(res, (4 - tries) * 1500); }).then(function () { return fetchJson(url, tries - 1); });
    });
  }
  function title(s) { return String(s).toLowerCase().replace(/\b\w/g, function (c) { return c.toUpperCase(); }); }

  function mapDgs(r) {
    var sqm = parseFloat(r.floor_area_sqm), price = parseFloat(r.resale_price);
    return { month: r.month, where: "Blk " + r.block + " " + title(r.street_name), block: r.block, floor: String(r.storey_range).replace(" TO ", "–"), sqft: Math.round(sqm * SQM), price: price, psf: price / (sqm * SQM), type: title(r.flat_type) };
  }
  function hdbRows(q) {
    var f = { town: q.town }; if (q.street) f.street_name = q.street; if (q.flat_type) f.flat_type = q.flat_type;
    var url = "https://data.gov.sg/api/action/datastore_search?resource_id=" + CFG.hdb + "&limit=200&sort=" + encodeURIComponent("month desc") + "&filters=" + encodeURIComponent(JSON.stringify(f));
    return fetchJson(url).then(function (j) {
      if (!j.success || !j.result) throw new Error("data.gov.sg: " + JSON.stringify(j).slice(0, 120));
      return j.result.records.map(mapDgs);
    }).catch(function (err) {
      // Fallback: the HDB copy held by our Replit data app
      console.warn("[FSP] data.gov.sg failed, using backup source", err);
      if (!CFG.hdbBackup) throw err;
      var u = CFG.hdbBackup + "?limit=1000&sort_by=month&sort_dir=desc&town=" + encodeURIComponent(q.town) + (q.flat_type ? "&flat_type=" + encodeURIComponent(q.flat_type) : "");
      return fetchJson(u, 2).then(function (j) {
        return (j.records || []).filter(function (r) { return !q.street || r.streetName === q.street; }).map(function (r) {
          return mapDgs({ month: r.month, block: r.block, street_name: r.streetName, storey_range: r.storeyRange, floor_area_sqm: r.floorAreaSqm, resale_price: r.resalePrice, flat_type: r.flatType });
        });
      });
    });
  }
  function mapUra(r) {
    return { month: r.contractMonth, where: title(r.project), floor: r.floorRange, sqft: Math.round(r.areaSqm * SQM), price: r.priceSgd, psf: r.psfSgd || r.priceSgd / (r.areaSqm * SQM), type: { "1": "New sale", "2": "Sub-sale", "3": "Resale" }[r.typeOfSale] || "", units: r.noOfUnits || 1 };
  }
  function uraRows(q) {
    var DATA = ROOT + "data/ura/";
    // 1) nightly data files on this website; 2) live feed from the data service
    return fetchJson(DATA + "projects.json", 1).then(function (idx) {
      var d = idx[q.project];
      if (!d) return [];
      return fetchJson(DATA + "t/" + d + ".json", 1).then(function (f) {
        return f.rows.filter(function (r) { return r[1] === q.project; }).map(function (r) {
          return mapUra({ contractMonth: r[0], project: r[1], floorRange: r[6], areaSqm: r[8], priceSgd: r[9], typeOfSale: r[5], noOfUnits: r[10] });
        });
      });
    }).catch(function (err) {
      console.warn("[FSP] stored URA data unavailable, using live feed", err);
      return fetchJson(CFG.ura + "?limit=60&project=" + encodeURIComponent(q.project)).then(function (j) { return (j.records || []).map(mapUra); });
    }).then(function (rows) {
      return rows.filter(function (r) { return r.units === 1; }).sort(function (a, b) { return a.month < b.month ? 1 : -1; });
    });
  }
  function renderSales(out, rows, opts) {
    var recent = rows.filter(function (r) { return r.month >= monthsAgo(12); });
    var basis = recent.length >= 3 ? recent : rows.slice(0, 10);
    if (!rows.length) { out.innerHTML = '<p class="muted">No recorded sales found. Check the spelling, or try fewer filters.</p>'; return; }
    var hl = opts.block ? function (r) { return r.block === opts.block; } : function () { return false; };
    var sameBlock = opts.block ? rows.filter(hl).length : 0;
    var period = basis === recent ? "in the last 12 months" : "in the " + basis.length + " latest sales";
    var html = '<div class="sales-sum"><div><span>Median price of past sales</span><strong>' + money(median(basis.map(function (r) { return r.price; }))) + '</strong></div>' +
      '<div><span>Median psf of past sales</span><strong>' + money(median(basis.map(function (r) { return r.psf; }))) + '</strong></div>' +
      '<div><span>Sales ' + (basis === recent ? "in 12 months" : "shown") + '</span><strong>' + basis.length + '</strong></div></div>';
    if (opts.sqft && basis.length) {
      var est = median(basis.map(function (r) { return r.psf; })) * opts.sqft;
      html += '<div class="notice" role="note"><p class="small" style="margin:0"><strong>This is not a valuation.</strong> It is simple arithmetic: the median price psf ' + period + ' multiplied by this home\'s size, which comes to about ' + money(Math.round(est / 1000) * 1000) + '. A home\'s actual value depends on its floor, facing, condition, remaining lease and the buyers in the market at the time. For a valuation, ask a licensed valuer or check with your bank.</p></div>';
    }
    if (sameBlock) html += '<p class="small muted">Highlighted rows are in the same block.</p>';
    html += '<div class="scroll"><table class="sales-table"><thead><tr><th>Month</th><th>' + (opts.kind === "hdb" ? "Address" : "Project") + '</th><th>Type</th><th class="num">Size</th><th class="num">Price</th><th class="num">psf</th></tr></thead><tbody>' +
      rows.slice(0, opts.max || 12).map(function (r) {
        return '<tr' + (hl(r) ? ' class="hl"' : "") + '><td>' + esc(monthLabel(r.month)) + '</td><td>' + esc(r.where) + '</td><td>' + esc(r.type) + '</td><td class="num">' + r.sqft.toLocaleString("en-SG") + ' sqft</td><td class="num">' + money(r.price) + '</td><td class="num">' + money(r.psf) + '</td></tr>';
      }).join("") + '</tbody></table></div>' +
      '<p class="small muted" style="margin-top:8px">Source: ' + (opts.kind === "hdb" ? "Housing & Development Board (HDB) resale flat prices, retrieved from data.gov.sg, the Singapore Government\'s official open data portal (Singapore Open Data Licence version 1.0)" : "Urban Redevelopment Authority (URA) private residential transactions (caveats lodged), retrieved from URA\'s official data service") + '. Updated as the agencies publish.</p>';
    out.innerHTML = html;
  }
  function failSales(out, kind, err) {
    console.warn("[FSP] recent sales failed", err);
    out.innerHTML = '<p class="muted">Recent sales couldn\'t be loaded just now. You can check them on ' + (kind === "hdb" ? '<a href="https://homes.hdb.gov.sg/home/finding-a-flat" target="_blank" rel="noopener">HDB\'s resale prices page</a>' : '<a href="https://eservice.ura.gov.sg/property-market-information/pmiResidentialTransactionSearch" target="_blank" rel="noopener">URA\'s transaction search</a>') + ', or ask us for a full price report.</p>';
  }
  $$("section.sales").forEach(function (sec) {
    var q = JSON.parse(sec.dataset.sales), out = $(".sales-out", sec);
    (q.kind === "hdb" ? hdbRows(q) : uraRows(q)).then(function (rows) {
      renderSales(out, rows, { kind: q.kind, block: q.block, sqft: num(sec.dataset.sqft), max: 12 });
    }).catch(function (err) { failSales(out, q.kind, err); });
  });
  var hl = $("#hdb-lookup");
  if (hl) hl.addEventListener("submit", function (e) {
    e.preventDefault();
    var f = hl.elements, out = $(".sales-out", hl);
    out.innerHTML = '<p class="muted">Loading…</p>';
    hdbRows({ town: f.town.value, street: f.street.value.trim().toUpperCase().replace(/\bAVENUE\b/g, "AVE").replace(/\bSTREET\b/g, "ST").replace(/\bROAD\b/g, "RD").replace(/\bDRIVE\b/g, "DR"), flat_type: f.flat_type.value })
      .then(function (rows) { renderSales(out, rows, { kind: "hdb", max: 15 }); }).catch(function () { failSales(out, "hdb"); });
  });

  /* ---------- what did my neighbours sell for (block search) ---------- */
  var bk = $("#blk-form");
  if (bk) {
    var streetsByTown = null;
    var loadStreets = function () {
      if (streetsByTown) return Promise.resolve(streetsByTown);
      return fetchJson(ROOT + "data/hdb/streets.json", 1).then(function (j) { streetsByTown = j; return j; }).catch(function () { streetsByTown = {}; return {}; });
    };
    var ABBR = [[/\bAVENUE\b/g, "AVE"], [/\bSTREET\b/g, "ST"], [/\bROAD\b/g, "RD"], [/\bDRIVE\b/g, "DR"], [/\bBUKIT\b/g, "BT"], [/\bCRESCENT\b/g, "CRES"],
      [/\bCENTRAL\b/g, "CTRL"], [/\bNORTH\b/g, "NTH"], [/\bSOUTH\b/g, "STH"], [/\bUPPER\b/g, "UPP"], [/\bJALAN\b/g, "JLN"], [/\bLORONG\b/g, "LOR"],
      [/\bKAMPONG\b/g, "KG"], [/\bTANJONG\b/g, "TG"], [/\bGARDENS?\b/g, "GDNS"], [/\bHEIGHTS\b/g, "HTS"], [/\bPLACE\b/g, "PL"], [/\bCLOSE\b/g, "CL"],
      [/\bTERRACE\b/g, "TER"], [/\bPARK\b/g, "PK"], [/\bMARKET\b/g, "MKT"], [/\bCOMMONWEALTH\b/g, "C'WEALTH"]];
    var normStreet = function (v) { v = String(v).trim().toUpperCase().replace(/\s+/g, " "); ABBR.forEach(function (a) { v = v.replace(a[0], a[1]); }); return v; };
    bk.elements.town.addEventListener("change", function () {
      var t = bk.elements.town.value;
      bk.elements.street.placeholder = t ? "Start typing, e.g. Bt Batok St 25" : "Choose a town first";
      loadStreets().then(function (all) {
        $("#bk-streets").innerHTML = (all[t] || []).map(function (st) { return '<option value="' + esc(title(st)) + '">'; }).join("");
      });
    });
    bk.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!bk.reportValidity()) return;
      var f = bk.elements, out = $(".sales-out", bk), block = f.block.value.trim().toUpperCase().replace(/^BLK\s*/, "");
      var street = normStreet(f.street.value);
      loadStreets().then(function (all) {
        var list = all[f.town.value] || [];
        var exact = list.filter(function (s2) { return s2 === street; })[0] || list.filter(function (s2) { return s2.indexOf(street) === 0; })[0];
        if (exact) street = exact;
        out.innerHTML = '<p class="muted">Loading…</p>';
        return hdbRows({ town: f.town.value, street: street, flat_type: f.flat_type.value }).then(function (rows) {
          if (block) {
            var mine = rows.filter(function (r) { return r.block === block; }), rest = rows.filter(function (r) { return r.block !== block; });
            rows = mine.concat(rest);
          }
          renderSales(out, rows, { kind: "hdb", block: block, max: 40 });
          if (block && !rows.some(function (r) { return r.block === block; })) out.insertAdjacentHTML("afterbegin", '<p class="small muted">No recent resales found in block ' + esc(block) + ', so here are the sales on the rest of the street.</p>');
        });
      }).catch(function (err) { failSales(out, "hdb", err); });
    });
  }

  var ul = $("#ura-lookup");
  if (ul) ul.addEventListener("submit", function (e) {
    e.preventDefault();
    if (!ul.reportValidity()) return;
    var out = $(".sales-out", ul);
    out.innerHTML = '<p class="muted">Loading…</p>';
    uraRows({ project: ul.elements.project.value.trim().toUpperCase() })
      .then(function (rows) { renderSales(out, rows, { kind: "ura", max: 15 }); }).catch(function () { failSales(out, "ura"); });
  });


  /* ---------- new launch filters ---------- */
  var lf = $("#lf");
  if (lf) {
    var HOMES = ["Condo", "Landed", "Residential", "Executive Condominium", "EC", "Apartment", "Cluster House"];
    var runLf = function () {
      var f = lf.elements, q = f.q.value.trim().toLowerCase(), max = num(f.max.value), shown = 0, box = $("#lf-results");
      var cards = $$("#lf-results .launch");
      cards.forEach(function (c) {
        var t = c.dataset.type, pr = num(c.dataset.price);
        var ok = (!q || c.dataset.search.indexOf(q) > -1) &&
          (f.type.value === "" || (f.type.value === "homes" ? HOMES.indexOf(t) > -1 : t === f.type.value)) &&
          (!f.district.value || c.dataset.district === f.district.value) &&
          (!max || (pr && pr <= max)) &&
          (!f.status.value || c.dataset.status === f.status.value);
        c.hidden = !ok; if (ok) shown++;
      });
      var sort = f.sort.value;
      if (!box._order) box._order = cards.slice();
      var list = sort ? cards.slice().sort(function (a, b) {
        if (sort === "price-asc") return (num(a.dataset.price) || 9e12) - (num(b.dataset.price) || 9e12);
        if (sort === "price-desc") return num(b.dataset.price) - num(a.dataset.price);
        if (sort === "top") return (num(a.dataset.top) || 9999) - (num(b.dataset.top) || 9999);
        return $("h3", a).textContent.localeCompare($("h3", b).textContent);
      }) : box._order;
      list.forEach(function (c) { box.appendChild(c); });
      $("#lf-count").textContent = shown + (shown === 1 ? " project" : " projects");
      $("#lf-none").hidden = shown > 0;
    };
    lf.addEventListener("input", runLf);
    lf.addEventListener("change", runLf);
    lf.addEventListener("submit", function (e) { e.preventDefault(); });
    runLf();
  }


  /* ---------- HDB resale timeline planner (sell page) ---------- */
  var tlp = $("#tl-plan");
  if (tlp) {
    var STEPS = [
      { id: "exercise", label: "Buyer exercises the OTP", note: "By 4pm, within 21 days", from: "otp", days: 21, max: 21 },
      { id: "submit", label: "Resale application submitted", note: "Days agreed in the OTP", from: "exercise", days: 30 },
      { id: "accept", label: "HDB accepts the application", note: "Can take up to about 28 working days", from: "submit", days: 21 },
      { id: "inspect", label: "HDB inspects the flat", note: "Usually within about 10 days", from: "accept", days: 10 },
      { id: "sms", label: "HDB asks you to endorse documents", note: "By SMS, usually within 21 days", from: "accept", days: 10 },
      { id: "endorse", label: "Documents endorsed, fees paid", note: "Within about 6 days", from: "sms", days: 6 },
      { id: "approve", label: "HDB approves the sale", note: "About 10 days later", from: "endorse", days: 10 },
      { id: "complete", label: "Completion: keys handed over", note: "About 8 weeks after acceptance", from: "accept", days: 56 },
      { id: "extend", label: "Extension of stay ends", note: "Only if the buyer agrees, up to 3 months", from: "complete", days: 90, optional: true }
    ];
    var NAMES = { otp: "OTP granted", exercise: "OTP exercised", submit: "Application submitted", accept: "HDB acceptance", inspect: "Inspection", sms: "SMS to endorse", endorse: "Endorsement", approve: "Approval", complete: "Completion", extend: "Extension" };
    var otpIn = $("#tl-otp"), rowsEl = $("#tl-rows"), chart = $("#tl-chart"), ext = $("#tl-ext");
    var today = new Date(); today.setHours(0, 0, 0, 0);
    var iso = function (d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); };
    var fmt = function (d) { return d.toLocaleDateString("en-SG", { day: "numeric", month: "short", year: "numeric" }); };
    var wk = function (d) { return d.toLocaleDateString("en-SG", { weekday: "long" }); };
    var short = function (d) { return d.toLocaleDateString("en-SG", { day: "numeric", month: "short" }); };
    try { otpIn.value = localStorage.getItem("fsp-tl-otp") || iso(today); } catch (e) { otpIn.value = iso(today); }
    rowsEl.innerHTML = STEPS.map(function (st) {
      return '<tr data-id="' + st.id + '"' + (st.optional ? ' hidden' : '') + '><td>' + st.label + '<small>' + st.note + '</small></td>' +
        '<td><input type="number" min="0" max="400" inputmode="numeric" value="' + st.days + '" aria-label="Days for: ' + st.label + '"></td>' +
        '<td class="muted">after ' + NAMES[st.from].toLowerCase().replace("otp", "OTP").replace("hdb", "HDB").replace("sms", "SMS") + '</td><td class="d"></td></tr>';
    }).join("");
    var calc = function () {
      var start = otpIn.value ? new Date(otpIn.value + "T00:00:00") : null;
      if (!start || isNaN(start)) { chart.innerHTML = ""; return; }
      try { localStorage.setItem("fsp-tl-otp", otpIn.value); } catch (e) {}
      var dates = { otp: start }, spans = [];
      $$("tr", rowsEl).forEach(function (tr) {
        var st = STEPS.filter(function (x) { return x.id === tr.dataset.id; })[0];
        if (st.optional) tr.hidden = !ext.checked;
        var n = Math.max(0, parseInt($("input", tr).value, 10) || 0);
        var d = new Date(dates[st.from]); d.setDate(d.getDate() + n);
        dates[st.id] = d;
        var warn = st.max && n > st.max ? '<span class="warn">The OTP expires after ' + st.max + ' days</span>' : "";
        $(".d", tr).innerHTML = fmt(d) + '<small>' + wk(d) + '</small>' + warn;
        if (!tr.hidden) spans.push({ st: st, a: dates[st.from], b: d });
      });
      // chart
      var end = spans.reduce(function (m, x) { return x.b > m ? x.b : m; }, start);
      var total = Math.max(1, (end - start) / 864e5);
      var pct = function (d) { return ((d - start) / 864e5) / total * 100; };
      var ticks = "", grid = "", m = new Date(start.getFullYear(), start.getMonth() + 1, 1);
      while (m <= end) { ticks += '<span class="tick" style="left:' + pct(m) + '%">' + m.toLocaleDateString("en-SG", { month: "short" }) + '</span>'; grid += '<span class="gl" style="left:' + pct(m) + '%"></span>'; m.setMonth(m.getMonth() + 1); }
      var row = function (label, a, b, cls) {
        var l = pct(a), w = Math.max(0, pct(b) - l);
        var mark = cls === "dot" ? '<span class="dot" style="left:' + l + '%"></span>' : '<span class="bar ' + (cls || "") + '" style="left:' + l + '%;width:' + w + '%"></span>';
        var x = l + w, left = x > 85;
        return '<div class="tl-row"><div class="lab">' + label + '</div><div class="track">' + grid + mark +
          '<span class="when' + (left ? ' left' : '') + '" style="left:' + x + '%">' + short(b) + '</span></div></div>';
      };
      chart.innerHTML = '<div class="tl-axis"><div></div><div class="track">' + ticks + '</div></div>' +
        row("OTP granted", start, start, "dot") +
        spans.map(function (x) { return row(NAMES[x.st.id], x.a, x.b, x.st.optional ? "soft" : ""); }).join("");
    };
    tlp.addEventListener("input", calc);
    tlp.addEventListener("change", calc);
    calc();
  }


  /* Seller's Stamp Duty rate from IRAS's schedule (bought on/after 4 Jul 2025: 16/12/8/4% over 4 years;
     11 Mar 2017 to 3 Jul 2025: 12/8/4% over 3 years; 14 Jan 2011 to 10 Mar 2017: 16/12/8/4% over 4 years). */
  function ssdRate(buy, sell) {
    if (!buy || !sell) return { rate: 0, note: "Enter both dates." };
    var bd = new Date(buy + "T00:00:00"), sd = new Date(sell + "T00:00:00");
    if (sd < bd) return { rate: 0, note: "The selling date is before the buying date." };
    var rates = buy >= "2025-07-04" ? [16, 12, 8, 4] : buy >= "2017-03-11" ? [12, 8, 4] : [16, 12, 8, 4];
    var yr = 0;
    while (yr < rates.length) { var lim = new Date(bd); lim.setFullYear(lim.getFullYear() + yr + 1); if (sd < lim) break; yr++; }
    if (yr >= rates.length) return { rate: 0, note: "No Seller's Stamp Duty: you'll have held the home for more than " + rates.length + " years." };
    var free = new Date(bd); free.setFullYear(free.getFullYear() + rates.length);
    return { rate: rates[yr], note: "Seller's Stamp Duty is " + rates[yr] + "% because you'd sell in year " + (yr + 1) + " of owning the home. None is payable if you sell from " + free.toLocaleDateString("en-SG", { day: "numeric", month: "short", year: "numeric" }) + ". IRAS charges it on the higher of the price or market value." };
  }

  /* ---------- cash from selling (sale proceeds) ---------- */
  var pr = $("#proceeds");
  if (pr) {
    var calcPr = function () {
      var f = pr.elements, price = num(f.price.value), loan = Math.min(num(f.loan.value), price), cpf = num(f.cpf.value);
      var known = String(f.interest.value).trim() !== "", yrs = num(f.years.value);
      var interest = known ? num(f.interest.value) : cpf * (Math.pow(1.025, yrs) - 1);
      $("#pr-years-f").hidden = known;
      var left = Math.max(0, price - loan), refund = Math.min(cpf + interest, left);
      var comm = price * num(f.comm.value) / 100 * (f.gst.checked ? 1.09 : 1), legal = num(f.legal.value);
      var ssdAmt = 0, sr = $("#pr-o-ssd-r"), sn = $("#pr-ssd-note");
      $("#pr-ssd-f").hidden = !f.pte.checked;
      if (f.pte.checked) {
        var iso = function (d) { return d.toISOString().slice(0, 10); };
        if (!f.sell.value) f.sell.value = iso(new Date());
        if (!f.buy.value) { var b0 = new Date(); b0.setFullYear(b0.getFullYear() - 2); f.buy.value = iso(b0); }
        var r = ssdRate(f.buy.value, f.sell.value);
        ssdAmt = r.rate ? Math.floor(price * r.rate / 100) : 0;
        sr.hidden = false; sn.hidden = false;
        $("#pr-o-ssd-l").textContent = "Seller's Stamp Duty" + (r.rate ? " (" + r.rate + "%)" : "");
        $("#pr-o-ssd").textContent = r.rate ? "− " + money(ssdAmt) : money(0);
        sn.textContent = r.note;
      } else { sr.hidden = true; sn.hidden = true; }
      var cash = left - refund - comm - legal - ssdAmt;
      $("#pr-label").textContent = cash >= 0 ? "Estimated cash to you" : "Estimated cash you'd need to top up";
      $("#pr-cash").textContent = money(Math.abs(cash));
      $("#pr-o-price").textContent = money(price);
      $("#pr-o-loan").textContent = "− " + money(loan);
      $("#pr-o-cpf").textContent = "− " + money(refund);
      $("#pr-o-int-l").textContent = "of which accrued interest" + (known ? "" : " (estimated)");
      $("#pr-o-int").textContent = money(Math.min(interest, refund));
      $("#pr-o-comm").textContent = "− " + money(comm);
      $("#pr-o-legal").textContent = "− " + money(legal);
    };
    pr.addEventListener("input", calcPr);
    pr.addEventListener("change", calcPr);
    pr.addEventListener("submit", function (e) { e.preventDefault(); });
    calcPr();
  }


  /* ---------- Seller's Stamp Duty check (private homes) ---------- */
  var ssd = $("#ssd");
  if (ssd) {
    var f0 = ssd.elements, today = new Date();
    var iso = function (d) { return d.toISOString().slice(0, 10); };
    if (!f0.sell.value) f0.sell.value = iso(today);
    if (!f0.buy.value) { var b = new Date(today); b.setFullYear(b.getFullYear() - 2); f0.buy.value = iso(b); }
    var calcSsd = function () {
      var f = ssd.elements, buy = f.buy.value, sell = f.sell.value, price = num(f.price.value), out = $("#ssd-out"), note = $("#ssd-note");
      if (!buy || !sell) { out.textContent = "–"; note.textContent = "Enter both dates."; return; }
      var bd = new Date(buy + "T00:00:00"), sd = new Date(sell + "T00:00:00");
      if (sd < bd) { out.textContent = "–"; note.textContent = "The selling date is before the buying date."; return; }
      var rates = buy >= "2025-07-04" ? [16, 12, 8, 4] : buy >= "2017-03-11" ? [12, 8, 4] : [16, 12, 8, 4];
      var yr = 0;
      while (yr < rates.length) { var lim = new Date(bd); lim.setFullYear(lim.getFullYear() + yr + 1); if (sd < lim) break; yr++; }
      if (yr >= rates.length) {
        out.textContent = "S$0";
        note.textContent = "You'll have held the home for more than " + rates.length + " years, so no SSD is payable.";
        return;
      }
      var free = new Date(bd); free.setFullYear(free.getFullYear() + rates.length);
      out.textContent = money(Math.floor(price * rates[yr] / 100));
      note.textContent = rates[yr] + "% (sold in year " + (yr + 1) + " of ownership). No SSD if you sell from " + free.toLocaleDateString("en-SG", { day: "numeric", month: "short", year: "numeric" }) + ". SSD is on the higher of the price or market value.";
    };
    ssd.addEventListener("input", calcSsd);
    ssd.addEventListener("change", calcSsd);
    ssd.addEventListener("submit", function (e) { e.preventDefault(); });
    calcSsd();
  }

  /* ---------- loan-to-value quick picks ---------- */
  $$(".ltv-chips button").forEach(function (b) {
    b.addEventListener("click", function () {
      var inp = b.closest(".field").querySelector("input");
      inp.value = b.dataset.ltv;
      inp.dispatchEvent(new Event("input", { bubbles: true }));
    });
  });


  /* ---------- home finder: requirements sent on WhatsApp ---------- */
  var finder = $("#finder");
  if (finder) {
    var FL = { goal: "Want to", ptype: "Property type", flat: "HDB flat type", beds: "Bedrooms", region: "Regions", towns: "Towns / districts",
      near: "Near", mrt: "Walk to MRT", schools: "Schools", bmin: "Budget from", bmax: "Budget up to", size: "Min size", lease: "Min remaining lease",
      age: "Building age", tenure: "Tenure", floor: "Floor", must: "Must-haves", other: "Other needs", when: "Move by", extension: "OK with seller staying up to 3 months", pay: "Paying with",
      ready: "Status", name: "Name", phone: "Mobile", call: "Best time to call" };
    var fmtVal = function (k, v) {
      if ((k === "bmin" || k === "bmax") && num(v)) return money(num(v));
      if (k === "size" && num(v)) return num(v).toLocaleString("en-SG") + " sqft";
      if (k === "lease" && num(v)) return num(v) + " years";
      return v;
    };
    (function () {
      var p = new URLSearchParams(location.search), used = false;
      var tick = function (name, val) { $$('input[name="' + name + '"]', finder).forEach(function (i) { if (i.value === val) { i.checked = true; used = true; } }); };
      var T = { hdb: "HDB", condo: "Condo", landed: "Landed", ec: "EC" };
      if (p.get("type") && T[p.get("type")]) tick("ptype", T[p.get("type")]);
      var b = parseInt(p.get("beds"), 10);
      if (b) ["1", "2", "3", "4", "5+"].forEach(function (v) { if (parseInt(v, 10) >= b) tick("beds", v); });
      var where = [p.get("district"), p.get("q")].filter(Boolean).join(", ");
      if (where && finder.elements.towns) { finder.elements.towns.value = where; used = true; }
      if (used) { var n = $(".prefill-note", finder); if (n) n.hidden = false; }
    })();
    finder.addEventListener("submit", function (e) {
      e.preventDefault();
      if (!finder.reportValidity()) return;
      var lines = ["Hi, I'm looking for a home. My requirements:"];
      $$("fieldset", finder).forEach(function (fs) {
        var vals = {}, order = [];
        $$("input,select,textarea", fs).forEach(function (el) {
          if (!el.name || !String(el.value).trim()) return;
          if ((el.type === "checkbox" || el.type === "radio") && !el.checked) return;
          if (!vals[el.name]) { vals[el.name] = []; order.push(el.name); }
          vals[el.name].push(String(el.value).trim());
        });
        if (!order.length) return;
        lines.push("", "*" + (fs.dataset.h || $("legend", fs).textContent) + "*");
        order.forEach(function (k) { lines.push((FL[k] || k) + ": " + vals[k].map(function (v) { return fmtVal(k, v); }).join(", ")); });
      });
      var url = waLink(lines.join("\n")), out = finder.querySelector(".wa-out");
      if (!out) { out = document.createElement("p"); out.className = "wa-out small"; $(".finder-send", finder).appendChild(out); }
      out.innerHTML = 'Your message is ready. <a target="_blank" rel="noopener" href="' + url + '">Open WhatsApp to send it</a>';
      try { window.open(url, "_blank", "noopener"); } catch (err) {}
    });
  }

  /* ---------- quick search (home) ---------- */
  var qs = $("#quick-search");
  if (qs) qs.addEventListener("submit", function (e) {
    e.preventDefault();
    var p = new URLSearchParams();
    ["type", "district", "beds"].forEach(function (k) { if (qs.elements[k].value) p.set(k, qs.elements[k].value); });
    location.href = qs.getAttribute("action") + (p.toString() ? "?" + p : "");
  });
})();

/* Team shortcut: tap the © line in the footer 3 times within 3 seconds to open the team login. */
(function () {
  var el = document.querySelector(".copy-line"); if (!el) return;
  var taps = 0, timer = null;
  el.addEventListener("click", function () {
    taps++; clearTimeout(timer); timer = setTimeout(function () { taps = 0; }, 3000);
    if (taps >= 3) { taps = 0; location.href = (document.documentElement.getAttribute("data-root") || "") + "admin.html"; }
  });
})();


/* Motion: rotating headline, live loan calculator (homepage) */
{const rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
const ems=[...document.querySelectorAll('#rotw em')];let i=0;
if(!rm&&ems.length)setInterval(()=>{const a=ems[i];i=(i+1)%ems.length;const b=ems[i];a.classList.replace('on','out');b.classList.add('on');setTimeout(()=>a.classList.remove('out'),1000)},3200);
const $=x=>document.getElementById(x),f=n=>'S$'+Math.round(n).toLocaleString('en-SG');
const c=()=>{const P=+$('lc-p').value,R=+$('lc-r').value,N=+$('lc-n').value,r=R/1200,n=N*12,m=r?P*r/(1-(1+r)**-n):P/n,t=m*n;
$('lc-po').textContent=f(P);$('lc-ro').textContent=R.toFixed(2)+'%';$('lc-no').textContent=N+' years';$('lc-m').textContent=f(m);$('lc-b').style.width=(P/t*100)+'%';$('lc-tp').textContent=f(P);$('lc-ti').textContent=f(t-P)};
const cb=$('cta-pro');if(cb&&!rm&&matchMedia('(hover:hover)').matches){cb.addEventListener('mousemove',e=>{const r=cb.getBoundingClientRect();cb.style.transform=`translate(${(e.clientX-r.left-r.width/2)*.2}px,${(e.clientY-r.top-r.height/2)*.3}px)`});cb.addEventListener('mouseleave',()=>cb.style.transform='')}
if($('lc-p')){['lc-p','lc-r','lc-n'].forEach(x=>$(x).addEventListener('input',c));c();}}

/* Motion: New launches sunrise scene */
/* Buy page: agent ticking a checklist with a couple, seller smiling in the background */
{const sv=document.getElementById('buysky');
if(sv){
const O='#2B3640',SK='#E0AC85',SK2='#C68E66',F=262;
// front-facing person, feet at 0, about 42 units tall
const TILT='<animateTransform attributeName="transform" type="rotate" values="0 0 -23;0 0 -23;-14 0 -23;-14 0 -23;0 0 -23;0 0 -23" keyTimes="0;.71;.76;.9;.95;1" dur="9s" repeatCount="indefinite"/>';
const person=(o)=>{const sk=o.skin||SK;let g='';
 if(o.hair==='long')g+=`<path d="M-3.9 -26 Q-4.4 -31 0 -30.4 Q4.4 -31 3.9 -26 L4.4 -19.5 H-4.4Z" fill="${o.hc}">${o.tilt?TILT:''}</path>`;
 if(o.skirt){g+=`<line x1="-1.4" y1="-6" x2="-1.4" y2="-.6" stroke="${sk}" stroke-width="1.5" stroke-linecap="round"/><line x1="1.4" y1="-6" x2="1.4" y2="-.6" stroke="${sk}" stroke-width="1.5" stroke-linecap="round"/><path d="M-1.6 -.4 h-1.8 M1.6 -.4 h1.8" stroke="${O}" stroke-width="1.1" stroke-linecap="round"/><path d="M-4.2 -12 H4.2 L5.6 -5.2 H-5.6Z" fill="${o.skirt}"/>`}
 else g+=`<line x1="-1.4" y1="-9" x2="-1.4" y2="-.6" stroke="${o.pants}" stroke-width="2.2" stroke-linecap="round"/><line x1="1.4" y1="-9" x2="1.4" y2="-.6" stroke="${o.pants}" stroke-width="2.2" stroke-linecap="round"/><path d="M-1.6 -.3 h-1.6 M1.6 -.3 h1.6" stroke="${O}" stroke-width="1.2" stroke-linecap="round"/>`;
 g+=`<path d="M-4 -21 Q0 -22.5 4 -21 L4.4 ${o.skirt?-11.5:-9} H-4.4Z" fill="${o.top}"/>`;
 if(o.tie)g+=`<path d="M-1.6 -21.3 L0 -17 L1.6 -21.3Z" fill="#fff"/><path d="M-.6 -20.4 L.6 -20.4 L.9 -15 L0 -13.6 L-.9 -15Z" fill="${o.tie}"/>`;
 else if(o.collar)g+=`<path d="M-2 -21.4 L0 -19.4 L2 -21.4" stroke="${o.collar}" stroke-width=".8" fill="none"/>`;
 g+=o.arms||`<path d="M-3.8 -20.4 L-5.2 -11" stroke="${o.top}" stroke-width="2" stroke-linecap="round"/><path d="M3.8 -20.4 L5.2 -11" stroke="${o.top}" stroke-width="2" stroke-linecap="round"/><circle cx="-5.3" cy="-10.3" r="1.1" fill="${sk}"/><circle cx="5.3" cy="-10.3" r="1.1" fill="${sk}"/>`;
 let h=`<rect x="-1" y="-23.6" width="2" height="2.4" fill="${sk}"/><circle cx="0" cy="-26.2" r="3.3" fill="${sk}"/>`;
 if(o.hair==='long')h+=`<path d="M-3.4 -26.4 Q-3.2 -30.4 0 -30.2 Q3.3 -30.4 3.4 -26.4 Q1.6 -29 -1.2 -28.2 Q-2.6 -27.8 -3.4 -26.4Z" fill="${o.hc}"/>`;
 else h+=`<path d="M-3.4 -26.6 Q-3.2 -30.2 0 -30 Q3.3 -30.2 3.4 -26.6 Q2 -28.4 0 -28.2 Q-2 -28.4 -3.4 -26.6Z" fill="${o.hc}"/>`;
 h+=`<circle cx="-1.1" cy="-26" r=".35" fill="#2A2420"/><circle cx="1.1" cy="-26" r=".35" fill="#2A2420"/><circle cx="-2" cy="-24.9" r=".6" fill="#F08A7E" opacity=".5"/><circle cx="2" cy="-24.9" r=".6" fill="#F08A7E" opacity=".5"/><path d="M-1.3 -24.7 Q0 -23.2 1.3 -24.7" stroke="#8A4A3A" stroke-width=".45" fill="${o.grin?'#fff':'none'}" stroke-linecap="round"/>`;
 return `<g transform="translate(${o.x},${o.y}) scale(${o.s})"><g class="${o.cls||''}">${g}<g>${o.tilt?TILT:''}<g class="${o.hcls||''}">${h}</g></g>${o.extra||''}</g></g>`};
let s=`<defs><linearGradient id="bwin" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9FD3EE"/><stop offset="1" stop-color="#E6F3F7"/></linearGradient><clipPath id="bwc"><rect x="36" y="42" width="152" height="132"/></clipPath><filter id="bsh" x="-10%" y="-10%" width="130%" height="140%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#2B3640" flood-opacity=".18"/></filter></defs>`;
// wall and floor
s+=`<rect width="600" height="${F}" fill="#F5EADB"/><rect y="${F-8}" width="600" height="8" fill="#fff" stroke="#E2D3BE"/><rect y="${F}" width="600" height="${340-F}" fill="#D9A86C"/>`;
for(let y=F+18;y<340;y+=20)s+=`<path d="M0 ${y} H600" stroke="#C8955A" stroke-width="1.2"/>`;
for(let i=0;i<14;i++){const y=F+(i%4)*20,x=(i*97)%600;s+=`<path d="M${x} ${y} V${y+18}" stroke="#C8955A" stroke-width="1.2"/>`}
// window with a city view and a passing MRT train
s+=`<rect x="30" y="36" width="164" height="144" rx="3" fill="#fff" stroke="${O}" stroke-width="2"/><g clip-path="url(#bwc)"><rect x="36" y="42" width="152" height="132" fill="url(#bwin)"/>`;
[[40,96,26,78],[70,78,22,96],[96,104,30,70],[130,86,24,88],[158,100,30,74]].forEach(([x,y,w,h],i)=>{s+=`<rect x="${x}" y="${y}" width="${w}" height="${h}" fill="${['#C9D6E0','#DCE4EA','#B9C8D4','#D3DDE5','#C2D0DB'][i]}"/>`;for(let yy=y+6;yy<y+h-4;yy+=8)for(let xx=x+4;xx<x+w-4;xx+=7)s+=`<rect x="${xx}" y="${yy}" width="3" height="4" fill="#fff" opacity=".7"/>`});
s+=`<rect x="36" y="150" width="152" height="6" fill="#9AA7B2"/><rect x="60" y="156" width="6" height="20" fill="#9AA7B2"/><rect x="150" y="156" width="6" height="20" fill="#9AA7B2"/>`;
s+=`<g class="mrt"><rect x="0" y="136" width="96" height="14" rx="5" fill="#fff" stroke="#6B7780" stroke-width="1"/><rect x="0" y="144" width="96" height="3" fill="#D62828"/>${[6,24,42,60,78].map(x=>`<rect x="${x}" y="139" width="12" height="4.5" rx="1" fill="#2E3A46"/>`).join('')}</g></g>`;
s+=`<path d="M112 36 V180 M30 108 H194" stroke="${O}" stroke-width="2"/><rect x="24" y="178" width="176" height="7" rx="2" fill="#fff" stroke="${O}" stroke-width="1.5"/>`;
s+=`<path d="M22 30 H202" stroke="#8B5E3C" stroke-width="3" stroke-linecap="round"/><path d="M24 31 Q34 110 22 196 H40 Q46 110 40 31Z" fill="#E8B04A" stroke="${O}" stroke-width="1.5"/><path d="M200 31 Q190 110 202 196 H184 Q178 110 184 31Z" fill="#E8B04A" stroke="${O}" stroke-width="1.5"/>`;
// picture frame, lamp, plant
s+=`<rect x="300" y="60" width="64" height="46" rx="2" fill="#fff" stroke="${O}" stroke-width="2"/><rect x="306" y="66" width="52" height="34" fill="#BFE3F5"/><path d="M306 100 L324 80 L336 92 L344 84 L358 100Z" fill="#6DB35E"/><circle cx="348" cy="74" r="4" fill="#FFCF5C"/>`;
s+=`<g><g class="sway"><path d="M566 ${F-34} q-18 -20 -10 -44 q10 16 10 44 q-2 -30 14 -50 q4 26 -14 50 q8 -24 30 -30 q-8 24 -30 30" fill="#5FA052" stroke="${O}" stroke-width="1.4"/></g><path d="M552 ${F-34} h28 l-4 34 h-20Z" fill="#C8553D" stroke="${O}" stroke-width="1.8"/></g>`;
// seller in the background, behind the sofa, waving now and then
const wave=`<path d="M3.8 -20.4 L5.2 -11" stroke="#2E8B6E" stroke-width="2" stroke-linecap="round"/><circle cx="5.3" cy="-10.3" r="1.1" fill="${SK2}"/><g><animateTransform attributeName="transform" type="rotate" values="0 -3.8 -20.4;0 -3.8 -20.4;-20 -3.8 -20.4;6 -3.8 -20.4;-20 -3.8 -20.4;6 -3.8 -20.4;0 -3.8 -20.4" keyTimes="0;.5;.6;.7;.8;.9;1" dur="5s" repeatCount="indefinite"/><path d="M-3.8 -20.4 L-6.6 -27.4" stroke="#2E8B6E" stroke-width="2" stroke-linecap="round"/><circle cx="-6.9" cy="-28.2" r="1.2" fill="${SK2}"/></g>`;
s+=person({x:524,y:F+12,s:4.0,skin:SK2,top:'#2E8B6E',collar:'#fff',pants:'#4A5560',hc:'#3B3B3B',arms:wave,grin:1});
// sofa
s+=`<rect x="290" y="186" width="208" height="52" rx="14" fill="#7C9CC2" stroke="${O}" stroke-width="2"/><rect x="276" y="206" width="32" height="54" rx="10" fill="#6D8DB4" stroke="${O}" stroke-width="2"/><rect x="480" y="206" width="32" height="54" rx="10" fill="#6D8DB4" stroke="${O}" stroke-width="2"/><rect x="304" y="222" width="180" height="36" rx="8" fill="#8BAACE" stroke="${O}" stroke-width="2"/><path d="M394 222 V258" stroke="${O}" stroke-width="1.5"/><rect x="316" y="196" width="34" height="26" rx="6" fill="#F2B134" stroke="${O}" stroke-width="1.5" transform="rotate(-8 333 209)"/><path d="M288 260 v6 M500 260 v6" stroke="${O}" stroke-width="3" stroke-linecap="round"/>`;
// rug
s+=`<ellipse cx="300" cy="318" rx="250" ry="18" fill="#E9D3B2" opacity=".9"/>`;
// the couple: one nods, one smiles
s+=person({x:124,y:340,s:6.0,top:'#3D7CC9',collar:'#fff',pants:'#3B4A5A',hc:'#2A2420',hcls:'nod',grin:1,arms:`<path d="M-3.8 -20.4 L-5.8 -15.4" stroke="#3D7CC9" stroke-width="2" stroke-linecap="round"/><g><animateTransform attributeName="transform" type="rotate" values="180 -5.8 -15.4;180 -5.8 -15.4;360 -5.8 -15.4;360 -5.8 -15.4;180 -5.8 -15.4;180 -5.8 -15.4" keyTimes="0;.69;.74;.9;.95;1" dur="9s" repeatCount="indefinite"/><path d="M-5.8 -15.4 L-6.2 -19.4" stroke="#3D7CC9" stroke-width="2" stroke-linecap="round"/><path d="M-6.9 -21.2 V-23.9" stroke="${SK}" stroke-width="1.15" stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.715;.72;.915;.92;1" dur="9s" repeatCount="indefinite"/></path><rect x="-8.3" y="-21.7" width="3.4" height="2.7" rx="1" fill="${SK}"/><path d="M-8.1 -20.8 h2.4 M-8.1 -20 h2.4" stroke="#B97E58" stroke-width=".25" stroke-linecap="round" opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;.715;.72;.915;.92;1" dur="9s" repeatCount="indefinite"/></path></g>`});
// his arm around her shoulders: sleeve behind her, hand on her far shoulder
s+=`<path d="M146 219 Q170 210 190 214" stroke="#3D7CC9" stroke-width="12" fill="none" stroke-linecap="round"/>`;
s+=person({x:174,y:340,s:5.8,top:'#F2B134',skirt:'#D9534F',hair:'long',hc:'#4A2E22',cls:'bob2',grin:1,tilt:1,arms:`<path d="M3.8 -20.4 L5.2 -11" stroke="#F2B134" stroke-width="2" stroke-linecap="round"/><circle cx="5.3" cy="-10.3" r="1.1" fill="${SK}"/>`});
s+=`<circle cx="196" cy="215" r="6.6" fill="${SK}"/>`;
// agent with clipboard and pen
const agArms=`<path d="M-3.8 -20.4 L-4.6 -14.6 L-2.6 -15" stroke="#1F2B3A" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" fill="none"/><rect x="-5" y="-21.5" width="8" height="10" rx=".6" fill="#A0673F"/><rect x="-4.4" y="-20.6" width="6.8" height="8.6" fill="#fff"/><rect x="-2.2" y="-22.2" width="2.4" height="1.2" rx=".3" fill="#9AA7B2"/>${[0,1,2,3].map(i=>`<rect x="-3.8" y="${-19.4+i*2}" width="1.1" height="1.1" fill="none" stroke="#5B6672" stroke-width=".25"/><path d="M-2.2 ${-18.85+i*2} h3.8" stroke="#C9D2DA" stroke-width=".5"/><path class="mk mk${i}" d="M-3.6 ${-18.9+i*2} l.35 .4 l.7 -.9" stroke="#1D8A4E" stroke-width=".45" fill="none" stroke-linecap="round"/>`).join('')}<circle cx="-2.4" cy="-14.8" r="1.1" fill="${SK}"/><path d="M3.8 -20.4 L5 -15" stroke="#1F2B3A" stroke-width="2" stroke-linecap="round"/><g><animateTransform attributeName="transform" type="rotate" values="0 5 -15;0 5 -15;-13 5 -15;-13 5 -15;-26 5 -15;-26 5 -15;-39 5 -15;-39 5 -15;0 5 -15;0 5 -15" keyTimes="0;.16;.26;.34;.44;.52;.62;.72;.85;1" dur="9s" repeatCount="indefinite"/><path d="M5 -15 L.6 -17.2" stroke="#1F2B3A" stroke-width="2" stroke-linecap="round"/><circle cx=".2" cy="-17.4" r="1.1" fill="${SK}"/><path d="M.4 -17.6 L-2.6 -19.4" stroke="#D62828" stroke-width=".7" stroke-linecap="round"/></g>`;
s+=person({x:262,y:340,s:6.2,top:'#1F2B3A',tie:'#D62828',pants:'#1F2B3A',hc:'#2A2420',arms:agArms,grin:1});
// the checklist card, ticked line by line
const items=['Location','Near MRT','High floor','Price'];
s+=`<g filter="url(#bsh)"><rect x="372" y="8" width="196" height="${34+items.length*26}" rx="12" fill="#fff"/></g><text x="390" y="31" font-family="Hanken Grotesk,system-ui,sans-serif" font-weight="700" font-size="16" fill="#17202A">Your checklist</text>`;
items.forEach((t,i)=>{const y=44+i*26;s+=`<rect x="390" y="${y}" width="18" height="18" rx="4" fill="#fff" stroke="#9AA7B2" stroke-width="1.6"/><path class="ck ck${i}" d="M393.5 ${y+9.5} l4 4 l7 -9" stroke="#1D8A4E" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/><text x="418" y="${y+14}" font-family="Hanken Grotesk,system-ui,sans-serif" font-weight="600" font-size="15" fill="#17202A">${t}</text>`});
sv.innerHTML=s;try{sv.setCurrentTime(0)}catch(e){}}}
/* Sell page: house with garden and letterbox, agent walking with a FOR SALE banner */
{const sv=document.getElementById('sellsky');
if(sv){
const O='#2B3640',P=276,R=292;
let s=`<defs><linearGradient id="ssk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#A9D8F0"/><stop offset=".75" stop-color="#E4F1F4"/><stop offset="1" stop-color="#F9E9CF"/></linearGradient><radialGradient id="ssg"><stop offset="0" stop-color="#FFE3A3" stop-opacity=".95"/><stop offset="1" stop-color="#FFE3A3" stop-opacity="0"/></radialGradient></defs>`;
s+=`<rect width="600" height="340" fill="url(#ssk)"/><circle class="sglow" cx="520" cy="64" r="70" fill="url(#ssg)"/><circle cx="520" cy="64" r="24" fill="#FFCF5C"/>`;
// clouds drift slowly across
const cloud=(y,sc,d,delay)=>`<g class="cl" style="animation-duration:${d}s;animation-delay:${delay}s"><g transform="translate(0,${y}) scale(${sc})" fill="#fff" opacity=".92"><ellipse cx="0" cy="0" rx="26" ry="12"/><ellipse cx="20" cy="-8" rx="20" ry="14"/><ellipse cx="42" cy="0" rx="24" ry="11"/></g></g>`;
s+=cloud(58,1,80,-10)+cloud(100,.75,95,-55)+cloud(40,.6,110,-85);
// distant trees
s+=`<path d="M0 218 C40 196 70 206 100 196 C140 182 170 204 210 198 L210 222 H0Z M390 222 V196 C430 184 460 200 500 190 C540 180 570 196 600 192 V222Z" fill="#9CCB8B"/>`;
// lawn
s+=`<rect x="0" y="214" width="600" height="${P-214}" fill="#8DC66C"/><path d="M0 214 H600" stroke="#7AB65B" stroke-width="2"/>`;
// tree left, bush right
s+=`<rect x="116" y="176" width="9" height="46" rx="3" fill="#8B5E3C" stroke="${O}" stroke-width="1.5"/><g class="sway2"><circle cx="120" cy="164" r="30" fill="#5FA052" stroke="${O}" stroke-width="2"/><circle cx="100" cy="176" r="18" fill="#6DB35E" stroke="${O}" stroke-width="2"/><circle cx="141" cy="178" r="16" fill="#6DB35E" stroke="${O}" stroke-width="2"/></g>`;
s+=`<ellipse cx="470" cy="214" rx="34" ry="20" fill="#6DB35E" stroke="${O}" stroke-width="2"/><ellipse cx="500" cy="218" rx="22" ry="14" fill="#5FA052" stroke="${O}" stroke-width="2"/>`;
// house
s+=`<rect x="226" y="122" width="16" height="30" fill="#C8553D" stroke="${O}" stroke-width="2"/>`;
s+=`<rect x="214" y="138" width="172" height="84" rx="3" fill="#FFF4E0" stroke="${O}" stroke-width="2"/>`;
s+=`<path d="M200 142 L300 82 L400 142Z" fill="#D9534F" stroke="${O}" stroke-width="2" stroke-linejoin="round"/><circle cx="300" cy="118" r="10" fill="#BFE3F5" stroke="${O}" stroke-width="2"/><path d="M300 108v20M290 118h20" stroke="${O}" stroke-width="1.5"/>`;
const win=(x)=>`<rect x="${x}" y="156" width="40" height="34" rx="2" fill="#BFE3F5" stroke="${O}" stroke-width="2"/><path d="M${x+20} 156v34M${x} 173h40" stroke="${O}" stroke-width="1.5"/><path d="M${x+4} 160 l10 10" stroke="#fff" stroke-width="2" opacity=".7"/><rect x="${x-3}" y="190" width="46" height="8" rx="2" fill="#A0673F" stroke="${O}" stroke-width="1.5"/>`
 +[0,1,2,3,4].map(i=>`<circle class="fl" style="animation-delay:${-i*.4}s" cx="${x+3+i*8.5}" cy="188" r="3.2" fill="${['#E86FA8','#F2B134','#fff','#D62828','#E86FA8'][i]}" stroke="${O}" stroke-width=".8"/>`).join('');
s+=win(230)+win(330);
s+=`<rect x="285" y="166" width="30" height="56" rx="2" fill="#2E7D6B" stroke="${O}" stroke-width="2"/><circle cx="309" cy="196" r="2" fill="#FFD27A"/><rect x="281" y="160" width="38" height="6" rx="2" fill="#C8553D" stroke="${O}" stroke-width="1.5"/>`;
// path to the pavement
s+=`<path d="M285 222 H315 L330 ${P} H270Z" fill="#E6DFCF" stroke="${O}" stroke-width="1.5"/>`;
// flower beds along the front
let fb='';for(let x=20;x<590;x+=13){if(x>262&&x<338)continue;const c=['#E86FA8','#F2B134','#fff','#D62828','#B48CE0'][(x/13|0)%5],h=10+(x*7)%6;
 fb+=`<g class="fl" style="animation-delay:${-(x%9)*.35}s"><path d="M${x} 250 v-${h}" stroke="#3F7A4F" stroke-width="1.6"/><circle cx="${x}" cy="${250-h}" r="3.6" fill="${c}" stroke="${O}" stroke-width=".8"/></g>`}
s+=fb;
// picket fence with a gap for the gate
let fe='';for(let x=4;x<600;x+=12){if(x>258&&x<342)continue;fe+=`<path d="M${x} 270 V250 l3.5 -5 l3.5 5 V270Z" fill="#fff" stroke="${O}" stroke-width="1.2"/>`}
s+=`<rect x="0" y="254" width="260" height="4" fill="#fff" stroke="${O}" stroke-width="1"/><rect x="340" y="254" width="260" height="4" fill="#fff" stroke="${O}" stroke-width="1"/>`+fe;
// letterbox by the gate
s+=`<rect x="352" y="238" width="5" height="34" fill="#8B5E3C" stroke="${O}" stroke-width="1.2"/><path d="M340 240 V226 a14 9 0 0 1 28 0 V240Z" fill="#2E6FB5" stroke="${O}" stroke-width="1.6"/><path d="M344 232 h12" stroke="${O}" stroke-width="1.2"/><g class="flag"><rect x="367" y="218" width="2.4" height="16" fill="${O}"/><rect x="369" y="218" width="9" height="6" fill="#D62828" stroke="${O}" stroke-width=".8"/></g>`;
// pavement and road
s+=`<rect x="0" y="${P-6}" width="600" height="${R-P+6}" fill="#E6E1D6"/><path d="M0 ${P-6} H600" stroke="#C9C2B2" stroke-width="2"/><rect x="0" y="${R}" width="600" height="${340-R}" fill="#5E6973"/><rect x="0" y="${R}" width="600" height="3" fill="#C9C2B2"/>`;
for(let x=6;x<600;x+=30)s+=`<rect x="${x}" y="${(R+340)/2}" width="16" height="2" fill="#F2EBD3" opacity=".85"/>`;
const car=(c,dir,cls,y,delay,dur)=>`<g class="${cls}" style="animation-delay:${delay}s;animation-duration:${dur}s"><g transform="translate(0,${y}) scale(${dir>0?2.6:-2.6},2.6)"><rect x="0" y="-5" width="26" height="5" rx="2" fill="${c}" stroke="${O}" stroke-width=".5"/><path d="M5 -5 L8 -9 H18 L21 -5Z" fill="${c}" stroke="${O}" stroke-width=".5"/><path d="M8.6 -5.6 L10 -8.2 H13 V-5.6Z M14 -5.6 V-8.2 H17.6 L19.6 -5.6Z" fill="#CFE3F0"/><circle cx="6" cy="0" r="2.4" fill="#1E242A"/><circle cx="20" cy="0" r="2.4" fill="#1E242A"/></g></g>`;
s+=car('#F2B134',1,'scR',R+20,-2,12)+car('#2E6FB5',1,'scR',R+20,-8,12)+car('#D62828',-1,'scL',R+42,-5,14)+car('#F2F2F2',-1,'scL',R+42,-12,14);
// the agent: dark suit, red tie, banner held up with both hands
const ag=`<g class="ag"><g transform="translate(0,${P+4}) scale(2.1)">
<g class="bob">
<line class="leg" x1="-1.4" y1="-9" x2="-1.4" y2="-.6" stroke="#1F2B3A" stroke-width="2.2" stroke-linecap="round"/><line class="leg b" x1="1.4" y1="-9" x2="1.4" y2="-.6" stroke="#1F2B3A" stroke-width="2.2" stroke-linecap="round"/>
<path d="M-4 -21 Q0 -22.5 4 -21 L4.4 -9 H-4.4Z" fill="#1F2B3A"/><path d="M-1.6 -21.3 L0 -17 L1.6 -21.3Z" fill="#fff"/><path d="M-.6 -20.4 L.6 -20.4 L.9 -15 L0 -13.6 L-.9 -15Z" fill="#D62828"/>
<path d="M-3.8 -20.4 L-7.2 -27.5" stroke="#1F2B3A" stroke-width="2" stroke-linecap="round"/><path d="M3.8 -20.4 L7.2 -27.5" stroke="#1F2B3A" stroke-width="2" stroke-linecap="round"/>
<circle cx="-7.4" cy="-28.4" r="1.2" fill="#E0AC85"/><circle cx="7.4" cy="-28.4" r="1.2" fill="#E0AC85"/>
<rect x="-1" y="-23.6" width="2" height="2.4" fill="#E0AC85"/><circle cx="0" cy="-26.2" r="3.3" fill="#E0AC85"/><path d="M-3.4 -26.6 Q-3.2 -30.2 0 -30 Q3.3 -30.2 3.4 -26.6 Q2 -28.4 0 -28.2 Q-2 -28.4 -3.4 -26.6Z" fill="#2A2420"/>
<circle cx="-1.1" cy="-26" r=".35" fill="#2A2420"/><circle cx="1.1" cy="-26" r=".35" fill="#2A2420"/><path d="M-1 -24.6 Q0 -23.8 1 -24.6" stroke="#8A4A3A" stroke-width=".4" fill="none"/>
<path d="M-7.6 -28.8 V-34" stroke="#8B5E3C" stroke-width=".8"/><path d="M7.6 -28.8 V-34" stroke="#8B5E3C" stroke-width=".8"/>
<rect x="-14" y="-41.5" width="28" height="9.5" rx="1" fill="#D62828" stroke="${O}" stroke-width=".5"/>
<text x="0" y="-34.6" text-anchor="middle" font-family="Hanken Grotesk,system-ui,sans-serif" font-weight="800" font-size="5.6" fill="#fff" letter-spacing=".3">FOR SALE</text>
</g></g></g>`;
s+=ag;
s+=`<g class="tag" font-family="Hanken Grotesk,system-ui,sans-serif" font-weight="600" fill="#17202A"><text x="18" y="46" font-size="21">Every home</text><text x="18" y="72" font-size="21">has its buyer.</text></g>`;
sv.innerHTML=s}}
{const rm=matchMedia('(prefers-reduced-motion: reduce)').matches,sv=document.getElementById('nlsky');
if(sv){
const G=250,RB=262,PB=271,SX=432,SY=78;
// condo towers: x, width, height, night colour, day colour
const T=[[212,46,186,'#222D37','#E9E5DC'],[264,40,120,'#2B3742','#D3DADD'],[310,46,152,'#33404B','#E4E0D6'],[506,40,104,'#2B3742','#DDE2E4'],[552,44,138,'#222D37','#E8E4DB']];
// shophouses: day colours
const SH=['#F2C6A0','#A8D5C2','#F5E1A4','#E8A8A8','#B8C9E8','#F2C6A0','#C9E0A8'];
let s=`<defs><linearGradient id="nsk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E1621"/><stop offset="1" stop-color="#2C3E55"/></linearGradient><linearGradient id="dsk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7FB3D5"/><stop offset=".6" stop-color="#F6C28B"/><stop offset="1" stop-color="#F3A066"/></linearGradient><linearGradient id="dw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E9B48A"/><stop offset=".35" stop-color="#8DB8CF"/><stop offset="1" stop-color="#5E93B0"/></linearGradient><radialGradient id="sg"><stop offset="0" stop-color="#FFD27A" stop-opacity=".9"/><stop offset="1" stop-color="#FFD27A" stop-opacity="0"/></radialGradient></defs>`;
s+='<rect width="600" height="340" fill="url(#nsk)"/><rect class="dawn" width="600" height="340" fill="url(#dsk)"/><g class="stars">';
for(let k=0;k<34;k++)s+=`<circle cx="${(k*157)%600}" cy="${(k*71)%150}" r="${k%4?1:1.6}" fill="#fff"/>`;
s+=`</g><g class="sunr"><circle class="glow" cx="${SX}" cy="${SY}" r="110" fill="url(#sg)" opacity=".9"/><circle cx="${SX}" cy="${SY}" r="38" fill="#F28C28"/></g>`;
s+=`<path class="face" data-d="#A9C4BA" d="M0 195 C70 160 130 170 190 145 C260 115 320 155 380 145 C440 133 500 115 560 140 C580 147 600 155 600 160 V${G} H0Z" fill="#1F2B36"/>`;
s+=`<path class="face" data-d="#6F9E80" d="M0 215 C60 195 120 204 180 192 C250 178 300 204 370 188 C430 176 470 192 520 182 C560 174 590 186 600 190 V${G} H0Z" fill="#18232C"/>`;
let refl='',k=0;
// shophouse row
for(let x=8;x<200;x+=27,k++){const h=40+(k%3)*4,y=G-h,d=SH[k%SH.length];
 let g=`<rect class="face" data-d="${d}" x="${x}" y="${y}" width="27" height="${h}" fill="#2B3742" stroke="#1A232C" stroke-width=".6"/>`;
 g+=`<path class="face" data-d="#B5543A" d="M${x-1} ${y} L${x+13.5} ${y-8} L${x+28} ${y}Z" fill="#1A232C"/>`;
 for(let r=0;r<2;r++)for(let c=0;c<3;c++)g+=`<rect class="win" x="${x+4+c*7}" y="${y+5+r*11}" width="5" height="7" fill="#FFE29A"/>`;
 g+=`<path class="face" data-d="#7A6A5A" d="M${x+5} ${G} V${G-8} a8.5 6 0 0 1 17 0 V${G}Z" fill="#141C24"/>`;
 s+=`<g class="bld" style="animation-delay:${k*.05}s">${g}</g>`;refl+=`<rect class="face" data-d="${d}" x="${x}" y="0" width="27" height="${h*.45}" fill="#2B3742"/>`}
T.forEach(([x,w,h,c,d],i)=>{const y=G-h;let g=`<rect class="face" data-d="${d}" x="${x}" y="${y}" width="${w}" height="${h}" fill="${c}"/><rect class="face" data-d="${d}" x="${x+w*.3}" y="${y-10}" width="${w*.4}" height="10" fill="${c}"/>`;
 for(let by=y+12;by<G-6;by+=12)g+=`<rect class="face" data-d="#9AA9B4" x="${x}" y="${by}" width="${w}" height="1.6" fill="#1A232C"/>`;
 for(let wy=y+5;wy<G-8;wy+=12)for(let wx=x+5;wx<x+w-6;wx+=10)g+=`<rect class="win" x="${wx}" y="${wy}" width="5" height="5" fill="#FFE29A"/>`;
 s+=`<g class="bld" style="animation-delay:${(i+4)*.08}s">${g}</g>`;refl+=`<rect class="face" data-d="${d}" x="${x}" y="0" width="${w}" height="${h*.45}" fill="${c}"/>`});
// trees between buildings
[205,262,306,362,400,470,500,548,596].forEach((x,i)=>s+=`<circle class="face" data-d="${i%2?'#4C8A5A':'#3F7A4F'}" cx="${x}" cy="${G-7}" r="${8+i%3*2}" fill="#14201A"/>`);
// road
s+=`<rect class="face" data-d="#6B7680" x="0" y="${G}" width="600" height="${RB-G}" fill="#20272E"/>`;
for(let x=4;x<600;x+=24)s+=`<rect x="${x}" y="${(G+RB)/2-.6}" width="12" height="1.2" fill="#E8E2C9" opacity=".8"/>`;
// cars
const car=(c,dir,cls,y,delay)=>{const f=dir>0;return `<g class="${cls}" style="animation-delay:${delay}s"><g transform="translate(0,${y})${f?'':' scale(-1,1)'}"><rect x="0" y="-5" width="26" height="5" rx="2" fill="${c}"/><path d="M5 -5 L8 -9 H18 L21 -5Z" fill="${c}"/><path d="M8.6 -5.6 L10 -8.2 H13 V-5.6Z M14 -5.6 V-8.2 H17.6 L19.6 -5.6Z" fill="#CFE3F0"/><circle cx="6" cy="0" r="2.2" fill="#111"/><circle cx="20" cy="0" r="2.2" fill="#111"/><path class="hl" d="M26 -3.5 L44 -6 V0Z" fill="#FFE8A8" opacity=".9"/></g></g>`};
s+=car('#D62828',1,'carR',G+5,-1)+car('#F2F2F2',1,'carR',G+5,-5.5)+car('#1F6F5C',-1,'carL',RB-1,-3)+car('#F2B134',-1,'carL',RB-1,-8.5);
// promenade
s+=`<rect class="face" data-d="#D9CBB0" x="0" y="${RB}" width="600" height="${PB-RB}" fill="#2B2F33"/><rect class="face" data-d="#4F8A5C" x="0" y="${PB}" width="600" height="2" fill="#14201A"/>`;
// joggers
const DOG='<g transform="translate(5,0)"><g class="bob"><ellipse cx="3" cy="-3.4" rx="3" ry="1.3" fill="#A8743F"/><circle cx="6.4" cy="-4.6" r="1.2" fill="#A8743F"/><path d="M6.6 -5.6 l.9 -1 l.2 1.2z" fill="#7A5230"/><path d="M.2 -3.8 q-1.2 -1.4 -1.6 -2.2" stroke="#A8743F" stroke-width=".7" fill="none"/><line class="leg" x1="1.2" y1="-2.6" x2="1.2" y2="-.2" stroke="#7A5230" stroke-width=".7"/><line class="leg b" x1="1.2" y1="-2.6" x2="1.2" y2="-.2" stroke="#7A5230" stroke-width=".7"/><line class="leg" x1="4.8" y1="-2.6" x2="4.8" y2="-.2" stroke="#7A5230" stroke-width=".7"/><line class="leg b" x1="4.8" y1="-2.6" x2="4.8" y2="-.2" stroke="#7A5230" stroke-width=".7"/></g><path d="M.4 -8.5 Q3 -6 6 -5.2" stroke="#D62828" stroke-width=".4" fill="none"/></g>';
const jog=(shirt,cls,delay,flip,d,dog)=>`<g class="${d?'dj ':''}${cls}" style="animation-delay:${delay}s"><g transform="translate(0,${PB-1}) scale(${flip?-1.5:1.5},1.5)"><g class="bob"><circle cx="0" cy="-12.5" r="1.7" fill="#5A3A2A"/><path d="M0 -10.8 L.6 -5.5" stroke="${shirt}" stroke-width="2.4" stroke-linecap="round"/><line class="arm a" x1="0" y1="-10" x2="0" y2="-6.5" stroke="#5A3A2A" stroke-width="1"/><line class="arm" x1="0" y1="-10" x2="0" y2="-6.5" stroke="#5A3A2A" stroke-width="1"/><line class="leg" x1=".6" y1="-5.5" x2=".6" y2="-.2" stroke="#2B3742" stroke-width="1.2"/><line class="leg b" x1=".6" y1="-5.5" x2=".6" y2="-.2" stroke="#2B3742" stroke-width="1.2"/></g>${dog?DOG:''}</g></g>`;
// one night runner; the rest join in the morning
s+=jog('#D62828','jogR',-4,0,0)+jog('#1F9BD6','jogR',-20,0,1)+jog('#F2B134','jogL',-12,1,1)+jog('#7DC36B','jogL',-30,1,1)+jog('#E86FA8','jogR',-11,0,1,1)+jog('#F28C28','jogL',-24,1,1);
// reservoir
s+=`<rect x="0" y="${PB+2}" width="600" height="${340-PB-2}" fill="#152231"/><rect class="dawn" x="0" y="${PB+2}" width="600" height="${340-PB-2}" fill="url(#dw)"/>`;
s+=`<g opacity=".2" transform="translate(0,${PB+3})">${refl}</g>`;
s+='<g class="refl">';for(let q=0;q<6;q++){const y=PB+12+q*10,w=46-q*5;s+=`<rect class="shim" x="${SX-w/2}" y="${y}" width="${w}" height="3" rx="1.5" fill="#FFD9A0" style="transform-origin:${SX}px ${y}px;animation-delay:${q*.3}s"/>`}s+='</g>';
s+=`<g class="tag" font-family="Hanken Grotesk,system-ui,sans-serif" font-weight="600" fill="#17202A"><text x="18" y="62" font-size="21">Your next chapter</text><text x="18" y="88" font-size="21">starts at sunrise.</text></g>`;
sv.innerHTML=s;
const F=[...sv.querySelectorAll('.face')],day=()=>{sv.classList.add('day');F.forEach(f=>f.style.fill=f.dataset.d)};if(rm)day();else setTimeout(day,2200);
const W=[...sv.querySelectorAll('.win')];
if(!rm){W.forEach(w=>Math.random()<.6&&w.classList.add('on'));
 const on=W.filter(w=>w.classList.contains('on')).sort(()=>Math.random()-.5),keep=Math.round(on.length*.12);let n=0;
 setTimeout(()=>{const t=setInterval(()=>{for(let m=0;m<4&&n<on.length-keep;m++)on[n++].classList.remove('on');if(n>=on.length-keep)clearInterval(t)},60)},1200)}
else W.forEach(w=>Math.random()<.1&&w.classList.add('on'))}}
