"""Later checks, written before the first score was run and run after it. They cannot change the verdict upward. Prints no barrel count.
Run: python -X utf8 checks.py > checks.txt"""
import csv, itertools, statistics as st
import score as S
qi, qs, table = S.qi, S.qs, S.table
ALL = S.cases(); C = [r for r in ALL if not r["part"] and S.outside(r["q"])]
side = lambda x, t, **k: table(x, t, show=False, **k)
print("=== 1. Large field purchases left out")
P = {"first Peregrino purchase (closed 5 December 2024)": ["2024Q4", "2025Q1"], "second Peregrino purchase (closed 11 November 2025)": ["2025Q4", "2026Q1"], "Wahoo's first oil (March 2026)": ["2026Q1", "2026Q2"],
     "both Peregrino purchases and Wahoo": ["2024Q4", "2025Q1", "2025Q4", "2026Q1", "2026Q2"], "all quarters whose four past quarters include January to March 2023, Albacora Leste's first": ["2024Q1"]}
for n, l in P.items(): side([r for r in C if qs(r["q"]) not in l], "without: " + n)
print("\n=== 2. Without the years in reais"); side([r for r in C if S.cur[r["q"]] == "USD"], "dollars only")
print("\n=== 3. Plain barrels x Brent as our forecast"); side(C, "plain", fc=lambda r: r["short"]["barrels sold x Brent, nothing else"])
print("\n=== 4. The other forms with barrels sold as our forecast")
for k in C[0]["short"]:
    if "nothing else" not in k: side(C, k, fc=lambda r, k=k: r["short"].get(k))
