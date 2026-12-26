"""checks.py: the checks named in frozen_choices.json. Nothing here changes the verdict."""
import csv, random, sys, statistics as st
sys.path.insert(0, __file__.rsplit("checks.py", 1)[0] or ".")
import score as s
from score import D, R, I, O, C, pe
sys.stdout.reconfigure(encoding="utf-8")
ps = [p for p in sorted(R) if p >= D("2013-12-31") and not 2020 <= p.year <= 2023 and p != D("2019-03-31")]
F = {p: s.forecasts(p) for p in ps + [D("2019-03-31")]}
m = lambda k, p: abs(F[p][k] / R[p] - 1) * 100 if F[p][k] else None
def line(name, S, a="M", b=None):
    h = b or min(s.RIV, key=lambda k: st.mean(m(k, p) for p in S)); S = [p for p in S if m(a, p) is not None]; x, y = st.mean(m(a, p) for p in S), st.mean(m(h, p) for p in S); w = sum(m(a, p) < m(h, p) for p in S)
    v = "building" if len(S) >= 12 and w >= .7 * len(S) and x < y and sum(m(a, p) < m(h, p) for p in S[-8:]) >= 5 else "caution" if x <= .9 * y and w >= len(S) / 2 else "skip"
    print(f"{name:58} {a} {x:5.2f}% v {h} {y:5.2f}%  closer {w}/{len(S)}, last 8 {sum(m(a,p)<m(h,p) for p in S[-8:])}/8  -> {v}"); return v
print("PER QUARTER signed miss, percent"); print(f"{'':11}" + "".join(f"{k:>8}" for k in ("M", "S1", "S2", "S3", "R6", "R7b")) + "   ratio booked/computed, all heads")
for p in ps: print(p, "".join(f"{(F[p][k]/R[p]-1)*100:8.2f}" if F[p][k] else f"{'-':>8}" for k in ("M", "S1", "S2", "S3", "R6", "R7b")), f"{R[p]*1e6/C(p):8.3f}")
line("all counted", ps); line("with January-March 2019 added", sorted(ps + [D("2019-03-31")]))
line("to 2019", [p for p in ps if p.year < 2020]); line("from 2024", [p for p in ps if p.year > 2023])
line("without quarters touched by a charge step", [p for p in ps if p not in (D("2024-06-30"), D("2026-06-30"), D("2026-09-30"))])
line("without assumed traffic dates", [p for p in ps if p < D("2025-12-31")])
line("hardest chosen on quarters before the last eight", ps, b=min(s.RIV, key=lambda k: st.mean(m(k, p) for p in ps[:-8])))
line("against R7, total heads only", ps, b="R7"); line("against R6", ps, b="R6")
from collections import Counter
import io, contextlib
def quiet(*a, **k):
    with contextlib.redirect_stdout(io.StringIO()): return line(*a, **k)
print("leave one quarter out:", Counter(quiet("", [q for q in ps if q != p]) for p in ps))
print("leave one calendar year out:", {y: quiet("", [q for q in ps if q.year != y]) for y in sorted({p.year for p in ps})})
for q in (10, 0):
    pass
print("by quarter end, M average signed miss:", {mth: round(st.mean((F[p]["M"] / R[p] - 1) * 100 for p in ps if p.month == mth), 2) for mth in (3, 6, 9, 12)})
print("SIDE VERSIONS (never decide)"); line("S1 tickets issued from the day", ps, "S1"); line("S2 same signal on the year-ago quarter", ps, "S2"); line("S2 against R6", ps, "S2", "R6"); line("S3 departing heads from workbooks", ps, "S3"); line("S3, September quarters only (workbook in print)", [p for p in ps if p.month == 9], "S3")
random.seed(1); base_i, base_o = dict(I), dict(O); out = Counter(); miss = []
for t in range(300):
    for p in base_i: s.I[p] = base_i[p] * random.gauss(1, .01); s.O[p] = base_o[p] * random.gauss(1, .01); s.T[p] = s.I[p] + s.O[p]
    F = {p: s.forecasts(p) for p in ps}; out[quiet("", ps)] += 1; miss.append(st.mean(m("M", p) for p in ps))
print("1% noise in every count, 300 draws:", dict(out), "average M miss", round(st.mean(miss), 2))
