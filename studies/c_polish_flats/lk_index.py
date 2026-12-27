import json, re, sys, glob, html
from text import plain
sys.stdout.reconfigure(encoding="utf8")
rows = {}
for f in glob.glob(f"data/lists/lk_{sys.argv[1]}_*.json"):
    v = json.load(open(f, encoding="utf8"))["view"]
    x = re.sub(r"(?s)<a [^>]*href=\"([^\"]+)\"[^>]*>", r"\n@@\1\n", v)
    x = [y for y in (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", z))).strip() for z in x.split("\n")) if y]
    d = n = t = None
    for i, y in enumerate(x):
        if re.fullmatch(r"20\d\d-\d\d-\d\d", y): d = y; n = t = None
        elif y.startswith("Numer raportu"): n = x[i+1] if y.endswith(":") else y.split(":")[1]
        elif y.startswith("Temat"): t = x[i+1] if y.endswith(":") else y.split(":", 1)[1]
        elif y.startswith("@@"): rows[y[2:]] = (d, n, t)
for u, r in sorted(rows.items(), key=lambda z: z[1][0] or ""): print(*r, u, sep=" | ")
