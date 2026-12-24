/* Exercises wc-ui.js against a DOM stub for every page configuration. */
const fs = require("fs");
const path = require("path");
const { makeDoc } = require("./domstub.js");

const ROOT = path.resolve(__dirname, "..");
const dataSrc = fs.readFileSync(path.join(ROOT, "assets/wc-data.js"), "utf8");
const engineSrc = fs.readFileSync(path.join(ROOT, "assets/wc-engine.js"), "utf8");
const uiSrc = fs.readFileSync(path.join(ROOT, "assets/wc-ui.js"), "utf8");

const PAGES = [
  ["home", { "data-wc": "", "data-rank": "any", "data-count": "6" }],
  ["hub", { "data-wc": "", "data-rank": "any", "data-count": "6" }],
  ["random", { "data-wc": "", "data-rank": "any", "data-count": "10" }],
  ["leader", { "data-wc": "", "data-rank": "leader", "data-lock-rank": "true", "data-count": "6", "data-hide": "lockSuffix" }],
  ["apprentice", { "data-wc": "", "data-rank": "apprentice", "data-lock-rank": "true", "data-count": "6", "data-hide": "lockSuffix" }],
  ["kit", { "data-wc": "", "data-rank": "kit", "data-lock-rank": "true", "data-count": "6", "data-hide": "lockSuffix" }],
  ["male", { "data-wc": "", "data-rank": "any", "data-gender": "tom", "data-lock-gender": "true", "data-count": "6", "data-hide": "gender" }],
  ["female", { "data-wc": "", "data-rank": "any", "data-gender": "shecat", "data-lock-gender": "true", "data-count": "6", "data-hide": "gender" }],
  ["evil", { "data-wc": "", "data-rank": "any", "data-tone": "dark", "data-lock-tone": "true", "data-count": "6", "data-hide": "tone", "data-skip-ranks": "kittypet,queen" }],
  ["wcue", { "data-wc": "", "data-rank": "any", "data-count": "10", "data-maxlen": "15" }],
  ["meanings", { "data-wc": "", "data-rank": "any", "data-count": "6", "data-prefix-table": "true", "data-suffix-table": "true" }],
  ["checker", { "data-wc": "", "data-rank": "any", "data-count": "3", "data-checker": "true" }],
  ["prefixlist", { "data-wc": "", "data-rank": "any", "data-count": "3", "data-prefix-table": "true" }],
  ["suffixlist", { "data-wc": "", "data-rank": "any", "data-count": "3", "data-suffix-table": "true" }]
];

function collect(node, out) {
  out = out || [];
  out.push(node);
  (node.children || []).forEach(function (c) { collect(c, out); });
  return out;
}

function textOf(node) {
  const all = collect(node);
  return all.map(function (n) { return (n._text || "") + (n._html || ""); }).join(" ");
}

let failures = 0;

