"""cum.csv (figures since July, as printed) -> lines.csv (one quarter each), blocks.csv (half-years whose quarters were not found), season_uefa.csv."""
import csv
R = list(csv.DictReader(open("cum.csv", encoding="utf8"))); K = ("total", "t_league", "t_euro", "tv_lfp", "tv_uefa")
f = lambda x: float(x) if x else None
D = {(int(r["season"]), int(r["months"])): {k: f(r[k]) for k in K} for r in R}
def q(s, m): return {3: f"{s}Q3", 6: f"{s}Q4", 9: f"{s+1}Q1", 12: f"{s+1}Q2"}[m]
ONE = {"2022Q3": (16.5, "tv_lfp"), "2023Q2": (23.5, "tv_lfp"), "2024Q1": (26.9, None), "2024Q2": (50.0, "tv_lfp")}
L, B = [], []
for (s, m), v in sorted(D.items()):
    if m == 3: p = dict.fromkeys(K, 0.0)
    elif (s, m - 3) in D: p = D[s, m - 3]
    elif m == 6 or (s, m - 6) in D:
        p = D.get((s, m - 6), dict.fromkeys(K, 0.0)); n = round(v["total"] - p["total"], 1)
        B += [(q(s, m - 3), round(n / 2, 2)), (q(s, m), round(n / 2, 2))]; continue
    else: continue
    v, p = dict(v), dict(p)
    if v["t_euro"] is None or p["t_euro"] is None:      # no split printed: whole ticketing and whole TV
        for a, b in (("t_league", "t_euro"), ("tv_lfp", "tv_uefa")):
            v[a] += v[b] or 0; p[a] += p[b] or 0; v[b] = p[b] = 0.0
    o = ONE.get(q(s, m), (0, None))
    L.append([q(s, m)] + [round(v[k] - p[k], 1) for k in K] + [o[0], o[1] or ""])
w = csv.writer(open("lines.csv", "w", newline="")); w.writerow(["q", *K, "one_off", "one_off_line"]); w.writerows(sorted(L))
w = csv.writer(open("blocks.csv", "w", newline="")); w.writerow(["q", "half_of_the_half_year"]); w.writerows(sorted(B))
w = csv.writer(open("season_uefa.csv", "w", newline="")); w.writerow(["season", "tv_uefa"]); w.writerows((s, D[s, m]["tv_uefa"]) for s, m in sorted(D) if m == 12)
print(len(L), "quarters;", sum(1 for l in L if not "2020" <= l[0] < "2024"), "outside 2020 to 2023;", len(B) // 2, "half-years without split")
