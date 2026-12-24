"""Independent rescoring, written from the words of frozen_choices.json and frozen_amendment.json; score.py is not imported.
Inputs: revenue.csv, balance.csv, sales.csv. out_first.txt is used only for the comparison at the end."""
import csv, re, random
from datetime import date
rd = lambda f: {r["quarter"]: r for r in csv.DictReader(open(f, encoding="utf-8"))}
R, B, N = rd("revenue.csv"), rd("balance.csv"), rd("sales.csv"); D = date.fromisoformat
def back(q, n=1): i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
Q = [f"{y}Q{k}" for y in range(2015, 2027) for k in range(1, 5)][:47]
# yearly ranges for the homes line: day in print, year, low, high
G = [("2023-02-07", 2023, 6600, 7200), ("2023-02-07", 2024, 7500, 8000), ("2024-03-15", 2024, 8000, 8500), ("2024-03-15", 2025, 9000, 9500), ("2025-02-24", 2025, 9500, 10500)]
def forecasts(q, cut={}, guide=G):
    fd = D(N[q]["date"]); a, b = back(q), back(q, 2)
    def rev(k): assert D(R[k]["public"]) <= fd, (q, k); return float(R[k]["net"])
    def bal(k): assert D(B[k]["public"]) <= fd, (q, k); return float(B[k]["b"])
    def sales(k):
        assert D(N[k]["date"]) <= fd
        if N[k]["net_notice"]: s = float(N[k]["net_notice"])
        elif D(R[k]["public"]) <= fd: s = float(N[k]["net_release"])          # its results are out: first printed net sales
        else: s = float(N[k]["gross"]) * (1 - float(N[back(k)]["cancel_share"]))  # gross less last quarter's cancelled share
        return s - cut.get(k, 0)
    L = [back(q, i) for i in (1, 2, 3, 4)]; base = bal(a) + sales(q); y = int(q[:4]); k = int(q[5])
    f = {"form": rev(a) / (bal(b) + sales(a)) * base, "F_4q": sum(map(rev, L)) / sum(bal(back(x)) + sales(x) for x in L) * base, "F_openonly": sum(map(rev, L)) / sum(bal(back(x)) for x in L) * bal(a),
         "S_last": rev(a), "S_yearago": rev(back(q, 4)), "S_growth": rev(back(q, 4)) * rev(a) / rev(back(q, 5)), "S_avg2y": (rev(back(q, 4)) + rev(back(q, 8))) / 2, "S_backlog": rev(a) / bal(b) * bal(a)}
    g = [(lo + hi) / 2 for d, yy, lo, hi in guide if yy == y and D(d) <= fd]
    if g: f["S_guid"] = (g[-1] - sum(rev(f"{y}Q{j}") for j in range(1, k))) / (5 - k)
    return f
act = {q: float(R[q]["net"]) for q in Q}; T = {q: forecasts(q) for q in Q}
E = lambda T: {q: {k: abs(v / act[q] - 1) * 100 for k, v in T[q].items()} for q in T}; e = E(T); avg = lambda x: sum(x) / len(x)
counted = [q for q in Q if not "2020" <= q < "2024"]; S = ["S_last", "S_yearago", "S_growth", "S_avg2y", "S_backlog"]
def line(name, qs, rival, a="form", e=e):
    x, y = avg([e[q][a] for q in qs]), avg([e[q][rival] for q in qs]); w = sum(e[q][a] < e[q][rival] for q in qs)
    print(f"  {name}: {a} v {rival}: won {w} of {len(qs)}, miss {x:.2f} v {y:.2f} ({100 * (1 - x / y):.0f}% smaller)" + (" CAUTION BAR MET" if x <= .9 * y and w * 2 >= len(qs) else " below the caution bar"))
rank = lambda qs: sorted((round(avg([e[q][s] for q in qs]), 2), s) for s in S)
H = rank(counted)[0][1]; old = [q for q in counted if q not in Q[-8:]]; H2 = rank(old)[0][1]
print(len(Q), "scored,", len(counted), "counted; every input in print on the notice date; ranking", rank(counted)); print("before the last 8:", rank(old)[:2])
for h in (H, H2):
    for n, qs in (("counted", counted), ("before last 8", old), ("last 8", Q[-8:]), ("2015-17", [q for q in Q if q < "2018"]), ("2018-19", [q for q in Q if "2018" <= q < "2020"]), ("2024 on", [q for q in Q if q >= "2024"]), ("2020-23", [q for q in Q if q not in counted]), ("all", Q)): line(n, qs, h)
for a in ("F_4q", "F_openonly"): line("side, counted", counted, H, a)
gq = [q for q in counted if "S_guid" in T[q]]; print("guided:", gq); line("guided", gq, "S_guid"); line("guided", gq, H)
print("\nFOR INFORMATION: other cuts, nothing here decides")
for h in (H, H2):
    line("without 2015Q1-2016Q2 (net sales worked out)", [q for q in counted if q > "2016Q2"], h)
    line("without 2019Q4", [q for q in counted if q != "2019Q4"], h); line("without 2019Q4 and 2015Q3", [q for q in counted if q not in ("2019Q4", "2015Q3")], h)
    line("without 2018Q4-2019Q4", [q for q in counted if not "2018Q4" <= q <= "2019Q4"], h); line("seen quarters out", [q for q in counted if q not in ("2024Q1", "2025Q1", "2025Q2", "2025Q3", "2025Q4", "2026Q1")], h)
