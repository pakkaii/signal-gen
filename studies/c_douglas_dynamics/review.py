"""Independent rebuild from frozen_choices.json. Uses the raw files in data/ (company facts, saved releases, station snow), not the study's tables."""
import json, re, csv, html, datetime as dt, statistics as st, pathlib
H = pathlib.Path(__file__).resolve().parent; D = H / "data"; day = dt.date.fromisoformat
# ---- 1. sales, first filing of each period
G = json.load(open(D / "facts.json", encoding="utf-8"))["facts"]["us-gaap"]; F = {}
for tag in ("SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues", "SalesRevenueGoodsNet"):
    for x in G.get(tag, {}).get("units", {}).get("USD", []):
        if "start" in x: F.setdefault((x["start"], x["end"]), []).append((x["filed"], x["val"] / 1e6))
def first(a, b): v = F.get((a, b)); return min(v)[1] if v else None
def many(a, b): return sorted({round(v, 3) for _, v in F.get((a, b), [])})
S, NINE = {}, {}
for y in range(2010, 2027):
    NINE[y] = first(f"{y}-01-01", f"{y}-09-30")
    S[y, 2], S[y, 3] = first(f"{y}-04-01", f"{y}-06-30"), first(f"{y}-07-01", f"{y}-09-30")
    S[y, 1] = first(f"{y}-01-01", f"{y}-03-31")
    if S[y, 1] is None: S[y, 1] = first(f"{y}-01-01", f"{y}-06-30") - S[y, 2]
    Y = first(f"{y}-01-01", f"{y}-12-31"); S[y, 4] = None if Y is None else Y - NINE[y]
S = {k: v for k, v in S.items() if v is not None}
# ---- 2. outlooks, read again from the saved releases
def text(i):
    t = (D / "ir" / f"r{i}.html").read_text(encoding="utf-8", errors="replace")
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style).*?</\1>", "", t, flags=re.S))))
IDS = {(2010,4):166,(2012,1):135,(2012,4):126,(2013,1):123,(2013,4):114,(2014,1):109,(2014,4):101,(2015,1):95,(2015,4):86,(2016,1):82,(2016,4):70,(2017,1):66,(2017,4):57,(2018,1):54,
 (2018,4):45,(2019,1):42,(2019,4):31,(2020,1):26,(2021,1):10,(2021,4):181,(2022,1):184,(2022,4):195,(2023,1):198,(2023,4):207,(2024,1):211,(2024,4):222,(2025,1):226,(2025,4):239,(2026,1):242,(2026,4):250}
O = {}
for p, i in IDS.items():
    for m in re.finditer(r"[Nn]et [Ss]ales[^$]{0,160}?\$\s?(\d{3})(?:\.\d+)?\s?(?:million )?(?:to|and|-|–) \$?\s?(\d{3})(?:\.\d+)? million", text(i)):
        a, b = float(m[1]), float(m[2])
        if 15 <= b - a <= 70: O[p] = (a, b); break
given = {(int(r["for_period"][:4]), int(r["for_period"][-1])): (float(r["low_usd_m"]), float(r["high_usd_m"])) for r in csv.DictReader(open(H / "outlook.csv", encoding="utf-8"))}
print("outlooks read again: found", len(O), "of", len(IDS), "| different from outlook.csv:", {p: (O.get(p), given[p]) for p in given if O.get(p) != given[p]})
for p in given: O[p] = given[p] if p not in O else O[p]
mine = {f"{y}Q{q}": round(v, 3) for (y, q), v in S.items()}; tab = {r["period"]: float(r["net_sales_usd_m"]) for r in csv.DictReader(open(H / "reported.csv", encoding="utf-8"))}
print("sales different from reported.csv:", {k: (v, tab.get(k)) for k, v in mine.items() if abs(v - tab.get(k, 0)) > .0011}, "| nine months:", {y: (v, tab.get(f"{y}9M")) for y, v in NINE.items() if v and abs(v - tab[f"{y}9M"]) > .0011})
print("quarters or nine months later restated in the file:", {k: v for y in range(2010, 2027) for k, v in ((f"{y} Q1", many(f"{y}-01-01", f"{y}-03-31")), (f"{y} 9M", many(f"{y}-01-01", f"{y}-09-30")), (f"{y} year", many(f"{y}-01-01", f"{y}-12-31"))) if len(v) > 1})
# ---- 3. snow
SN = {}
for r in csv.DictReader(open(D / "snow_gsom.csv", encoding="utf-8")):
    if r["SNOW"].strip(): SN[r["STATION"], r["DATE"]] = float(r["SNOW"])
