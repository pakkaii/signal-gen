"""Checks after the first score. They cannot change a verdict."""
import csv
import datetime as dt
import email.utils

import score as s

RES = {"2017Q1": "2017-04-27", "2017Q2": "2017-07-27", "2017Q3": "2017-10-30", "2017Q4": "2018-02-28", "2018Q1": "2018-04-27", "2018Q2": "2018-07-31",
       "2018Q3": "2018-10-30", "2018Q4": "2019-02-28", "2019Q1": "2019-04-29", "2019Q2": "2019-07-31", "2019Q3": "2019-10-30", "2019Q4": "2020-04-07",
       "2024Q1": "2024-05-16", "2024Q2": "2024-08-22", "2024Q3": "2024-11-07", "2024Q4": "2025-03-25", "2025Q1": "2025-05-14", "2025Q2": "2025-08-20",
       "2025Q3": "2025-11-17", "2025Q4": "2026-03-23", "2026Q1": "2026-05-25", "2026Q2": "2026-09-03", "2026Q3": "2026-11-16"}
fd = {r["quarter"]: email.utils.parsedate_to_datetime(r["server_date"]).date() for r in csv.DictReader(open(s.H / "file_dates.csv", encoding="utf-8"))}
fd.update({"2017Q4": dt.date(2018, 1, 4), "2025Q3": dt.date(2025, 10, 1)})      # opened in earlier rounds
cnt = list(RES)
print("Timing: file date, results date, days between; days from the cut-off (15th) to the results")
L, C = [], []
for q in cnt:
    r = dt.date.fromisoformat(RES[q])
    y, m = (int(q[:4]), int(q[5]) * 3 + 1) if q[5] != "4" else (int(q[:4]) + 1, 1)
    C.append((r - dt.date(y, m, 15)).days)
    ok = q in fd and fd[q] <= dt.date(y, m, 15)
    if ok:
        L.append((r - fd[q]).days)
    print(f"  {q}  {fd.get(q, 'link dead')}  {r}  {(r - fd[q]).days if ok else 'not shown'}  {C[-1]}")
print("shown for", len(L), "of", len(cnt), "| file to results: shortest", min(L), "middle", sorted(L)[len(L) // 2], "| cut-off to results: shortest", min(C), "middle", sorted(C)[len(C) // 2])

for name, S, ours, riv, hard in (("SHARES", s.A, s.shares, s.rivals_shares, "last quarter x sessions x WIG, 0.75"),
                                 ("COMMODITIES", s.B, s.commodities, lambda q: s.rivals(s.B, q), "average of last 4")):
    print("\n" + name)
    m = {q: abs(ours(q)["MAIN"] / S[q] - 1) for q in cnt}
    R = {q: {k: abs(v / S[q] - 1) for k, v in riv(q).items()} for q in cnt}
    h = {q: R[q][hard] for q in cnt}
    for t, drop in (("without the four quarters whose file date is not shown", ("2017Q1", "2017Q2", "2017Q3", "2024Q1")),
                    ("without the fourth quarters that rest on the workbook", ("2017Q4", "2018Q4", "2019Q4", "2025Q4")),
                    ("without the half-years seen after the freeze", ("2024Q1", "2024Q2", "2025Q1", "2025Q2", "2026Q1", "2026Q2"))):
        Q = [q for q in cnt if q not in drop]
        k = min(R[cnt[0]], key=lambda k: sum(R[q][k] for q in Q))
        print(f"  {t}: won {sum(m[q] < R[q][k] for q in Q)} of {len(Q)}, {100 * sum(m[q] for q in Q) / len(Q):.1f}% against {100 * sum(R[q][k] for q in Q) / len(Q):.1f}% ({k}): {s.verdict(m, {q: R[q][k] for q in Q}, Q)}")
    big = sorted(cnt, key=lambda q: -abs(S[q] / S[s.back(q, 1)] - 1))[:8]
    print(f"  the 8 quarters that moved most: won {sum(m[q] < h[q] for q in big)}, ours {100 * sum(m[q] for q in big) / 8:.1f}%, hardest {100 * sum(h[q] for q in big) / 8:.1f}%")
    print(f"  largest miss of ours {100 * max(m.values()):.1f}%, of the hardest {100 * max(h.values()):.1f}%")
    d = [ours(q)["MAIN"] > S[s.back(q, 1)] for q in cnt]
    print("  direction against last quarter called right:", sum(a == (S[q] > S[s.back(q, 1)]) for a, q in zip(d, cnt)), "of", len(cnt))
    best = [q for q in cnt if m[q] < min(R[q].values())]
    print("  beat every one of the rivals at once in", len(best), "of", len(cnt))

print("\nCOMMODITIES: which line made the misses of 2017 to 2019 and of 2024 on (average miss of each line forecast, percent of the total)")
for t, Q in (("2017 to 2019", cnt[:12]), ("2024 on", cnt[12:])):
    out = {}
    for k in s.LINES:
        out[k] = sum(abs(s.R[s.back(q, 1)][k] * s.V[q][k] / s.V[s.back(q, 1)][k] - s.R[q][k]) / s.B[q] for q in Q) / len(Q)
    print(" ", t, {k: round(100 * v, 1) for k, v in out.items()})
