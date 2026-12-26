"""Independent review, 26 December 2026. Written from frozen_choices.json, not from score.py. Reads the local files in data/.
Run with the project's own Python: python review.py > out_review.txt"""
import csv, glob, math, pathlib, re, sys, warnings
import pandas as pd
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
N = lambda v: " ".join(str(v).split()).upper()

# ---------- 1. registrations, read again from the detailed list of every sheet
def sheet(f):
    x = pd.read_excel(f, sheet_name=None, header=None); d = next((x[k] for k in x if k.strip().startswith("Uued s")), None)
    side = next((x[k] for k in x if k.strip().startswith("Sõidu-uus")), None); out = {}
    if d is not None:
        h = next((i for i in range(8) if {"MARK", "KATEGOORIA"} <= {N(v) for v in d.iloc[i]}), None)
        if h is not None:
            c = [N(v) for v in d.iloc[h]]; a, m = c.index("KATEGOORIA"), c.index("MARK")
            k = max([i for i, v in enumerate(c) if v in ("KOKKU", "ARV", "KOGUS", "SÕIDUKEID")] or [max(i for i, v in enumerate(c) if v != "NAN")]); b = d.iloc[h + 1:]
            q = pd.to_numeric(b[k], errors="coerce").fillna(0); cat, mk = b[a].map(N), b[m].map(N)
            car = cat.isin(["M1", "M1G"]); kia = mk.str.startswith("KIA")
            out = {"kia": int(q[car & kia].sum()), "all": int(q[car & (mk != "NAN")].sum()), "vans": int(q[kia & cat.str.startswith("N")].sum())}
    if side is not None:                                                    # the small list of totals by make at the right edge
        for r in side.values:
            r = [N(v) for v in r if N(v) != "NAN"]
            if len(r) >= 2 and r[-2] == "KIA" and re.fullmatch(r"\d+(\.0)?", r[-1]): out["list"] = int(float(r[-1])); break
    return out
S = {r["month"]: r for r in csv.DictReader(open(D / "signal.csv", encoding="utf-8"))}
K, A, V, bad = {}, {}, {}, []
for f in sorted(glob.glob(str(D / "sheets" / "20*.xls*"))):
    k = pathlib.Path(f).stem; o = sheet(f); s = S[k]
    K[k], A[k], V[k] = int(s["kia"]), int(s["all_makes"]), o.get("vans")
    if o.get("kia") != K[k] or o.get("all") != A[k] or o.get("list") != K[k]: bad.append((k, "table", K[k], A[k], "review", o))
print("1. SHEETS:", len(K), "read; months where detail list, list by make and the table do not all agree:", len(bad))
for b in bad: print("  ", b)
print("   Kia vans (N1) by year, not in the count:", {y: sum(v or 0 for k, v in V.items() if k[:4] == str(y)) for y in range(2012, 2027)})
late = []
for k in S:
    y, m = map(int, k.split("-")); q = (m - 1) // 3; lim = f"{y}-{3 * q + 3:02d}-10"
    if m % 3 and S[k]["file_saved"] > lim: late.append((k, S[k]["file_saved"]))
print("   first or second month saved after the forecast date (or unreadable):", late)

# ---------- 2. reported figures against the words of each report
R = {r["quarter"]: r for r in csv.DictReader(open(D / "revenue.csv", encoding="utf-8"))}
car = {q: float(r["car"]) for q, r in R.items()}; abroad = {q: float(r["latvia"]) + float(r["lithuania"]) for q, r in R.items()}
ok, no = [], []
for q in sorted(R):
    f = D / "txt" / f"{q[:4]}_q{q[5]}.txt"
    if not f.exists(): continue
    t = " ".join(f.read_text(encoding="utf8", errors="replace").split())
    vals = {float(v) for s in re.findall(r"(?i)[^.]*\b(?:car|automo\w+)(?: trade)?(?:’s|'s)? segment.{0,420}", t) for v in re.findall(r"(\d+\.\d) million euros", s)}
    n = int(q[5]); cum = sum(car[f"{q[:4]}Q{i}"] for i in range(1, n + 1)) / 1000
    hit = [w for w, v in (("quarter", car[q] / 1000), ("year so far", cum)) if any(abs(v - x) < .0501 for x in vals)]
    (ok if hit else no).append((q, hit or [round(car[q] / 1000, 1), round(cum, 1), sorted(vals)]))
print("\n2. REPORTED SALES against the sentences of the management report: agree", len(ok), "of", len(ok) + len(no), "| of these, the quarter itself:", sum("quarter" in h for _, h in ok))
print("   no matching sentence:", no)

