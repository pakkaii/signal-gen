"""Writes inputs_chains.csv (each chain's revenue and the year-ago figure printed beside it) and inputs_reading.csv (each quarter's first print and first day out). No forecast, no comparison."""
import csv, pathlib, score as S
H = pathlib.Path(__file__).resolve().parent
with open(H / "inputs_chains.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("chain,quarter,results_day,revenue_musd,year_ago_same_report_musd,days,days_year_ago,left_out_for_purchase".split(","))
    for k in S.CHAINS:
        for q, (d, v, c, n, m) in S.C[k].items(): w.writerow([S.CHAINS[k], S.qs(q), d, round(v, 3), round(c, 3), n, m, int(q in S.BOUGHT.get(k, ()))])
P, first = S.reading()
with open(H / "inputs_reading.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("quarter,first_day_out,filed,form,revenue_first_filed_musd,later_prints_that_differ".split(","))
    for q in sorted(P):
        d, v, form = P[q][0]
        w.writerow([S.qs(q), first[q], d, form, round(v, 3), "; ".join(f"{x[0]}: {x[1]:.3f}" for i, x in enumerate(P[q][1:], 1) if abs(x[1] - P[q][i - 1][1]) > .0005)])
