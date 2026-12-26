/* Warrior Cats naming engine.
   Rules enforced (from the books and the fandom's roleplay conventions):
   - kits end in -kit, apprentices in -paw, leaders in -star, always
   - medicine cats never receive battle suffixes (-claw, -fang, -strike ...)
   - prefixes are things a cat could know: plants, weather, terrain, prey, pelt colour
   - moon / star / spirit are never used as prefixes
   - a prefix and a suffix may not both be body parts (no Tailheart)
   - generated names are checked against a canon denylist so results are original
*/
(function (root) {
  "use strict";
  var D = root.WC_DATA;
  if (!D) { throw new Error("WC_DATA missing - load assets/wc-data.js first"); }

  var CLANS = ["ThunderClan", "RiverClan", "ShadowClan", "WindClan", "SkyClan"];
  var CLAN_CODE = { T: "ThunderClan", R: "RiverClan", S: "ShadowClan", W: "WindClan", K: "SkyClan" };
  var RANK_ORDER = ["warrior", "medicine", "apprentice", "kit", "leader", "queen", "elder", "loner", "kittypet"];

  /* words that would turn a name into a human place or object */
  var HUMAN_COMBO = ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "chester", "ham", "ton"];


  /* ---------- helpers ---------- */
  function pick(a) { return a[Math.floor(Math.random() * a.length)]; }
  function cap(s) { return s ? s.charAt(0).toUpperCase() + s.slice(1) : s; }
  function lower(s) { return String(s || "").toLowerCase(); }

  /* de-duplicate prefixes that were listed twice for the same clan */
  var PREFIXES = (function () {
    var seen = {}, out = [];
    D.prefixes.forEach(function (x) {
      var k = lower(x.p) + "|" + x.c;
      if (seen[k]) { return; }
      seen[k] = 1;
      out.push({ p: cap(x.p), m: x.m, c: x.c === "*" ? "*" : (CLAN_CODE[x.c] || x.c), g: x.g || "A", k: x.k || "", t: x.t || "" });
    });
    return out;
  })();

  var SUFFIXES = D.suffixes.map(function (x) {
    return { s: lower(x.s), m: x.m, r: (x.r || "").split(",") };
  });

  var CANON = {};
  (D.canon || []).forEach(function (n) { CANON[lower(n)] = 1; });

  var BODY = {};
  D.bodyParts.forEach(function (b) { BODY[lower(b)] = 1; });

  function suffixPool(code) {
    var out = SUFFIXES.filter(function (x) { return x.r.indexOf(code) > -1; });
    var seen = {}, uniq = [];
    out.forEach(function (x) { if (!seen[x.s]) { seen[x.s] = 1; uniq.push(x); } });
    return uniq;
  }
  var POOLS = { w: suffixPool("w"), m: suffixPool("m"), q: suffixPool("q"), e: suffixPool("e"), d: suffixPool("d") };

  /* ---------- filters ---------- */
  function prefixPool(o) {
    var list = PREFIXES.filter(function (x) {
      if (o.clan && o.clan !== "Any" && x.c !== o.clan && x.c !== "*") { return false; }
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
      var locked = list.filter(function (x) { return lower(x.p) === lower(o.lockPrefix); });
      if (locked.length) { return locked; }
      return [{ p: cap(o.lockPrefix), m: "your chosen prefix", c: o.clan && o.clan !== "Any" ? o.clan : "*", g: "A", k: "", t: "" }];
    }
    return list.length ? list : PREFIXES;
  }

  function suffixFor(rank, o) {
    if (rank === "kit" || rank === "apprentice" || rank === "leader") {
      return { s: D.ranks[rank].suffix[0], m: rankNote(rank) };
    }
    var pool = POOLS[D.ranks[rank].pool] || POOLS.w;
    if (o.tone === "dark") {
      var dark = pool.filter(function (x) { return x.r.indexOf("d") > -1; });
      if (dark.length >= 4) { pool = dark; }
    }
    if (o.lockSuffix) {
      var s = lower(o.lockSuffix);
      var hit = SUFFIXES.filter(function (x) { return x.s === s; })[0];
      return hit || { s: s, m: "your chosen suffix", r: "" };
    }
    return pick(pool);
  }

  function rankNote(rank) {
    if (rank === "kit") { return "the suffix every kit carries"; }
    if (rank === "apprentice") { return "the suffix every apprentice carries"; }
    if (rank === "leader") { return "the suffix given at the nine-life ceremony"; }
    return "";
  }

  /* combinations that read as a different word once the two halves are joined */
  var AWKWARD = {
    fir: ["star", "step", "strike", "stripe", "storm", "stream", "stone", "ear", "eye"],
    grey: ["ear", "eye", "ember"],
    gray: ["ear", "eye", "ember"],
    dove: ["rest", "rain", "rock", "root", "ripple"],
    stone: ["step", "stone"],
    tide: ["wing", "whisker", "wave", "whisper"],
    one: ["star"],
    half: ["star", "moon"],
    quick: ["step"],
    long: ["star"],
    short: ["star"],
    tall: ["star"],
    little: ["star"],
    bone: ["step", "stone"],
    pine: ["step"],
    hare: ["step"],
    mire: ["step"],
    fire: ["step"],
    shade: ["wing", "whisker", "wave", "whisper"],
    shadow: ["nose", "nest", "night"],
    flame: ["nose", "nest", "night"],
    black: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    white: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    green: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    red: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    blue: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    silver: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    golden: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    yellow: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"],
    brown: ["pool", "stone", "brook", "stream", "ridge", "peak", "field", "wood", "ford", "bridge", "market", "street", "road", "park", "bay", "port", "haven", "bury", "ton"]
  };

  /* ---------- validity ---------- */
  function problems(prefix, suffix) {
    var out = [];
    var p = lower(prefix), s = lower(suffix);
    if (!p || !s) { out.push("empty"); }
    if (p === s) { out.push("prefix and suffix are the same word"); }
    if (BODY[p] && BODY[s]) { out.push("prefix and suffix are both body parts"); }
    if (p === "moon" || p === "star" || p === "spirit") { out.push("moon, star and spirit are not used as prefixes"); }
    if (/([a-z])\1\1/.test(p + s)) { out.push("three identical letters in a row"); }
    if (AWKWARD[p] && AWKWARD[p].indexOf(s) > -1) { out.push("the two halves read as a different word"); }
    return out;
  }

  function isCanon(name) { return !!CANON[lower(name)]; }

  /* ---------- generation ---------- */
  /* When the rank is left open, optionally leave some ranks out of the random pool.
     Used by pages whose topic does not fit those ranks (for example a villain page
     should not roll a Twoleg pet name). Clan ranks are weighted so that an open roll
     is mostly Clan cats, with loners and kittypets as the occasional outlier. */
  var RANK_WEIGHT = {
    warrior: 10, medicine: 4, apprentice: 5, kit: 4, leader: 4,
    queen: 3, elder: 3, loner: 2, kittypet: 1
  };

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

  function genderFor(prefix, o) {
    if (o.gender === "tom") { return "tom"; }
    if (o.gender === "shecat") { return "she-cat"; }
    if (prefix.g === "F") { return "she-cat"; }
    if (prefix.g === "M") { return "tom"; }
    return Math.random() < 0.5 ? "tom" : "she-cat";
  }

  function peltFor(prefix, o) {
    var map = {
      ginger: "ginger", black: "black", white: "white", grey: "grey", brown: "brown",
      cream: "cream", gold: "golden", blue: "blue-grey", silver: "silver", green: "moss-green"
    };
    if (o.coat && o.coat !== "any" && map[o.coat]) { return map[o.coat]; }
    if (prefix.k && map[prefix.k]) { return map[prefix.k]; }
    return pick(["ginger", "black", "white", "grey", "brown", "cream", "golden", "blue-grey", "silver"]);
  }

  function lifecycle(prefix, warriorSuffix) {
    return {
      kit: prefix + "kit",
      apprentice: prefix + "paw",
      warrior: prefix + warriorSuffix,
      leader: prefix + "star"
    };
  }

  function buildOne(o) {
    var rank = o.rank && o.rank !== "any" ? o.rank : pickRank(o);
    var rankDef = D.ranks[rank];
    if (!rankDef) { rank = "warrior"; rankDef = D.ranks.warrior; }

    if (rankDef.single) {
      var pool = D[rankDef.single];
      var entry = pick(pool);
      var nm = cap(entry[0]);
      return {
        name: nm,
        prefix: nm,
        suffix: "",
        prefixMeaning: entry[1],
        suffixMeaning: "",
        rank: rank,
        rankLabel: rankDef.label,
        clan: rank === "loner" ? "Loner" : "Kittypet",
        gender: o.gender === "tom" ? "tom" : (o.gender === "shecat" ? "she-cat" : (Math.random() < 0.5 ? "tom" : "she-cat")),
        pelt: peltFor({ k: "" }, o),
        meaning: entry[1],
        lifecycle: null,
        note: rankDef.note,
        canon: isCanon(nm)
      };
    }

    var pre = pick(prefixPool(o));
    var suf = suffixFor(rank, o);
    var name = pre.p + suf.s;

    return {
      name: name,
      prefix: pre.p,
      suffix: suf.s,
      prefixMeaning: pre.m,
      suffixMeaning: suf.m,
      rank: rank,
      rankLabel: rankDef.label,
      clan: pre.c === "*" ? (o.clan && o.clan !== "Any" ? o.clan : pick(CLANS)) : pre.c,
      gender: genderFor(pre, o),
      pelt: peltFor(pre, o),
      meaning: pre.m + " + " + suf.m,
      lifecycle: lifecycle(pre.p, rank === "warrior" ? suf.s : pick(POOLS.w).s),
      note: rankDef.note,
      canon: isCanon(name)
    };
  }

  function generate(opts) {
    var o = opts || {};
    var count = Math.max(1, Math.min(50, parseInt(o.count, 10) || 6));
    var maxLen = o.maxLen ? parseInt(o.maxLen, 10) : 0;
    var avoid = lower(o.avoid || "");
    var out = [], used = {}, guard = 0;

    while (out.length < count && guard < count * 60) {
      guard++;
      var r = buildOne(o);
      var key = lower(r.name);
      if (used[key]) { continue; }
      if (o.excludeCanon !== false && r.canon) { continue; }
      if (avoid && key.indexOf(avoid) > -1) { continue; }
      if (maxLen && r.name.length > maxLen) { continue; }
      if (r.suffix && problems(r.prefix, r.suffix).length) { continue; }
      used[key] = 1;
      out.push(r);
    }
    /* if the filters were so tight that nothing came back, relax the canon rule
       rather than showing an empty result area */
    if (!out.length) {
      var relaxed = {};
      for (var k in o) { if (Object.prototype.hasOwnProperty.call(o, k)) { relaxed[k] = o[k]; } }
      relaxed.excludeCanon = false;
      relaxed.maxLen = 0;
      relaxed.avoid = "";
      return generate(relaxed);
    }
    return out;
  }

  /* ---------- name checker ---------- */
  var FIXED = { kit: "kit", paw: "apprentice", star: "leader" };

  function splitName(name) {
    var n = cap(String(name || "").trim());
    var low = lower(n);
    var pHit = null, sHit = null, fixed = "";
    PREFIXES.forEach(function (x) { if (!pHit && low.indexOf(lower(x.p)) === 0) { pHit = x; } });
    ["kit", "paw", "star"].forEach(function (s) {
      if (!fixed && low.length > s.length && low.slice(-s.length) === s) { fixed = s; }
    });
    if (fixed) {
      return {
        name: n, prefix: cap(low.slice(0, low.length - fixed.length)), suffix: fixed,
        prefixMeaning: pHit && lower(pHit.p) === low.slice(0, low.length - fixed.length) ? pHit.m : "",
        suffixMeaning: rankNote(FIXED[fixed]), fixed: fixed
      };
    }
    SUFFIXES.forEach(function (x) { if (!sHit && low.length > x.s.length && low.slice(-x.s.length) === x.s) { sHit = x; } });
    if (!pHit || !sHit) {
      return { name: n, prefix: "", suffix: "", prefixMeaning: "", suffixMeaning: "", single: true };
    }
    return { name: n, prefix: pHit.p, suffix: sHit.s, prefixMeaning: pHit.m, suffixMeaning: sHit.m, fixed: "" };
  }

  function check(name) {
    var parts = splitName(name);
    var issues = [], ok = [];
    var low = lower(parts.name);

    if (parts.single) {
      if (isCanon(parts.name)) {
        issues.push(parts.name + " is an existing character from the books, so it would make your cat a copy rather than an original.");
      } else {
        ok.push(parts.name + " reads as a single-word name, which suits a loner, rogue or kittypet.");
      }
      var petWords = ["sock", "socks", "boot", "zip", "bell"];
      petWords.forEach(function (w) { if (low === w) { ok.push("A Twoleg-style name like this fits a kittypet rather than a Clan cat."); } });
      return { name: parts.name, parts: parts, issues: issues, ok: ok, valid: issues.length === 0 };
    }

    if (parts.suffix === "kit") {
      ok.push("-kit is correct, but only for a kit under six moons old.");
    } else if (parts.suffix === "paw") {
      ok.push("-paw is correct, but only for an apprentice.");
    } else if (parts.suffix === "star") {
      ok.push("-star is correct for a clan leader.");
    }
    if (parts.prefix && BODY[lower(parts.prefix)] && parts.suffix && BODY[parts.suffix]) {
      issues.push("Prefix and suffix are both body parts, which the books avoid (for example Tailheart).");
    }
    if (parts.prefix && /^(moon|star|spirit)$/i.test(parts.prefix)) {
      issues.push("Moon, Star and Spirit are not used as prefixes in the books or in most roleplay groups.");
    }
    if (isCanon(parts.name)) {
      issues.push(parts.name + " is an existing character from the books. Using it makes your cat a copy rather than an original.");
    } else {
      ok.push(parts.name + " does not match a known book character in our list.");
    }
    if (parts.prefixMeaning && parts.suffixMeaning) {
      ok.push("Prefix " + parts.prefix + " (" + parts.prefixMeaning + ") + suffix -" + parts.suffix + " (" + parts.suffixMeaning + ").");
    }
    var humanWords = ["hammer", "steel", "iron", "glass", "plastic", "gun", "bullet", "rocket", "engine", "wheel", "clock", "phone", "money", "shoe", "brick", "concrete", "metal", "nylon", "zip", "computer", "radio"];
    humanWords.forEach(function (w) { if (low.indexOf(w) > -1) { issues.push("\"" + w + "\" is a human-made word. Clan cats only use things they could meet in the wild."); } });
    return { name: parts.name, parts: parts, issues: issues, ok: ok, valid: issues.length === 0 };
  }

  /* ---------- litter: siblings that share one naming theme ---------- */
  /* Each theme lists prefixes that already exist in the pool, so a litter is
     always a set of valid kit names drawn from one corner of the natural world
     (trees, frost, birds, embers ...), the way littermates are named in the books. */
  var THEMES = [
    { t: "woodland plants", p: ["Fern", "Bramble", "Thistle", "Nettle", "Ivy", "Moss", "Sorrel"] },
    { t: "trees of the forest", p: ["Oak", "Birch", "Pine", "Cedar", "Maple", "Willow", "Hazel"] },
    { t: "frost and snow", p: ["Frost", "Snow", "Ice", "Hail", "Mist", "Dew"] },
    { t: "fire and embers", p: ["Fire", "Ember", "Flame", "Blaze", "Spark", "Cinder"] },
    { t: "rivers and reeds", p: ["Reed", "Rush", "Sedge", "Ripple", "Brook", "Stream"] },
    { t: "birds of the air", p: ["Robin", "Wren", "Jay", "Finch", "Sparrow", "Raven"] },
    { t: "dusk and shadow", p: ["Dusk", "Night", "Shadow", "Shade", "Dark", "Crow"] },
    { t: "meadow flowers", p: ["Daisy", "Poppy", "Marigold", "Clover", "Lily", "Iris"] },
    { t: "moor and heather", p: ["Heather", "Gorse", "Hare", "Rabbit", "Moor", "Breeze"] },
    { t: "small prey", p: ["Mouse", "Vole", "Shrew", "Mole", "Beetle", "Cricket"] },
    { t: "sky and weather", p: ["Cloud", "Storm", "Wind", "Rain", "Gust", "Mist"] },
    { t: "autumn harvest", p: ["Acorn", "Bark", "Nutmeg", "Russet", "Tawny", "Amber"] },
    { t: "fierce predators", p: ["Tiger", "Lion", "Badger", "Fox", "Adder", "Viper"] }
  ];

  var BY_WORD = {};
  PREFIXES.forEach(function (x) {
    var k = lower(x.p);
    (BY_WORD[k] = BY_WORD[k] || []).push(x);
  });

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = Math.floor(Math.random() * (i + 1));
      var tmp = a[i]; a[i] = a[j]; a[j] = tmp;
    }
    return a;
  }

  function preAllowed(x, o) {
    if (o.clan && o.clan !== "Any" && x.c !== o.clan && x.c !== "*") { return false; }
    if (o.gender === "tom" && x.g === "F") { return false; }
    if (o.gender === "shecat" && x.g === "M") { return false; }
    if (o.coat && o.coat !== "any" && x.k !== o.coat) { return false; }
    return true;
  }

  function kitCard(pre, clan, themeLabel, o, oo) {
    return {
      name: pre.p + "kit",
      prefix: pre.p,
      suffix: "kit",
      prefixMeaning: pre.m,
      suffixMeaning: rankNote("kit"),
      rank: "kit",
      rankLabel: D.ranks.kit.label,
      clan: clan,
      gender: genderFor(pre, o),
      pelt: peltFor(pre, oo),
      meaning: pre.m + " + " + rankNote("kit"),
      lifecycle: lifecycle(pre.p, pick(POOLS.w).s),
      note: D.ranks.kit.note,
      canon: false,
      theme: themeLabel
    };
  }

  function litter(o) {
    o = o || {};
    var size = Math.max(2, Math.min(6, parseInt(o.size, 10) || 3));
    /* strict first; a coat or gender filter is relaxed only when no litter can
       be filled under it, so one clan and one theme still hold for every cat */
    var passes = [
      { coat: o.coat, gender: o.gender },
      { coat: o.coat, gender: "any" },
      { coat: "any", gender: o.gender },
      { coat: "any", gender: "any" }
    ];
    for (var pi = 0; pi < passes.length; pi++) {
      var base = {};
      for (var key in o) { if (Object.prototype.hasOwnProperty.call(o, key)) { base[key] = o[key]; } }
      base.coat = passes[pi].coat;
      base.gender = passes[pi].gender;
      var clanList = (o.clan && o.clan !== "Any") ? [o.clan] : shuffle(CLANS.slice());
      for (var c = 0; c < clanList.length; c++) {
        var clan = clanList[c];
        var oo = {};
        for (var k2 in base) { if (Object.prototype.hasOwnProperty.call(base, k2)) { oo[k2] = base[k2]; } }
        oo.clan = clan;
        var themes = shuffle(THEMES.slice());
        for (var t = 0; t < themes.length; t++) {
          var theme = themes[t];
          var words = shuffle(theme.p.slice());
          var chosen = [], used = {};
          for (var i = 0; i < words.length && chosen.length < size; i++) {
            if (used[lower(words[i])]) { continue; }
            var entries = BY_WORD[lower(words[i])] || [];
            var hit = null;
            for (var j = 0; j < entries.length; j++) {
              if (preAllowed(entries[j], oo)) { hit = entries[j]; break; }
            }
            if (!hit || isCanon(hit.p + "kit")) { continue; }
            used[lower(hit.p)] = 1;
            chosen.push(hit);
          }
          if (chosen.length === size) {
            return chosen.map(function (pre) { return kitCard(pre, clan, theme.t, o, oo); });
          }
        }
        /* coat-coloured littermates: when no named theme holds enough words of the
           chosen coat, build the litter from the coat itself (Frost/Snow/Cloud kits) */
        if (oo.coat && oo.coat !== "any") {
          var coatPool = [], seen = {};
          shuffle(PREFIXES.slice()).forEach(function (x) {
            if (coatPool.length >= size) { return; }
            var w = lower(x.p);
            if (seen[w] || isCanon(x.p + "kit")) { return; }
            if (!preAllowed(x, oo)) { return; }
            seen[w] = 1;
            coatPool.push(x);
          });
          if (coatPool.length === size) {
            var coatName = ({ gold: "golden", blue: "blue-grey" }[oo.coat] || oo.coat) + " coats";
            return coatPool.map(function (pre) { return kitCard(pre, clan, coatName, o, oo); });
          }
        }
      }
    }
    return generate({ rank: "kit", count: size, clan: o.clan, gender: o.gender, coat: o.coat });
  }

  /* ---------- bio: turn a name into a usable character description ---------- */
  var EYES = ["amber", "green", "blue", "yellow", "hazel", "copper", "pale blue"];
  var MARKS = ["a torn ear", "a white chest", "darker stripes along the back", "a pale muzzle",
    "a bushy tail", "one white paw", "a scar across the shoulder", "bright white whiskers",
    "a notch in the ear", "a pale patch over one eye"];
  var TRAITS = [["patient", "observant"], ["fierce", "loyal"], ["curious", "restless"],
    ["quiet", "clever"], ["gentle", "stubborn"], ["bold", "protective"],
    ["sharp-tongued", "loyal"], ["steady", "practical"], ["warm", "quick-witted"]];
  var WEAKNESSES = ["too quick to trust", "stubborn once decided", "easily rattled by loud noise",
    "slow to forgive", "too proud to ask for help", "too curious to stay out of trouble",
    "impatient with ceremony", "quiet when a word is needed"];
  var SKILLS = {
    med: ["knows every herb on the territory", "stays calm around blood and panic", "can quiet a frightened kit",
      "reads a fever before the cat shows it"],
    young: ["already sneaks out of the nursery", "learns faster than any denmate", "copies the warriors on patrol",
      "asks more questions than anyone can answer"],
    warrior: ["reads the wind before a hunt", "swims like an otter", "climbs better than any cat in camp",
      "never loses a trail", "keeps calm when others panic", "fights best beside a partner"]
  };
  var HOOKS = ["was the only survivor of a greenleaf storm", "has never told anyone what they saw at the border",
    "once healed a rogue instead of chasing it off", "was found as a kit and raised by a queen from another Clan",
    "carries a sparrow feather from the first catch", "used to live with Twolegs before joining the Clan",
    "was apprentice to a cat the whole Clan still argues about", "keeps a secret that could split the Clan in two"];
  function article(w) { return /^[aeiou]/i.test(String(w)) ? "an " : "a "; }
  var PELT_DESC = {
    ginger: "ginger tabby", black: "black", white: "white", grey: "grey tabby", brown: "brown tabby",
    cream: "cream", golden: "golden tabby", "blue-grey": "blue-grey", silver: "silver tabby", "moss-green": "moss-green"
  };

  function bio(o) {
    o = o || {};
    var rank = o.rank && o.rank !== "any" && D.ranks[o.rank] ? o.rank : "warrior";
    var rankDef = D.ranks[rank];
    var r = null;
    var typed = String(o.name || "").trim();

    if (typed) {
      var parts = splitName(typed);
      var nm = cap(typed);
      r = {
        name: nm,
        prefix: parts.prefix || nm,
        suffix: parts.suffix || "",
        prefixMeaning: parts.prefixMeaning || "",
        suffixMeaning: parts.suffixMeaning || "",
        rank: rank,
        rankLabel: rankDef.label,
        clan: (rank === "loner" || rank === "kittypet") ? rankDef.label.replace(" / Rogue", "")
          : (o.clan && o.clan !== "Any" ? o.clan : pick(CLANS)),
        gender: o.gender === "tom" ? "tom" : (o.gender === "shecat" ? "she-cat" : (Math.random() < 0.5 ? "tom" : "she-cat")),
        pelt: peltFor({ k: "" }, o),
        note: rankDef.note
      };
    } else {
      var made = generate({ rank: rank, clan: o.clan || "Any", gender: o.gender || "any",
        coat: o.coat || "any", tone: o.tone || "any", count: 1 });
      r = made[0];
    }

    var peltKey = r.pelt || peltFor({ k: "" }, o);
    var pelt = PELT_DESC[peltKey] || peltKey;
    var eyes = pick(EYES);
    var mark = pick(MARKS);
    var trait = pick(TRAITS);
    var weakness = pick(WEAKNESSES);
    var skillPool = rank === "medicine" ? SKILLS.med : ((rank === "kit" || rank === "apprentice" || rank === "queen") ? SKILLS.young : SKILLS.warrior);
    var skill = pick(skillPool);
    var hook = pick(HOOKS);
    var pronoun = r.gender === "she-cat" ? "she" : "he";
    var rankLower = rankDef.label.toLowerCase();
    var outside = r.clan === "Loner" || r.clan === "Kittypet";
    var group = outside ? r.clan : (r.clan + " " + rankLower);
    var meaningTxt = r.suffix
      ? "Prefix " + r.prefix + " (" + r.prefixMeaning + ") + suffix -" + r.suffix + " (" + r.suffixMeaning + ")."
      : (r.prefixMeaning || "A single-word name, the kind loners and kittypets carry.");

    var wcue = r.name + " \u00b7 " + group + " \u00b7 " + pelt + " \u00b7 " + eyes + " eyes \u00b7 " +
      trait[0] + ", " + trait[1] + " \u00b7 Open to RP";

    var where = outside ? " outside the Clans" : " of " + r.clan;
    var allegiance = r.name + " is a " + pelt + " " + r.gender + " with " + eyes + " eyes and " + mark + ". " +
      cap(pronoun) + " lives as " + article(rankLower) + rankLower + where + ", " + trait[0] + " and " + trait[1] +
      ", though " + pronoun + " is " + weakness + ".";

    var full = [
      r.name + " \u2014 " + group + " (" + r.gender + ")",
      "Appearance: " + cap(pelt) + ", " + eyes + " eyes, " + mark + ".",
      "Personality: " + cap(trait[0]) + " and " + trait[1] + "; " + pronoun + " is " + weakness + ".",
      "Strength: " + cap(skill) + ".",
      "Backstory hook: " + cap(hook) + ".",
      "Name meaning: " + meaningTxt
    ].join("\n");

    var rp = [
      "NAME: " + r.name,
      "CLAN: " + (outside ? r.clan : r.clan),
      "RANK: " + rankDef.label,
      "GENDER: " + cap(r.gender),
      "PELT: " + cap(pelt) + ", " + eyes + " eyes, " + mark,
      "PERSONALITY: " + cap(trait[0]) + ", " + trait[1],
      "STRENGTH: " + cap(skill),
      "WEAKNESS: " + cap(pronoun) + " is " + weakness,
      "RP HOOK: " + cap(hook),
      "NAME MEANING: " + meaningTxt
    ].join("\n");

    return {
      name: r.name, pelt: pelt, eyes: eyes, r: r,
      formats: { wcue: wcue, allegiance: allegiance, full: full, rp: rp }
    };
  }

  /* ---------- export ---------- */
  function formatShort(r) { return r.name; }
  function formatFull(r) {
    var lines = [r.name + " - " + r.rankLabel + (r.clan ? ", " + r.clan : "") + " (" + r.gender + ", " + r.pelt + " pelt)"];
    if (r.suffix) {
      lines.push("Prefix " + r.prefix + ": " + r.prefixMeaning + ". Suffix -" + r.suffix + ": " + r.suffixMeaning + ".");
    } else {
      lines.push(r.prefixMeaning);
    }
    if (r.lifecycle) {
      lines.push("Life stages: " + r.lifecycle.kit + " > " + r.lifecycle.apprentice + " > " + r.lifecycle.warrior + " > " + r.lifecycle.leader + ".");
    }
    return lines.join("\n");
  }
  function formatAllegiance(r) {
    var who = r.gender === "she-cat" ? "she-cat" : "tom";
    return r.name + " - " + r.rankLabel.toLowerCase() + ", " + who + " with a " + r.pelt + " pelt" + (r.clan && r.clan !== "Loner" && r.clan !== "Kittypet" ? " of " + r.clan : "") + ".";
  }

  root.WC = {
    CLANS: CLANS,
    RANKS: RANK_ORDER,
    PREFIXES: PREFIXES,
    SUFFIXES: SUFFIXES,
    POOLS: POOLS,
    generate: generate,
    litter: litter,
    bio: bio,
    check: check,
    splitName: splitName,
    isCanon: isCanon,
    formatShort: formatShort,
    formatFull: formatFull,
    formatAllegiance: formatAllegiance,
    rankInfo: function (r) { return D.ranks[r]; },
    clanInfo: function (c) { return D.clans[c]; }
  };
})(typeof window !== "undefined" ? window : this);