# ---------- 3. the score
Q = [f"{y}Q{n}" for y in range(2010, 2028) for n in (1, 2, 3, 4)]
B = lambda q, n: Q[Q.index(q) - n]
mon = lambda q, ms: [f"{q[:4]}-{3 * int(q[5]) - 3 + m:02d}" for m in ms]
tot = lambda X, q, ms: sum(X[m] for m in mon(q, ms))
def own(q, known): return (21 / 90 if known else 0) if q == "2026Q1" else float(q >= "2026Q2")
def make(q, known=True):
    L, Y, g = car[B(q, 1)], car[B(q, 4)], car[B(q, 1)] / car[B(q, 5)]; l4 = [B(q, i) for i in (1, 2, 3, 4)]; p4 = [B(q, i) for i in (5, 6, 7, 8)]
    s = min(1, max(0, 1 - sum(abroad[x] for x in l4) / sum(car[x] for x in l4)))
    step = [math.log(car[B(q, i)] / car[B(q, i + 1)]) for i in (4, 8, 12) if Q.index(q) >= i + 1]; st = math.exp(sum(step) / len(step))
    k, a = (tot(X, q, (1, 2)) / tot(X, B(q, 4), (1, 2)) for X in (K, A)); kv = {m: K[m] + (V[m] or 0) for m in K}
    r = tot(K, q, (1, 2)) / 2 / (tot(K, B(q, 1), (1, 2, 3)) / 3); buy = .33 * (own(q, known) - own(B(q, 1), True))
    yoy = .33 * (own(q, known) - own(B(q, 4), True))           # whole yearly effect of the purchase, for a formula that starts from the year-ago figure
    m4 = sum(car[x] for x in l4)
    return {"main": Y * (s * k + (1 - s) * g), "A1": L, "A2": Y, "A3": Y * g, "A4": Y * m4 / sum(car[x] for x in p4), "A5": L * st, "A6": (L + Y) / 2, "A7": (Y + car[B(q, 8)]) / 2,
        "A8": m4 / 4, "A9": Y * (1 + (g - 1) / 2), "A10": Y * (s + (1 - s) * g), "A11": Y * (g + buy),
        "B1": Y * k, "B2": Y * (k + g) / 2, "B3": Y * (s * k + 1 - s), "B4": L * (s * r + 1 - s), "B5": Y * (s * a + (1 - s) * g), "B6": Y * a,
        # added in review
        "R1 A9 with the purchase step": Y * (1 + (g - 1) / 2 + buy), "R2 A6 with the purchase step": (L + Y) / 2 + Y * buy, "R3 A5 with the purchase step": L * st + Y * buy,
        "R4 half last quarter, half A11": (L + Y * (g + buy)) / 2, "R5 half A5, half A11": (L * st + Y * (g + buy)) / 2, "R6 average of A1, A5, A11": (L + L * st + Y * (g + buy)) / 3,
        "M1 main, purchase step as in A11": Y * (s * k + (1 - s) * g + buy), "M2 main, purchase kept while year-ago lacks it": Y * (s * (k + yoy) + (1 - s) * g + (1 - s) * buy),
        "M3 main, Kia vans added": Y * (s * tot(kv, q, (1, 2)) / tot(kv, B(q, 4), (1, 2)) + (1 - s) * g), "M4 main, s = 0.4": Y * (.4 * k + .6 * g), "M5 main, s = 0.6": Y * (.6 * k + .4 * g),
        "W1 B4 with the purchase step": L * (s * r + 1 - s) + Y * buy, "_s": s, "_r": r}
P = [q for q in Q if "2013Q1" <= q <= "2026Q3"]; T = {q: make(q) for q in P}; C = [q for q in P if not 2020 <= int(q[:4]) <= 2023]
e = lambda q, k, T=T: abs(T[q][k] / car[q] - 1) * 100
av = lambda k, X, T=T: sum(e(q, k, T) for q in X) / len(X)
def grade(k, r, X, T=T):
    w = [e(q, k, T) < e(q, r, T) for q in X]; a, b = av(k, X, T), av(r, X, T)
    v = "too few" if len(X) < 12 else "worth building" if sum(w) >= .7 * len(X) and sum(w[-8:]) >= 5 and a < b else "build with caution" if a <= .9 * b and sum(w) >= .5 * len(X) else "skip"
    return f"{a:6.2f} v {b:6.2f}  won {sum(w)}/{len(X)}, last 8 {sum(w[-8:])}/8 (miss {av(k, X[-8:], T):.2f} v {av(r, X[-8:], T):.2f})  {v}"
