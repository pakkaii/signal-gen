"""Later checks, all after the first score. None changes the verdict. Run: python -X utf8 checks.py > checks.txt"""
import collections, csv, io, contextlib, itertools, pathlib, statistics as st, datetime as dt, zipfile
import score as S
H = pathlib.Path(__file__).resolve().parent
qi = S.qi; cnt = lambda c: [r for r in c if S.out23(r["q"])]
def line(c, title, fc=lambda r: r["ours"]):
    gr = []
    for me, res in S.compare(c, "simple", fc).items():
        h = res[0]; g, g1 = S.grade(h[3], h[2], h[4], h[6], h[0]), S.grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0])
        gr.append("caution" if g == "worth building" and g1 != g else g); print(f"  {title[:60]:60s} {me:8s} n={h[2]} won {h[3]} last8 {h[4]} ours {h[6]:.1%} hardest {h[0]:.1%} ({h[1][:70]}) -> {gr[-1]}")
    return min(gr, key=S.RANK.get)
K = cnt(S.cases()); print("1. First score again"); line(K, "as scored")
print("\n2. All forecasts worked out again from the two input lists, with separate code")
ch, rd = list(csv.DictReader(open(H / "inputs_chains.csv"))), {r["quarter"]: r for r in csv.DictReader(open(H / "inputs_reading.csv"))}
fx = collections.defaultdict(list)
for r in csv.DictReader(io.StringIO(zipfile.ZipFile(H / "data/eurofxref-hist-2026-12-23.zip").read("eurofxref-hist.csv").decode())):
    if r["Date"] >= "2009": fx[f"{r['Date'][:4]}Q{(int(r['Date'][5:7]) + 2) // 3}"].append((float(r["USD"]) / float(r["AUD"]), float(r["USD"]) / float(r["NZD"])))
bad = 0
for r in K:
    q = S.qs(r["q"]); p = f"{int(q[:4]) - 1}{q[4:]}"; lim = dt.date.fromisoformat(rd[q]["first_day_out"]) - dt.timedelta(5); g = []
    for c in ch:
        if c["quarter"] == q and c["left_out_for_purchase"] == "0" and dt.date.fromisoformat(c["results_day"]) <= lim:
            x = float(c["revenue_musd"]) / float(c["year_ago_same_report_musd"]); a, b = int(c["days"]), int(c["days_year_ago"])
            g.append(min(2, max(.5, x * b / a if c["chain"] == "Marcus" and abs(a - b) > 3 else x)))
    base = float(rd[p]["revenue_first_filed_musd"])
    for z in filter(None, rd[p]["later_prints_that_differ"].split("; ")):
        if dt.date.fromisoformat(z[:10]) <= lim: base = float(z[12:])
    av = lambda s, i: st.fmean(v[i] for v in fx[s])
    f = base * st.fmean(g) * (.5 + .42 * av(q, 0) / av(p, 0) + .08 * av(q, 1) / av(p, 1)); bad += abs(f - r["ours"]) > .01
print(f"  {len(K)} forecasts, {bad} differ by more than 0.01 million")
print("\n3. Against every named simple forecast alone (share of the quarter itself)")
res = S.compare(K)["percent"]; print("  ", collections.Counter(S.grade(h[3], h[2], h[4], h[6], h[0]) for h in res), "of", len(res))
print("\n4. Leaving out one quarter, and two")
def g(c): return min((S.grade(h[3], h[2], h[4], h[6], h[0]) for h in (v[0] for v in S.compare(c).values())), key=S.RANK.get)
one = {S.qs(r["q"]): g([x for x in K if x is not r]) for r in K}; print("   one:", collections.Counter(one.values()), [k for k, v in one.items() if v != "skip"])
top = res[0][1]; m = lambda f: st.mean(abs(f(r) / r["a"] - 1) for r in K)
print("\n5. Other weights for Australia and New Zealand (half in the rules)")
for w in (0, .4, .6):
    S.W_US, S.W_AU, S.W_NZ = 1 - w, w * .84, w * .16; line(cnt(S.cases()), f"abroad {w:.0%}")
S.W_US, S.W_AU, S.W_NZ = .5, .42, .08
print("\n6. Marcus also left out while the Wehrenberg cinemas (bought December 2016) lift its growth")
old = dict(S.BOUGHT)
for a, t in ((qi(2016, 4), "Marcus out October 2016 to December 2017"), (qi(2017, 1), "Marcus out January to December 2017")):
    S.BOUGHT["mcs"] = list(old["mcs"]) + list(range(a, qi(2017, 4) + 1)); c = cnt(S.cases()); print("   ->", line(c, t))
    print("   quarters lost:", sorted({S.qs(r["q"]) for r in K} - {S.qs(r["q"]) for r in c}))
c6 = c
for n in c[0]["side"]: line([r for r in c if r["side"][n]], "   side " + n, fc=lambda r: r["side"][n])
print("   leaving out one quarter:", collections.Counter(g([x for x in c6 if x is not r]) for r in c6))
S.BOUGHT.update(old)
print("\n7. Way of missing, and the quarters that moved most on a year ago")
print(f"   up to 2019: {st.mean(r['ours'] / r['a'] - 1 for r in K if r['q'] < qi(2020, 1)):+.1%}; since 2024: {st.mean(r['ours'] / r['a'] - 1 for r in K if r['q'] >= qi(2024, 1)):+.1%}; within 5%: {sum(abs(r['ours'] / r['a'] - 1) <= .05 for r in K)} of {len(K)}, within 10%: {sum(abs(r['ours'] / r['a'] - 1) <= .10 for r in K)}")
ya = lambda r: r["simple"]["year ago"]; big = sorted(K, key=lambda r: -abs(r["a"] / ya(r) - 1))[:12]
print(f"   12 largest moves: ours {st.mean(abs(r['ours'] / r['a'] - 1) for r in big):.1%}, hardest {st.mean(abs(r['simple'][top] / r['a'] - 1) for r in big):.1%}, year ago {st.mean(abs(ya(r) / r['a'] - 1) for r in big):.1%}; ours closer than the hardest in {sum(abs(r['ours'] - r['a']) < abs(r['simple'][top] - r['a']) for r in big)}")
print(f"   right direction against a year ago: {sum((r['ours'] - ya(r)) * (r['a'] - ya(r)) > 0 for r in K)} of {len(K)}; since 2024: {sum((r['ours'] - ya(r)) * (r['a'] - ya(r)) > 0 for r in K if r['q'] >= qi(2024, 1))} of 11")
