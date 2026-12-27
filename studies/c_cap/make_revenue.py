"""Builds data/revenue.csv, tonnes.csv, plan.csv from the typed figures (data/typed/values.py, not in git) and checks each twice:
1. the typed string stands in the text of that quarter's own paper, in the line about the mining arm or its segment table;
2. the next year's paper reprints the same amount as its year-ago figure (differences over 0.2% are listed)."""
import csv, pathlib, re, sys
import openpyxl
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
ns = {}; exec((D / "typed/values.py").read_text(encoding="utf8"), ns); V, T, YT = ns["V"], ns["T"], ns["YT"]
num = lambda s: float(s.replace(".", "").replace(",", ".")) / (1 if "," in s else 1000)
def text(q): return re.sub(r"\s+", " ", (D / f"txt/{q}.txt").read_text(encoding="utf8"))
def made(q):
    m = re.findall(rb"CreationDate ?\(D:(\d{8})", (D / f"pdf/{q}.pdf").read_bytes())[-1].decode()
    return f"{m[:4]}-{m[4:6]}-{m[6:]}"
bad, rows, n1, n2 = [], [], 0, 0
for q, (a, b) in V.items():
    t = text(q); y = int(q[:4])
    pat = (r"(CMP|CAP Miner.a)[^.]{0,60}?(?:MUS\$ )" if y < 2020 else r"(Resumen de resultados por segmento).{0,520}?") + re.escape(a) + (r"\b" if y < 2020 else r"\s+" + re.escape(b))
    if re.search(pat, t): n1 += 1
    else: bad.append((q, "not found by the first check"))
    if b and b not in t: bad.append((q, "year-ago figure not in the paper"))
    p = f"{y - 1}{q[4:]}"
    if b and p in V:
        d = num(b) / num(V[p][0]) - 1
        if abs(d) <= .002: n2 += 1
        else: bad.append((q, f"year-ago reprint differs from the first print by {d:+.1%}"))
    rows.append([q, num(a), made(q), "first", "x" if y == 2026 else ""])
    if b and p not in V: rows.append([p, num(b), "", "yearago", ""])
rows.sort()
def put(f, h, r):
    with open(D / f, "w", newline="", encoding="utf8") as o: w = csv.writer(o); w.writerow(h); w.writerows(r)
put("revenue.csv", ["quarter", "ytd", "made", "kind", "seen"], rows)
for y in T:
    s = [sum(T[y][:i + 1]) for i in range(4)]
    if any(abs(u - v) > 2 for u, v in zip(s, YT[y])): bad.append((y, "tonnes do not add up", s, YT[y]))
tn = [[f"{y}Q{i + 1}", v] for y in T for i, v in enumerate(T[y])]
ws = openpyxl.load_workbook(D / "raw/plan_2026Q3.xlsx", data_only=True).active
L = [[c for c in r if c is not None] for r in ws.iter_rows(values_only=True)]
hd = next(r for r in L if r and r[0] == "CMP"); dp = next(r for r in L if r and r[0] == "Despachos")
i = 1; tn += [[f"20{h[2:4]}Q{h[0]}", v] for h, v in zip([x for x in hd[1:] if re.fullmatch(r"\dQ\d\d", str(x))], dp[2:])]
put("tonnes.csv", ["quarter", "kt"], tn)
# company plans in thousand tonnes (middle of a range), day printed, source: typed table kept in data/typed/plan.py (moved there in review)
np = {}; exec((D / "typed/plan.py").read_text(encoding="utf8"), np)
put("plan.csv", ["year", "kt", "printed", "source"], np["PLAN"])
print("figures", len(V), "| found in own paper", n1, "| reprinted unchanged a year later", n2); print("quarters of tonnes", len(tn)); print("to look at:", *bad, sep="\n  ")
import hashlib
for f in ("revenue.csv", "tonnes.csv", "plan.csv"): print(f, hashlib.sha256((D / f).read_bytes().replace(b"\r\n", b"\n")).hexdigest()[:16])
