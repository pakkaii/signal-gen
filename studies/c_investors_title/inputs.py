"""Writes inputs_rivals.csv (each rival's revenue parts and the year-ago ones printed beside them) and inputs_premiums.csv (each quarter's first print and first day out). No forecast, no comparison."""
import csv, pathlib, score as S
H = pathlib.Path(__file__).resolve().parent
with open(H / "inputs_rivals.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("rival,quarter,results_day,from_customers_musd,from_customers_year_ago,total_musd,total_year_ago,agents_kept_musd,agents_kept_year_ago,left_out_for_purchase,note".split(","))
    for k in S.RIV:
        for q, (d, v, n) in S.C[k].items(): w.writerow([S.RIV[k], S.qs(q), d, *(round(x, 3) for a in ("customers", "total", "agents") for x in v[a]), int(q in S.BOUGHT[k]), "; ".join(n)])
P, first = S.own()
with open(H / "inputs_premiums.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f); w.writerow("quarter,first_day_out,filed,form,net_premiums_written_first_filed_musd,later_prints_that_differ".split(","))
    for q in sorted(P):
        d, v, form = P[q][0]
        w.writerow([S.qs(q), first[q], d, form, round(v, 3), "; ".join(f"{x[0]}: {x[1]:.3f}" for i, x in enumerate(P[q][1:], 1) if abs(x[1] - P[q][i - 1][1]) > .0005)])
