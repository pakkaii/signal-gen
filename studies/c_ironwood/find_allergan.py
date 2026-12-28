"""Finds Allergan's results releases in AbbVie's own news archive list (no guessed addresses)."""
import re, sys
from net import fetch, DATA
for o in range(int(sys.argv[1]), int(sys.argv[2]), 100):
    s, h, b = fetch(f"https://news.abbvie.com/news-archive?l=100&o={o}", DATA / f"archive_{o}.html")
    if s != 200: sys.exit(f"stopped {s}")
    L = sorted(set(re.findall(r"https://news\.abbvie\.com/(\d{4}-\d\d-\d\d-[^\"'<> ?#]+)", b.decode("utf-8", "replace"))))
    print(o, len(b), len(L), L[0][:10] if L else "", L[-1][:10] if L else "")
    for x in L:
        if re.search(r"Allergan.*(Report|Result|Quarter|Outlook)", x): print("   ", re.sub(r"(?<=-)\d+-Increase", "#-Increase", x)[:150])
