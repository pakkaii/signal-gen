"""Checks made AFTER the first score. Nothing here changes the verdict. Uses score.py's own functions."""
import pathlib, random, statistics, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import score as s
sys.stdout.reconfigure(encoding="utf-8")
T = s.T; ALL = [h for h in s.halves if h in T and h >= "2014"]; C = [h for h in ALL if not "2020" <= h[:4] <= "2023"]
F = {h: s.forecasts(h) for h in ALL}
for h in ALL:                                  # rivals thought of after the score, none uses the signal
    v = [T[s.prev(h, 2 * k)] for k in (1, 2, 3) if s.prev(h, 2 * k) in T]
    F[h]["X1 mean of three years"] = sum(v) / len(v)
    F[h]["X2 middle of three years"] = statistics.median(v)
    F[h]["X3 half A5, half A11"] = (F[h]["A5"] + F[h]["A11"]) / 2
    F[h]["X4 half A5, half last half's growth"] = (F[h]["A5"] + F[h]["A3"]) / 2
e = lambda h, m: abs(F[h][m] / T[h] - 1) * 100
print("half    reported  main  miss%   two-year average  miss%   closer")
for h in C: print(f"{h} {T[h]:8.1f} {F[h]['MAIN']:7.1f} {e(h,'MAIN'):6.1f} {F[h]['A5']:12.1f} {e(h,'A5'):12.1f}   {'main' if e(h,'MAIN') < e(h,'A5') else 'average'}")
mv = sorted(C, key=lambda h: -abs(T[h] / T[s.prev(h, 2)] - 1)); big, small = mv[:6], mv[6:]
for t, L in (("six biggest moves on the year", big), ("the other eleven", small)):
    print(f"{t}: wins {sum(e(h,'MAIN') < e(h,'A5') for h in L)}/{len(L)}, miss {sum(e(h,'MAIN') for h in L)/len(L):.1f} against {sum(e(h,'A5') for h in L)/len(L):.1f} (year ago {sum(e(h,'A1') for h in L)/len(L):.1f})", sorted(L))
print("worst miss: main %.1f, two-year average %.1f; middle miss: main %.1f, average %.1f" % (max(e(h,'MAIN') for h in C), max(e(h,'A5') for h in C), statistics.median(e(h,'MAIN') for h in C), statistics.median(e(h,'A5') for h in C)))
print("right side of year ago: %d of %d" % (sum((F[h]['MAIN'] - T[s.prev(h,2)]) * (T[h] - T[s.prev(h,2)]) > 0 for h in C), len(C)))
for m in [k for k in F[C[0]] if k[0] == "X"]:
    print(f"{m}: miss {sum(e(h,m) for h in C)/len(C):.1f}, main closer {sum(e(h,'MAIN') < e(h,m) for h in C)}/17, last 8 {sum(e(h,'MAIN') < e(h,m) for h in C[-8:])}")
for a, b in (("2014", "2016"), ("2017", "2019"), ("2024", "2026")):
    L = [h for h in C if a <= h[:4] <= b]; print(f"{a}-{b}: wins {sum(e(h,'MAIN') < e(h,'A5') for h in L)}/{len(L)}, miss {sum(e(h,'MAIN') for h in L)/len(L):.1f} against {sum(e(h,'A5') for h in L)/len(L):.1f}")
random.seed(1); base = {h: [dict(r) for r in s.S[h]] for h in s.S}; wins, ms = [], []
for _ in range(1000):                          # pelt counts wrong by up to 10 percent, values by up to 1
    for h in s.S:
        for r, q in zip(s.S[h], base[h]):
            r["sold_k"] = float(q["sold_k"]) * random.uniform(.9, 1.1); r["value_meur"] = float(q["value_meur"]) * random.uniform(.99, 1.01)
    g = {h: s.forecasts(h)["MAIN"] for h in C}; x = [abs(g[h] / T[h] - 1) * 100 for h in C]
    wins.append(sum(a < e(h, 'A5') for a, h in zip(x, C))); ms.append(sum(x) / 17)
print(f"noise test, 1000 runs: wins {min(wins)} to {max(wins)} of 17, at least 9 in {sum(w >= 9 for w in wins)/10:.0f}%; miss {min(ms):.1f} to {max(ms):.1f}")
for h in s.S: s.S[h] = base[h]
f = s.forecasts("2026H2"); y, b = "2025H2", s.shares("2026-09-24")
print(f"\nLIVE May to October 2026, report due 26 January 2027: V {s.V('2026H2'):.0f} against {s.V(y):.0f}, N {s.N('2026H2'):.0f} against {s.N(y):.0f}, shares {b}")
print("  main %.1f; shorter forms %s; year ago %.1f, two-year average %.1f" % (f["MAIN"], ", ".join(f"{k} {f[k]:.1f}" for k in f if k[0] == "B"), f["A1"], f["A5"]))
