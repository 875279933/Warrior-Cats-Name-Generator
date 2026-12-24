# -*- coding: utf-8 -*-
"""Repositions the 206 canon character pages as naming reference pages.

Each page gains:
  - a naming breakdown of the character's own name (prefix + suffix + meaning)
  - links into the generator matrix, so the character pages feed the tools
    instead of competing with them
  - a visible breadcrumb and matching BreadcrumbList structured data
  - a footer link to the generator hub
"""
import os, re, json, glob, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://warriorcatsnamegenerator.net"

DATA = json.load(open(os.path.join(ROOT, "build", "naming-data.json"), encoding="utf-8"))
PREFIXES = DATA["prefixes"]
SUFFIXES = DATA["suffixes"]
BODY = set(DATA["bodyParts"])

CLAN_LABEL = {
    "thunderclan": "ThunderClan", "riverclan": "RiverClan", "shadowclan": "ShadowClan",
    "windclan": "WindClan", "skyclan": "SkyClan", "kittypet": "Kittypet"
}


def split_name(name):
    """Split a name into the longest known prefix and a known suffix."""
    low = name.lower()
    for fixed in ("kit", "paw", "star"):
        if low.endswith(fixed) and len(low) > len(fixed):
            pre = low[: -len(fixed)]
            p = PREFIXES.get(pre)
            return {
                "prefix": p["p"] if p else pre.capitalize(),
                "prefix_meaning": p["m"] if p else "",
                "suffix": fixed,
                "suffix_meaning": {"kit": "the suffix every kit carries",
                                   "paw": "the suffix every apprentice carries",
                                   "star": "the suffix given at the nine-life ceremony"}[fixed],
                "fixed": True,
            }
    best_pre = None
    for k in PREFIXES:
        if low.startswith(k) and (best_pre is None or len(k) > len(best_pre)):
            best_pre = k
    best_suf = None
    for k in SUFFIXES:
        if low.endswith(k) and len(low) > len(k) and (best_suf is None or len(k) > len(best_suf)):
            best_suf = k
    if not best_pre or not best_suf:
        return None
    return {
        "prefix": PREFIXES[best_pre]["p"],
        "prefix_meaning": PREFIXES[best_pre]["m"],
        "suffix": SUFFIXES[best_suf]["s"],
        "suffix_meaning": SUFFIXES[best_suf]["m"],
        "fixed": False,
    }


def name_block(name, clan_dir, slug):
    parts = split_name(name)
    clan = CLAN_LABEL.get(clan_dir, clan_dir.title())
    tools = [
        ("/name/", "all name generators"),
        ("/name/warrior-cats-prefix-list.html", "the full prefix list"),
        ("/name/warrior-cats-suffix-list.html", "the full suffix list"),
        ("/name/warrior-cats-name-checker.html", "the name checker"),
    ]
    if clan_dir == "kittypet":
        tools.insert(1, ("/name/warrior-cats-name-generator-female.html", "the female name generator"))
    else:
        tools.insert(1, ("/name/warrior-cats-leader-name-generator.html", "the leader name generator"))

    if parts:
        rows = (
            '<table class="tbl">'
            '<tr><th>Part</th><th>Word</th><th>What it means</th></tr>'
            '<tr><td>Prefix</td><td><b>%s</b></td><td>%s</td></tr>'
            '<tr><td>Suffix</td><td><b>-%s</b></td><td>%s</td></tr>'
            '</table>' % (html.escape(parts["prefix"]), html.escape(parts["prefix_meaning"] or "a prefix used in the books"),
                          html.escape(parts["suffix"]), html.escape(parts["suffix_meaning"]))
        )
        if parts["fixed"]:
            rank_note = {
                "kit": "%s is a kit name, so the suffix is fixed at -kit until the cat is six moons old." % name,
                "paw": "%s is an apprentice name, so the suffix is fixed at -paw until the warrior ceremony." % name,
                "star": "%s is a leader name. Every leader receives -star at the nine-life ceremony." % name,
            }[parts["suffix"]]
        else:
            rank_note = ("%s is built the way every Clan name is built: a prefix describing the cat, "
                         "plus a suffix the clan chose to honour in them." % name)
    else:
        rows = ('<p>%s is a single-word name, which is how loners, rogues and kittypets are named. '
                'There is no prefix and suffix to break down.</p>' % html.escape(name))
        rank_note = ("Single-word names belong to cats outside the clans. A Clan cat always carries a "
                     "prefix and a suffix.")

    links = " &middot; ".join('<a href="%s">%s</a>' % (h, html.escape(t)) for h, t in tools)

    return (
        '<div class="content-card" id="name-anatomy">'
        '<div class="card-header"><span class="section-icon">&#x1F3F7;</span>'
        '<h2>How the name %s is built</h2></div>'
        '%s'
        '<p>%s</p>'
        '<p>Want a name like this for your own cat? Every generator on this site follows the same '
        'rules, so a name you roll there will sit beside %s without clashing.</p>'
        '<div class="internal-links">%s</div>'
        '</div>' % (html.escape(name), rows, html.escape(rank_note), html.escape(name), links)
    )


