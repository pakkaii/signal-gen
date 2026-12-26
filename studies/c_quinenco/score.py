"""Scores the frozen formula against the rivals. Reads frozen_choices.json, enex.csv, copec.csv and the local price file."""
import csv, datetime as dt, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from prices import table
HERE = pathlib.Path(__file__).resolve().parent
FZ = json.load(open(HERE / "frozen_choices.json", encoding="utf-8"))
SHOW = "--detail" in sys.argv

def shift(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 + n
    return f"{i // 4}Q{i % 4 + 1}"

def end(q):
    y, k = int(q[:4]), int(q[5])
    return (dt.date(y + (k == 4), k * 3 % 12 + 1, 1) - dt.timedelta(days=1))

E = {r["period"]: r for r in csv.DictReader(open(HERE / "enex.csv", encoding="utf-8")) if r["sales_mch"]}
S = {q: float(r["sales_mch"]) for q, r in E.items()}                       # first printed
PY = {q: float(r["year_ago_same_release_mch"]) for q, r in E.items() if r["year_ago_same_release_mch"]}
REL = {q: dt.date.fromisoformat(r["release_date"]) for q, r in E.items()}
C, CD = {}, {}
if (HERE / "copec.csv").exists():
    for r in csv.DictReader(open(HERE / "copec.csv", encoding="utf-8")):
        if r["litres_growth_pct"]:
            C[r["period"]] = 1 + float(r["litres_growth_pct"]) / 100
            CD[r["period"]] = dt.date.fromisoformat(r["release_date"])

def quarters(a, b):
    q, out = a, []
    while q <= b:
        out.append(q); q = shift(q, 1)
    return out

COUNTED = quarters("2014Q4", "2019Q4") + quarters("2024Q1", "2026Q3")

def forecasts(q, w=0.4, drop=0):
    full, now = table(w), table(w, drop)
    l, y, g = shift(q, -1), shift(q, -4), shift(q, -5)
    fdate = end(q) + dt.timedelta(days=10)
    need = [l in S, y in S, l in PY or g in S, q in now, all(k in full for k in (l, y, g))]
    if not all(need) or REL[l] > fdate or REL[y] > fdate:
        return None
    P = lambda k: full[k][0]
    R = lambda k: full[k][1]
    pr, pl = now[q][0] / P(y), P(l) / P(g)
    G = S[l] / (PY[l] if l in PY else S[g])
    soft = lambda x: 1 + 0.69 * (x - 1)
    f = {"M": S[y] * pr * G / pl,
         "R1": S[l], "R2": S[y], "R3": S[y] * G, "R4": (S[l] + S[y]) / 2, "R5": S[y] * pr, "R6": S[l] * now[q][0] / P(l),
         "S3": S[y] * soft(now[q][1] / R(y)) * G / soft(R(l) / R(g))}
    if q in C and q in REL and (REL[q] - CD[q]).days >= 5:
        f["S2"] = S[y] * pr * C[q]
        if l in C:
            f["S1"] = f["M"] * C[q] / C[l]
    return f

def run(qs, w=0.4, drop=0):
    out = {}
    for q in qs:
        f = forecasts(q, w, drop) if q in S else None
        if f:
            out[q] = {k: 100 * (v / S[q] - 1) for k, v in f.items()}
    return out

RIV = ["R1", "R2", "R3", "R4", "R5", "R6"]
avg = lambda e, k: sum(abs(e[q][k]) for q in e) / len(e)
wins = lambda e, a, b: sum(abs(e[q][a]) < abs(e[q][b]) for q in e)

def line(name, e, hard=None, who="M"):
    e = {q: v for q, v in e.items() if who in v}
    if not e:
        print(f"{name}: no quarters"); return
    h = hard or min(RIV, key=lambda k: avg(e, k))
    print(f"{name}: n={len(e)} | {who} miss {avg(e, who):.2f} | rival {h} miss {avg(e, h):.2f} | won {wins(e, who, h)} of {len(e)}"
          + (f" | own hardest there {min(RIV, key=lambda k: avg(e, k))} {min(avg(e, k) for k in RIV):.2f}" if hard else ""))
    return h

if __name__ == "__main__":
    e = run(COUNTED)
    print("counted quarters:", len(e), "| missing:", [q for q in COUNTED if q not in e])
    print("average miss, %:", {k: round(avg(e, k), 2) for k in ["M"] + RIV + ["S3"]})
    H = line("COUNTED", e)
    last8 = dict(sorted(e.items())[-8:])
    line("LAST 8", last8, H)
    n, won = len(e), wins(e, "M", H)
    a, b = avg(e, "M"), avg(e, H)
    w8 = wins(last8, "M", H)
    v = "too few quarters" if n < 12 else "worth building" if won / n >= .7 and w8 >= 5 and a < b else "build with caution" if a <= .9 * b and won / n >= .5 else "skip"
    print("VERDICT BY THE BAR:", v)
    line("2014Q4 to 2019Q4", {q: x for q, x in e.items() if q < "2020"}, H)
    line("2024Q1 to 2026Q3", {q: x for q, x in e.items() if q > "2020"}, H)
    t = [q for k in FZ["counted"]["touched_by_purchases"].values() if isinstance(k, list) for q in k]
    line("without touched quarters", {q: x for q, x in e.items() if q not in t}, H)
    for k, d in FZ["seen_before_the_freeze"]["drop_lists"].items():
        line(f"without quarters seen beforehand ({k})", {q: x for q, x in e.items() if q not in d}, H)
    line("against plain rivals only (information)", e, min(["R1", "R2", "R3", "R4"], key=lambda k: avg(e, k)))
    for r in RIV:
        print(f"  M against {r}: won {wins(e, 'M', r)} of {n}")
    for w in (.3, .5):
        line(f"petrol weight {w}", run(COUNTED, w), H)
    for d in (1, 2, 4):
        line(f"last {d} price weeks missing", run(COUNTED, .4, d), H)
    for s in ("S1", "S2", "S3"):
        c = {q: x for q, x in e.items() if s in x}
        if c:
            line(f"side version {s}", c, H, s); print(f"   M on the same quarters: {avg(c, 'M'):.2f}, won by {s} over M: {wins(c, s, 'M')} of {len(c)}")
            line(f"side version {s}, last 8", dict(sorted(c.items())[-8:]), H, s)
    loo = {q: (avg({k: x for k, x in e.items() if k != q}, "M"), avg({k: x for k, x in e.items() if k != q}, H)) for q in e}
    print("leave one out: M miss", round(min(x[0] for x in loo.values()), 2), "to", round(max(x[0] for x in loo.values()), 2), "| ratio to rival", round(min(x[0] / x[1] for x in loo.values()), 2), "to", round(max(x[0] / x[1] for x in loo.values()), 2))
    print("signed last-8 misses of M:", [round(x["M"], 1) for x in last8.values()])
    al = run(quarters("2014Q4", "2026Q3"))
    line("all quarters with data, 2020 to 2023 included", al, H)
    leads = [(REL[q] - end(q)).days for q in e]
    print("days from quarter end to release: min", min(leads), "middle", sorted(leads)[len(leads) // 2], "max", max(leads))
    cl = [(REL[q] - CD[q]).days for q in e if q in CD]
    if cl:
        print("days from Copec release to Quinenco release: min", min(cl), "middle", sorted(cl)[len(cl) // 2], "max", max(cl), "| under 5:", [q for q in e if q in CD and (REL[q] - CD[q]).days < 5])
    if SHOW:
        for q, x in al.items():
            print(q, "*" if q in COUNTED else " ", {k: round(v, 1) for k, v in x.items()})
