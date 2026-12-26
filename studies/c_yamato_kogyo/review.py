"""review.py: the reviewer's own rebuild from the inputs (written before reading score.py)."""
import csv, io, json, sys, zipfile, datetime as D
from statistics import median, mean
from collections import defaultdict
sys.stdout.reconfigure(encoding="utf-8")
def qend(y, q): return f"{y}-" + ["03-31", "06-30", "09-30", "12-31"][q - 1]
def shift(e, n):
    y, m = int(e[:4]), int(e[5:7]); k = y * 4 + m // 3 - 1 + n; return qend(k // 4, k % 4 + 1)
day = D.date.fromisoformat
# --- Nucor: first filed values, straight from the saved SEC file
U = json.load(open("data/nucor.json"))["units"]["USD"]
first = {}
for x in sorted(U, key=lambda x: x["filed"]):
    n = (day(x["end"]) - day(x["start"])).days; e = day(x["end"])
    m = round((e.month - 1 + e.day / 31) / 3) or 4; y = e.year - (1 if m == 4 and e.month < 3 else 0)
    L = "Q" if n < 110 else "9M" if 250 < n < 290 else "Y" if n > 350 else "6M"
    first.setdefault((L, qend(y, m)), (x["val"], x["filed"], x["accn"]))
N, filed = {}, {}
for (L, e), v in first.items():
    if L == "Q" and e[5:7] != "12": N[e], filed[e] = v[0], v[1]
    if L == "Y" and ("9M", shift(e, -1)) in first:
        N[e], filed[e] = v[0] - first[("9M", shift(e, -1))][0], v[1]
