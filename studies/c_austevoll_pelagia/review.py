"""Independent review of c_austevoll_pelagia, 28 December 2026. Own code, written from frozen_choices.json; score.py is not imported.
Landings are read again from the raw yearly files (local cache data/review/own.parquet, made by data/review/agg.py).

ADDED RIVALS, written down and committed before any of them was scored. No plant names. An added rival may lower the word, never raise it.
 1 species x season: the fitted weights (mackerel, the rest), times how the year-ago quarter came out against the same weights
 2 species, season counted more: weights fitted on the past, quarters of the same season counting four times
 3 three groups: mackerel, all herring, the rest; weights fitted on the past, none below nil
 4 species, fitted on shares: the same two weights, fitted so that every past quarter counts alike whatever its size
 5 species, last 8 quarters only; 6 species, last 12 quarters only
 7 national x share of the same season, average of two years; 8 of three years; 9 national x share of last eight quarters
10 district: south (codes R, H, V, SF, M) and north (N, NT, T, F, others), two weights fitted on the past, none below nil
11 district x season: rival 10 times how the year-ago quarter came out against it
12 Austevoll's estimate updated: what is left of it x this quarter's national landings / (the same + the remaining quarters of last year)
13 the same, with last year's remaining quarters moved by this year's national growth so far (quarters 1 to k against last year's)
14 the estimate's leftover in fourth quarters, the fitted weights in the others
15 half rival 1, half the fitted weights; 16 half rival 1, half rival 12; 17 half fitted weights, half rival 12; 18 half rival 1, half national x share a year ago
19-20 the two hardest mixes the tester made up afterwards (half estimate by two years' seasons, half fitted; half fitted, half 'mackerel, herring, capelin' x share a year ago)
Year ago x national growth is the same thing as national x share a year ago, which was already there."""
import csv, datetime as dt, re, statistics as st, sys
import numpy as np, pandas as pd
FEW = 8
D = dt.date.fromisoformat
rd = lambda f: list(csv.DictReader(open("data/" + f, encoding="utf8")))
n_ = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
nm_ = lambda q: f"{q // 4}Q{q % 4 + 1}"
rep = {n_(r["quarter"]): float(r["value"]) for r in rd("reported.csv")}; rel = {n_(r["quarter"]): D(r["released"]) for r in rd("reported.csv")}
est = [(int(r["year"]), D(r["printed"]), float(r["value"])) for r in rd("estimates.csv")]
def qend(q): y, k = divmod(q + 1, 4); return dt.date(y, 3 * k + 1, 1) - dt.timedelta(1)
d = pd.read_parquet("data/review/own.parquet"); d["q"] = d.t.dt.year * 4 + d.t.dt.quarter - 1; d = d[d.q >= 2014 * 4]
ends = {q: pd.Timestamp(qend(q)) for q in d.q.unique()}
d["left"] = (d.q.map(ends) - d.t).dt.days; d["after"] = (d.v - d.q.map(ends)).dt.days
CORE = "R150 SF104 SF189 SF72 N1036 N830 M314 T212".split()
Y = d.t.dt.year
def plants(extra_out=(), f633=(2014, 2026), r131=(2014, 2026), floro=(2014, 2016), h50=(2014, 2020)):
    m = d.plant.isin([p for p in CORE if p not in extra_out])
    for p, (a, b) in {"F633": f633, "R131": r131, "H50": h50, "R79": (2015, 2017), "T274": (2014, 2015), "SF225": floro}.items(): m |= (d.plant == p) & Y.between(a, b)
    return m & (d.land == "NOR")
