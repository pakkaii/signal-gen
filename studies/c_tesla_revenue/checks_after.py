"""Checks made AFTER the first score. They change nothing in the verdict."""
import copy, datetime as dt, statistics as st, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import score as s
cnt = [q for q in s.CAND if q not in s.OUT]
def run(name, qs=cnt):
    F = {q: s.forecasts("automotive", q) for q in qs}; a = {q: s.first("automotive", q) for q in qs}
    ms = lambda g, k, q: abs(F[q][g][k] - a[q]) / a[q]; mean = lambda g, k: st.mean(ms(g, k, q) for q in qs)
    h = min(F[qs[0]][1], key=lambda k: mean(1, k)); w = [ms(0, "MAIN", q) < ms(1, h, q) for q in qs]
    print(f"{name}: {sum(w)}/{len(qs)} last8 {sum(w[-8:])} | {mean(0,'MAIN'):.2%} v {mean(1,h):.2%} {h} | {s.verdict(len(qs), sum(w), sum(w[-8:]), mean(0,'MAIN'), mean(1,h))}")
    return F, a, w, h
F, a, w, h = run("as scored")
n = len(cnt); print("one flipped win:", s.verdict(n, sum(w) - 1, sum(w[-8:]) - 1, *(st.mean(abs(F[q][g][k] - a[q]) / a[q] for q in cnt) for g, k in ((0, "MAIN"), (1, h)))), f"{sum(w)-1}/{n}; wins needed for half: {-(-n//2)}, for 70%: {next(k for k in range(n+1) if k/n >= .7)}")
base = copy.deepcopy(s.out_rows)
def alt(name, ch):
    s.out_rows.clear(); s.out_rows.update(copy.deepcopy(base)); s.out_rows.update(ch); run(name); s.out_rows.clear(); s.out_rows.update(base)
Y = lambda v: [{"scope": "total", "basis": "year", "value": v}]
alt("2019Q3+Q4 yearly number", {"2019Q3": Y(380000), "2019Q4": Y(360000)})
alt("2025Q2 growth still valid", {"2025Q2": Y(1789226)})
alt("both", {"2019Q3": Y(380000), "2019Q4": Y(360000), "2025Q2": Y(1789226)})
quarters_with = [q for q in cnt if q in base]; quarters_without = [q for q in cnt if q not in base]
run("quarters with a company number", quarters_with); run("quarters without", quarters_without)
lead = [(s.D(s.dates[q]["first_release"]) - s.D(s.sig[q]["notice_date"])).days for q in cnt]
print("lead days: min", min(lead), "middle", st.median(lead), "max", max(lead), "| last 8", lead[-8:])
print("per-car revenue change, quarter on quarter, middle size:", f"{st.median(abs(1 - F[q][0]['MAIN'] / a[q]) for q in cnt):.1%}")
print("bias main:", f"{st.mean(F[q][0]['MAIN'] / a[q] - 1 for q in cnt):+.2%}", "bias 2024 on", f"{st.mean(F[q][0]['MAIN'] / a[q] - 1 for q in cnt if q > '2020'):+.2%}")
print("direction v last quarter right:", sum((F[q][0]['MAIN'] > F[q][1]['A01_last_quarter']) == (a[q] > F[q][1]['A01_last_quarter']) for q in cnt), "of", n)
d, r, t = 486532, 20560, 28046
print("live Q4 2026: automotive = deliveries x", f"{r/d*1e6:,.1f} USD; total = that +", t - r, "| example 450,000 cars:", round(450000 * r / d), "| S1 factor", f"{r/(2*8295+478237)*1e6:,.1f}")
