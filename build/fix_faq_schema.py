# -*- coding: utf-8 -*-
"""Rewrite every FAQPage JSON-LD node so it matches the FAQ text that is
actually visible on the page. Google forbids marking up content users cannot see."""
import os, re, json, html, sys

ROOT = "."
DRY = "--apply" not in sys.argv

def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s).replace("\u00a0", " ")
    return re.sub(r"\s+", " ", s).strip()

# Pattern A: <button class="faq-toggle" ...><span>Q</span>... </button>
#           <div class="faq-answer" id="X" ...>A</div>
PAT_A = re.compile(
    r'<button[^>]*class="[^"]*faq-toggle[^"]*"[^>]*>\s*<span>(.*?)</span>.*?</button>\s*'
    r'<div[^>]*class="[^"]*faq-answer[^"]*"[^>]*>(.*?)</div>', re.S | re.I)

# Pattern B: <div class="faq-item"><h4>Q</h4><p>A</p>...</div>
PAT_B = re.compile(
    r'<div[^>]*class="[^"]*faq-item[^"]*"[^>]*>\s*<h4>(.*?)</h4>\s*(.*?)</div>', re.S | re.I)

def visible_faqs(raw):
    pairs = []
    for q, a in PAT_A.findall(raw):
        q, a = clean(q), clean(a)
        if q and a:
            pairs.append((q, a))
    if pairs:
        return pairs
    for q, a in PAT_B.findall(raw):
        q, a = clean(q), clean(a)
        if q and a:
            pairs.append((q, a))
    return pairs

def walk_files():
    for dp, dn, fn in os.walk(ROOT):
        n = os.path.normpath(dp)
        if n.startswith(os.path.join(".", "build")) or n.startswith(os.path.join(".", ".workbuddy")):
            continue
        for f in fn:
            if f.endswith(".html"):
                yield os.path.join(dp, f)

changed, removed, ok = [], [], 0
for fp in walk_files():
    raw = open(fp, encoding="utf-8").read()
    blocks = list(re.finditer(r'(<script type="application/ld\+json">)(.*?)(</script>)', raw, re.S))
    if not blocks:
        continue
    pairs = visible_faqs(raw)
    new_raw = raw
    touched = False
    for m in blocks:
        try:
            d = json.loads(m.group(2))
        except Exception:
            continue
        graph = d.get("@graph") if isinstance(d, dict) else None
        if not isinstance(graph, list):
            continue
        idx = [i for i, n in enumerate(graph) if isinstance(n, dict) and n.get("@type") == "FAQPage"]
        if not idx:
            continue
        i = idx[0]
        if not pairs:
            graph.pop(i)
            removed.append(fp)
        else:
            old = graph[i].get("mainEntity", [])
            new = [{"@type": "Question", "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]
            if old == new:
                continue
            graph[i]["mainEntity"] = new
            changed.append((fp, len(old), len(new)))
        touched = True
        blob = json.dumps(d, ensure_ascii=False, separators=(",", ":"))
        new_raw = new_raw.replace(m.group(0), m.group(1) + blob + m.group(3), 1)
    if touched and new_raw != raw:
        if not DRY:
            open(fp, "w", encoding="utf-8").write(new_raw)
        ok += 1

print("mode:", "DRY RUN" if DRY else "APPLIED")
print("pages rewritten:", ok)
print("pages whose FAQPage node was dropped (no visible FAQ):", len(set(removed)))
for p in sorted(set(removed)):
    print("   -", p)
print("FAQPage mainEntity replaced on:", len(changed))
for fp, a, b in changed:
    print("   %s  %d -> %d Q&A" % (fp, a, b))
