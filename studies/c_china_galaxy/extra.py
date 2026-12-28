"""After the score, for information only: direction, big moves, and the 2018Q2 figure without the restatement."""
import datetime as dt
import score as s
M = s.Model(); r = []
for q in s.QS:
    cut = s.day(s.RESULTS[q]) - dt.timedelta(5)
    r.append((q, M.A[q], M.ours(q, cut)["main"], M.fee(s.back(q, 1), cut), M.rivals(q, cut)[0]["avg3 +price"]))
print("direction against last quarter:", sum((f > l) == (a > l) for q, a, f, l, h in r), "of", len(r))
big = sorted(r, key=lambda x: -abs(x[1] / x[3] - 1))[:7]
m = lambda f, a: abs(f / a - 1)
print("seven biggest moves:", *[f"{q} {a / l - 1:+.0%}" for q, a, f, l, h in big], "| won", sum(m(f, a) < m(h, a) for q, a, f, l, h in big),
      f"| miss {sum(m(f, a) for q, a, f, l, h in big) / 7:.1%} against {sum(m(h, a) for q, a, f, l, h in big) / 7:.1%}")
up = [x for x in r if x[2] / x[3] > 1.1]; dn = [x for x in r if x[2] / x[3] < .9]
for n, z in (("turnover up over 10%", up), ("turnover down over 10%", dn)):
    print(n, len(z), "quarters, average signed miss", f"{sum(f / a - 1 for q, a, f, l, h in z) / len(z):+.1%}")
M.A["2018Q2"] = 1972.371 - 1187.856
d, g = s.run(M, show=False)
print("2018Q2 from first prints only (784.5):", d["won"], "of", d["n"], f"{d['m']:.1%} against {d['r']:.1%} [{d['h']}]", g)
