"""Later checks, after the first score; none changes the verdict. Averages only. python -I -X utf8 checks.py > checks.txt"""
import csv, datetime as dt, pathlib, re, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import score as S
A = S.cases(); C = [r for r in A if S.out23(r["h"])]; avg = st.mean(abs(r["a"]) for r in C); miss = lambda f, c=C: st.mean(abs(f(r) - r["a"]) for r in c) / avg
# 1. everything again with pandas, from the same local files
import pandas as pd
ln = pd.read_csv(H / "data/line.csv").set_index("half").value; ac = pd.read_csv(H / "data/airchina.csv").set_index("report"); sk = pd.read_csv(H / "data/stake.csv")
fx = pd.read_csv(H / "data/eurofxref-hist.zip", index_col=0, parse_dates=True).sort_index(); rt = pd.to_numeric(fx.HKD, errors="coerce") / pd.to_numeric(fx.CNY, errors="coerce")
def prod(y, k, unit=False):
    v = ac.value; p = v[f"{y-1}FY"] - v[f"{y-1}M9"] + v[f"{y}Q1"] if k == 1 else v[f"{y}M9"] - v[f"{y}Q1"]
    on = ac.printed[f"{y}Q1" if k == 1 else f"{y}M9"]; end = f"{y}-03-31" if k == 1 else f"{y}-09-30"; s = sk[(sk.printed <= on) & (sk.effective <= end)].stake.iloc[-1] / 100
    return s * p * rt[f"{y-1}-10-01":f"{y}-03-31"].mean() if k == 1 else s * p * rt[f"{y}-04-01":f"{y}-09-30"].mean()
d = {}
for h in range(S.hi("2010H1"), S.LAST + 1): d[h] = prod(h // 2, h % 2 + 1)
bad = 0
for r in A:
    k = [i for i in range(S.hi("2010H1"), r["h"])][-4:]; f = d[r["h"]] + sum(ln[S.hs(i)] - d[i] for i in k) / len(k); bad += abs(f - r["ours"]) > .01
print(f"1. forecasts worked out again with other code: {len(A)}, different: {bad}")
# 2. arithmetic of the parts
print(f"2. average size of Air China's part {st.mean(abs(r['part']) for r in C):.0f}, of the remainder {st.mean(abs(r['rem']) for r in C):.0f}, of the line {avg:.0f} (HK$ million, 23 halves)")
print(f"   our average miss HK${miss(lambda r: r['ours']) * avg:.0f} million; forecast too low by {st.mean(r['a'] - r['ours'] for r in C):.0f} on average; 2011-16 {st.mean(r['a'] - r['ours'] for r in C if r['h'] < 4034):.0f}, 2017-19 {st.mean(r['a'] - r['ours'] for r in C if 4034 <= r['h'] < 4040):.0f}, since 2024 {st.mean(r['a'] - r['ours'] for r in C if r['h'] >= 4048):.0f}")
print(f"   right sign (profit or loss): {sum((r['ours'] > 0) == (r['a'] > 0) for r in C)} of {len(C)}, year ago {sum((r['simple']['year ago'] > 0) == (r['a'] > 0) for r in C)}")
dirn = lambda g: sum((g(r) > r['simple']['year ago']) == (r['a'] > r['simple']['year ago']) for r in C); print(f"   right side of the year-ago half: {dirn(lambda r: r['ours'])} of {len(C)}")
print("   within HK$200 million:", sum(abs(r["ours"] - r["a"]) <= 200 for r in C), "of", len(C), "| year ago:", sum(abs(r["simple"]["year ago"] - r["a"]) <= 200 for r in C))
x = [r["part"] for r in C]; y = [r["a"] for r in C]; print(f"   correlation of Air China's part with the line {st.correlation(x, y):.2f}; changes from a year ago {st.correlation([r['part'] - S.part(r['h'] - 2) for r in C], [r['a'] - S.LINE[r['h'] - 2][0] for r in C]):.2f}")
# 3. cross-holding, by hindsight: Cathay's own half-year profit spread evenly over its months
cx = {}
T = {f.name: f.read_text(encoding="utf8") for f in (H / "data/txt").glob("cathay_results_*.txt")}; seen = 0; n = 0
for r in csv.reader(open(H / "data/cx_profit.csv")):
    if r[0] == "half1": continue
    y, a = int(r[0]), float(r[1]); cx[y * 2] = a
    if r[2]: cx[y * 2 + 1] = float(r[2]) - a
    for v, tag in ((r[1], f"{y}08"), (r[2], f"{y + 1}03")):
        if not v: continue
        n += 1; s = f"{abs(int(v)):,}"; ok = any(f"_{tag}" in k and re.search(r"(?<![\d,])" + s + r"(?![\d,])", t) for k, t in T.items()); seen += ok
        if not ok: print("   not found:", tag, "-", "Cathay's own profit")
print(f"3. Cathay's own profits found in its papers: {seen} of {n}")
loop = lambda h: S.stake(h) * .2999 * (cx[h - 1] + cx[h]) / 2 if h - 1 in cx else S.stake(h) * .2999 * cx[h]
def out(r):
    p = [i for i in range(S.hi("2010H1"), r["h"])][-4:]; q = lambda i: S.part(i) - loop(i); return q(r["h"]) + st.mean(S.LINE[i][0] - q(i) for i in p)
print(f"   the loop is worth HK${st.mean(abs(loop(r['h'])) for r in C):.0f} million a half on average ({st.mean(abs(loop(r['h'])) for r in C) / avg:.0%} of the line); our miss with it taken out {miss(out):.1%} against {miss(lambda r: r['ours']):.1%}")
# 4. remainder: other averages, by hindsight
for k in (2, 3, 6, 8):
    print(f"4. remainder as average of last {k}: miss {miss(lambda r: r['part'] + st.mean(S.LINE[i][0] - S.part(i) for i in list(range(S.hi('2010H1'), r['h']))[-k:])):.1%}")
ho = lambda r: r["part"] + st.mean(S.LINE[i][0] - S.part(i) for i in [i for i in range(S.hi("2010H1"), r["h"]) if i % 2 == r["h"] % 2][-2:]); print(f"   same half of the last two years: {miss(ho):.1%}")
# 5. simplest rival
ya = lambda r: r["simple"]["year ago"]; w = [abs(r["ours"] - r["a"]) < abs(ya(r) - r["a"]) for r in C]; print(f"5. against the year-ago half alone: won {sum(w)} of {len(C)}, miss {miss(lambda r: r['ours']):.1%} against {miss(ya):.1%}; in the halves lost we were worse by HK${st.mean(abs(r['ours'] - r['a']) - abs(ya(r) - r['a']) for x, r in zip(w, C) if not x):.0f} million on average, in those won better by {st.mean(abs(ya(r) - r['a']) - abs(r['ours'] - r['a']) for x, r in zip(w, C) if x):.0f}")
big = sorted(C, key=lambda r: -abs(r["a"] - ya(r))); print(f"   the 12 halves with the largest change from a year ago: won {sum(abs(r['ours'] - r['a']) < abs(ya(r) - r['a']) for r in big[:12])} of 12; the 11 with the smallest: {sum(abs(r['ours'] - r['a']) < abs(ya(r) - r['a']) for r in big[12:])} of 11")
