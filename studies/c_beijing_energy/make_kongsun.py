"""Kong Sun (0295): 'Sales of electricity' as first printed and output of its June and December notices -> data/ks_revenue.csv, data/ks_notices.csv. Prints checks only."""
import csv, re, sys
from make_inputs import H, lines, pl, meta
from make_notices import TOK, num
sys.stdout.reconfigure(encoding="utf8")
R, N = [], []
for n, r in meta.items():
    p = r["period"]
    if not (H / "data/txt" / (n + ".txt")).exists() or n.endswith("b"): continue
    if n.startswith("ks_r_") and p >= "2015":
        L = lines(n)
        try: a = pl(L, "Sales? of electricity")
        except ValueError: print(p, "sales of electricity NOT READ"); continue
        R.append([p, r["date"], a[0], a[1]])
    if n.startswith("ks_n_"):
        t = re.sub(r"\s+", " ", (H / "data/txt" / (n + ".txt")).read_text(encoding="utf8"))
        g = re.findall(r"([\d,]{5,}) ?(?:megawatt|MWh)", t); tot = [l for l in lines(n) if re.match(r"(Total|TOTAL|Grand)", l)]
        N.append([p, r["date"], num(g[0]) if g else ""]); print(p, "figures in the text:", g, "| total rows:", tot[:4])
prior = {r[0]: r[3] for r in R}
for p, d, v, _ in R:
    nx = str(int(p[:4]) + 1) + p[4:]
    if nx in prior and v: print(f"  {p} as reprinted a year later over first print: {prior[nx] / v - 1:+.2%}")
w = lambda f, h, x: csv.writer(open(H / "data" / f, "w", newline="", encoding="utf8")).writerows([h] + x)
w("ks_revenue.csv", ["report", "date", "ytd", "prior_ytd"], R); w("ks_notices.csv", ["period", "date", "ytd"], N)