CT = sorted({c for c, _ in SN})
def q3(c, y, q, third=True):
    v = [SN.get((c, f"{y}-{m:02d}")) for m in ((1, 2, 3) if q == 1 else (10, 11, 12))]
    return None if None in v else v
CITYCOUNT = {}
def snow(p, back=10, how="mean", drop=()):
    y, q = p; r, tot, nor = [], 0, 0
    for c in CT:
        if c in drop: continue
        now = q3(c, y, q); old = [sum(v) for k in range(1, back + 1) if (v := q3(c, y - k, q))]
        if now is None or len(old) < 5: continue
        n = st.mean(old); r.append(sum(now) / n - 1); tot += sum(now); nor += n
    CITYCOUNT[p] = len(r)
    if len(r) < 9: return None
    return st.mean(r) if how == "mean" else st.median(r) if how == "median" else tot / nor - 1
# ---- 4. purchases, base, learning
BUY = [(dt.date(2014, 12, 31), 76), (dt.date(2016, 7, 15), 145)]
cut = lambda p: dt.date(p[0] + 1, 1, 10) if p[1] == 4 else dt.date(p[0], 4, 10)
def grown(k, d, buy=None):
    if k not in S: return None
    a = dt.date(k[0], 3 * k[1] - 2, 1); b = dt.date(k[0] + (k[1] == 4), k[1] * 3 % 12 + 1, 1); n = (b - a).days
    return S[k] + sum(s / 4 * min(n, max(0, (w - a).days)) / n for w, s in (BUY if buy is None else buy) if w <= d)
def share(p, n, q=1, add=True):
    s = []
    for k in range(1, n + 1):
        v = [grown((p[0] - k, i), cut(p), None if add else []) for i in (1, 2, 3, 4)]
        if None not in v: s.append(v[q - 1] / sum(v))
    return st.mean(s) if s else None
def base(p, l=.5, n=3, add=True, buy=None):
    if p not in O: return None
    o = O[p][0] + l * (O[p][1] - O[p][0])
    if p[1] == 4: return o - NINE[p[0]]
    s = share(p, n, 1, add); return None if s is None else o * s
ALLP = sorted(k for k in S if k[1] in (1, 4)); house = lambda p: 2020 <= p[0] <= 2023
def slope(p, X, least=3):
    t = [k for k in ALLP if k < p and not house(k) and base(k) is not None and X(k) is not None]
    return None if len(t) < least else max(0, sum(X(k) * (S[k] - base(k)) for k in t) / sum(X(k) ** 2 for k in t))
def main(p, X=snow, least=3):
    b, x, B = base(p), X(p), slope(p, X, least); return None if None in (b, x, B) else b + B * x
C = [p for p in ALLP if not house(p) and main(p) is not None]
nm = lambda p: f"{p[0]}Q{p[1]}"
miss = lambda f, p: abs(f(p) / S[p] - 1) * 100
avg = lambda f, P: st.mean(miss(f, p) for p in P); won = lambda f, g, P: sum(miss(f, p) < miss(g, p) for p in P)
def word(f, g, P):
    n, w, a, b, w8 = len(P), won(f, g, P), avg(f, P), avg(g, P), won(f, g, P[-8:])
    v = "too few" if n < 12 else "worth building" if w >= .7 * n and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= n / 2 else "skip"
    return f"{v}: {w} of {n}, {a:.2f}% v {b:.2f}%, last eight {w8}"
