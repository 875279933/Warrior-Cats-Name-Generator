# -*- coding: utf-8 -*-
"""riverclan/blackpatch-warrior-cats.html was corrupted: a leaked tool-call
wrapper embedded a second, complete HTML document inside the first one.
Rebuild the page from the complete embedded document."""
import re, shutil, os

p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "riverclan", "blackpatch-warrior-cats.html")
s = open(p, encoding="utf-8").read()

first = s.find("<!DOCTYPE html>")
second = s.find("<!DOCTYPE html>", first + 1)
assert second > 0, "no second document found"

shutil.copyfile(p, p + ".corrupt.bak")

doc = s[second:]
# the leaked block sits inside a <div<function_calls><invoke><parameter> wrapper,
# so keep only up to the last </html> and drop whatever follows it
doc = doc[: doc.rfind("</html>") + len("</html>")].strip()
assert doc.startswith("<!DOCTYPE html>"), doc[:60]
assert doc.endswith("</html>"), doc[-60:]

open(p, "w", encoding="utf-8", newline="").write(doc + "\n")

d = open(p, encoding="utf-8").read()
print("rebuilt:", len(d), "chars")
print("  doctype count :", d.count("<!DOCTYPE html>"))
print("  <html>        :", d.count("<html"), "/", d.count("</html>"))
print("  <body>        :", d.count("<body"), "/", d.count("</body>"))
print("  <h1> count    :", len(re.findall(r"<h1[\s>]", d)))
print("  tool markup   :", ("function_calls" in d) or ("<parameter" in d) or ("<invoke" in d))
print("  name-anatomy  :", 'id="name-anatomy"' in d)
print("  breadcrumb    :", 'aria-label="Breadcrumb"' in d)
