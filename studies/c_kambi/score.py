"""Scores the fixed formula. Reads data/margins.csv (quarter, margin, ...), data/ranges.csv (printed, low, high, ...), data/signal.csv."""
import csv, datetime as dt, itertools, pathlib, sys
H = pathlib.Path(__file__).resolve().parent
D = H / "data"
LAB = {"last": "last quarter", "ya": "year ago", "a3": "average of last 3", "a4": "average of last 4", "a6": "average of last 6", "a8": "average of last 8",
       "all": "average of all past", "sq": "same-quarter average", "rng": "middle of Kambi's range", "rest": "range less what is done",
       "ls": "last + usual step", "as": "average of 4 + season", "yg": "year ago x latest growth", "dr": "average of 4 + drift"}


def idx(q):
    return int(q[:4]) * 4 + int(q[5]) - 1


def name(i):
    return f"{i // 4}Q{i % 4 + 1}"


def qend(i):
    y, q = i // 4, i % 4 + 1
    return dt.date(y + (q == 4), 1 if q == 4 else q * 3 + 1, 1) - dt.timedelta(1)


def read(sig=None):
    M = {idx(r["quarter"]): float(r["margin"]) for r in csv.DictReader(open(D / "margins.csv", encoding="utf-8")) if r["margin"]}
    R = sorted((dt.date.fromisoformat(r["printed"]), (float(r["low"]) + float(r["high"])) / 2) for r in csv.DictReader(open(D / "ranges.csv", encoding="utf-8")))
    if sig is None:
        sig = {r["quarter"]: {k: float(v) if v else None for k, v in r.items() if k != "quarter"} for r in csv.DictReader(open(D / "signal.csv", encoding="utf-8"))}
    return M, R, {idx(k): v for k, v in sig.items()}


def avg(x):
    return sum(x) / len(x)


def rivals(M, R, t):
    past = [M[i] for i in sorted(M) if i < t]
    f = {"last": M[t - 1], "ya": M[t - 4], "all": avg(past)}
    for n in (3, 4, 6, 8):
        f[f"a{n}"] = avg(past[-n:])
    same = [i for i in M if i < t and (t - i) % 4 == 0]
    f["sq"] = avg([M[i] for i in same])
    cut = qend(t) + dt.timedelta(5)
    r = [m for d, m in R if d <= cut]
    f["rng"] = r[-1] if r else f["a4"]
    for p in csv.DictReader(open(D / "pre.csv", encoding="utf-8")):      # margin told early by Kambi for this very quarter
        if idx(p["quarter"]) == t and dt.date.fromisoformat(p["printed"]) <= cut:
            f["rng"] = float(p["value"])
    done = [M[i] for i in range(t - t % 4, t)]
    f["rest"] = (4 * f["rng"] - sum(done)) / (4 - len(done))
    f["ls"] = f["last"] + avg([M[i] - M[i - 1] for i in same if i - 1 in M])
    gaps = [M[i] - avg([M[i - j] for j in range(1, 5)]) for i in same if all(i - j in M for j in range(1, 5))]
    f["as"] = f["a4"] + (avg(gaps) if gaps else 0)
    f["yg"] = f["ya"] * M[t - 1] / M[t - 5]
    f["dr"] = f["a4"] + .625 * (f["a4"] - avg(past[-8:-4]))
    base, av = ["last", "ya", "rng", "sq", "all"], ["a3", "a4", "a6", "a8"]
    for a, b in list(itertools.product(base, av)) + list(itertools.combinations(base, 2)):
        f[a + "+" + b] = (f[a] + f[b]) / 2
    return f


def before(S, t, c):
    v = [S[i][c] for i in range(t - 4, t) if i in S and S[i][c] is not None]
    return avg(v) if v else None


def slope(xy):
    if len(xy) < 3:
        return 0.
    xx = sum(x * x for x, _ in xy)
    return min(1., max(0., sum(x * y for x, y in xy) / xx)) if xx else 0.


def ours(M, S, t, c="F", form="main"):
    def x(i):
        if i not in S or S[i][c] is None:
            return None
        if form == "B1":
            return S[i][c]
        if form == "B2":
            return S[i][c] - S[i - 1][c] if i - 1 in S and S[i - 1][c] is not None else None
        b = before(S, i, c)
        return None if b is None else S[i][c] - b

    def base(i):
        if form == "B2":
            return M.get(i - 1)
        v = [M.get(i - j) for j in range(1, 5)]
        return None if None in v else avg(v)
    if x(t) is None:
        return None, None
    if form == "B6":
        k = .25
    else:
        end = min(t, idx("2017Q1")) if form == "B3" else t
        k = slope([(x(i), M[i] - base(i)) for i in sorted(M) if i < end and x(i) is not None and base(i) is not None])
    return base(t) + k * x(t), k


