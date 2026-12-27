"""Prints copper and zinc output guidance per mine from the summary table of the report that rules for each half-year:
June quarter report (first half), September quarter report (second half)."""
import csv, pathlib, re, sys
from look_tables import text
from parse_tonnes import MINES
H = pathlib.Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
out = []
for y in range(2012, 2027):
    for q in (2, 3):
        n = f"p_{y}Q{q}"
        if not (H / "data/docs" / (n + ".pdf")).exists(): continue
        L = text(n); ix = [i for i, l in enumerate(L) if re.search(r"guidance\s+summary", l, re.I)]
        if not ix: print(n, "NO SUMMARY"); continue
        mine = None; got = []
        for l in L[ix[-1]:ix[-1] + 60]:
            s = re.sub(r"\s+", " ", l).strip(); u = re.sub(r"[\d,*() ]+$", "", s.upper())
            for M in MINES:
                if u == M or u.startswith(M) and "GUIDANCE" in u: mine = MINES[M]
            m = re.match(r"(copper|zinc)\b.*?production\S*\s*(?:\(?tonnes\)?)?\s*(.*)", s, re.I)
            if m and mine and "equivalent" not in s.lower():
                r = re.match(r"\D{0,3}([\d,]+)\s*[–—-]+\s*([\d,]+)", m[2])
                got.append((mine, m[1].lower(), r and r[1].replace(",", ""), r and r[2].replace(",", ""), "" if r else m[2][:70]))
            if re.search("QUARTER ENDED", l): break
        print(n, re.sub(r"\s+", " ", L[ix[-1] + 1])[:60], got)
        for g in got: out.append([f"{y}H{1 if q == 2 else 2}", *g[:4], n])
with open(H / "guidance_auto.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("half mine metal low high doc".split()); w.writerows(out)