top = lambda p: base(p, 1, 1); mid = lambda p: base(p)
if __name__ == "__main__":
    print("\ncounted", len(C), [nm(p) for p in C]); print("cities in each counted reading:", sorted({snow(p) and CITYCOUNT[p] for p in C}))
    for p in ALLP:
        if not house(p) and p not in C: print("  not counted", nm(p), "outlook", O.get(p), "snow", None if snow(p) is None else round(snow(p), 2), "earlier periods to learn from", sum(k < p and not house(k) and base(k) is not None and snow(k) is not None for k in ALLP))
    print("\nMAIN v top of the outlook, last year's share:", word(main, top, C))
    print("PERIOD  main    top     middle  actual | errors in $m: main, top, difference (minus = ours closer)")
    for p in C: a, b = abs(main(p) - S[p]), abs(top(p) - S[p]); print(f"{nm(p)} {main(p):8.3f}{top(p):8.3f}{mid(p):8.3f}{S[p]:8.3f} | {a:7.3f}{b:7.3f}{a-b:8.3f}")
    print("\nEVERY READING OF THE OUTLOOK (main against each)")
    RV = {f"{a}, {b}, {c}": (lambda p, l=l, n=n, ad=ad: base(p, l, n, ad)) for a, l in (("low", 0), ("middle", .5), ("top", 1)) for b, n in (("3-year share", 3), ("last-year share", 1)) for c, ad in (("added back", True), ("as reported", False))}
    for k, f in sorted(RV.items(), key=lambda z: avg(z[1], C)): print(f"  {k:42s}", word(main, f, C))
    def joined(p):   # hardest picked on earlier periods only, no hindsight
        past = [k for k in ALLP if k < p and not house(k) and all(f(k) is not None for f in RV.values())]
        return RV["middle, 3-year share, added back"](p) if len(past) < 3 else min(RV.values(), key=lambda f: avg(f, past))(p)
    print("  picked before each quarter by the past record  ", word(main, joined, C))
    print("\nRIVALS NOBODY NAMED (made after the score, for information)")
    past = lambda p: [k for k in ALLP if k < p and not house(k) and base(k) is not None]
    def pb(p, same): t = [k for k in past(p) if not same or k[1] == p[1]]; return base(p) * st.mean(S[k] / base(k) for k in t) if t else base(p)
    def q4share(l, n): return lambda p: base(p, l, n) if p[1] == 1 else (O[p][0] + l * (O[p][1] - O[p][0])) * share(p, n, 4)
    def rest(p):
        if p[1] == 4: return base(p)
        return sum(O[p]) / 2 - sum(grown((p[0] - 1, i), cut(p)) for i in (2, 3, 4))
    back = lambda p: grown((p[0] - 1, p[1]), cut(p))
    NEW = {"three quarters up the range, last-year share": lambda p: base(p, .75, 1), "three quarters up, 3-year share": lambda p: base(p, .75, 3), "middle x usual percent miss": lambda p: pb(p, False), "middle x usual percent miss, by season": lambda p: pb(p, True),
        "Q4 as usual share of the outlook middle, 3 years": q4share(.5, 3), "Q4 as last year's share of the middle": q4share(.5, 1), "Q4 as last year's share of the top": q4share(1, 1),
        "Q1 = middle less last year's other quarters": rest, "half outlook middle, half year ago": lambda p: (mid(p) + back(p)) / 2, "half outlook top, half year ago": lambda p: (top(p) + back(p)) / 2,
        "middle for Q4, top with last-year share for Q1": lambda p: mid(p) if p[1] == 4 else top(p), "last quarter with purchases added back": lambda p: grown((p[0], p[1] - 1) if p[1] > 1 else (p[0] - 1, 4), cut(p)) }
    def step(p):
        d = cut(p); pr = lambda k: (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 4)
        r = [grown((p[0] - j, p[1]), d) / grown(pr((p[0] - j, p[1])), d) for j in (1, 2, 3) if grown(pr((p[0] - j, p[1])), d) and grown((p[0] - j, p[1]), d)]
        return grown(pr(p), d) * st.mean(r)
    NEW["last quarter (added back) x usual step"] = step
    for k, f in sorted(NEW.items(), key=lambda z: avg(z[1], C)): print(f"  {k:50s}", word(main, f, C))
    print("\nTHE TWO QUARTERS THE IDEA CHECK EXPECTED (one or two learning periods only; information)")
    for p in ((2012, 1), (2012, 4)): print(" ", nm(p), "main", round(main(p, least=1), 2), "top", round(top(p), 2), "middle", round(mid(p), 2), "actual", round(S[p], 2), "ours closer than top:", miss(lambda k: main(k, least=1), p) < miss(top, p))
    m1 = lambda p: main(p, least=1); P21 = sorted(C + [(2012, 1), (2012, 4)]); print("  21 quarters:", word(m1, top, P21)); print("  best outlook reading on the 21:", min((round(avg(f, P21), 2), k) for k, f in RV.items())); P20 = sorted(C + [(2012, 1)]); print("  with Q1 2012 only:", word(m1, top, P20))
    print("  each reading of the outlook on the 20 quarters with Q1 2012:")
    for k, f in sorted(RV.items(), key=lambda z: avg(z[1], P20))[:4]: print("     ", k, "|", word(m1, f, P20))
    for k in ("Q4 as last year's share of the top", "middle for Q4, top with last-year share for Q1"): print("      unnamed:", k, "|", word(m1, NEW[k], P20) if S.get((2010, 4)) else "")
    print("\nNEIGHBOURS OF THE CHOICES (after the score)")
    def var(label, f): print(f"  {label:44s}", word(f, top, C))
    for n in (5, 7, 12, 15): var(f"normal over {n} years", lambda p, n=n: main(p, X=lambda k: snow(k, back=n)))
    var("median city", lambda p: main(p, X=lambda k: snow(k, how="median"))); var("total inches", lambda p: main(p, X=lambda k: snow(k, how="tot")))
    for f_ in (5, 10, 15, 20): var(f"no learning, ${f_}m for double snow", lambda p, f_=f_: base(p) + f_ * snow(p))
    var("only three years' share as reported in ours", lambda p: base(p, .5, 3, False) + slope(p, snow) * snow(p)); var("last-year share in ours", lambda p: base(p, .5, 1) + slope(p, snow) * snow(p))
    keep = list(BUY)
    for lab, w in (("no purchases added back on either side", []), ("Dejana dated 18 July 2016", [keep[0], (dt.date(2016, 7, 18), 145)]), ("both purchases 20% smaller", [(a, b * .8) for a, b in keep]), ("both purchases 20% larger", [(a, b * 1.2) for a, b in keep])): BUY[:] = w; var(lab, main)
    BUY[:] = keep
    # a future-proof check: does learning or the normal look ahead?
    print("\nLOOK-AHEAD TEST: every figure after each forecast date wiped, main worked out again")
    S0, SN0, NI, bad = dict(S), dict(SN), dict(NINE), []
    want = {p: main(p) for p in C}
    for p in C:
        S.clear(); S.update({k: v for k, v in S0.items() if k < p}); last = f"{p[0]}-{3 if p[1] == 1 else 12:02d}"
        SN.clear(); SN.update({k: v for k, v in SN0.items() if k[1] <= last}); ALLP[:] = sorted([k for k in S if k[1] in (1, 4)])
        if abs(main(p) - want[p]) > 1e-9: bad.append(nm(p))
        S.clear(); S.update(S0); SN.clear(); SN.update(SN0); ALLP[:] = sorted(k for k in S if k[1] in (1, 4))
    print("  changed:", bad)
    r = lambda P: word(main, top, P); print("\nLEAVE ONE OUT, top of outlook kept:", {nm(x): r([p for p in C if p != x]).split(",")[0] for x in C})
    print("without 2014Q1:", r([p for p in C if p != (2014, 1)])); print("v middle with last-year share, without 2014Q1:", word(main, lambda p: base(p, .5, 1), [p for p in C if p != (2014, 1)])); print("v middle without 2014Q1:", word(main, mid, [p for p in C if p != (2014, 1)]))