FORMS = {"main": ("F", "main"), "V1 goals": ("V1", "main"), "V2 fair odds": ("V2", "main"), "V3 strong favourites": ("V3", "main"),
         "B1 luck in average left": ("F", "B1"), "B2 from last quarter": ("F", "B2"), "B3 slope to 2016 only": ("F", "B3"),
         "B4 no expectation": ("B4", "main"), "B5 home wins": ("B5", "main"), "B6 slope 0.25 by hand": ("F", "B6")}


def counted(t):
    return not 2020 <= t // 4 <= 2023


def compute(M, R, S):
    T = [t for t in sorted(M) if t >= idx("2017Q1") and ours(M, S, t)[0] is not None]
    return T, {t: rivals(M, R, t) for t in T}, {n: {t: ours(M, S, t, *a) for t in T} for n, a in FORMS.items()}


def lab(k):
    return " + ".join(LAB[x] for x in k.split("+")) + (", half each" if "+" in k else "")


def verdict(n, w, l8, mo, mr):
    def raw(w, l8):
        if n < 12:
            return "too few quarters"
        if w / n >= .7 and l8 >= 5 and mo < mr:
            return "worth building"
        return "build with caution" if mo <= .9 * mr and w / n >= .5 else "skip"
    v = raw(w, l8)
    return "build with caution (one more loss breaks 'worth building')" if v == "worth building" and raw(w - 1, l8 - 1) != v else v


def judge(M, T, us, riv, own=False):
    """us {t: f}; riv {name: {t: f}} -> for both measures: hardest, misses, wins, last 8, verdict"""
    out = []
    m = avg([M[t] for t in T])
    for meas in (0, 1):
        miss = lambda f: 100 * avg([abs(f[t] - M[t]) / (M[t] if meas else m) for t in T])
        h = min(riv, key=lambda k: miss(riv[k]))
        W = [abs(us[t] - M[t]) < abs(riv[h][t] - M[t]) - 1e-9 for t in T]
        out.append((h, miss(us), miss(riv[h]), sum(W), sum(W[-8:]), verdict(len(T), sum(W), sum(W[-8:]), miss(us), miss(riv[h])), W))
    return out


def show(title, res, n, names=lab):
    print(title)
    for meas, (h, a, b, w, l8, v, W) in zip(("share of the average quarter", "share of the quarter itself"), res):
        print(f"  {meas}: ours {a:.1f}%, hardest = {names(h)} {b:.1f}%, won {w} of {n}, last 8: {l8} -> {v}")


if __name__ == "__main__":
    M, R, S = read()
    T, RV, F = compute(M, R, S)
    C = [t for t in T if counted(t)]
    names = list(RV[T[0]])
    riv = {k: {t: RV[t][k] for t in T} for k in names}
    us = {n: {t: F[n][t][0] for t in T} for n in F}
    print("Kambi, operator trading margin. Counted", len(C), "of", len(T), "quarters scored; rivals without match results:", len(names))
    res = judge(M, C, us["main"], riv)
    show("GRADE A, main formula", res, len(C))
    print("  won by quarter:", " ".join(name(t) + ("+" if w else "-") for t, w in zip(C, res[0][6])))
    print("  slope k by quarter:", " ".join(f"{name(t)}:{F['main'][t][1]:.2f}" for t in T))
    print("VERDICT (lower of the two):", sorted((r[5] for r in res), key=lambda v: ["skip", "too", "bui", "wor"].index(v[:3] if v != "skip" else "skip"))[0])
    b = {n: us[n] for n in us if n.startswith("B")}
    show("GRADE B, against our shorter forms", judge(M, C, us["main"], b), len(C), str)
    print("Every version against its hardest rival (share of average quarter; information):")
    for n in us:
        r = judge(M, C, us[n], riv)[0]
        print(f"  {n}: miss {r[1]:.1f}%, won {r[3]} of {len(C)}, last 8: {r[4]}")
    print("Rivals, miss as share of average quarter / of quarter itself / we win:")
    m = avg([M[t] for t in C])
    rows = []
    for k in names:
        e = [abs(riv[k][t] - M[t]) for t in C]
        rows.append((100 * avg(e) / m, 100 * avg([x / M[t] for x, t in zip(e, C)]), sum(abs(us["main"][t] - M[t]) < x - 1e-9 for x, t in zip(e, C)), lab(k)))
    for r in sorted(rows):
        print(f"  {r[0]:.1f} / {r[1]:.1f} / {r[2]}  {r[3]}")
    for ti, G in (("2017 to 2019", [t for t in C if t // 4 < 2020]), ("2024 on", [t for t in C if t // 4 > 2023]), ("2020 to 2023, not counted", [t for t in T if not counted(t)]), ("all", T)):
        for hh in sorted({r[0] for r in res}):
            print(f"  {ti}: against {lab(hh)}: ours {100 * avg([abs(us['main'][t] - M[t]) for t in G]) / avg([M[t] for t in G]):.1f}%, theirs {100 * avg([abs(riv[hh][t] - M[t]) for t in G]) / avg([M[t] for t in G]):.1f}%, won {sum(abs(us['main'][t] - M[t]) < abs(riv[hh][t] - M[t]) - 1e-9 for t in G)} of {len(G)}")
