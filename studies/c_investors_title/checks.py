"""Later checks, all after the first score. None changes the verdict. Run: python -X utf8 checks.py > checks.txt"""
import collections, csv, datetime as dt, pathlib, statistics as st
import score as S
H = pathlib.Path(__file__).resolve().parent; qi = S.qi
ALL = S.cases(); K = [r for r in ALL if S.count(r["q"])]
def line(c, title, fc=lambda r: r["ours"], keep=None):
    gr = []
    for me, res in S.compare(c if keep is None else [{**r, "simple": {n: v for n, v in r["simple"].items() if keep(n)}} for r in c], "simple", fc).items():
        h = res[0]; g, g1 = S.grade(h[3], h[2], h[4], h[6], h[0]), S.grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0])
        gr.append("caution" if g == "worth building" and g1 != g else g); print(f"  {title[:62]:62s} {me:8s} n={h[2]} won {h[3]} last8 {h[4]} ours {h[6]:.2%} hardest {h[0]:.2%} ({h[1][:90]}) -> {gr[-1]}")
    return min(gr, key=S.RANK.get)
print("1. First score again"); line(K, "as scored")
print("\n2. All forecasts worked out again from the two input lists, with separate code")
rv, pm = list(csv.DictReader(open(H / "inputs_rivals.csv"))), {r["quarter"]: r for r in csv.DictReader(open(H / "inputs_premiums.csv"))}; bad = 0
for r in ALL:
    q = S.qs(r["q"]); p = f"{int(q[:4]) - 1}{q[4:]}"; lim = dt.date.fromisoformat(pm[q]["first_day_out"]) - dt.timedelta(5)
    g = [float(x["from_customers_musd"]) / float(x["from_customers_year_ago"]) for x in rv if x["quarter"] == q and x["left_out_for_purchase"] == "0" and dt.date.fromisoformat(x["results_day"]) <= lim]
    b = float(pm[p]["net_premiums_written_first_filed_musd"])
    for z in filter(None, pm[p]["later_prints_that_differ"].split("; ")):
        if dt.date.fromisoformat(z[:10]) <= lim: b = float(z[12:])
    bad += abs(b * st.fmean(g) - r["ours"]) > .01
print(f"  {len(ALL)} forecasts, {bad} differ by more than 0.01 million")
print("\n3. Simple side without some of its helps")
line(K, "own past only", keep=lambda n: "home sales" not in n and "rate" not in n and "rivals'" not in n)
line(K, "no home sales (own past, bond rate, rivals' quarter before)", keep=lambda n: "home sales" not in n)
line(K, "home sales only", keep=lambda n: "home sales" in n)
print("\n4. Against every named simple forecast alone")
for me, res in S.compare(K).items(): print("  ", me, collections.Counter(S.grade(h[3], h[2], h[4], h[6], h[0]) for h in res), "of", len(res), "; ours is closer on average than", sum(h[6] < h[0] for h in res))
print("\n5. Leaving out one quarter")
def g(c): return min((S.grade(h[3], h[2], h[4], h[6], h[0]) for h in (v[0] for v in S.compare(c).values())), key=S.RANK.get)
print("  ", collections.Counter(g([x for x in K if x is not r]) for r in K))
print("\n6. Side version 2 (last quarter x the rivals' step since last quarter)")
f2 = lambda r: r["side"]["2: last quarter x the rivals' step since last quarter"]
for c, t in ((K, "all counted"), ([r for r in K if r["q"] < qi(2020, 1)], "up to 2019"), ([r for r in K if r["q"] >= qi(2024, 1)], "since 2024"), ([r for r in ALL if not S.out23(r["q"])], "2020 to 2023")): line(c, t, f2)
line(K, "all counted, against own past only", f2, keep=lambda n: "home sales" not in n and "rate" not in n and "rivals'" not in n)
print("\n7. How it misses")
for c, t in (([r for r in K if r["q"] < qi(2020, 1)], "up to 2019"), ([r for r in K if r["q"] >= qi(2024, 1)], "since 2024")): print(f"   {t}: too high on average by {st.mean(r['ours'] / r['a'] - 1 for r in c):+.1%}")
ya = lambda r: r["simple"]["year ago"]; lq = lambda r: r["simple"]["last quarter"]
print(f"   within 5%: {sum(abs(r['ours'] / r['a'] - 1) <= .05 for r in K)}, within 10%: {sum(abs(r['ours'] / r['a'] - 1) <= .1 for r in K)} of {len(K)}; right direction against a year ago: {sum((r['ours'] - ya(r)) * (r['a'] - ya(r)) > 0 for r in K)}, against last quarter: {sum((r['ours'] - lq(r)) * (r['a'] - lq(r)) > 0 for r in K)}")
x, y = [r["g"] - 1 for r in K], [r["a"] / ya(r) - 1 for r in K]
print(f"   growth of Investors Title against growth of the rivals, counted quarters: correlation {st.correlation(x, y):.2f}; 2020 to 2023: {st.correlation([r['g'] for r in ALL if not S.out23(r['q'])], [r['a'] / ya(r) for r in ALL if not S.out23(r['q'])]):.2f}")
print("\n8. Purchase rule loosened"); old = dict(S.BOUGHT); S.BOUGHT.update(stc=old["stc"][:10]); line([r for r in S.cases() if S.count(r["q"])], "Stewart kept in since October 2025"); S.BOUGHT.update(old)
