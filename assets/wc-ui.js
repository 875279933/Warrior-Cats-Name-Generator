/* Shared UI for every Warrior Cats generator page.
   One script builds the filter form, the result cards, the saved list and the
   optional name checker, driven by data- attributes on the root element. */
(function () {
  "use strict";
  var WC = window.WC;
  if (!WC) { return; }

  var root = document.querySelector("[data-wc]");
  if (!root) { return; }

  var cfg = {
    rank: root.getAttribute("data-rank") || "any",
    clan: root.getAttribute("data-clan") || "Any",
    gender: root.getAttribute("data-gender") || "any",
    coat: root.getAttribute("data-coat") || "any",
    tone: root.getAttribute("data-tone") || "any",
    count: parseInt(root.getAttribute("data-count"), 10) || 6,
    maxLen: parseInt(root.getAttribute("data-maxlen"), 10) || 0,
    lockRank: root.getAttribute("data-lock-rank") === "true",
    lockClan: root.getAttribute("data-lock-clan") === "true",
    lockGender: root.getAttribute("data-lock-gender") === "true",
    lockTone: root.getAttribute("data-lock-tone") === "true",
    hide: (root.getAttribute("data-hide") || "").split(",").filter(Boolean),
    skipRanks: (root.getAttribute("data-skip-ranks") || "").split(",").filter(Boolean),
    checker: root.getAttribute("data-checker") === "true",
    prefixTable: root.getAttribute("data-prefix-table") === "true",
    suffixTable: root.getAttribute("data-suffix-table") === "true",
    storeKey: root.getAttribute("data-store") || "wc-saved"
  };

  var RANK_LABELS = {
    any: "Any rank", warrior: "Warrior", medicine: "Medicine cat", apprentice: "Apprentice",
    kit: "Kit", leader: "Leader", queen: "Queen", elder: "Elder", loner: "Loner / rogue", kittypet: "Kittypet"
  };
  var COATS = [["any", "Any coat"], ["ginger", "Ginger"], ["black", "Black"], ["white", "White"],
    ["grey", "Grey"], ["brown", "Brown"], ["cream", "Cream"], ["gold", "Golden"], ["blue", "Blue-grey"], ["silver", "Silver"]];
  var TONES = [["any", "Any mood"], ["light", "Bright and gentle"], ["dark", "Dark and fierce"]];

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) { n.className = cls; }
    if (text !== undefined && text !== null) { n.textContent = text; }
    return n;
  }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]; }); }

  /* ---------- toast ---------- */
  var toastEl = el("div", "wc-toast");
  toastEl.setAttribute("role", "status");
  toastEl.setAttribute("aria-live", "polite");
  document.body.appendChild(toastEl);
  var toastTimer = null;
  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove("show"); }, 1900);
  }

  /* ---------- clipboard ---------- */
  function copy(text, label) {
    function done() { toast(label || "Copied"); }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done, function () { legacy(); });
      return;
    }
    legacy();
    function legacy() {
      var ta = el("textarea");
      ta.value = text;
      ta.style.position = "fixed";
      ta.style.left = "-9999px";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { toast("Press Ctrl+C to copy"); }
      document.body.removeChild(ta);
    }
  }

  /* ---------- saved names ---------- */
  function loadSaved() {
    try { return JSON.parse(localStorage.getItem(cfg.storeKey) || "[]"); } catch (e) { return []; }
  }
  function persist(list) {
    try { localStorage.setItem(cfg.storeKey, JSON.stringify(list)); } catch (e) { /* private mode */ }
  }
  var saved = loadSaved();

  /* ---------- form ---------- */
  var form = el("div", "wc-form");
  var grid = el("div", "wc-form-grid");
  form.appendChild(grid);
  var controls = {};

  function addSelect(key, label, options, value, locked, hint) {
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
      if (o[0] === value) { opt.selected = true; }
      sel.appendChild(opt);
    });
    sel.value = value;
    if (locked) { sel.disabled = true; }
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

  var rankOptions = [["any", RANK_LABELS.any]].concat(WC.RANKS.map(function (r) { return [r, RANK_LABELS[r] || r]; }));
  addSelect("rank", "Rank", rankOptions, cfg.rank, cfg.lockRank,
    cfg.lockRank ? "This page always generates " + (RANK_LABELS[cfg.rank] || cfg.rank).toLowerCase() + " names." : "Kits get -kit, apprentices -paw, leaders -star.");
  addSelect("clan", "Clan", [["Any", "Any clan"]].concat(WC.CLANS.map(function (c) { return [c, c]; })), cfg.clan, cfg.lockClan);
  addSelect("gender", "Gender", [["any", "Any"], ["tom", "Tom"], ["shecat", "She-cat"]], cfg.gender, cfg.lockGender);
  addSelect("coat", "Coat colour", COATS, cfg.coat, false, "Matches the prefix to a pelt colour.");
  addSelect("tone", "Mood", TONES, cfg.tone, cfg.lockTone);
  addSelect("count", "How many", [["1", "1 name"], ["3", "3 names"], ["6", "6 names"], ["10", "10 names"], ["20", "20 names"]], String(cfg.count), false);
  if (cfg.maxLen) {
    addText("maxlen", "Maximum length", String(cfg.maxLen), "Names are capped at " + cfg.maxLen + " characters.");
    controls.maxlen.value = String(cfg.maxLen);
  }
  addText("avoid", "Avoid a word", "e.g. claw", "Leave out any name containing this.");
  addText("lockPrefix", "Fix the prefix", "e.g. Bramble", "Optional: keep one prefix for every name.");
  addText("lockSuffix", "Fix the suffix", "e.g. heart", "Optional: keep one suffix for every name.");

  var actions = el("div", "wc-actions");
  var genBtn = el("button", "wc-btn", "Generate names");
  genBtn.type = "button";
  genBtn.id = "wc-generate";
  var copyAllBtn = el("button", "wc-btn ghost", "Copy all");
  copyAllBtn.type = "button";
  var clearSavedBtn = el("button", "wc-btn ghost", "Clear saved");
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
  var savedHead = el("h3", null, "Saved names");
  var savedList = el("div", "wc-saved-list");
  savedBox.appendChild(savedHead);
  savedBox.appendChild(savedList);

  root.appendChild(form);
  root.appendChild(results);
  root.appendChild(savedBox);

  /* ---------- rendering ---------- */
  var lastResults = [];

  function readOpts() {
    var o = {
      rank: controls.rank ? controls.rank.value : cfg.rank,
      clan: controls.clan ? controls.clan.value : cfg.clan,
      gender: controls.gender ? controls.gender.value : cfg.gender,
      coat: controls.coat ? controls.coat.value : cfg.coat,
      tone: controls.tone ? controls.tone.value : cfg.tone,
      count: controls.count ? parseInt(controls.count.value, 10) : cfg.count,
      maxLen: controls.maxlen ? (parseInt(controls.maxlen.value, 10) || 0) : cfg.maxLen,
      avoid: controls.avoid ? controls.avoid.value.trim() : "",
      lockPrefix: controls.lockPrefix ? controls.lockPrefix.value.trim() : "",
      lockSuffix: controls.lockSuffix ? controls.lockSuffix.value.trim() : "",
      skipRanks: cfg.skipRanks
    };
    if (cfg.lockRank) { o.rank = cfg.rank; }
    if (cfg.lockClan) { o.clan = cfg.clan; }
    if (cfg.lockGender) { o.gender = cfg.gender; }
    if (cfg.lockTone) { o.tone = cfg.tone; }
    return o;
  }

  function card(r) {
    var c = el("div", "wc-card");
    var top = el("div", "wc-card-top");
    top.appendChild(el("span", "wc-tag rank", r.rankLabel));
    if (r.clan) { top.appendChild(el("span", "wc-tag clan", r.clan)); }
    top.appendChild(el("span", "wc-tag gender", r.gender));
    c.appendChild(top);
    c.appendChild(el("div", "wc-name", r.name));

    var meaning = el("div", "wc-meaning");
    if (r.suffix) {
      meaning.innerHTML = "<b>" + esc(r.prefix) + "</b> - " + esc(r.prefixMeaning) + "<br><b>-" + esc(r.suffix) +
        "</b> - " + esc(r.suffixMeaning);
    } else {
      meaning.textContent = r.prefixMeaning;
    }
    c.appendChild(meaning);

    if (r.lifecycle) {
      var life = el("div", "wc-life");
      life.appendChild(el("span", null, r.lifecycle.kit));
      life.appendChild(el("span", null, r.lifecycle.apprentice));
      life.appendChild(el("span", null, r.lifecycle.warrior));
      life.appendChild(el("span", null, r.lifecycle.leader));
      c.appendChild(life);
    }

    var acts = el("div", "wc-card-actions");
    var b1 = el("button", "wc-mini", "Copy name");
    b1.type = "button";
    b1.addEventListener("click", function () { copy(r.name, "Copied " + r.name); });
    var b2 = el("button", "wc-mini", "Copy profile");
    b2.type = "button";
    b2.addEventListener("click", function () { copy(WC.formatFull(r), "Copied profile"); });
    var b3 = el("button", "wc-mini", isSaved(r.name) ? "Saved" : "Save");
    b3.type = "button";
    if (isSaved(r.name)) { b3.classList.add("saved"); }
    b3.addEventListener("click", function () {
      toggleSave(r.name);
      b3.textContent = isSaved(r.name) ? "Saved" : "Save";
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
      results.appendChild(el("div", "wc-empty", "No names matched those filters. Try widening the clan, coat or length."));
      countNote.textContent = "";
      return;
    }
    list.forEach(function (r) { results.appendChild(card(r)); });
    countNote.textContent = list.length + (list.length === 1 ? " name" : " names") + " generated";
  }

  function isSaved(n) { return saved.indexOf(n) > -1; }
  function toggleSave(n) {
    var i = saved.indexOf(n);
    if (i > -1) { saved.splice(i, 1); toast("Removed " + n); }
    else { saved.push(n); toast("Saved " + n); }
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
      x.setAttribute("aria-label", "Remove " + n);
      x.addEventListener("click", function () { toggleSave(n); });
      chip.appendChild(x);
      savedList.appendChild(chip);
    });
  }

  function run() {
    lastResults = WC.generate(readOpts());
    render(lastResults);
  }

  genBtn.addEventListener("click", run);
  copyAllBtn.addEventListener("click", function () {
    if (!lastResults.length) { toast("Generate first"); return; }
    copy(lastResults.map(WC.formatFull).join("\n\n"), "Copied " + lastResults.length + " profiles");
  });
  clearSavedBtn.addEventListener("click", function () {
    saved = [];
    persist(saved);
    renderSaved();
    toast("Saved names cleared");
  });

  /* ---------- name checker ---------- */
  if (cfg.checker) {
    var box = el("div", "wc-checker");
    box.appendChild(el("h2", null, "Check a name you already have"));
    var row = el("div", "wc-check-row");
    var input = el("input");
    input.type = "text";
    input.id = "wc-check-input";
    input.placeholder = "Type a name, e.g. Brambleheart";
    input.setAttribute("aria-label", "Name to check");
    var btn = el("button", "wc-btn", "Check name");
    btn.type = "button";
    var out = el("div");
    out.id = "wc-check-result";
    out.setAttribute("aria-live", "polite");
    row.appendChild(input);
    row.appendChild(btn);
    box.appendChild(row);
    box.appendChild(out);
    root.insertBefore(box, results);

    function doCheck() {
      var v = input.value.trim();
      if (!v) { toast("Type a name first"); return; }
      var res = WC.check(v);
      out.innerHTML = "";
      var vbox = el("div", "wc-verdict " + (res.valid ? "ok" : "bad"));
      vbox.appendChild(el("strong", null, res.valid ? res.name + " follows the naming rules" : res.name + " has a problem"));
      var ul = el("ul");
      res.issues.forEach(function (t) { ul.appendChild(el("li", null, t)); });
      res.ok.forEach(function (t) { ul.appendChild(el("li", null, t)); });
      vbox.appendChild(ul);
      out.appendChild(vbox);
    }
    btn.addEventListener("click", doCheck);
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") { doCheck(); } });
  }

  /* ---------- reference tables ---------- */
  function buildTable(kind) {
    var wrap = el("div", "wc-table-wrap");
    var bar = el("div", "wc-filter-bar");
    var search = el("input");
    search.type = "search";
    search.placeholder = "Filter by word or meaning";
    search.setAttribute("aria-label", "Filter the list");
    var clanSel = el("select");
    clanSel.setAttribute("aria-label", "Filter by clan");
    [["Any", "All clans"]].concat(WC.CLANS.map(function (c) { return [c, c]; })).forEach(function (o) {
      var opt = el("option", null, o[1]);
      opt.value = o[0];
      clanSel.appendChild(opt);
    });
    clanSel.value = "Any";
    var note = el("span", "wc-count");
    bar.appendChild(search);
    bar.appendChild(clanSel);
    bar.appendChild(note);

    var table = el("table", "wc-table");
    var thead = el("thead");
    var hr = el("tr");
    var cols = kind === "prefix" ? ["Prefix", "Meaning", "Clan", "Coat"] : ["Suffix", "Meaning", "Used for"];
    cols.forEach(function (h) { hr.appendChild(el("th", null, h)); });
    thead.appendChild(hr);
    table.appendChild(thead);
    var tbody = el("tbody");
    table.appendChild(tbody);
    wrap.appendChild(bar);
    wrap.appendChild(table);

    var rows = kind === "prefix"
      ? WC.PREFIXES.map(function (x) { return { w: x.p, m: x.m, c: x.c === "*" ? "Any" : x.c, k: x.k || "any" }; })
      : WC.SUFFIXES.map(function (x) {
          var used = [];
          if (x.r.indexOf("w") > -1) { used.push("warriors"); }
          if (x.r.indexOf("m") > -1) { used.push("medicine cats"); }
          if (x.r.indexOf("q") > -1) { used.push("queens"); }
          if (x.r.indexOf("e") > -1) { used.push("elders"); }
          return { w: "-" + x.s, m: x.m, used: used.join(", ") };
        });

    function draw() {
      var q = search.value.trim().toLowerCase();
      var clan = clanSel.value;
      tbody.innerHTML = "";
      var shown = 0;
      rows.forEach(function (r) {
        if (q && (r.w.toLowerCase().indexOf(q) < 0 && r.m.toLowerCase().indexOf(q) < 0)) { return; }
        if (kind === "prefix" && clan !== "Any" && r.c !== clan && r.c !== "Any") { return; }
        shown++;
        var tr = el("tr");
        var td1 = el("td");
        td1.appendChild(el("b", null, r.w));
        tr.appendChild(td1);
        tr.appendChild(el("td", null, r.m));
        tr.appendChild(el("td", null, kind === "prefix" ? r.c : r.used));
        if (kind === "prefix") { tr.appendChild(el("td", null, r.k === "any" ? "-" : r.k)); }
        tbody.appendChild(tr);
      });
      note.textContent = shown + " of " + rows.length + " shown";
    }
    search.addEventListener("input", draw);
    clanSel.addEventListener("change", draw);
    draw();
    return wrap;
  }

  if (cfg.prefixTable) {
    var ph = el("div", "wc-form");
    ph.appendChild(el("h2", null, "Every prefix in the generator"));
    ph.appendChild(buildTable("prefix"));
    root.appendChild(ph);
  }
  if (cfg.suffixTable) {
    var sh = el("div", "wc-form");
    sh.appendChild(el("h2", null, "Every suffix in the generator"));
    sh.appendChild(buildTable("suffix"));
    root.appendChild(sh);
  }

  renderSaved();
  run();
})();
