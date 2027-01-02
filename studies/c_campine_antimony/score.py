"""Scores the frozen rule (frozen_choices.json). Reads, from data/ (not tracked): prints.csv (period, foot, antimony, rest, group, printed), guidance.csv (half, group_sales, printed), flags.csv (half, reason),
trade.csv (series, month, eur, kg), eurofxref-hist.zip; and dates.csv (tracked: half, results). Prints averages and wins only; half by half goes to data/out_periods.csv."""
import csv, datetime as dt, io, pathlib, sys, zipfile
H = pathlib.Path(__file__).resolve().parent
rd = lambda p: list(csv.DictReader(open(H / p, encoding="utf-8")))
mean = lambda x: sum(x) / len(x)
ix = lambda s: int(s[:4]) * 2 + int(s[5]) - 1                     # '2016H1' -> number of the half-year
nm = lambda h: f"{h // 2}H{h % 2 + 1}"
months = lambda h: [h // 2 * 12 + h % 2 * 6 + i for i in range(6)]
day = dt.date.fromisoformat
results = {ix(r["half"]): day(r["results"]) for r in rd("dates.csv")}
flags = {ix(r["half"]): r["reason"] for r in rd("data/flags.csv")}
guide = {ix(r["half"]): (float(r["group_sales"]), day(r["printed"])) for r in rd("data/guidance.csv")}
P = {}
for r in rd("data/prints.csv"):
    P.setdefault((r["period"], r["foot"]), []).append(dict(A=float(r["antimony"]), R=float(r["rest"]), G=float(r["group"] or 0), d=day(r["printed"])))
for v in P.values(): v.sort(key=lambda x: x["d"])
T = {}
for r in rd("data/trade.csv"): T[(r["series"], int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1)] = (float(r["eur"]), float(r["kg"]))
with zipfile.ZipFile(H / "data/eurofxref-hist.zip") as z:
    u = {}
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
        if r["USD"] not in ("", "N/A"): u.setdefault(int(r["Date"][:4]) * 12 + int(r["Date"][5:7]) - 1, []).append(float(r["USD"]))
USD = {m: 1 / mean(v) for m, v in u.items()}                       # euros for one dollar
B21, B18 = 2021 * 12, ix("2018H2")


# ---------- trade ----------
def t(s, m, k): return T.get((s, m), (0.0, 0.0))[k]
def out_eu(s, m, k, gb): return t(s + "_EXT", m, k) - (0 if gb else t(s + "_GB", m, k))     # gb: Britain counted as outside
def export(h, gb, k=0, form="5+1"):
    M = months(h); w = [t("BE_X_WORLD", m, k) for m in M]; x = [out_eu("BE_X", m, k, gb) for m in M]
    return {"5+1": sum(w[:5]) + x[5], "5": sum(w[:5]), "out": sum(x), "6": sum(w), "scaled": sum(w[:5]) * (1 + x[5] / sum(x[:5]))}[form]
def price(s, M, gb): return sum(out_eu(s, m, 0, gb) for m in M) / sum(out_eu(s, m, 1, gb) for m in M)
def movers(h, hs):
    """every public series for the half h and the base halves hs, on one footing"""
    gb = h >= B21 // 6; al = [h, *hs]; lag = lambda g: [m - 3 for m in months(g)]
    o = {"metal price": {g: price("EU_M_METAL", months(g), gb) for g in al}, "metal price 3 months earlier": {g: price("EU_M_METAL", lag(g), gb) for g in al},
         "oxide import price": {g: price("EU_M_OXIDE", months(g), gb) for g in al}, "dollar": {g: mean([USD[m] for m in months(g)]) for g in al},
         "other EU makers' exports": {g: sum(out_eu("EU_X_OXIDE", m, 0, gb) - out_eu("BE_X", m, 0, gb) for m in months(g)) for g in al}}
    s = {g: export(g, gb, form="6") for g in hs}; s[h] = s[h - 1]; o["exports of the half before"] = s
    return o


# ---------- company ----------
def pick(period, foot, D):
    v = [x for x in P.get((period, foot), []) if x["d"] <= D]
    if not v: return None
    return v[-1] if abs((v[-1]["A"] + v[-1]["R"]) / (v[0]["A"] + v[0]["R"]) - 1) > .05 else v[0]
def half(h, foot, D):
    a = pick(nm(h), foot, D) if h % 2 == 0 else None
    if h % 2: 
        y, a1 = pick(f"{h // 2}FY", foot, D), pick(nm(h - 1), foot, D)
        a = {k: y[k] - a1[k] for k in "ARG"} if y and a1 else None
    return a and (a["A"], a["R"], a["G"])
def past(h, D):
    """antimony part, rest, group for every half before h that was in print on day D, on the footing of h; yearly figures / 2 stand in for halves never printed"""
    new = h >= B18; A, R, G = {}, {}, {}
    k = P[("2017H1", "new")][0]["A"] / P[("2017H1", "old")][0]["A"]
    for g in range(ix("2013H1"), h):
        v = half(g, "new" if new else "old", D); s = 1
        if v is None and new: v, s = half(g, "old", D), k
        if v is None:
            y = pick(f"{g // 2}FY", "old", D)
            if y is None: continue
            v = (y["A"] / 2, y["R"] / 2, y["G"] / 2)
        A[g], R[g], G[g] = v[0] * s, v[1], v[2]
    return A, R, G
def actual(h):
    f = "new" if h >= B18 else "old"; a = P[(nm(h - h % 2), f)][0]
    if h % 2 == 0: return a["A"] + a["R"]
    y = P[(f"{h // 2}FY", f)][0]; return y["A"] + y["R"] - a["A"] - a["R"]


def bases(X, h):
    L = X[h - 1]; av = lambda rs: mean([X[r] for r in rs if r in X])
    a = {"last half": L, **{f"average of last {n}": av(range(h - n, h)) for n in (2, 3, 4, 6, 8)}}
    z = [X[h - i] / X[h - i - 1] for i in (2, 4) if h - i - 1 in X]
    b = {"year ago": X[h - 2], "same half of 2 years": av([h - 2, h - 4]), "same half of 3 years": av([h - 2, h - 4, h - 6]),
         "year ago x latest growth": X[h - 2] * L / X[h - 3], "last x season": L * X[h - 2] / X[h - 3], "last x season of 2 years": L * mean(z)}
    return a, b


def rivals(h, D, A, R, G):
    both = {g: A[g] + R[g] for g in A}; MV = movers(h, list(A)); O = {}
    def put(mover, a, b, mix):
        for n, v in {**a, **b}.items(): O[(n, mover)] = v
        if mix:
            for i in a:
                for j in b: O[(f"half {i}, half {j}", mover)] = (a[i] + b[j]) / 2
    W, S, Z = bases(both, h), bases(A, h), bases(R, h); put("as it is", *W, True)
    for n, m in MV.items():
        now, B = m[h], bases({g: v for g, v in m.items() if g != h}, h); mix = n == "metal price"
        put(n + ", whole line", *[{k: w[k] * now / b[k] for k in w} for w, b in zip(W, B)], mix)
        put(n + ", antimony part", *[{k: s[k] * now / b[k] + z[k] for k in s} for s, b, z in zip(S, B, Z)], mix)
        if "price" in n:
            put(n + ", half, whole line", *[{k: w[k] * (1 + now / b[k]) / 2 for k in w} for w, b in zip(W, B)], mix)
            put(n + ", half, antimony part", *[{k: s[k] * (1 + now / b[k]) / 2 + z[k] for k in s} for s, b, z in zip(S, B, Z)], mix)
    g = guide[h][0] if h in guide and guide[h][1] <= D else None; L = h - 1
    gd = {"less the other part": g - (G[L] - both[L]), "x last share": g * both[L] / G[L]} if g else {}
    for n in ("less the other part", "x last share"):
        for src in ("as it is", "metal price, antimony part"):
            for k in [*W[0], *W[1]]:
                v = O[(k, src)]; O[(k, src + " | company's sales forecast " + n)] = gd.get(n, v); O[(k, src + " | half company's sales forecast " + n)] = (gd.get(n, v) + v) / 2
    return O


def ours(h, A, R):
    gb = h >= B21 // 6; E = lambda g, k=0, form="5+1": export(g, gb, k, form); L = h - 1; G = E(h) / E(L); Y = h - 2
    pr = lambda g: price("EU_M_METAL", months(g), gb); tt = A[L] + R[L]
    o = {"OURS": A[L] * G + R[L], "B1 whole line moved": tt * G, "B2 five months only": A[L] * E(h, form="5") / E(L, form="5") + R[L], "B3 outside the EU only": A[L] * E(h, form="out") / E(L, form="out") + R[L],
         "B4 year ago x exports": A[Y] * E(h) / E(Y) + R[Y], "B6 last two halves": (A[L] + A[L - 1]) / (E(L) + E(L - 1)) * E(h) + R[L], "B7 tonnes only": A[L] * E(h, 1) / E(L, 1) + R[L],
         "B8 Belgian price per tonne only": A[L] * (E(h) / E(h, 1)) / (E(L) / E(L, 1)) + R[L], "B9 half of the move": A[L] * (1 + G) / 2 + R[L], "B10 tonnes x metal price": A[L] * E(h, 1) / E(L, 1) * pr(h) / pr(L) + R[L],
         "B11 all six months (not in time everywhere)": A[L] * E(h, form="6") / E(L, form="6") + R[L], "B12 sixth month scaled up": A[L] * E(h, form="scaled") / E(L, form="scaled") + R[L]}
    o["B5 half OURS, half B4"] = (o["OURS"] + o["B4 year ago x exports"]) / 2
    return o


def verdict(w, n, l8, mo, mr):
    if n < 12: return "too few"
    f = lambda w, l: w / n >= .7 and l >= 5 and mo < mr
    if f(w, l8): return "bar for worth building met, capped at caution" if f(w - 1, l8 - 1) else "caution (one flipped win loses the bar)"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"


def build():
    rows = []
    for h in range(ix("2016H2"), ix("2026H1") + 1):
        m = months(h)[5]; end = dt.date(m // 12 + (m % 12 == 11), (m + 1) % 12 + 1, 1) - dt.timedelta(1); D = end + dt.timedelta(48)
        A, R, G = past(h, D); mid = 2020 <= h // 2 <= 2023; lead = (results[h] - D).days; why = flags.get(h, "") + (" lead" if lead < 5 else "")
        rows.append(dict(h=h, act=actual(h), lead=lead, mid=mid, ok=not why.strip(), why=why.strip(), f=ours(h, A, R), r=rivals(h, D, A, R, G)))
    return rows


def main():
    rows = build(); C = [r for r in rows if r["ok"] and not r["mid"]]; names = list(C[0]["r"]); O = lambda r: r["f"]["OURS"]; hard = []
    print("half-years worked out", len(rows), "| counted", len(C), "| left out outside 2020 to 2023", sum(not r["ok"] and not r["mid"] for r in rows), "| lead", sorted(r["lead"] for r in C), "| easy guesses", len(names) + 1)
    miss = lambda R, f, m: mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R]) / (1 if m == 0 else mean([r["act"] for r in R]))
    for m in (0, 1):
        rank = sorted(names, key=lambda n: miss(C, lambda r: r["r"][n], m)); a = rank[0]; b = next(n for n in rank if n[0] != a[0]); duo = ("average of the two hardest", f"{a} + {b}")
        for r in rows: r["r"][duo] = (r["r"][a] + r["r"][b]) / 2
        h = min([a, duo], key=lambda n: miss(C, lambda r: r["r"][n], m)); hard.append(h)
        print(f"\n== measure {m + 1}: {'share of the half-year itself' if m == 0 else 'share of the average half-year'} ==\nhardest without the signal:", h)
        for n in rank[:8]: print(f"   {100 * miss(C, lambda r: r['r'][n], m):5.2f}%  {n[0]} | {n[1]}")
        for lab, ok in (("nothing but past figures", lambda n: n[1] == "as it is"), ("with a public price, no company forecast", lambda n: "company" not in n[1] and ("price" in n[1] or n[1].startswith("dollar")))):
            q = min((n for n in names if ok(n)), key=lambda n: miss(C, lambda r: r["r"][n], m)); print(f"  hardest {lab}: {100 * miss(C, lambda r: r['r'][q], m):.2f}%", q)

        def line(tx, Q, f=O, riv=None):
            riv = riv or (lambda r: r["r"][h])
            if not Q: return
            w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in Q]; mo, mr = miss(Q, f, m), miss(Q, riv, m)
            print(f"  {tx:<52} {sum(w):>2} of {len(w):<2} last8 {sum(w[-8:])}  {100 * mo:5.2f}% vs {100 * mr:5.2f}%  {verdict(sum(w), len(w), sum(w[-8:]), mo, mr)}")
        line("VERDICT: ours v hardest, counted", C); print(" views")
        for tx, Q in {"last 8": C[-8:], "before 2020": [r for r in C if r["h"] < ix("2020H1")], "from 2024": [r for r in C if r["h"] >= ix("2024H1")], "2020 to 2023 (not counted)": [r for r in rows if r["mid"]], "all half-years": rows,
                      "first halves": [r for r in C if r["h"] % 2 == 0], "second halves": [r for r in C if r["h"] % 2], "without July-December 2016": [r for r in C if r["h"] != ix("2016H2")], "without January-June 2018": [r for r in C if r["h"] != ix("2018H1")]}.items(): line(tx, Q)
        for n in (("last half", "as it is"), ("year ago", "as it is"), ("last half", "metal price, antimony part"), ("last half", "metal price, whole line")): line("ours v " + " | ".join(n), C, riv=lambda r: r["r"][n])
        lo = []
        for i in range(len(C)):
            Q = C[:i] + C[i + 1:]; lo.append((sum(abs(O(r) - r["act"]) < abs(r["r"][h] - r["act"]) for r in Q), miss(Q, O, m) / miss(Q, lambda r: r["r"][h], m)))
        print(f" leaving out any one half-year: wins {min(x[0] for x in lo)} to {max(x[0] for x in lo)} of {len(C) - 1}, our miss / rival's {min(x[1] for x in lo):.2f} to {max(x[1] for x in lo):.2f}")
        print(" grade B: each shorter form v hardest without the signal")
        for n in C[-1]["f"]: line(n, C, f=lambda r: r["f"][n])
        print(" grade B: ours v each shorter form")
        for n in C[-1]["f"]:
            if n != "OURS": line(n, C, riv=lambda r: r["f"][n])
        up = lambda f: sum((f(r) > r["r"][("last half", "as it is")]) == (r["act"] > r["r"][("last half", "as it is")]) for r in C); print(f" up or down on last half: ours right {up(O)} of {len(C)}, hardest {up(lambda r: r['r'][h])}")
    with open(H / "data/out_periods.csv", "w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); fn = list(C[-1]["f"]); w.writerow(["half", "counted", "why", "lead", "actual", *fn, "hard1", "hard2"])
        for r in rows: w.writerow([nm(r["h"]), r["ok"] and not r["mid"], r["why"], r["lead"], round(r["act"]), *[round(r["f"][n]) for n in fn], *[round(r["r"][x]) for x in hard]])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8"); main()
