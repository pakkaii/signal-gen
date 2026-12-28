"""Later checks, after the first score. They never change the verdict of out_first.txt. Run: python -X utf8 checks.py > out_checks.txt
Prints no figure of the arm; its share of the group's profit only rounded and over several halves."""
import csv, datetime as dt, pathlib, statistics as st
import fx, score as S
H = pathlib.Path(__file__).resolve().parent
hi, hs = S.hi, S.hs
ALL = [f for h in sorted(S.G) for f in [S.forecasts(h)] if f and f["ours"] is not None and f["a"] is not None]
C = [r for r in ALL if S.out23(r["h"])]
print("1. WITHOUT THE HALF ADDED BY THE AMENDMENT (March 2016): the 14 first expected")
c14 = [r for r in C if r["h"] != hi("2016-03")]
for k, t in (("simple", "reading 1"), ("plain", "reading 2"), ("short", "grade B")): S.table(c14, t, k)
print("\n2. WITHOUT THE HALVES THE CHANGED LABEL TOUCHES (March and September 2019)")
for k, t in (("simple", "reading 1"), ("plain", "reading 2")): S.table([r for r in C if r["h"] not in (hi("2019-03"), hi("2019-09"))], t, k)
print("\n3. TWO MORE RIVALS from the company's core profit (they differ in the half to March 2024 only)")
G = S.G; core = dict(y23=4144.1, h1=2458.9, h1_before=3289.9)
X = []
for r in C:
    s = dict(r["simple"]); base = s["profit target, year less first half, else year ago"]
    m = r["h"] == hi("2024-03")
    s["core year x target less core first half, else profit target"] = core["y23"] * 1.075 - core["h1"] if m else base
    s["core half a year ago x target, else profit target"] = (core["y23"] - core["h1_before"]) * 1.075 if m else s["profit target, else year ago"]
    X.append(dict(r, simple=s))
S.table(X, "reading 1 with them")
print("\n4. THE OTHER VIEWS FOR READING 2 AND GRADE B")
for t, f in (("without the half to March 2024", lambda h: h != hi("2024-03")), ("first halves", lambda h: h % 2 == 1), ("second halves", lambda h: h % 2 == 0), ("2015 to 2019", lambda h: h < hi("2020-03")), ("since 2024", lambda h: h > hi("2023-09"))):
    for k in ("plain", "short"): S.table([r for r in C if f(r["h"])], f"{t}, {k}", k)
print("\n5. DOES THE ARM'S PROFIT MOVE WITH THE GROUP'S?")
def corr(x, y):
    a, b = st.mean(x), st.mean(y); return sum((p - a) * (q - b) for p, q in zip(x, y)) / (sum((p - a) ** 2 for p in x) * sum((q - b) ** 2 for q in y)) ** .5
rows = []
for r in ALL:
    h = r["h"]; ya = G[h - 2]["owners"]; rows.append((h, r["ours"] - ya, r["a"] - ya))
for t, f in (("all, with 2020 to 2023", lambda h: True), ("counted", S.out23), ("2015 to 2019", lambda h: h < hi("2020-03")), ("since 2024", lambda h: h > hi("2023-09"))):
    v = [(x, y) for h, x, y in rows if f(h)]
    print(f"  {t}: n={len(v)}, correlation of the two changes against a year ago {corr(*zip(*v)):+.2f}, same direction {sum((x > 0) == (y > 0) for x, y in v)} of {len(v)}")
sh = {}
for h in G:
    on = S.notice(h)
    if on is None: continue
    a = S.arm6(h, on)
    if a is not None: sh[h] = a * S.rate(h) / G[h]["owners"]
for t, f in (("2014 to 2019", lambda h: h < hi("2020-03")), ("2020 to 2023", lambda h: hi("2020-03") <= h <= hi("2023-09")), ("since 2024", lambda h: h > hi("2023-09"))):
    v = [x for h, x in sh.items() if f(h)]
    print(f"  arm's profit as a share of the group's owners' profit, {t}: middle {round(st.median(v) * 20) * 5}%, {len(v)} halves")
print("\n6. INDEPENDENT RECOMPUTATION of our forecast and of 'year ago' (own reading of the files, own dates)")
arm = {(int(r["year"]), int(r["months"])): float(r["profit"]) for r in csv.DictReader(open(H / "data/arm.csv", encoding="utf8"))}
rep = {r["half"]: float(r["owners_profit_hkd_million"]) for r in csv.DictReader(open(H / "reported_profit.csv", encoding="utf8"))}
def six(y, m):
    if m == 9: v, a, b = arm[y, 9] - arm[y, 3], dt.date(y, 3, 31), dt.date(y, 10, 1)
    else: v, a, b = arm[y - 1, 12] - arm[y - 1, 9] + arm[y, 3], dt.date(y - 1, 9, 30), dt.date(y, 4, 1)
    q = [x for d, x in fx.R.items() if a < d < b]; return v * st.fmean(q)
E1, E0, A, D = [], [], [], []
for r in C:
    y, m = r["h"] // 2, 9 if r["h"] % 2 else 3; k, k0 = f"{y}-{m:02d}", f"{y - 1}-{m:02d}"
    f = rep[k0] + six(y, m) - six(y - 1, m); D.append(abs(f - r["ours"])); E1.append(abs(f - rep[k])); E0.append(abs(rep[k0] - rep[k])); A.append(rep[k])
print(f"  halves {len(A)}, largest difference from the scorer {max(D):.3f} million; ours {st.fmean(E1) / st.fmean(A):.1%} / year ago {st.fmean(E0) / st.fmean(A):.1%} of the average half; of the half itself {st.fmean([e / a for e, a in zip(E1, A)]):.1%} / {st.fmean([e / a for e, a in zip(E0, A)]):.1%} (all halves kept)")
print("\n7. HOW MANY RIVALS MISS BY LESS THAN WE DO, and the plain ones by name (% of the average half)")
av = st.mean(r["a"] for r in C); our = st.mean(abs(r["ours"] - r["a"]) for r in C) / av
m = {k: st.mean(abs(r["simple"][k] - r["a"]) for r in C) / av for k in C[0]["simple"] if all(r["simple"].get(k) is not None for r in C)}
print(f"  {sum(x < our for x in m.values())} of {len(m)} simple forecasts that exist for every half miss by less than ours ({our:.1%})")
for k in ("year ago", "last half", "average of last 2", "average of last 4", "year ago x latest growth"):
    print(f"  {k}: {m[k]:.1%}; we win {sum(abs(r['ours'] - r['a']) < abs(r['simple'][k] - r['a']) for r in C)} of {len(C)}")