add = lambda m: d[m].groupby("q").w.sum().reindex(range(2014 * 4, 2026 * 4 + 4), fill_value=0.0).to_dict()
sp = d.sp.fillna("").str.lower(); nor = d.land == "NOR"
herr = sp.str.contains("sild") & ~sp.str.contains("strømsild|vassild"); mack = sp == "makrell"
own, nat, mac, her, main, alln = add(plants()), add(nor), add(nor & mack), add(nor & herr), add(nor & (mack | herr | sp.str.contains("lodde"))), add(d.w > -9)
rest = {q: nat[q] - mac[q] for q in nat}; rest3 = {q: rest[q] - her[q] for q in nat}
let = d.plant.fillna("").str.extract(r"^([A-ZÆØÅ]+)")[0]; south = add(nor & let.isin(["R", "RBRB", "H", "HBRB", "V", "SF", "SFBRB", "M", "MBRB", "MBFB"])); north = {q: nat[q] - south[q] for q in nat}

def known(q):                                              # reported quarters in print ten days after q ended
    on = qend(q) + dt.timedelta(10); return [i for i in range(8056, q) if i in rep and (i < 8060 or rel[i] <= on)]
def ours(q, L=own, Lq=None): b = range(q - 4, q); return (Lq or L)[q] * sum(rep[i] for i in b) / sum(L[i] for i in b)
def nnls(X, y):                                            # least squares, no weight below nil, by trying every subset
    best = None; k = X.shape[1]
    for s in range(1, 2 ** k):
        c = [i for i in range(k) if s >> i & 1]; w = np.zeros(k); w[c] = np.linalg.lstsq(X[:, c], y, rcond=None)[0]
        if (w >= 0).all():
            e = ((X @ w - y) ** 2).sum()
            if best is None or e < best[0]: best = (e, w)
    return best[1]
def fit(q, cols, past=None, wt=None, neg=True):
    ks = known(q)
    if past: ks = ks[-past:]
    if len(ks) < FEW: return {i: nat[i] * sum(rep[j] for j in range(q - 4, q)) / sum(nat[j] for j in range(q - 4, q)) for i in nat}
    X, y = np.array([[c[i] for c in cols] for i in ks]), np.array([rep[i] for i in ks]); s = np.sqrt([wt(i) for i in ks]) if wt else np.ones(len(ks))
    b = np.linalg.lstsq(X * s[:, None], y * s, rcond=None)[0] if neg else nnls(X * s[:, None], y * s)
    return {i: max(sum(w * c[i] for w, c in zip(b, cols)), 0) for i in nat}
def seas(q, f): return f[q] * rep[q - 4] / f[q - 4] if f[q - 4] > 0 else f[q]
def estimate(q):
    y, k = divmod(q, 4); on = qend(q) + dt.timedelta(10); e = [v for yy, p, v in sorted(est) if yy == y and p <= on]
    return (max(e[-1] - sum(rep[y * 4 + i] for i in range(k)), 0), y * 4, k) if e else None
def split(q, m):                                           # leftover by the seasons of the last m years
    e = estimate(q)
    if not e: return rep[q - 4]
    s = [rep[q - 4 * j] / sum(rep[e[1] - 4 * j + i] for i in range(e[2], 4)) for j in range(1, m + 1) if q - 4 * j >= 8056 and q - 4 * j in rep]
    return e[0] * st.mean(s)
def upd(q, grow):
    e = estimate(q)
    if not e: return rep[q - 4]
    lo, y0, k = e; later = sum(nat[y0 - 4 + i] for i in range(k + 1, 4)); g = sum(nat[y0 + i] for i in range(k + 1)) / sum(nat[y0 - 4 + i] for i in range(k + 1)) if grow else 1
    return lo * nat[q] / (nat[q] + later * g)