PAGES.forEach(function (cfg) {
  const label = cfg[0];
  const env = makeDoc(cfg[1]);
  global.window = env.win;
  global.document = env.doc;
  global.localStorage = env.win.localStorage;
  global.navigator = env.win.navigator;

  // fresh module instances each run
  delete require.cache[require.resolve(path.join(ROOT, "assets/wc-data.js"))];
  const vm = require("vm");
  const ctx = { window: env.win, document: env.doc, localStorage: env.win.localStorage, navigator: env.win.navigator, console: console,
    setTimeout: setTimeout, clearTimeout: clearTimeout, setInterval: setInterval, clearInterval: clearInterval };
  ctx.window.window = ctx.window;
  vm.createContext(ctx);
  vm.runInContext(dataSrc, ctx);
  vm.runInContext(engineSrc, ctx);
  try {
    vm.runInContext(uiSrc, ctx);
  } catch (e) {
    console.log("FAIL " + label + " ui threw: " + e.message);
    failures++;
    return;
  }

  const nodes = collect(env.root);
  const cards = nodes.filter(function (n) { return n.className === "wc-card"; });
  const names = cards.map(function (c) {
    const n = collect(c).find(function (x) { return x.className === "wc-name"; });
    return n ? n._text : "";
  });

  const problems = [];
  if (!cards.length) { problems.push("no result cards rendered"); }
  if (names.some(function (n) { return !n; })) { problems.push("a card has no name"); }

  // rank lock must hold
  const lockRank = cfg[1]["data-lock-rank"] === "true" ? cfg[1]["data-rank"] : null;
  if (lockRank) {
    const tags = [];
    cards.forEach(function (c) {
      collect(c).forEach(function (n) { if (n.className === "wc-tag rank") { tags.push(n._text); } });
    });
    const expect = { leader: "Leader", apprentice: "Apprentice", kit: "Kit" }[lockRank];
    if (tags.some(function (t) { return t !== expect; })) { problems.push("rank lock broken: " + tags.join(",")); }
  }
  // gender lock
  const lockGender = cfg[1]["data-lock-gender"] === "true" ? cfg[1]["data-gender"] : null;
  if (lockGender) {
    const gtags = [];
    cards.forEach(function (c) {
      collect(c).forEach(function (n) { if (n.className === "wc-tag gender") { gtags.push(n._text); } });
    });
    const expect = lockGender === "tom" ? "tom" : "she-cat";
    if (gtags.some(function (t) { return t !== expect; })) { problems.push("gender lock broken: " + gtags.join(",")); }
  }
  // maxlen
  if (cfg[1]["data-maxlen"]) {
    const cap = parseInt(cfg[1]["data-maxlen"], 10);
    const over = names.filter(function (n) { return n.length > cap; });
    if (over.length) { problems.push("length cap broken: " + over.join(",")); }
  }
  // hidden controls must not exist
  (cfg[1]["data-hide"] || "").split(",").filter(Boolean).forEach(function (key) {
    if (env.doc.getElementById("wc-" + key)) { problems.push("hidden control rendered: " + key); }
  });
  // checker present
  if (cfg[1]["data-checker"] === "true") {
    const input = env.doc.getElementById("wc-check-input");
    const out = env.doc.getElementById("wc-check-result");
    if (!input || !out) { problems.push("checker controls missing"); }
    else {
      input.value = "Moonstar";
      const btn = collect(env.root).find(function (n) { return n.tagName === "BUTTON" && n._text === "Check name"; });
      if (!btn) { problems.push("check button missing"); }
      else {
        btn.fire("click");
        const verdict = textOf(out);
        if (verdict.indexOf("Moonstar") < 0) { problems.push("checker produced no verdict"); }
        if (verdict.toLowerCase().indexOf("prefix") < 0) { problems.push("checker did not flag the banned prefix"); }
      }
    }
  }
  // tables
  if (cfg[1]["data-prefix-table"] === "true" || cfg[1]["data-suffix-table"] === "true") {
    const rows = nodes.filter(function (n) { return n.tagName === "TR"; });
    if (rows.length < 50) { problems.push("reference table too small: " + rows.length + " rows"); }
  }
  // generate button must re-roll
  const genBtn = env.doc.getElementById("wc-generate");
  if (!genBtn) { problems.push("generate button missing"); }
  else {
    const before = names.join("|");
    let changed = false;
    for (let i = 0; i < 5 && !changed; i++) {
      genBtn.fire("click");
      const after = collect(env.root).filter(function (n) { return n.className === "wc-name"; }).map(function (n) { return n._text; }).join("|");
      if (after !== before) { changed = true; }
    }
    if (!changed) { problems.push("generate button did not change results"); }
  }
  // save button must persist
  const saveBtn = collect(env.root).find(function (n) { return n.tagName === "BUTTON" && n._text === "Save"; });
  if (!saveBtn) { problems.push("save button missing"); }
  else {
    saveBtn.fire("click");
    const stored = JSON.parse(env.store["wc-saved"] || "[]");
    if (!stored.length) { problems.push("save did not persist"); }
  }

  if (problems.length) {
    failures++;
    console.log("FAIL " + label + ": " + problems.join(" | "));
  } else {
    console.log("ok   " + label.padEnd(12) + " cards=" + String(cards.length).padEnd(3) + " e.g. " + names.slice(0, 3).join(", "));
  }
});

console.log(failures ? "\n" + failures + " page(s) failed" : "\nall pages passed");
process.exit(failures ? 1 : 0);
