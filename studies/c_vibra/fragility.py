"""The five robustness items fixed in frozen_choices.json before the first score. Set A unless said. Nothing here changes the verdict."""
import csv, pandas as pd
import score as s
rev, own, mkt, pr = s.load(); R = {k: float(r["value"]) for k, r in rev.items()}
A = [q for q in rev if q >= "2024Q1"]; B = [q for q in rev if q[:4] == "2019"]
def err(q, vol=own, **k):
    l = s.q_add(q, -1); return 100 * (R[l] * s.base(vol, pr, q, **k) / s.base(vol, pr, l, **k) / R[q] - 1)
def riv(q, k): return 100 * (s.forecast(q, R, own, mkt, pr)[k] / R[q] - 1)
H = "last_volume_new_price"
def line(name, qs, **k):
    e = [abs(err(q, **k)) for q in qs]; h = [abs(riv(q, H)) for q in qs]
    print(f"{name:58s} miss {sum(e)/len(e):.2f} v {sum(h)/len(h):.2f}, won {sum(x < y for x, y in zip(e, h))} of {len(qs)}, worst {max(e):.2f}")
line("as frozen", A)
line("(i) last month of both quarters left out", A, last=2)
line("(ii) fuel oil and jet left out", A, prods=["petrol", "ethanol", "diesel"])
line("(iii) pump prices less R$0.60 a litre", A, cut=0.60)
line("(iv) 2019, today's volumes", B)
c = pd.read_csv("volumes_copy2022.csv"); c = c.pivot(index="month", columns="product", values="vibra"); c["jet"] = own["jet"]  # the 2022 copy has no aviation file
line("(iv) 2019, volumes from the 2022 copy", B, vol=c)
print("(v) each counted quarter dropped in turn: formula's miss, hardest rival and its miss")
F = {q: s.forecast(q, R, own, mkt, pr) for q in A}
for d in A:
    qs = [q for q in A if q != d]; m = lambda k: sum(abs(100 * (F[q][k] / R[q] - 1)) for q in qs) / len(qs)
    h = min(s.RIV, key=m); print("   without", d, f"{m('FORMULA'):.2f} v {h} {m(h):.2f}")
print("\nAdded after the first score, for information only")
ren = {"2025Q1": 1198, "2025Q2": 1350, "2025Q3": 1681, "2025Q4": 1741, "2026Q1": 1587, "2026Q2": 1608, "2026Q3": 1432}  # consolidated less Retail and B2B, first print
a, b = [], []
for q in list(ren)[1:]:
    l = s.q_add(q, -1); t = R[q] + ren[q]; a.append(abs(100 * ((F[q]["FORMULA"] + ren[l]) / t - 1))); b.append(abs(100 * ((R[l] + ren[l]) / t - 1)))
print(f"headline revenue incl. electricity, last quarter's electricity added: miss {sum(a)/len(a):.2f} v {sum(b)/len(b):.2f} same as last quarter, {len(a)} quarters")
print("direction against the quarter before right in", sum((F[q]["FORMULA"] > R[s.q_add(q, -1)]) == (R[q] > R[s.q_add(q, -1)]) for q in A), "of", len(A))
P = [q for q in A if q >= "2025Q1"]; line("only quarters with a dated update seen before results", P)
import statistics, datetime as dt
g = lambda q: (dt.date.fromisoformat(rev[q]["release_date"]) - dt.date(int(q[:4]) + (q[5] == "4"), {"1": 4, "2": 7, "3": 10, "4": 1}[q[5]], 25)).days
print("median lead", statistics.median(g(q) for q in A))