print("\n3. SCORE. counted", len(C), "| 2013-19:", sum(q < "2020" for q in C), "| 2024 on:", sum(q > "2023Q4" for q in C), "| 2020-23 not counted:", len(P) - len(C), "| from 2015:", sum(q > "2014Q4" for q in C))
old = (H / "out_first.txt").read_text(encoding="utf-8")
for k in [f"A{i}" for i in range(1, 12)] + [f"B{i}" for i in range(1, 7)]:
    m = re.search(rf"^   {k} .*?miss\s+([\d.]+)\s+ours closer (\d+)", old, re.M); w = sum(e(q, "main") < e(q, k) for q in C)
    print(f"   {k:4s} {av(k, C):6.2f}  ours closer {w}   {'same as out_first.txt' if abs(av(k, C) - float(m[1])) < .0051 and w == int(m[2]) else 'DIFFERS ' + m[0]}")
print("   GRADE A, against A11:", grade("main", "A11", C)); print("   all quarters:", grade("main", "A11", P)); print("   GRADE B, against B4: ", grade("main", "B4", C))
print("   against each other A rival:", {k: grade("main", k, C).split(")")[-1].strip() for k in [f"A{i}" for i in range(1, 11)]})

# ---------- 4. the purchase
print("\n4. PURCHASE. Completion (11 March 2026) came one day after the forecast date for Q1 2026 (10 March), so 21 days of 90 could not be known then.")
T0 = {**T, "2026Q1": make("2026Q1", False)}; print("   A11 with no step in Q1 2026:", grade("main", "A11", C, T0))
for q in ("2026Q1", "2026Q2", "2026Q3"): print("  ", q, "reported", round(car[q]), {k: round(T[q][k]) for k in ("main", "A3", "A11", "M1 main, purchase step as in A11", "M2 main, purchase kept while year-ago lacks it", "B4", "W1 B4 with the purchase step")})

# ---------- 5. rivals and neighbours nobody named; none can raise the verdict
print("\n5. ADDED IN REVIEW, 39 counted quarters")
for k in T[C[0]]:
    if k[0] == "R": print(f"   {k:46s} {av(k, C):6.2f}   main against it: {grade('main', k, C)}")
hard = min([k for k in T[C[0]] if k[0] in "AR"], key=lambda k: av(k, C)); print("   hardest of all:", hard)
for k in T[C[0]]:
    if k[0] == "M": print(f"   {k:46s} against A11: {grade(k, 'A11', C)}")
print("   verdict changes when one quarter is removed:", [q for q in C if not grade("main", "A11", [x for x in C if x != q]).endswith("skip")])
print("   start in 2015 (31 quarters or so):", grade("main", "A11", [q for q in C if q > "2014Q4"]))
sh = {q: (car[q] - abroad[q]) / car[q] for q in P}
print("\n6. ESTONIAN PART, single quarters by number of the quarter, 2020 on:", {n: [round(sh[q], 2) for q in P if q[5] == str(n) and q >= "2020"] for n in (1, 2, 3, 4)})
print("   share used by the formula:", {q: round(T[q]["_s"], 2) for q in ("2013Q1", "2016Q1", "2019Q4", "2024Q1", "2026Q3")})

# ---------- 7. the watch item, information only
print("\n7. WATCH ITEM (B4). Information only: picked after the scores as the best of six")
for r in ("A11", "R4 half last quarter, half A11", hard): print(f"   B4 against {r}: {grade('B4', r, C)}")
print("   B4 given the purchase step too, against A11:", grade("W1 B4 with the purchase step", "A11", C))
wb = sum(e(q, "B4") < e(q, "A11") for q in C); print("   wins that can flip before it falls to skip:", next(n for n in range(40) if wb - n < 19.5) - 1)
print("   B4 with one win flipped: at most", sum(e(q, "B4") < e(q, "A11") for q in C) - 1, "of 39; half is 19.5")
gone = [(q, grade("B4", "A11", [x for x in C if x != q]).split(")")[-1].strip()) for q in C]; print("   grade with one quarter removed:", {v: sum(g == v for _, g in gone) for v in {g for _, g in gone}})
car["2026Q4"] = float("nan"); abroad["2026Q4"] = 0; F = make("2026Q4")
print("   Q4 2026 forecasts, thousand euros:", {k: round(F[k]) for k in ("B4", "main", "A11", "A3", "A1", "A5", "R4 half last quarter, half A11")}, "| Estonian part", round(F["_s"], 3), "| Kia per month against last quarter", round(F["_r"], 3))
print("   sheets used:", {m: (K[m], S[m]["file_saved"]) for m in mon("2026Q4", (1, 2)) + mon("2026Q3", (1, 2, 3))})
