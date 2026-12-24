# -*- coding: utf-8 -*-
"""Builds every generator page from one template so head, nav, schema and
visible FAQ text can never drift apart."""
import json, os, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = "https://warriorcatsnamegenerator.net"
TODAY = "2026-12-24"

NAV = [
    ("/", "Name Generator"),
    ("/name/", "All generators"),
    ("/name/warrior-cats-leader-name-generator.html", "Leader"),
    ("/name/warrior-cats-apprentice-name-generator.html", "Apprentice"),
    ("/name/warrior-cats-kit-name-generator.html", "Kit"),
    ("/name/warrior-cat-name-generator-male.html", "Male"),
    ("/name/warrior-cats-name-generator-female.html", "Female"),
    ("/name/evil-warrior-cats-name-generator.html", "Evil"),
    ("/name/wcue-warrior-cats-name-generator.html", "WCUE short"),
    ("/name/warrior-cats-name-checker.html", "Name checker"),
    ("/clan/", "Clan names"),
]

TOOLS = [
    ("/name/random-warrior-cats-name-generator.html", "Random name generator",
     "Roll a mixed batch across every rank and clan in one click."),
    ("/name/warrior-cats-leader-name-generator.html", "Leader name generator",
     "Every result ends in -star, the way a nine-life ceremony names a leader."),
    ("/name/warrior-cats-apprentice-name-generator.html", "Apprentice name generator",
     "Only -paw names, so an apprentice never comes out with a warrior suffix."),
    ("/name/warrior-cats-kit-name-generator.html", "Kit name generator",
     "Only -kit names for cats under six moons old."),
    ("/name/warrior-cat-name-generator-male.html", "Male name generator",
     "Toms only, with prefixes the books use on toms."),
    ("/name/warrior-cats-name-generator-female.html", "Female name generator",
     "She-cats only, with prefixes the books use on she-cats."),
    ("/name/evil-warrior-cats-name-generator.html", "Evil and Dark Forest names",
     "Darker prefixes and suffixes for villains, exiles and Dark Forest cats."),
    ("/name/wcue-warrior-cats-name-generator.html", "WCUE short names",
     "Names capped short enough for a Roblox Warrior Cats Ultimate Edition tag."),
    ("/name/warrior-cats-name-generator-with-meanings.html", "Names with meanings",
     "Every name broken into its prefix and suffix, with what each part means."),
    ("/name/warrior-cats-name-checker.html", "Name checker",
     "Paste a name you already have and see whether it breaks the rules."),
    ("/name/warrior-cats-prefix-list.html", "Prefix list",
     "Every prefix in the generator, searchable, with meaning, clan and coat."),
    ("/name/warrior-cats-suffix-list.html", "Suffix list",
     "Every suffix in the generator, searchable, with meaning and which ranks use it."),
    ("/clan/", "Clan name generator", "Name a whole clan instead of a single cat."),
]


def nav_html(current):
    out = ['<nav class="site-nav" aria-label="Generator navigation">', '<div class="nav-row">',
           '<span class="nav-label">Generators</span>']
    for href, label in NAV:
        cls = ' class="current"' if href == current else ""
        out.append('<a href="%s"%s>%s</a>' % (href, cls, html.escape(label)))
    out.append('</div></nav>')
    return "\n".join(out)


def breadcrumb_html(trail):
    parts = []
    for i, (href, label) in enumerate(trail):
        if i == len(trail) - 1:
            parts.append('<span aria-current="page">%s</span>' % html.escape(label))
        else:
            parts.append('<a href="%s">%s</a>' % (href, html.escape(label)))
    return '<div class="breadcrumb">%s</div>' % ' <span>&rsaquo;</span> '.join(parts)


def faq_html(faqs, prefix):
    out = []
    for i, (q, a) in enumerate(faqs):
        fid = "%s%d" % (prefix, i + 1)
        out.append(
            '<div class="faq-item">'
            '<button class="faq-toggle" aria-expanded="%s" aria-controls="%s">'
            '<span>%s</span><span class="faq-icon">%s</span></button>'
            '<div class="faq-answer" id="%s" style="display:%s"><p>%s</p></div>'
            '</div>' % ("true" if i == 0 else "false", fid, html.escape(q),
                        "\u2212" if i == 0 else "+", fid,
                        "block" if i == 0 else "none", html.escape(a)))
    return "\n".join(out)


def schema_html(page):
    graph = [{
        "@type": "WebApplication",
        "name": page["schema_name"],
        "description": page["schema_desc"],
        "applicationCategory": "UtilityApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript",
        "url": page["url"],
        "creator": {"@type": "Organization", "name": "Warrior Cats Name Generator",
                    "url": DOMAIN + "/"},
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}
    }]
    if page.get("trail"):
        graph.append({
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": label, "item": DOMAIN + href}
                for i, (href, label) in enumerate(page["trail"])
            ]
        })
    if page.get("faqs"):
        graph.append({
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": a}}
                for q, a in page["faqs"]
            ]
        })
    data = {"@context": "https://schema.org", "@graph": graph}
    return '<script type="application/ld+json">%s</script>' % json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def tools_html(skip=None):
    cards = []
    for href, title, desc in TOOLS:
        if href == skip:
            continue
        cards.append('<a class="tool-card" href="%s"><h3>%s</h3><p>%s</p></a>'
                     % (href, html.escape(title), html.escape(desc)))
    return '<div class="tool-grid">%s</div>' % "\n".join(cards)