print("\n=== 5. Without 2018, where the finder had seen barrels and revenue of every quarter"); side([r for r in C if r["q"] // 4 != 2018], "without 2018")

print("\n=== 6. Harder rivals looked for after the score (none uses barrels sold in the quarter)")
X = {}
for r in C:
    q, on, c = r["q"], r["on"], S.cur[r["q"]]; L = r["L"]; pq = S.price(q, c)
    v = lambda k: S.rev[k] / S.price(k, S.cur[k]); s, m = S.past, S.made
    rat = lambda n: sum(v(L - i) for i in range(n)) / sum(s(L - i) for i in range(n))
    x = {}
    for n in (1, 2, 3, 4):
        for back in (1, 2, 3, 4):
            left = sum(m[L - i] - s(L - i) for i in range(back))
            for w in (0, .25, .5, .75, 1):
                if w == 0 and back > 1: continue
                x[f"(PRODUCTION + {w} x unsold of last {back}) x Brent x ratio of last {n}"] = max(m[q] + w * left, 0) * pq * rat(n)
                x[f"(production of last quarter + {w} x unsold of last {back}) x Brent x ratio of last {n}"] = max(m[L] + w * left, 0) * pq * rat(n)
    share = [sum(s(L - i) for i in range(n)) / sum(m[L - i] for i in range(n)) for n in (4, 6) if all(L - i in m and L - i in S.sold for i in range(n))]
    for n, sh in zip((4, 6), share):
        for k in (1, 4): x[f"PRODUCTION x usual share sold (last {n}) x Brent x ratio of last {k}"] = m[q] * sh * pq * rat(k)
    X[q] = x; r["x"] = dict(x)
names = [k for k in C[0]["x"] if all(k in r["x"] for r in C)]
base = [k for k in C[0]["simple"] if sum(r["simple"].get(k) is not None for r in C) == len(C)]
for r in C:
    y = {**{k: r["simple"][k] for k in base}, **{k: r["x"][k] for k in names}}
    r["y"] = y
miss = lambda k: st.mean(abs(r["y"][k] - r["a"]) / r["a"] for r in C)
top = sorted(C[0]["y"], key=miss)[:25]
for r in C:                                                  # mixes of the 25 best single ones: half and half, two thirds and one third
    for a, b in itertools.permutations(top, 2):
        if a < b: r["y"][f"half [{a}], half [{b}]"] = (r["y"][a] + r["y"][b]) / 2
        r["y"][f"two thirds [{a}], one third [{b}]"] = (2 * r["y"][a] + r["y"][b]) / 3
allk = list(C[0]["y"]); words = {}
def one(k, me):
    allavg = st.mean(r["a"] * r["us"] for r in C); e = {x: st.mean(r["a"] for r in C if S.era(r["q"]) == x) for x in {S.era(r["q"]) for r in C}}
    d = lambda r: r["a"] if me == "own" else e[S.era(r["q"])] if me == "era" else allavg / r["us"]
    o = [abs(r["ours"] - r["a"]) / d(r) for r in C]; s = [abs(r["y"][k] - r["a"]) / d(r) for r in C]; w = [a < b for a, b in zip(o, s)]
    g = S.grade(sum(w), len(w), sum(w[-8:]), st.mean(o), st.mean(s)); g1 = S.grade(sum(w) - 1, len(w), sum(w[-8:]) - 1, st.mean(o), st.mean(s))
    return st.mean(s), sum(w), sum(w[-8:]), st.mean(o), ("caution (held: one more loss undoes it)" if g == "worth building" and g1 != g else g)
print("rivals tried after the score:", len(allk) - len(base), "; with the named ones", len(allk))
for me in ("own", "era", "all"):
    R = sorted(((*one(k, me), k) for k in allk), key=lambda t: t[0]); print(f"\nmeasure '{me}':  ours {R[0][3]:.1%};  words over all:", {g: sum(t[4].startswith(g) for t in R) for g in ("worth building", "caution", "skip")})
    for t in R[:6]: print(f"   rival {t[0]:.1%} won {t[1]} of {len(C)} last8 {t[2]} -> {t[4]} | {t[5]}")

print("\n=== 7. Second calculation of our forecast with separate code")
B = {r["quarter"]: r for r in csv.DictReader(open("data/barrels.csv"))}; R = {r["quarter"]: r for r in csv.DictReader(open("data/revenue.csv"))}; Z = {r["quarter"]: r for r in csv.DictReader(open("data/prices.csv"))}
prev = lambda s: f"{s[:4]}Q{int(s[-1]) - 1}" if s[-1] != "1" else f"{int(s[:4]) - 1}Q4"
def val(s, cur):
    z = Z[s]; p = (float(z["b1"]) + float(z["b2"]) + float(z["b3"])) / 3; f = (float(z["f1"]) + float(z["f2"]) + float(z["f3"])) / 3
    return float(B[s]["sold_final"] or B[s]["sold"]) / 1e6 * p * (f if cur == "BRL" else 1)
bad = 0
for r in C:
    s = qs(r["q"]); cur = R[s]["currency"]; k, ks = s, []
    for _ in range(4): k = prev(k); ks.append(k)
    assert all(R[k]["currency"] == cur and R[k]["results_date"] < str(r["on"]) for k in ks)
    f = val(s, cur) * sum(float(R[k]["revenue"]) for k in ks) / sum(val(k, cur) for k in ks); bad += abs(f / r["ours"] - 1) > 1e-9
print("counted quarters:", len(C), "; forecasts that differ:", bad)

print("\n=== 8. How steady is the ratio, and where do we win")
rt = [(qs(r["q"]), r["a"] / r["short"]["barrels sold x Brent, nothing else"]) for r in C]
for n, a in (("2017 and 2018", [x for q, x in rt if q < "2020"]), ("2024 on", [x for q, x in rt if q > "2024"])): print("revenue / (barrels sold x Brent),", n, f": average {st.mean(a):.2f}, from {min(a):.2f} to {max(a):.2f}")      # no ratio by quarter: it would give the barrels away
print("gap between the quarter's ratio and that of the four quarters before, middle case", f"{st.median(abs(r['a'] / r['ours'] - 1) for r in C):.1%}")
print("signed misses:", " ".join(f"{qs(r['q'])} {r['ours'] / r['a'] - 1:+.1%}" for r in C))
print("lead in days:", " ".join(f"{qs(r['q'])} {r['lead']}" for r in C))

print("\n=== 9. Added after the score: why check 7 differs. The rules' text divides the revenue of four quarters by their barrels x Brent; score.py adds up (revenue / Brent) and divides by the barrels")
def text_form(r):
    cur = S.cur[r["q"]]; k, ks = qs(r["q"]), []
    for _ in range(4): k = prev(k); ks.append(k)
    return val(qs(r["q"]), cur) * sum(float(R[k]["revenue"]) for k in ks) / sum(val(k, cur) for k in ks)
R = {r["quarter"]: r for r in csv.DictReader(open("data/revenue.csv"))}
print("largest gap between the two:", f"{max(abs(text_form(r) / r['ours'] - 1) for r in C):.2%}")
side(C, "the formula as the text has it", fc=text_form)
def as_scored(r):                                            # separate code, same order of adding up as score.py
    cur = S.cur[r["q"]]; k, ks = qs(r["q"]), []
    for _ in range(4): k = prev(k); ks.append(k)
    unit = lambda k: val(k, cur) / float(B[k]["sold_final"] or B[k]["sold"]) * 1e6
    return val(qs(r["q"]), cur) * sum(float(R[k]["revenue"]) / unit(k) for k in ks) / sum(float(B[k]["sold_final"] or B[k]["sold"]) / 1e6 for k in ks)
print("separate code in score.py's order: forecasts that differ:", sum(abs(as_scored(r) / r["ours"] - 1) > 1e-9 for r in C))
print("\n=== 10. Added after the score: the named rivals as judge, one after the other (85 fixed beforehand)")
nm = [k for k in base]
for me in ("own", "era", "all"):
    t = [one(k, me) for k in nm]; print(me, {g: sum(x[4].startswith(g) for x in t) for g in ("worth building", "caution", "skip")}, "of", len(nm))