for n, cut in (("city sales out (118 in 2023Q4, 294 in 2024Q3)", {"2023Q4": 118, "2024Q3": 294}), ("fund sale out (83 in 2019Q4)", {"2019Q4": 83}), ("all block sales out", {"2023Q4": 118, "2024Q3": 294, "2019Q4": 83})):
    e2 = E({q: forecasts(q, cut) for q in Q}); print(n); line("counted", counted, H, e=e2); line("last 8", Q[-8:], H, e=e2); line("counted", counted, H2, e=e2)
fix = E({q: forecasts(q, {"2019Q4": 83}) for q in Q}); print("2019Q4 with the 83 its notice prints taken out, as the frozen rule says: forecast", round(forecasts("2019Q4", {"2019Q4": 83})["form"], 1), "actual", act["2019Q4"], "miss", round(fix["2019Q4"]["form"], 2))
mid = avg([abs((T[q]["S_last"] + T[q]["S_growth"]) / 2 / act[q] - 1) * 100 for q in counted]); print("the two leading rivals averaged (not a frozen rival): miss", round(mid, 2))
Z = {r["quarter"]: r for r in csv.DictReader(open("../c_direcional/out/periods.csv"))}; z = lambda q, c: abs(float(Z[q][c]) / float(Z[q]["actual"]) - 1) * 100
print("Direcional's counted quarters the same as here:", [q for q in Z if not "2020" <= q < "2024"] == counted)
def corr(x, y): a, b = avg(x), avg(y); return sum((i - a) * (j - b) for i, j in zip(x, y)) / (sum((i - a) ** 2 for i in x) * sum((j - b) ** 2 for j in y)) ** .5
for v in ("F_lastpace", "F_nosplit"):   # with no services line and revenue already net, both of these become the MRV formula
    gd = [z(q, "S_last") - z(q, v) for q in counted]; gm = [e[q]["S_last"] - e[q]["form"] for q in counted]; x, y = avg([z(q, v) for q in counted]), avg([z(q, "S_last") for q in counted])
    print(f"  Direcional {v}: won {sum(g > 0 for g in gd)} of {len(gd)}, miss {x:.2f} v {y:.2f} ({100 * (1 - x / y):.0f}% smaller); both builders won in {sum(a > 0 and b > 0 for a, b in zip(gd, gm))} quarters; link between the two gains {corr(gd, gm):.2f};", {n: f"{sum(z(q, v) < z(q, 'S_last') for q in counted if lo <= q < hi)} of {sum(lo <= q < hi for q in counted)}" for n, lo, hi in (("2015-17", "2015", "2018"), ("2018-19", "2018", "2020"), ("2024 on", "2024", "2027"))})
two = max(((a, b) for i, a in enumerate(counted) for b in counted[i + 1:]), key=lambda p: avg([e[q]["form"] for q in counted if q not in p]) / avg([e[q][H] for q in counted if q not in p]))
print("worst pair to lose:", two); line("without them", [q for q in counted if q not in two], H)
one = {q: avg([e[x]["form"] for x in counted if x != q]) / avg([e[x][H] for x in counted if x != q]) for q in counted}; print("any one out, highest ratio:", max((round(v, 3), q) for q, v in one.items()))
d = [e[q][H] - e[q]["form"] for q in counted]; print("points gained on the hardest rival:", round(sum(d), 1), "in all;", {q: round(e[q][H] - e[q]["form"], 1) for q in ("2019Q4", "2015Q3")})
both = [q for q in counted if e[q]["form"] < min(e[q]["S_last"], e[q]["S_growth"])]; print("closer than both leading rivals at once:", len(both), "of", len(counted))
print("direction right:", sum((T[q]["form"] > T[q]["S_last"]) == (act[q] > T[q]["S_last"]) for q in counted), "| too low:", sum(T[q]["form"] < act[q] for q in counted), "| largest misses:", sorted(((round(e[q]["form"], 1), q) for q in counted), reverse=True)[:6])
lead = sorted((D(R[q]["public"]) - D(N[q]["date"])).days for q in Q); print("lead: shortest", lead[0], "middle", lead[len(lead) // 2])
t = open("out_first.txt", encoding="utf-8").read(); bad = n = 0
for q, ld, a, f, h, g, f_, h_ in re.findall(r"^ (20\d\dQ\d)\s+(\d+)\s+([\d.]+)\s+([\d.]+)\s+([\d.]+) S_last\s+(NaN|[\d.]+)\s+(-?[\d.]+)\s+(-?[\d.]+)", t, re.M):
    n += 1; x = T[q]; k = [abs(float(a) - act[q]) > .006, abs(float(f) - x["form"]) > .006, abs(float(h) - x["S_last"]) > .006, (g == "NaN") != ("S_guid" not in x) or (g != "NaN" and abs(float(g) - x["S_guid"]) > .006), int(ld) != (D(R[q]["public"]) - D(N[q]["date"])).days]; bad += sum(k); any(k) and print("DIFFERS", q, k)
P = {r["quarter"]: r for r in csv.DictReader(open("out/periods.csv"))}; m = 0
for q in Q:
    for c, v in T[q].items(): m += 1; z = abs(float(P[q][c]) - v) > .006; bad += z; z and print("DIFFERS", q, c, P[q][c], v)
M = eval(re.search(r"outside 2020-23: (\{.*\})", t)[1])
for c, v in M.items(): z = abs(avg([e[q][c] for q in counted]) - v) > .006; bad += z; z and print("DIFFERS", c, v)
print(f"compared with the first score: {n} quarters, {m} forecasts, {len(M)} average misses; differences: {bad}")
