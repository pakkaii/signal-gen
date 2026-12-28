"""masked.py QUARTER...: collaboration table, revenue lines and guidance of an Ironwood release with every digit hidden."""
import sys, re, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "c_enanta")); from text import body
sys.stdout.reconfigure(encoding="utf-8"); m = lambda s: re.sub(r"\d[\d,.]*", "#", s)
for q in sys.argv[1:]:
    L = body(pathlib.Path(__file__).with_name("data") / f"{q}.html"); print("=====", q, len(L))
    a = next((i for i, l in enumerate(L) if re.search(r"Brand Collaboration", l) and i > 40), None)
    if a:
        for l in L[a:a + 45]:
            if l.strip("| "): print("  T", m(l)[:1100])
    for i, l in enumerate(L):
        if re.search(r"guidance|change in estimate|gross.to.net|rebate|true.up|one-time|LINZESS U\.S\. net sales (were|of)|collaborative arrangements? revenue|Total revenues? (were|was)|Total revenues", l, re.I) and not (a and a <= i < a + 45): print("  G", i, m(l)[:700])
