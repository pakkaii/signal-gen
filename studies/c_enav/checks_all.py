"""Extra looks after the first score on the enlarged history. They change no verdict."""
import statistics as st, sys
import score as s, score_all as a
sys.stdout.reconfigure(encoding="utf-8")
c = a.build("issue of October 2018"); H = "price_x_last_traffic"; new = [p for p in c if p < "2020"]
print("1. our units against the totals ENAV printed in its own slides and reports (difference, %)")
P = {("2016Q2", 2): 3784665, ("2016Q4", 4): 8299670, ("2017Q1", 1): 1572061, ("2017Q2", 2): 3876837, ("2017Q3", 3): 6706828, ("2017Q4", 4): 8631816, ("2018Q2", 2): 4215603, ("2018Q3", 3): 7323676, ("2018Q4", 4): 9433866, ("2019Q2", 2): 4528609}
for (p, n), v in P.items(): print("  ", p, "year to date", round((sum(s.units(s.back(p, i)) for i in range(n)) / v - 1) * 100, 3))
print("2. main formula against each simple forecast: wins and last 8, all counted, then new quarters alone")
for n in s.RIV:
    w = [s.miss(p, "MAIN") < s.miss(p, n) for p in c]; print(f"   {n:22s} {sum(w)} of {len(c)}, last 8: {sum(w[-8:])}, miss {s.avg(c, n):.2f}% | new: {sum(w[:12])} of 12, miss {s.avg(new, n):.2f}%")
print("3. sign of our miss by quarter of the year (average, %):", {k: round(st.mean((s.F[p]['MAIN'] / s.rev[p] - 1) * 100 for p in c if p[5] == k), 2) for k in "1234"})
print("4. ENAV's 2017 to 2019 remarks read another way (company numbers put in): won of 23, last 8, won of the 12 new, average miss of the rival on the 12")
base = a.old_rd
def run(name, change):
    def rd(f):
        r = base(f)
        if f == "guidance.csv": r = r + [x for x in (change(dict(q)) for q in base("guidance_early.csv")) if x]
        if f == "early_traffic.csv": r = r + base("early_traffic_early.csv")
        return r
    s.rd = rd; d = a.build("issue of October 2018"); w = [s.miss(p, "MAIN") < a.closer(p, H) for p in d]
    print(f"   {name:58s} {sum(w)}, {sum(w[-8:])}, {sum(w[:12])}, {st.mean(a.closer(p, H) for p in d[:12]):.2f}%")
run("as frozen", lambda q: q)
run("low end of the 2018 range (3.2%)", lambda q: {**q, "growth_pct": "3.2"} if q["growth_pct"] == "4.3" else q)
run("high end of the 2018 range (5.4%)", lambda q: {**q, "growth_pct": "5.4"} if q["growth_pct"] == "4.3" else q)
run("'same as the first half' not taken as a number", lambda q: None if q["growth_pct"] in ("8.7", "7.4") else q)
run("numbers quoted from Eurocontrol left out", lambda q: None if q["growth_pct"] in ("2.8", "4.3") else q)
s.rd = lambda f: base(f) + (base(f.replace(".csv", "_early.csv")) if f in ("guidance.csv", "early_traffic.csv") else []); a.build("issue of October 2018")
print("5. days from the 25th to the results, new quarters:", {p: (s.rel[p] - s.fdate(p)).days for p in new})
o = dict(__import__("csv").reader(open("revenue.csv", encoding="utf-8"))) if 0 else {r["period"]: float(r["ytd_eur_m"]) for r in base("revenue.csv") if r["period"] < "2020"}
print("6. 2019 first prints equal the comparatives printed a year later:", all(o[p] == s.ytd[p] for p in o))
