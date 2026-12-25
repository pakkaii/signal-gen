"""Downloads the Census steel import files (FT900A) through net.py: the final file of every month from June 2008,
and the preliminary file of the middle month of every quarter (the newest one in print at quarter end).
File names are taken from the saved history page. Reruns skip files already saved."""
import re
import sys
from net import fetch, DATA
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
s = (DATA / "idx/steel_hist.html").read_text(encoding="utf8", errors="replace")
links = sorted(set(re.findall(r'href="([^"]*/steel/[^"]*\.(?:pdf|zip))"', s)))
name = {}
for u in links:
    n = u.rsplit("/", 1)[1]
    name[n] = "https://www.census.gov" + u if u.startswith("/") else u


def pick(kind, ym):
    c = [f"steel{kind}-excel_{ym}.zip", f"steel{kind}_{ym}.zip"]
    if kind == "f":
        c += [f"steel-excel_{ym}.zip", f"steel_{ym}.zip"]
    return next((x for x in c if x in name), None)


months = [f"{y % 100:02d}{m:02d}" for y in range(2008, 2027) for m in range(1, 13) if (2008, 6) <= (y, m) <= (2026, 11)]
todo = [("f", ym) for ym in reversed(months)] + [("p", ym) for ym in reversed(months) if ym[2:] in ("02", "05", "08", "11")]
missing = []
for kind, ym in todo:
    n = pick(kind, ym)
    if not n:
        missing.append(kind + ym)
        continue
    st, h, b = fetch(name[n], DATA / "zip" / n)
    if st != 200:
        print("STATUS", st, n, flush=True)
        if st in (401, 403, 429):
            sys.exit("refused: stopping")
print("no file listed for:", missing)
# cover pages of the preliminary releases (they carry the release date)
if "--pdf" in sys.argv:
    for ym in reversed(months):
        if ym[2:] in ("02", "05", "08", "11"):
            n = f"steelp_{ym}.pdf"
            if n in name:
                st, h, b = fetch(name[n], DATA / "pdf" / n)
                if st in (401, 403, 429):
                    sys.exit("refused: stopping")
print("done")
