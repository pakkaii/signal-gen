"""abbvie.csv from the saved releases: the Mavyret and Viekira rows of the product tables, worldwide column. First table = quarter, second = year to date."""
import csv, re, pathlib, sys; sys.path.insert(0, str(pathlib.Path(__file__).parent))
from text import body
from get_dates import D
n = lambda s: 0.0 if s in ("—", "-", "–") else float(s.replace(",", "").strip("()$ ")) * (-1 if s.startswith("(") else 1)
def rows(L, name):
    out = []
    for i, l in enumerate(L):
        if re.fullmatch(re.escape(name) + r"\s*(\([a-z]\)|\*+|[a-z])?", l.strip("| "), re.I):
            v = []
            for x in L[i + 1:i + 30]:
                x = x.strip("| ")
                if not x: continue                          # empty cells
                if re.search(r"[A-Za-z]{3}", x) or len(v) == 9: break
                v.append(x)
            out.append(v)
    return out
R = []
for q, d in D.items():
    p = pathlib.Path(f"data/abbv_{q}.html")
    if not p.exists(): print(q, "no file"); continue
    L = body(p); m, v = rows(L, "Mavyret"), rows(L, "Viekira"); f = lambda T, k: n(T[k][2]) if len(T) > k else ""
    if not m: print(q, "no Mavyret row"); continue
    k = 0 if q[-1] == "1" else 1; g = ""
    if q in ("2019Q1", "2019Q2"): g = round(n(m[0][2]) / (1 + n(m[0][7]) / 100), 1)
    ok = len(m) >= k + 1; print(q, "tables with Mavyret", len(m), [r[:3] for r in m], "Viekira", [r[:3] for r in v], g, m[0][3:8] if g else "")
    R.append(dict(quarter=q, release_date=d, mavyret_q=f(m, 0), mavyret_ytd=f(m, k), viekira_q=f(v, 0), viekira_ytd=f(v, k), mavyret_q_yearago=g,
                  source="news.abbvie.com results release of " + d))
with open("abbvie.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.DictWriter(h, list(R[0])); w.writeheader(); w.writerows(R)
for a, b in zip(R, R[1:]):                       # year to date should equal the last one plus the quarter, up to rounding or restating
    if b["quarter"][:4] == a["quarter"][:4] and abs(b["mavyret_ytd"] - a["mavyret_ytd"] - b["mavyret_q"]) > 1.5: print("check", b["quarter"], a["mavyret_ytd"], b["mavyret_q"], b["mavyret_ytd"])
