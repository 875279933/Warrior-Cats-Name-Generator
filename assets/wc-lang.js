/* Localised generator runtime for the German, Spanish, French, Italian,
   Portuguese and Russian home pages. One script carries the rules engine and
   the UI; every word, label and name pool comes from window.WC_LANG, which is
   written per language into assets/wc-lang-<code>.js by build/build_lang.py.
   The English site keeps using wc-data.js / wc-engine.js / wc-ui.js. */
(function () {
  "use strict";
  var D = window.WC_LANG;
  if (!D || !window.document) { return; }
  var doc = window.document;
  var U = D.ui;

  var RANK_ORDER = ["warrior", "medicine", "apprentice", "kit", "leader", "queen", "elder", "loner", "kittypet"];
  var POOL_CODE = { warrior: "w", medicine: "m", queen: "q", elder: "e" };
  var RANK_WEIGHT = { warrior: 10, medicine: 4, apprentice: 5, kit: 4, leader: 4, queen: 3, elder: 3, loner: 2, kittypet: 1 };
  var COAT_KEYS = ["any", "ginger", "black", "white", "grey", "brown", "cream", "gold", "blue", "silver"];
  var TONE_KEYS = [["any", "toneAny"], ["light", "toneLight"], ["dark", "toneDark"]];
  var COUNTS = ["1", "3", "6", "10", "20"];

  function lower(s) { return String(s === undefined || s === null ? "" : s).toLowerCase(); }
  function cap(s) { s = String(s || ""); return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function fill(tpl, map) {
    return String(tpl || "").replace(/\{(\w+)\}/g, function (m, k) {
      return map[k] === undefined || map[k] === null ? "" : String(map[k]);
    });
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]; }); }

  /* ---------- data prep ---------- */
  var CANON = {};
  (D.canon || []).forEach(function (n) { CANON[lower(n)] = 1; });

  function preKey(x) { return lower(x.p); }

  var CLAN_CODES = Object.keys(D.clans || {});
  var COATS = {};        /* coat code -> capitalised label for the profile line */
  COAT_KEYS.forEach(function (k) { COATS[k] = U["coat_" + k] || k; });
  var GENDERS = { tom: U.tom, shecat: U.shecat };
  var GENDER_RAW = { tom: U.genderTom || U.tom, shecat: U.genderShecat || U.shecat };

  /* ---------- rules engine ---------- */
  function prefixPool(o) {
    var list = D.prefixes.filter(function (x) {
      if (o.clan && o.clan !== "any" && x.c !== "*" && x.c !== o.clan) { return false; }
      if (o.gender === "tom" && x.g === "F") { return false; }
      if (o.gender === "shecat" && x.g === "M") { return false; }
      return true;
    });
    if (o.tone === "dark") {
      var dark = list.filter(function (x) { return x.t === "dark"; });
      if (dark.length >= 8) { list = dark; }
    }
    if (o.tone === "light") {
      var light = list.filter(function (x) { return x.t !== "dark"; });
      if (light.length >= 8) { list = light; }
    }
    if (o.coat && o.coat !== "any") {
      var byCoat = list.filter(function (x) { return x.k === o.coat; });
      if (byCoat.length >= 4) { list = byCoat; }
    }
    if (o.lockPrefix) {
      var lp = lower(o.lockPrefix);
      var locked = list.filter(function (x) { return preKey(x) === lp; });
      if (locked.length) { return locked; }
      var forms = D.join === "ru" ? [cap(o.lockPrefix), cap(o.lockPrefix), cap(o.lockPrefix)] : null;
      return [{
        p: cap(o.lockPrefix), m: U.lockPrefixMeaning, c: o.clan && o.clan !== "any" ? o.clan : "*",
        g: "A", k: "", t: "", a: D.join === "sp" ? (LANG_DEFAULT_ART()) : "", forms: forms, virtual: true
      }];
    }
    return list.length ? list : D.prefixes;
  }
  function LANG_DEFAULT_ART() { return D.defaultArt || "de"; }

  function suffixFor(rank, o) {
    if (rank === "kit" || rank === "apprentice" || rank === "leader") { return D.fixed[rank]; }
    var code = POOL_CODE[rank] || "w";
    var pool = D.suffixes.filter(function (x) { return x.r.indexOf(code) > -1; });
    if (!pool.length) { pool = D.suffixes.filter(function (x) { return x.r.indexOf("w") > -1; }); }
    if (o.tone === "dark") {
      var dark = pool.filter(function (x) { return x.r.indexOf("d") > -1; });
      if (dark.length >= 4) { pool = dark; }
    }
    if (o.lockSuffix) {
      var ls = lower(o.lockSuffix);
      var hit = D.suffixes.filter(function (x) { return lower(x.s) === ls; })[0];
      if (hit) { return hit; }
      return { s: o.lockSuffix, m: U.lockSuffixMeaning, r: "", g: "m", virtual: true };
    }
    return pick(pool);
  }

  function pickRank(o) {
    var skip = o.skipRanks || [];
    var pool = RANK_ORDER.filter(function (r) { return skip.indexOf(r) < 0; });
    if (!pool.length) { pool = RANK_ORDER; }
    var total = 0, i;
    for (i = 0; i < pool.length; i++) { total += RANK_WEIGHT[pool[i]] || 1; }
    var roll = Math.random() * total;
    for (i = 0; i < pool.length; i++) {
      roll -= RANK_WEIGHT[pool[i]] || 1;
      if (roll <= 0) { return pool[i]; }
    }
    return pool[pool.length - 1];
  }

  /* Joins a prefix and a suffix word the way the language does it.
     join "ps": prefix + suffix (English, German)
     join "sp": suffix + preposition + prefix (French, Spanish, Italian, Portuguese)
     join "ru": inflected adjective + noun (Russian) */
  function compose(pre, suf) {
    if (D.join === "sp") {
      if (suf.pre) { return { name: cap(suf.s) + " " + pre.p, pName: pre.p, sName: suf.s }; }
      var a = pre.a || D.defaultArt || "de";
      var sep = /'$/.test(a) ? a : a + " ";
      return { name: cap(suf.s) + " " + sep + pre.p, pName: pre.p, sName: suf.s };
    }
    if (D.join === "ru") {
      var f = pre.forms || [pre.p, pre.p, pre.p];
      var gi = suf.g === "f" ? 1 : (suf.g === "n" ? 2 : 0);
      var ruSuf = cap(suf.s);
      return { name: f[gi] + " " + ruSuf, pName: f[gi], sName: ruSuf };
    }
    return { name: pre.p + suf.s, pName: pre.p, sName: suf.s };
  }

  function peltFor(pre, o) {
    var names = ["ginger", "black", "white", "grey", "brown", "cream", "gold", "blue", "silver"];
    if (o.coat && o.coat !== "any" && COATS[o.coat]) { return o.coat; }
    if (pre && pre.k && COATS[pre.k]) { return pre.k; }
    return pick(names);
  }

  function genderFor(pre, o) {
    if (o.gender === "tom") { return "tom"; }
    if (o.gender === "shecat") { return "shecat"; }
    if (pre && pre.g === "F") { return "shecat"; }
    if (pre && pre.g === "M") { return "tom"; }
    return Math.random() < 0.5 ? "tom" : "shecat";
  }

  function buildOne(o) {
    var rank = o.rank && o.rank !== "any" ? o.rank : pickRank(o);
    var rankDef = D.ranks[rank] || D.ranks.warrior;
    if (!rankDef) { rank = "warrior"; rankDef = D.ranks.warrior; }

    if (rankDef.single) {
      var entry = pick(D[rankDef.single]);
      return {
        name: entry[0], prefix: entry[0], suffix: "", prefixMeaning: entry[1], suffixMeaning: "",
        rank: rank, rankLabel: rankDef.label, clan: "", clanLabel: "",
        gender: o.gender === "tom" ? "tom" : (o.gender === "shecat" ? "shecat" : (Math.random() < 0.5 ? "tom" : "shecat")),
        pelt: peltFor(null, o),
        single: true, lifecycle: null, canon: !!CANON[lower(entry[0])]
      };
    }

    var pre = pick(prefixPool(o));
    var suf = suffixFor(rank, o);
    var c = compose(pre, suf);
    var warriorSuf = suffixFor("warrior", { tone: o.tone });
    var life = {
      kit: compose(pre, D.fixed.kit).name,
      apprentice: compose(pre, D.fixed.apprentice).name,
      warrior: compose(pre, warriorSuf).name,
      leader: compose(pre, D.fixed.leader).name
    };
    return {
      name: c.name, prefix: pre.p, prefixName: c.pName, suffix: suf.s, suffixName: c.sName,
      prefixMeaning: pre.m, suffixMeaning: suf.m,
      rank: rank, rankLabel: rankDef.label,
      clan: (pre.c === "*" ? (o.clan && o.clan !== "any" ? o.clan : pick(CLAN_CODES)) : pre.c),
      clanLabel: "",
      gender: genderFor(pre, o), pelt: peltFor(pre, o),
      single: false, lifecycle: [life.kit, life.apprentice, life.warrior, life.leader],
      canon: !!CANON[lower(c.name)]
    };
  }
  function buildOneFull(o) {
    var r = buildOne(o);
    if (!r.single) { r.clanLabel = D.clans[r.clan] || ""; }
    return r;
  }

  function generate(opts) {
    var o = opts || {};
    var count = Math.max(1, Math.min(50, parseInt(o.count, 10) || 6));
    var maxLen = o.maxLen ? parseInt(o.maxLen, 10) : 0;
    var avoid = lower(o.avoid || "");
    var out = [], used = {}, guard = 0;
    while (out.length < count && guard < count * 60) {
      guard++;
      var r = buildOneFull(o);
      var key = lower(r.name);
      if (used[key]) { continue; }
      if (o.excludeCanon !== false && r.canon) { continue; }
      if (avoid && key.indexOf(avoid) > -1) { continue; }
      if (maxLen && r.name.length > maxLen) { continue; }
      used[key] = 1;
      out.push(r);
    }
    if (!out.length) {
      var relaxed = {};
      for (var k in o) { if (Object.prototype.hasOwnProperty.call(o, k)) { relaxed[k] = o[k]; } }
      relaxed.excludeCanon = false; relaxed.maxLen = 0; relaxed.avoid = "";
      return generate(relaxed);
    }
    return out;
  }

  function formatFull(r) {
    var clanPart = r.clanLabel ? ", " + r.clanLabel : "";
    var lines = [fill(U.fmtLine, {
      name: r.name, rank: r.rankLabel, clan: clanPart,
      gender: GENDER_RAW[r.gender] || r.gender, pelt: COATS[r.pelt] || r.pelt
    })];
    if (r.single) {
      lines.push(r.prefixMeaning);
    } else {
      lines.push(fill(U.fmtParts, { p: r.prefixName || r.prefix, pm: r.prefixMeaning, s: r.suffixName || r.suffix, sm: r.suffixMeaning }));
      if (r.lifecycle) {
        lines.push(fill(U.fmtLife, { kit: r.lifecycle[0], paw: r.lifecycle[1], warrior: r.lifecycle[2], leader: r.lifecycle[3] }));
      }
    }
    return lines.join("\n");
  }

  window.WC_LANG_API = { generate: generate, formatFull: formatFull, compose: compose };

  /* ---------- DOM helpers ---------- */
  function el(tag, cls, text) {
    var n = doc.createElement(tag);
    if (cls) { n.className = cls; }
    if (text !== undefined && text !== null) { n.textContent = text; }
    return n;
  }
  var root = doc.querySelector ? doc.querySelector("[data-wc]") : null;
  if (!root) { return; }

  var cfg = {
    rank: root.getAttribute("data-rank") || "any",
    count: parseInt(root.getAttribute("data-count"), 10) || 6,
    hide: (root.getAttribute("data-hide") || "").split(",").filter(Boolean),
    storeKey: root.getAttribute("data-store") || ("wc-saved-" + D.lang)
  };

  /* ---------- toast ---------- */
  var toastEl = el("div", "wc-toast");
  toastEl.setAttribute("role", "status");
  toastEl.setAttribute("aria-live", "polite");
  doc.body.appendChild(toastEl);
  var toastTimer = null;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("show"); }, 1900);
  }

  /* ---------- clipboard ---------- */
  function copy(text, label) {
    function done() { toast(label); }
    function legacy() {
      var ta = el("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      doc.body.appendChild(ta);
      ta.select();
      try { doc.execCommand("copy"); done(); } catch (e) { toast(U.copyFail || label); }
      doc.body.removeChild(ta);
    }
    if (window.navigator && window.navigator.clipboard && window.navigator.clipboard.writeText) {
      window.navigator.clipboard.writeText(text).then(done, legacy);
      return;
    }
    legacy();
  }

  /* ---------- saved names ---------- */
  function loadSaved() {
    try { return JSON.parse(window.localStorage.getItem(cfg.storeKey) || "[]"); } catch (e) { return []; }
  }
  function persist(list) {
    try { window.localStorage.setItem(cfg.storeKey, JSON.stringify(list)); } catch (e) { /* private mode */ }
  }
  var saved = loadSaved();

  /* ---------- form ---------- */
  var form = el("div", "wc-form");
  var grid = el("div", "wc-form-grid");
  form.appendChild(grid);
  var controls = {};

  function addSelect(key, label, options, value, hint) {
    if (cfg.hide.indexOf(key) > -1) { return; }
    var f = el("div", "wc-field");
    var id = "wc-" + key;
    var lab = el("label", null, label);
    lab.setAttribute("for", id);
    var sel = el("select");
    sel.id = id;
    options.forEach(function (o) {
      var opt = el("option", null, o[1]);
      opt.value = o[0];
      if (String(o[0]) === String(value)) { opt.selected = true; }
      sel.appendChild(opt);
    });
    sel.value = String(value);
    f.appendChild(lab);
    f.appendChild(sel);
    if (hint) { f.appendChild(el("small", null, hint)); }
    grid.appendChild(f);
    controls[key] = sel;
  }
  function addText(key, label, placeholder, hint) {
    if (cfg.hide.indexOf(key) > -1) { return; }
    var f = el("div", "wc-field");
    var id = "wc-" + key;
    var lab = el("label", null, label);
    lab.setAttribute("for", id);
    var inp = el("input");
    inp.type = "text";
    inp.id = id;
    inp.placeholder = placeholder || "";
    inp.maxLength = 24;
    f.appendChild(lab);
    f.appendChild(inp);
    if (hint) { f.appendChild(el("small", null, hint)); }
    grid.appendChild(f);
    controls[key] = inp;
  }

  var rankOptions = [["any", U.anyRank]].concat(RANK_ORDER.map(function (r) { return [r, D.ranks[r].label]; }));
  addSelect("rank", U.rank, rankOptions, cfg.rank, U.rankHint);
  addSelect("clan", U.clan, [["any", U.anyClan]].concat(CLAN_CODES.map(function (c) { return [c, D.clans[c]]; })), "any");
  addSelect("gender", U.gender, [["any", U.anyGender], ["tom", U.tom], ["shecat", U.shecat]], "any");
  addSelect("coat", U.coat, COAT_KEYS.map(function (k) { return [k, COATS[k]]; }), "any", U.coatHint);
  addSelect("mood", U.mood, TONE_KEYS.map(function (t) { return [t[0], U[t[1]]]; }), "any");
  addSelect("count", U.count, COUNTS.map(function (n) { return [n, U["count_" + n]]; }), String(cfg.count));
  addText("avoid", U.avoid, U.avoidPh, null);
  addText("lockPrefix", U.lockPrefix, U.lockPrefixPh, null);
  addText("lockSuffix", U.lockSuffix, U.lockSuffixPh, null);

  var actions = el("div", "wc-actions");
  var genBtn = el("button", "wc-btn", U.generate);
  genBtn.type = "button";
  genBtn.id = "wc-generate";
  var copyAllBtn = el("button", "wc-btn ghost", U.copyAll);
  copyAllBtn.type = "button";
  var clearSavedBtn = el("button", "wc-btn ghost", U.clearSaved);
  clearSavedBtn.type = "button";
  var countNote = el("span", "wc-count");
  actions.appendChild(genBtn);
  actions.appendChild(copyAllBtn);
  actions.appendChild(clearSavedBtn);
  actions.appendChild(countNote);
  form.appendChild(actions);

  var results = el("div", "wc-results");
  results.id = "wc-results";
  results.setAttribute("aria-live", "polite");

  var savedBox = el("div", "wc-saved");
  savedBox.hidden = true;
  savedBox.appendChild(el("h3", null, U.savedTitle));
  var savedList = el("div", "wc-saved-list");
  savedBox.appendChild(savedList);

  root.appendChild(form);
  root.appendChild(results);
  root.appendChild(savedBox);

  /* ---------- rendering ---------- */
  var lastResults = [];

  function readOpts() {
    return {
      rank: controls.rank ? controls.rank.value : cfg.rank,
      clan: controls.clan ? controls.clan.value : "any",
      gender: controls.gender ? controls.gender.value : "any",
      coat: controls.coat ? controls.coat.value : "any",
      tone: controls.mood ? controls.mood.value : "any",
      count: parseInt(controls.count ? controls.count.value : cfg.count, 10),
      avoid: controls.avoid ? controls.avoid.value.trim() : "",
      lockPrefix: controls.lockPrefix ? controls.lockPrefix.value.trim() : "",
      lockSuffix: controls.lockSuffix ? controls.lockSuffix.value.trim() : ""
    };
  }

  function meaningHtml(r) {
    if (r.single) { return esc(r.prefixMeaning); }
    var pLine = "<b>" + esc(r.prefixName || r.prefix) + "</b> – " + esc(r.prefixMeaning);
    var sLine = "<b>" + esc(r.suffixName || r.suffix) + "</b> – " + esc(r.suffixMeaning);
    return D.order === "sp" ? (sLine + "<br>" + pLine) : (pLine + "<br>" + sLine);
  }

  function card(r) {
    var c = el("div", "wc-card");
    var top = el("div", "wc-card-top");
    top.appendChild(el("span", "wc-tag rank", r.rankLabel));
    if (r.clanLabel) { top.appendChild(el("span", "wc-tag clan", r.clanLabel)); }
    top.appendChild(el("span", "wc-tag gender", GENDERS[r.gender] || r.gender));
    c.appendChild(top);
    c.appendChild(el("div", "wc-name", r.name));

    var meaning = el("div", "wc-meaning");
    meaning.innerHTML = meaningHtml(r);
    c.appendChild(meaning);

    if (r.lifecycle) {
      var life = el("div", "wc-life");
      r.lifecycle.forEach(function (n) { life.appendChild(el("span", null, n)); });
      c.appendChild(life);
    }

    var acts = el("div", "wc-card-actions");
    var b1 = el("button", "wc-mini", U.copyName);
    b1.type = "button";
    b1.addEventListener("click", function () { copy(r.name, fill(U.copied, { name: r.name })); });
    var b2 = el("button", "wc-mini", U.copyProfile);
    b2.type = "button";
    b2.addEventListener("click", function () { copy(formatFull(r), U.copiedProfile); });
    var b3 = el("button", "wc-mini", isSaved(r.name) ? U.saved : U.save);
    b3.type = "button";
    if (isSaved(r.name)) { b3.classList.add("saved"); }
    b3.addEventListener("click", function () {
      toggleSave(r.name);
      b3.textContent = isSaved(r.name) ? U.saved : U.save;
      b3.classList.toggle("saved", isSaved(r.name));
    });
    acts.appendChild(b1);
    acts.appendChild(b2);
    acts.appendChild(b3);
    c.appendChild(acts);
    return c;
  }

  function render(list) {
    results.innerHTML = "";
    if (!list.length) {
      results.appendChild(el("div", "wc-empty", U.empty));
      countNote.textContent = "";
      return;
    }
    list.forEach(function (r) { results.appendChild(card(r)); });
    countNote.textContent = fill(U.countTpl, { n: list.length });
  }

  function isSaved(n) { return saved.indexOf(n) > -1; }
  function toggleSave(n) {
    var i = saved.indexOf(n);
    if (i > -1) { saved.splice(i, 1); toast(fill(U.removedToast, { name: n })); }
    else { saved.push(n); toast(fill(U.savedToast, { name: n })); }
    persist(saved);
    renderSaved();
  }
  function renderSaved() {
    savedList.innerHTML = "";
    savedBox.hidden = saved.length === 0;
    saved.forEach(function (n) {
      var chip = el("span", "wc-chip");
      chip.appendChild(el("span", null, n));
      var x = el("button", null, "×");
      x.type = "button";
      x.setAttribute("aria-label", fill(U.removeAria, { name: n }));
      x.addEventListener("click", function () { toggleSave(n); });
      chip.appendChild(x);
      savedList.appendChild(chip);
    });
  }

  function run() {
    lastResults = generate(readOpts());
    render(lastResults);
  }

  genBtn.addEventListener("click", run);
  copyAllBtn.addEventListener("click", function () {
    if (!lastResults.length) { toast(U.generateFirst); return; }
    copy(lastResults.map(formatFull).join("\n\n"), fill(U.copiedAll, { n: lastResults.length }));
  });
  clearSavedBtn.addEventListener("click", function () {
    saved = [];
    persist(saved);
    renderSaved();
    toast(U.clearedToast);
  });

  renderSaved();
  run();
})();