def build(page):
    depth = page["depth"]            # 0 for root, 1 for name/
    up = "../" * depth if depth else ""
    asset = up + "assets/"
    og_img = page.get("og_image", "/images/Bluestar.jpg")

    head = [
        '<!DOCTYPE html>',
        '<html lang="en">',
        '<head>',
        '<meta charset="UTF-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1.0">',
        '<meta name="theme-color" content="#2c3e2f">',
        '<title>%s</title>' % html.escape(page["title"]),
        '<meta name="description" content="%s">' % html.escape(page["desc"]),
        '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">',
        '<link rel="canonical" href="%s">' % page["url"],
        '<link rel="alternate" hreflang="en" href="%s">' % page["url"],
        '<link rel="alternate" hreflang="x-default" href="%s">' % page["url"],
        '<link rel="icon" type="image/x-icon" href="%simages/favicon.ico">' % up,
        '<meta property="og:title" content="%s">' % html.escape(page["og_title"]),
        '<meta property="og:description" content="%s">' % html.escape(page["og_desc"]),
        '<meta property="og:type" content="website">',
        '<meta property="og:url" content="%s">' % page["url"],
        '<meta property="og:image" content="%s%s">' % (DOMAIN, og_img),
        '<meta property="og:image:alt" content="%s">' % html.escape(page["og_alt"]),
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % html.escape(page["og_title"]),
        '<meta name="twitter:description" content="%s">' % html.escape(page["og_desc"]),
        schema_html(page),
        '<link rel="stylesheet" href="%swc-page.css">' % asset,
        '<link rel="stylesheet" href="%swc-ui.css">' % asset,
        '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-2752790357159920" crossorigin="anonymous"></script>',
        '</head>',
        '<body>',
        '<a href="#generator" class="skip-link">Skip to the generator</a>',
        '<div class="container">',
        '<header>',
        nav_html(page["nav_current"]),
        '<h1>%s<span class="subtitle">%s</span></h1>' % (html.escape(page["h1"]), html.escape(page["subtitle"])),
        breadcrumb_html(page["trail"]),
        '</header>',
        '<main>',
    ]

    body = [
        '<section class="content-card">',
        page["intro"],
        '</section>',
        '<div class="wc-app" id="generator" data-wc%s></div>' % page["data_attrs"],
        page["content"],
    ]

    if page.get("faqs"):
        body.append('<section class="content-card" id="faq">')
        body.append('<h2>Frequently asked questions</h2>')
        body.append(faq_html(page["faqs"], "faq"))
        body.append('</section>')

    body.append('<section class="content-card">')
    body.append('<h2>Every generator on this site</h2>')
    body.append('<p>Each page below is a working tool, not an article. Pick the one that matches the cat you are naming.</p>')
    body.append(tools_html(skip=page.get("skip_tool")))
    body.append('</section>')

    tail = [
        '</main>',
        '<footer>',
        '<p>Warrior Cats Name Generator &mdash; a fan tool, not affiliated with Erin Hunter or HarperCollins.</p>',
        '<div class="lang-grid">',
        '<a href="/de/">Deutsch</a><a href="/fr/">Fran&ccedil;ais</a><a href="/it/">Italiano</a>',
        '<a href="/pt/">Portugu&ecirc;s</a><a href="/es/">Espa&ntilde;ol</a><a href="/ru/">&#1056;&#1091;&#1089;&#1089;&#1082;&#1080;&#1081;</a>',
        '</div>',
        '<p><a href="/">Home</a> &middot; <a href="/name/">All generators</a> &middot; <a href="/clan/">Clan names</a> '
        '&middot; <a href="/game/">Games</a> &middot; <a href="/family/">Family tree</a></p>',
        '<p><a href="/about.html">About</a> &middot; <a href="/contact.html">Contact</a> &middot; '
        '<a href="/privacy.html">Privacy</a> &middot; <a href="/terms.html">Terms</a> &middot; '
        '<a href="/cookies.html">Cookies</a> &middot; <a href="/disclaimer.html">Disclaimer</a></p>',
        '</footer>',
        '</div>',
        '<script src="%swc-data.js"></script>' % asset,
        '<script src="%swc-engine.js"></script>' % asset,
        '<script src="%swc-ui.js"></script>' % asset,
        '<script>',
        'document.querySelectorAll(".faq-toggle").forEach(function(btn){',
        '  btn.addEventListener("click",function(){',
        '    var ans=document.getElementById(btn.getAttribute("aria-controls"));',
        '    var open=ans.style.display==="block";',
        '    ans.style.display=open?"none":"block";',
        '    btn.setAttribute("aria-expanded",open?"false":"true");',
        '    btn.querySelector(".faq-icon").textContent=open?"+":"\\u2212";',
        '  });',
        '});',
        '</script>',
        '<script async src="https://www.googletagmanager.com/gtag/js?id=G-M9RQWWJM19"></script>',
        '<script>',
        'window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}',
        'gtag("js",new Date());gtag("config","G-M9RQWWJM19");',
        '</script>',
        '</body>',
        '</html>',
    ]

    return "\n".join(head + body + tail) + "\n"


def write(path, content):
    rel = path.lstrip("/")
    if rel == "" or rel.endswith("/"):
        rel = rel + "index.html"
    full = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)
    print("wrote", path, len(content))
