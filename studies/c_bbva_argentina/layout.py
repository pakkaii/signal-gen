"""Layout look at one central bank file (September 2026), digits masked: no figure is shown."""
import re, sys, pathlib
sys.stdout.reconfigure(encoding="utf-8")
pages = pathlib.Path("data/bcra/202609e.txt").read_text(encoding="utf-8", errors="replace").split("\f")
print(len(pages), "pages")
m = lambda t: re.sub(r"\d", "9", re.sub(r" {3,}", "   ", t))
hits = 0
for i, t in enumerate(pages):
    if i < 2: print("--- page", i + 1, m(t)[:900])
    if "BBVA" in t and re.search(r"(?i)resultado", t):
        hits += 1
        if hits <= 3: print("=== page", i + 1, m(t)[:3500])
print(hits, "pages name the bank and a result line")