def breadcrumb_html(clan_dir, name):
    clan = CLAN_LABEL.get(clan_dir, clan_dir.title())
    return (
        '<nav class="breadcrumb" aria-label="Breadcrumb">'
        '<a href="/">Home</a> &rsaquo; <a href="/%s/">%s</a> &rsaquo; '
        '<span aria-current="page">%s</span>'
        '</nav>' % (clan_dir, html.escape(clan), html.escape(name))
    )


def breadcrumb_ld(clan_dir, name, slug):
    clan = CLAN_LABEL.get(clan_dir, clan_dir.title())
    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": clan + " cats",
             "item": DOMAIN + "/" + clan_dir + "/"},
            {"@type": "ListItem", "position": 3, "name": name + " Warrior Cats",
             "item": DOMAIN + slug},
        ]
    }
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False, separators=(",", ":"))


FOOTER_LINK = '<a href="/name/">Name generators</a>'


def process(path):
    full = os.path.join(ROOT, path)
    raw = open(full, "rb").read()
    bom = raw.startswith(b"\xef\xbb\xbf")
    s = raw.decode("utf-8-sig", errors="replace")
    orig = s
    changes = []

    clan_dir = path.replace("\\", "/").split("/")[0]
    slug = "/" + path.replace("\\", "/")
    m = re.search(r'class="hero-name"[^>]*>(.*?)</div>', s, re.S)
    if not m:
        return None
    name = re.sub(r"<[^>]+>", "", m.group(1)).strip()
    if not name:
        return None

    # 1. naming block before </main>
    if 'id="name-anatomy"' not in s:
        block = name_block(name, clan_dir, slug)
        idx = s.rfind("</main>")
        if idx > -1:
            s = s[:idx] + block + "\n" + s[idx:]
            changes.append("naming block")

    # 2. visible breadcrumb after the header's h1 or at header start
    if 'aria-label="Breadcrumb"' not in s:
        bc = breadcrumb_html(clan_dir, name)
        hm = re.search(r"<h1[^>]*>.*?</h1>", s, re.S)
        if hm:
            s = s[:hm.end()] + "\n" + bc + s[hm.end():]
            changes.append("breadcrumb")
        else:
            hstart = re.search(r"<header[^>]*>", s)
            if hstart:
                s = s[:hstart.end()] + "\n" + bc + s[hstart.end():]
                changes.append("breadcrumb")

    # 3. BreadcrumbList structured data
    if '"@type":"BreadcrumbList"' not in s and '"@type": "BreadcrumbList"' not in s:
        ld = breadcrumb_ld(clan_dir, name, slug)
        head_end = s.find("</head>")
        if head_end > -1:
            s = s[:head_end] + ld + "\n" + s[head_end:]
            changes.append("breadcrumb ld")

    # 4. footer link to the generator hub
    if FOOTER_LINK not in s:
        fm = re.search(r'(<nav class="internal-links">)', s)
        if fm:
            s = s[:fm.end()] + FOOTER_LINK + s[fm.end():]
            changes.append("footer link")
        else:
            fm2 = re.search(r"<footer[^>]*>", s)
            if fm2:
                s = s[:fm2.end()] + '<p>' + FOOTER_LINK + '</p>' + s[fm2.end():]
                changes.append("footer link")

    if s != orig:
        open(full, "w", encoding="utf-8-sig" if bom else "utf-8", newline="").write(s)
    return changes


if __name__ == "__main__":
    files = sorted(glob.glob(os.path.join(ROOT, "*", "*-warrior-cats.html")))
    done = 0
    skipped = []
    tally = {}
    for f in files:
        rel = os.path.relpath(f, ROOT)
        ch = process(rel)
        if ch is None:
            skipped.append(rel)
            continue
        if ch:
            done += 1
            for c in ch:
                tally[c] = tally.get(c, 0) + 1
    print("modified", done, "of", len(files))
    print("changes:", tally)
    if skipped:
        print("skipped:", len(skipped), skipped[:10])