# --- yen per dollar, ECB daily, quarter average
z = zipfile.ZipFile("data/eurofxref-hist-2026-12-23.zip"); acc = defaultdict(list)
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
    try: acc[qend(int(r["Date"][:4]), (int(r["Date"][5:7]) + 2) // 3)].append(float(r["JPY"]) / float(r["USD"]))
    except ValueError: pass
FX = {k: mean(v) for k, v in acc.items()}
diff = [(r["calendar_quarter_end"], r["nucor_partner_line_usd"], N.get(r["calendar_quarter_end"])) for r in csv.DictReader(open("signal.csv"))
        if N.get(r["calendar_quarter_end"]) != int(r["nucor_partner_line_usd"]) or filed[r["calendar_quarter_end"]] != r["filed"] or abs(FX[r["calendar_quarter_end"]] - float(r["yen_per_dollar"])) > .0002]
# --- steel stand-in
st = defaultdict(list)
for r in csv.DictReader(open("../c_stock_clock/prices.csv")):
    if r["ippi_hot_rolled_USD"]: st[qend(int(r["month"][:4]), (int(r["month"][5:]) + 2) // 3)].append(float(r["ippi_hot_rolled_USD"]))
ST = {k: mean(v) for k, v in st.items()}
# --- Yamato
F = {r["quarter_end"]: r for r in csv.DictReader(open("data/figures.csv", encoding="utf8"))}
f = lambda e, c: float(F[e][c]) if e in F and F[e][c] != "" else None
def single(col):
    o = {}
    for e in F:
        v = f(e, col); p = 0 if e[5:7] == "06" else f(shift(e, -1), col)
        if v is not None and p is not None: o[e] = v - p
    return o
E, ORD, OP = single("cum_equity"), single("cum_ordinary"), single("cum_operating")
REL = {e: F[e]["release_date"] for e in F}
# the year to March 2014 from the year-ago column, in print from the later report
for e in list(F):
    if e < "2015-04" :
        p = shift(e, -4); q = f(e, "cum_equity_prior"); b = 0 if e[5:7] == "06" else f(shift(e, -1), "cum_equity_prior")
        if q is not None and b is not None and p not in E: E[p] = q - b; REL[p] = REL[e]
sig = lambda t: shift(t, -1)
B = {e: N[sig(e)] * FX[sig(e)] / 1e6 for e in E if sig(e) in N}
def when(t): return max(filed[sig(t)], REL[shift(t, -1)])
def main(t, w=lambda e: 1, k=4, how=median, rem=None):
    d = when(t); w_ = w if callable(w) else (lambda e: w)
    past = [E[e] - w_(e) * B[e] for e in [shift(t, -i) for i in range(1, k + 1)] if e in E and e in B and REL[e] <= d]
    return w_(t) * B[t] + how(past)
def guide(t, half=None):
    """ordinary profit still to come in this quarter, and the same for operating profit"""
    p = shift(t, -1); m = t[5:7]; out = []
    for c, H, Y in (("cum_ordinary", "g_half_ord", "g_full_ord"), ("cum_operating", "g_half_op", "g_full_op")):
        h, y, done = f(p, H), f(p, Y), f(p, c)
        if m == "09" and h is None: h = None
        if m == "06": v = h / 2 if h is not None else y / 4 if y is not None else None
        if m == "09": v = h - done if h is not None else (y - done) / 3 if y is not None else None
        if m == "12": v = (y - done) / 2 if y is not None else None
        if m == "03": v = y - done if y is not None else None
        out.append(v)
    return out
def rivals(t):
    a = lambda i: E.get(shift(t, -i)) if shift(t, -i) in E and REL[shift(t, -i)] <= when(t) else None
    e1, e4, e5 = a(1), a(4), a(5); L4 = [a(i) for i in (1, 2, 3, 4) if a(i) is not None]; s = sig(t); s1 = shift(s, -1)
    r = {"R1 last quarter": e1, "R2 year ago": e4, "R6 average of four": mean(L4), "R7 median of four": median(L4)}
    if e4 is not None: r["R5 half and half"] = (e1 + e4) / 2
    if e4 is not None and e5 is not None:
        r["R4 year ago + latest change"] = e4 + e1 - e5; r["R3 year ago x growth"] = e4 * e1 / e5 if e1 > 0 and e5 > 0 else r["R4 year ago + latest change"]
    r["R8 last, moved by yen"] = e1 * FX[s] / FX[s1]
    r["R9 no Nucor"] = median([a(i) / FX[sig(shift(t, -i))] for i in (1, 2, 3, 4) if a(i) is not None]) * FX[s]
    if s in ST: r["R10 last x steel x yen"] = e1 * FX[s] / FX[s1] * ST[s] / ST[s1]
    o, p = guide(t); q = shift(t, -1)
    if o is not None and q in OP and q in ORD:
        r["G1"] = o - OP[q]; r["G2"] = o - (ORD[q] - E[q]); r["G3"] = o - p - (ORD[q] - OP[q] - E[q])
    return r
T = sorted(e for e in F if e >= "2014-06" and sig(e) in N)
M = {t: main(t) for t in T}; R = {t: rivals(t) for t in T}
counted = [t for t in T if t >= "2015-03-31" and not "2020-01" <= t <= "2023-12-31"]
def show(name, qs, a, b):
    qs = [t for t in qs if a.get(t) is not None and b.get(t) is not None]
    if not qs: return
    x = [abs(a[t] - E[t]) for t in qs]; y = [abs(b[t] - E[t]) for t in qs]; w = sum(i < j for i, j in zip(x, y))
    print(f"{name:52s} n {len(qs):2d}  closer {w:2d} ({w/len(qs):.0%})  last 8 {sum(i<j for i,j in zip(x[-8:],y[-8:]))}  miss {mean(x):6.0f} v {mean(y):6.0f} ({1-mean(x)/mean(y):+.0%})  median {median(x):5.0f} v {median(y):5.0f}")
    return mean(x), mean(y), w, len(qs)
col = lambda k: {t: R[t].get(k) for t in T}
if __name__ == "__main__":
    print("signal.csv against my rebuild, differences:", diff or "none")
    print("counted", len(counted))
    for k in ["R1 last quarter", "R2 year ago", "R3 year ago x growth", "R4 year ago + latest change", "R5 half and half", "R6 average of four", "R7 median of four", "R8 last, moved by yen", "R9 no Nucor", "R10 last x steel x yen", "G1", "G2", "G3"]:
        show("main v " + k, counted, M, col(k))
    import random
    G1 = col("G1"); q29 = [t for t in counted if G1[t] is not None]
    gain = {t: abs(G1[t] - E[t]) - abs(M[t] - E[t]) for t in q29}; tot = sum(gain.values())
    DET = open("data/review_detail.txt", "w", encoding="utf8")
    print("\nTHE 29 QUARTERS: figures in data/review_detail.txt (kept local) (gain = company forecast's miss less ours, million yen)")
    for t in q29: print(f"  {t} actual {E[t]:7.0f}  ours {M[t]:7.0f}  company {G1[t]:7.0f}  gain {gain[t]:+6.0f}", file=DET)
    top = sorted(gain, key=lambda t: -gain[t])[:3]; print(f"total gain {tot:.0f}; the three best quarters give {sum(gain[t] for t in top):.0f}: {top}; closest calls: {sorted((round(abs(g)), t) for t, g in gain.items())[:5]}")
    ver = lambda r: "caution" if r and r[0] <= .9 * r[1] and 2 * r[2] >= r[3] else "skip"
    print("\nLEAVE OUT ONE QUARTER")
    o = []
    for x in q29:
        k = [t for t in q29 if t != x]; a = mean(abs(M[t] - E[t]) for t in k); b = mean(abs(G1[t] - E[t]) for t in k); w = sum(gain[t] > 0 for t in k); o.append((1 - a / b, w, x))
    print(f"  margin from {min(o)[0]:.1%} ({min(o)[2]}) to {max(o)[0]:.1%}; wins {min(i[1] for i in o)} to {max(i[1] for i in o)} of 28")
    print("\nLEAVE OUT ONE YEAR TO MARCH")
    fy = lambda t: int(t[:4]) + (t[5:7] != "03")
    for y in sorted({fy(t) for t in q29}): r = show(f"without the year to March {y}", [t for t in q29 if fy(t) != y], M, G1); print("      ->", ver(r))
    print("\nOTHER CUTS")
    loss = ["2024-12-31", "2025-06-30"]
    for nm, qs in {"without the two loss quarters": [t for t in q29 if t not in loss], "without them and the quarter after each": [t for t in q29 if t not in loss + ["2025-03-31", "2025-09-30"]], "2015 to 2019": [t for t in q29 if t < "2020"], "2024 on": [t for t in q29 if t > "2024"], "last 8": q29[-8:]}.items():
        r = show(nm, qs, M, G1); print("      ->", ver(r))
    print("\nTHE COMPANY FORECAST REPAIRED (papers already in data/, and stronger readings)")
    r = show("0 as scored", counted, M, G1)
    X = {r["quarter_end"]: {k: v for k, v in r.items() if k.startswith("g_") and v} for r in csv.DictReader(open("data/review_forecasts.csv", encoding="utf8"))}
    FOUND = ("2014-12-31", "2016-03-31", "2016-06-30")
    def put(on):
        for e in FOUND: F[e].update(X[e] if on else dict.fromkeys(X[e], ""))
    put(True)
    G = {t: rivals(t).get("G1") for t in T}; r = show("1 with the 3 forecasts found in the study's own papers", counted, M, G); print("      ->", ver(r))
    F["2015-12-31"].update(X["2015-12-31"]); Gx = {t: rivals(t).get("G1") for t in T}
    r = show("2 as 1, and January 2016 forecast ASSUMED kept", counted, M, Gx); print("      ->", ver(r)); F["2015-12-31"].update(g_full_ord="", g_full_op="")
    Gl = dict(G); Gl["2025-06-30"] -= 4800
    r = show("3 as 1, rival also told of the June 2025 loss", counted, M, Gl); print("      ->", ver(r))
    Ml = dict(M); Ml["2025-06-30"] -= 4800
    r = show("4 as 3, and ours told too", counted, Ml, Gl); print("      ->", ver(r))
    def alt(kind):
        o = {}
        for t in T:
            g, p = guide(t); L = [shift(t, -i) for i in (1, 2, 3, 4) if shift(t, -i) in ORD and shift(t, -i) in OP and shift(t, -i) in E]
            if g is None or not L: continue
            oth = [ORD[x] - OP[x] - E[x] for x in L]; op = [OP[x] for x in L]
            o[t] = {"mid op": g - median(op), "mid op, mid other": g - median(op) - median(oth), "forecast op": g - p, "forecast op, mid other": g - p - median(oth), "last op, mid other": g - op[0] - median(oth), "year-ago op": g - OP[shift(t, -4)] if shift(t, -4) in OP else None}[kind]
        return o
    A = {k: alt(k) for k in ("mid op", "mid op, mid other", "forecast op", "forecast op, mid other", "last op, mid other", "year-ago op")}
    for k in A: r = show("company forecast, " + k, counted, M, A[k]); print("      ->", ver(r))
    last = col("R1 last quarter"); mid4 = col("R7 median of four"); nn = col("R9 no Nucor")
    mix = lambda *x: {t: mean(v[t] for v in x) for t in T if all(v.get(t) is not None for v in x)}
    print("\nSIMPLE BLENDS")
    BL = {"half last quarter, half company": mix(last, G), "half middle of four, half company": mix(mid4, G), "last, middle of four, company": mix(last, mid4, G), "half last, half company (mid op)": mix(last, A["mid op"]), "half no-Nucor formula, half company": mix(nn, G)}
    for k in BL: r = show(k, counted, M, BL[k]); print("      ->", ver(r))
    show("ours half and half with company, against company", counted, mix(M, G), G)
    print("\nWHAT NUCOR ADDS: the same formula with no Nucor")
    r0 = {}
    for t in T:
        r0[t] = median([E[shift(t, -i)] for i in (1, 2, 3, 4) if shift(t, -i) in E and REL[shift(t, -i)] <= when(t)])
    for nm, qs in {"counted": counted, "2015 to 2019": [t for t in counted if t < "2020"], "2024 on": [t for t in counted if t > "2024"], "without the two loss quarters": [t for t in counted if t not in loss]}.items():
        show(nm + ": v no Nucor, dollars", qs, M, nn)
    show("counted: v no Nucor, yen", counted, M, r0)
    dn = [(B[t] - B[shift(t, -1)], E[t] - E[shift(t, -1)]) for t in counted if shift(t, -1) in B and t not in ("2024-12-31", "2025-03-31")]
    mx, my = mean(a for a, b in dn), mean(b for a, b in dn); print(f"  change in Nucor's line against change in Yamato's, {len(dn)} quarters without the big loss and the next: correlation {sum((a-mx)*(b-my) for a,b in dn)/(sum((a-mx)**2 for a,b in dn)*sum((b-my)**2 for a,b in dn))**.5:.2f}, same direction {sum(a*b>0 for a,b in dn)}")
    print("\nTHE 2017 ACCOUNTING YEAR ON ONE BASIS (January to March 2017 less the nine months as restated a year later)")
    sv = E["2017-03-31"]; E["2017-03-31"] = f("2017-03-31", "cum_equity") - f("2017-12-31", "cum_equity_prior"); M2 = {t: main(t) for t in T}; G2 = {t: rivals(t).get("G1") for t in T}; r = show("one basis for that quarter", q29, M2, G2); print("      ->", ver(r)); E["2017-03-31"] = sv
    print("\nCHANCE"); random.seed(1); n = 20000; s = c = 0
    for _ in range(n):
        d = random.choices(q29, k=29); a = mean(abs(M[t] - E[t]) for t in d); b = mean(abs(G1[t] - E[t]) for t in d); w = sum(gain[t] > 0 for t in d); s += a < b; c += a <= .9 * b and 2 * w >= 29
    print(f"  redrawn 20,000 times: smaller miss {s/n:.0%}, 'caution' reached {c/n:.0%}")
    print("\nCALIFORNIA STEEL: weight on Nucor's line from January to March 2022 on")
    for k in (1, .9, .8, .7, .6, .5): m = {t: main(t, lambda e: k if e >= "2022-06" else 1) for t in T}; print(f"  weight {k}: miss {mean(abs(m[t]-E[t]) for t in counted):.0f} (31), {mean(abs(m[t]-E[t]) for t in counted if t > '2024'):.0f} (2024 on)")
    print("\nLIVE: October to December 2026")
    t = "2026-12-31"; s = sig(t); rm = [(shift(t, -i), round(E[shift(t, -i)] - B[shift(t, -i)])) for i in (1, 2, 3, 4)]
    print(f"  Nucor {N[s]/1e6:.0f}m filed {filed[s]}, yen {FX[s]:.2f}, product {N[s]*FX[s]/1e6:.0f}; middle bridge {median(v for _, v in rm):.0f}; forecast {N[s]*FX[s]/1e6 + median(v for _, v in rm):.0f}")
    g, _ = guide(t); print(f"  company: {g:.0f} still to come less {OP['2026-09-30']:.0f} = {g-OP['2026-09-30']:.0f}")
    e = [(t, round(E[t] - M[t])) for t in counted if t > "2024"]; print("  misses since 2024, smallest first:", sorted(abs(v) for _, v in e)); print("  bridges", rm, "misses", e, file=DET)
    print("  weights .8 and .6 give", *[round(k*N[s]*FX[s]/1e6 + median(E[shift(t,-i)] - k*B[shift(t,-i)] for i in (1,2,3,4))) for k in (.8, .6)])
    print("\nTHE PLAIN READING THE TEST LEFT OUT (P): the company's own ordinary profit forecast less its own operating profit forecast, each less what is done")
    P = A["forecast op"]; Pg = {t: abs(P[t] - E[t]) - abs(M[t] - E[t]) for t in counted if P.get(t) is not None}; q30 = list(Pg)
    for nm, qs in {"all 30": q30, "the test's own 29 quarters": q29, "2015 to 2019": [t for t in q30 if t < "2020"], "2024 on": [t for t in q30 if t > "2024"], "without the two loss quarters": [t for t in q30 if t not in loss], "without them and the quarter after each": [t for t in q30 if t not in loss + ["2025-03-31", "2025-09-30"]], "last 8": q30[-8:], "without the year to March 2017": [t for t in q30 if fy(t) != 2017]}.items():
        r = show("P: " + nm, qs, M, P); print("      ->", ver(r))
    put(False); P0 = alt("forecast op"); r = show("P: figures exactly as the test had them", counted, M, P0); print("      ->", ver(r))
    put(True)
    vs = []
    for x in q30:
        k = [t for t in q30 if t != x]; a = mean(abs(M[t] - E[t]) for t in k); b = mean(abs(P[t] - E[t]) for t in k); vs.append((round(1 - a / b, 3), sum(Pg[t] > 0 for t in k), x, "caution" if a <= .9 * b and 2 * sum(Pg[t] > 0 for t in k) >= 29 else "skip"))
    print("  leave out one quarter: margin", min(vs)[:3], "to", max(vs)[:3], "; caution in", sum(v[3] == "caution" for v in vs), "of 30")
    show("P against no Nucor", counted, P, nn); show("P against G1 (repaired)", counted, P, G)
    r = show("ours half and half with P, against P", counted, mix(M, P), P)
    r = show("ours half and half with P, against ours", counted, mix(M, P), M)
    print("  was the forecast in print by our forecast date in every counted quarter?", all(REL[shift(t, -1)] <= when(t) for t in q30))
    for t in q30: print(f"  {t} actual {E[t]:7.0f}  ours {M[t]:7.0f}  P {P[t]:7.0f}  gain {Pg[t]:+6.0f}", file=DET)
    F["2026-12-31"] = dict.fromkeys(F["2026-09-30"], ""); g, p = guide("2026-12-31"); print(f"  live P: {g:.0f} - {p:.0f} = {g-p:.0f}")