def rivals(q):
    b = range(q - 4, q); sh4 = lambda c: c[q] * sum(rep[i] for i in b) / sum(c[i] for i in b); shy = lambda c: c[q] * rep[q - 4] / c[q - 4]
    F = fit(q, [mac, rest]); f = F[q]; ya = rep[q - 4]
    old = {"fitted weights": f, "national x share a year ago": shy(nat), "national x share of last four": sh4(nat), "main kinds x share of last four": sh4(main), "main kinds x share a year ago": shy(main), "with landings abroad x share of last four": sh4(alln),
           "year ago": ya, "year ago + share x change": max(ya + sum(rep[i] for i in b) / sum(nat[i] for i in b) * (nat[q] - nat[q - 4]), 0), "estimate, seasons of 2 years": split(q, 2), "half fitted, half estimate (1 year)": (f + split(q, 1)) / 2}
    ss = [rep[q - 4 * j] / nat[q - 4 * j] for j in (1, 2, 3) if q - 4 * j >= 8056]; k8 = range(max(q - 8, 8056), q)
    G = fit(q, [south, north], neg=False); s1 = seas(q, F); u = upd(q, False)
    new = {"1 species x season": s1, "2 species, season counted more": fit(q, [mac, rest], wt=lambda i: 4 if (q - i) % 4 == 0 else 1)[q], "3 three groups": fit(q, [mac, her, rest3], neg=False)[q],
           "4 species, fitted on shares": fit(q, [mac, rest], wt=lambda i: 1 / rep[i] ** 2)[q], "5 species, last 8": fit(q, [mac, rest], past=8)[q], "6 species, last 12": fit(q, [mac, rest], past=12)[q],
           "7 national x season share, 2 years": nat[q] * st.mean(ss[:2]), "8 national x season share, 3 years": nat[q] * st.mean(ss), "9 national x share of last eight": nat[q] * sum(rep[i] for i in k8) / sum(nat[i] for i in k8),
           "10 district": G[q], "11 district x season": seas(q, G), "12 estimate updated": u, "13 estimate updated, growth": upd(q, True), "14 estimate in Q4, fitted else": estimate(q)[0] if q % 4 == 3 else f,
           "15 half 1, half fitted": (s1 + f) / 2, "16 half 1, half 12": (s1 + u) / 2, "17 half fitted, half 12": (f + u) / 2, "18 half 1, half share a year ago": (s1 + shy(nat)) / 2,
           "19 half fitted, half estimate (2 years)": (f + split(q, 2)) / 2, "20 half fitted, half main kinds a year ago": (f + shy(main)) / 2}
    return old, new
QS = [q for q in range(8060, 8108) if q in rep and not 2020 <= q // 4 <= 2023]
def duel(o, x, qs=QS):                                     # both measures: (won, last 8, our miss, its miss, word)
    av = st.mean(rep[q] for q in qs); out = []; w = [abs(o[q] - rep[q]) < abs(x[q] - rep[q]) for q in qs]
    for den in (lambda q: av, lambda q: rep[q]):
        a = st.mean(abs(o[q] - rep[q]) / den(q) for q in qs); b = st.mean(abs(x[q] - rep[q]) / den(q) for q in qs); W, L8 = sum(w), sum(w[-8:])
        g = lambda W, L8: "worth building" if W / len(qs) >= .7 and L8 >= 5 and a < b else "caution" if a <= .9 * b and W / len(qs) >= .5 else "skip"
        out.append((W, L8, a, b, "caution (held)" if g(W, L8) == "worth building" != g(W - 1, L8 - 1) else g(W, L8)))
    return out
line = lambda r: " | ".join(f"won {w} last8 {l} {a:.2%} v {b:.2%} {g}" for w, l, a, b, g in r)

if __name__ == "__main__":
    O = {q: ours(q) for q in QS}; R = {q: rivals(q) for q in QS}
    print("1. REBUILD:", len(QS), "quarters; own landings against data/landings.csv, largest gap in 1,000 t:", end=" ")
    L = {n_(r["quarter"]): r for r in rd("landings.csv")}; print(max(abs(float(L[q][c]) - v[q]) for q in L for c, v in (("own", own), ("nat", nat), ("natmac", mac), ("natmain", main), ("natall", alln)) if q in v).__round__(4))
    lead = [(rel[q] - qend(q)).days - 10 for q in QS]; print("lead days", min(lead), st.median(lead), max(lead))
    for i, t in ((0, "rivals already there"), (1, "ADDED rivals")):
        print("\n" + t + ": share of average quarter | of the quarter itself")
        for k in R[QS[0]][i]: print(f"  {k:45s}", line(duel(O, {q: R[q][i][k] for q in QS})))
