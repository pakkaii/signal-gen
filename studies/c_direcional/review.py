"""Independent rescoring, written from frozen_choices.json and frozen_amendment.json; score.py and trio_score.py are neither read nor imported here.
Inputs: revenue.csv, balance.csv, sales.csv. out_first.txt is used only for the comparison at the end."""
import csv, datetime as dt, re
from statistics import mean, median
rd = lambda f: {r["quarter"]: r for r in csv.DictReader(open(f, encoding="utf-8"))}
R, B, N = rd("revenue.csv"), rd("balance.csv"), rd("sales.csv"); D = dt.date.fromisoformat; f = lambda x: float(x) if x not in ("", None) else None
def back(q, n): i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
def forecast(q, strict=True):
    day = D(N[q]["date"]); four = [back(q, i) for i in range(1, 5)]; a, b = four[0], back(q, 2)
    def R_(k): assert not strict or D(R[k]["public"]) <= day, (q, k); return R[k]
    def bal(k): assert D(B[k]["public"]) <= day, (q, k); return float(B[k]["b"])
    def sal(k): assert D(N[k]["date"]) <= day, (q, k); return float(N[k]["s"])
    net = lambda k: float(R_(k)["net"]) if k in R and D(R[k]["public"]) <= day else None
    if all(f(R_(k)["gross"]) for k in four): home = lambda k: f(R_(k)["re"]); serv = lambda k: f(R_(k)["sv"]); tax = lambda ks: sum(net(k) for k in ks) / sum(f(R_(k)["gross"]) for k in ks)
    else:   # amendment: net terms, no tax step
        home = lambda k: f(R_(k)["re_net"]) if f(R_(k)["re_net"]) else f(R_(k)["re"]) * net(k) / f(R_(k)["gross"]); serv = lambda k: net(k) - home(k); tax = lambda ks: 1
    pool = bal(a) + sal(q); prev = bal(b) + sal(a); y, y5, y8 = net(back(q, 4)), net(back(q, 5)), net(back(q, 8))
    o = {"form": (sum(map(home, four)) / sum(bal(back(k, 1)) + sal(k) for k in four) * pool + serv(a)) * tax(four), "F_lastpace": (home(a) / prev * pool + serv(a)) * tax([a]), "F_nosplit": net(a) * pool / prev,
         "F_openonly": (sum(map(home, four)) / sum(bal(back(k, 1)) for k in four) * bal(a) + serv(a)) * tax(four), "S_last": net(a), "S_yearago": y, "S_growth": y * net(a) / y5 if y5 else None, "S_avg2y": (y + y8) / 2 if y8 else None, "S_backlog": net(a) / bal(b) * bal(a)}
    return o
Q = [f"{y}Q{k}" for y in range(2015, 2027) for k in range(1, 5)][:47]; T = {q: forecast(q) for q in Q}; A = {q: float(R[q]["net"]) for q in Q}
miss = lambda q, c: 100 * abs(T[q][c] / A[q] - 1); C = list(T[Q[0]]); RIV = C[4:]; out = [q for q in Q if not "2020" <= q[:4] <= "2023"]
avg = {c: mean(miss(q, c) for q in out if T[q][c]) for c in C}; H = min(RIV, key=avg.get); pre = [q for q in out if q not in Q[-8:]]; H2 = min(RIV, key=lambda c: mean(miss(q, c) for q in pre if T[q][c]))
print("counted:", len(out), "| average miss:", {c: round(v, 2) for c, v in avg.items()}, "| hardest", H, "| before the last 8", H2)
def row(c, ks, h=None): h = h or H; return f"{sum(miss(q, c) < miss(q, h) for q in ks)}/{len(ks)} {mean(miss(q, c) for q in ks):.2f} v {mean(miss(q, h) for q in ks):.2f}"
views = {"counted": out, "last 8": Q[-8:], "2015-17": [q for q in Q if q < "2018"], "2018-19": [q for q in Q if "2018" <= q < "2020"], "2024 on": [q for q in Q if q >= "2024"], "2020-23": [q for q in Q if q not in out], "all": Q, "no 2018": [q for q in out if q[:4] != "2018"], "no 2018Q3-Q4": [q for q in out if q not in ("2018Q3", "2018Q4")]}
for k, ks in views.items(): print(f"{k:13}", " | ".join(c + " " + row(c, ks) for c in C[:4]))
for c in C[:4]:
    w = sum(miss(q, c) < miss(q, H) for q in out); w8 = sum(miss(q, c) < miss(q, H) for q in Q[-8:]); a, b = avg[c], avg[H]; print(c, "->", "worth building" if w >= .7 * len(out) and w8 >= 5 and a < b else "caution" if a <= .9 * b and w >= .5 * len(out) else "skip")
print("notice adds:", row("F_nosplit", out, "S_backlog"), "| direction right:", sum((T[q]["form"] > T[q]["S_last"]) == (A[q] > T[q]["S_last"]) for q in out))
ld = [(D(R[q]["public"]) - D(N[q]["date"])).days for q in Q]; print("lead: middle", median(ld), "shortest", min(ld))
one = [(row("form", [x for x in out if x != q]), mean(miss(x, "form") - miss(x, H) for x in out if x != q)) for q in out]; print("one quarter out, points worse than rival: from", round(min(o[1] for o in one), 2), "to", round(max(o[1] for o in one), 2))
txt = open("out_first.txt", encoding="utf-8").read(); bad = n = 0
for q, act, fm, ba in re.findall(r"^\s*(20\d\dQ\d)\s+\d+\s+([\d.]+)\s+([\d.]+)\s+([\d.]+)\s+S_last", txt, re.M):
    n += 1; ok = max(abs(float(act) - A[q]), abs(float(fm) - T[q]["form"]), abs(float(ba) - T[q]["S_last"])) < .006; bad += not ok
    if not ok: print("DIFFERS", q, act, A[q], fm, T[q]["form"])
per = {r["quarter"]: r for r in csv.DictReader(open("out/periods.csv"))}; m = 0
for q in Q:
    for c in C:
        v = f(per[q][c]); m += 1
        if (v is None) != (T[q][c] is None) or v and abs(v / T[q][c] - 1) > 1e-5: bad += 1; print("DIFFERS", q, c, v, T[q][c])
print(n, "quarters in out_first.txt and", m, "forecasts in out/periods.csv compared; differences:", bad)
