"""Looked at after the first score. Nothing here sets the verdict. Prints misses in percent and forecasts for the open quarter; no company table."""
import csv, datetime, score as s, sys
R, FX, D, back = s.R, s.FX, s.D, s.back
al = [q for q in s.qs if "2013Q1" <= q <= "2019Q4" or "2024Q1" <= q <= "2026Q3"]
big = [q for q in al if "2015" <= q[:4] <= "2017" or q >= "2024"]; C = [q for q in big if q not in ("2025Q2", "2026Q2")]
C17 = [q for q in C if q < "2025Q2"]
F = {}
for q in al: m, A, B, V, sh = s.forecasts(q); F[q] = {"main": m, **A, **B, **V}
# operator-kept part only (percent of net win from the state's legal table): found after the score
def kept(q):
    y, n, t = q[:4], int(q[5]), 0
    for m in (1, 2, 3):
        k = f"{y}-{3 * (n - 1) + m:02d}"; r = s.M[k]
        op = 23.5 if k <= "2012-10" else 22.75 if k <= "2013-10" else 22 if k <= "2019-03" else None
        t += (r["rw_commission"] * op / 38 + r["rw_marketing"] + r["rw_capital"]) if op else r["rw_commission"] * 34 / 50
        t += (r["nas_commission"] * 30 / 35 + r["nas_marketing"]) if op else r["nas_commission"] * 40 / 45
        t += r["rwc_ggr"]; w = 0 if k < "2025-05" else .5 if k == "2025-05" else 1
        t += w * (r["cat_ggr"] + r["hv_commission"])
    return t
for q in al:
    f, d1, d4 = FX[q], D[back(q, 1)], D[back(q, 4)]; k0, k1, k4 = kept(q), kept(back(q, 1)), kept(back(q, 4))
    F[q]["K1 split, operator-kept part"] = (d4 - k4 + k0) * f; F[q]["K2 last quarter + kept change"] = (d1 - k1 + k0) * f; F[q]["K3 year ago x kept growth"] = d4 * k0 / k4 * f
    F[q]["K4 average of K1 and K2"] = (F[q]["K1 split, operator-kept part"] + F[q]["K2 last quarter + kept change"]) / 2; F[q]["kept share"] = k4 / d4
e = lambda q, k: (F[q][k] / R[q] - 1) * 100
av = lambda Q, k: sum(abs(e(q, k)) for q in Q) / len(Q)
w = lambda Q, a, b: sum(abs(e(q, a)) < abs(e(q, b)) for q in Q)
Anames = [k for k in F[C[0]] if k[0] == "A"]
print("Quarters where the declared fallback (year ago x NY growth) was used:", sum(abs(F[q]["main"] - F[q]["B1 year ago x NY growth"]) < 1e-9 for q in al), "of", len(al))
for nm, Q in (("counted 21", C), ("23 with the two put back", big), ("17 before the changes", C17), ("their last 8", C17[-8:]), ("all 39", al), ("33 before the changes", [q for q in al if q < "2025Q2"])):
    h = min(Anames, key=lambda k: av(Q, k)); print(f"{nm}: hardest there {h} {av(Q, h):.2f}; ours {av(Q, 'main'):.2f}, won {w(Q, 'main', h)} of {len(Q)}")
H = "A24 A13, knowing the changes"
for k in ("main", "B3 last quarter + NY change", "S3 average of main and B3", "K1 split, operator-kept part", "K2 last quarter + kept change", "K3 year ago x kept growth", "K4 average of K1 and K2"):
    print(f"{k:34s}", " | ".join(f"{n}: {av(Q, k):.2f} against {av(Q, H):.2f}, won {w(Q, k, H)}/{len(Q)}" for n, Q in (("21", C), ("last 8", C[-8:]), ("17", C17), ("23", big), ("39", al))))
print("operator-kept NY as a part of the year-ago segment:", [round(F[q]["kept share"], 2) for q in al])
print("miss, percent, ours / hardest / K1:"); print(*[f"{q} {e(q, 'main'):+.1f} {e(q, H):+.1f} {e(q, 'K1 split, operator-kept part'):+.1f}" for q in al], sep="\n")
days = {r["quarter"]: r["results_day"] for r in csv.DictReader(open(s.H / "data" / "revenue.csv"))}
lead = []
for q in al:
    if not days[q]: continue
    y, n = int(q[:4]), int(q[5]); fd = datetime.date(y + (n == 4), {1: 4, 2: 7, 3: 10, 4: 1}[n], 20); lead.append(((datetime.date.fromisoformat(days[q]) - fd).days, q))
print("lead in days, shortest and longest:", min(lead), max(lead))
q = "2026Q4"; y2 = dict(months=(1, 2)); f = FX[q]; d1, d4 = D["2026Q3"], D["2025Q4"]
n2, a2, n1 = s.ny(q, **y2), s.ny("2025Q4", **y2), s.ny("2026Q3")
gA = 1; print("OPEN QUARTER Q4 2026, October and November only, RM million: main form", round(d4 * n2 / a2 * f), "| last quarter + NY change (B3)", round((d1 - n1 + 1.5 * n2) * f), "| average", round((d4 * n2 / a2 + d1 - n1 + 1.5 * n2) / 2 * f), "| last quarter with currency", round(d1 * f), "| rate", round(f, 3))
