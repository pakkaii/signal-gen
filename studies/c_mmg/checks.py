"""Checks made after the first score. None of them changes the verdict's rules or rivals."""
import statistics as st, sys
sys.path.insert(0, __file__.rsplit("checks.py", 1)[0] or ".")
import score as s
T = [h for h in s.HALVES[1:] if s.REV.get(h) is not None]
cnt = [t for t in T if t not in s.OUT and t not in s.CRISIS and t not in s.LATE_BASE]
ms = lambda f, t: abs(f / s.REV[t] - 1) * 100
main = {t: s.ours(t) for t in T}; R = {t: s.rivals(t) for t in T}
def line(nm, F):
    X = [ms(F[t], t) for t in cnt]; M = [ms(main[t], t) for t in cnt]
    print(f"  {nm:64s} miss {st.mean(X):5.2f} middle {st.median(X):5.2f} | main formula wins {sum(a < b - 1e-9 for a, b in zip(M, X))}/19, last 8 {sum(a < b - 1e-9 for a, b in zip(M[-8:], X[-8:]))}, ties {sum(abs(a - b) < 1e-9 for a, b in zip(M, X))}")
print("1. Rivals without tonnes, thought of after the score")
g, gs, l, y = "guidance (even halves) + price", "guidance (last year's split) + price", "last half + price", "year ago + price"
mk = lambda *n: {t: st.mean(R[t][k] for k in n) for t in T}
line("frozen hardest: mean of guidance and last half + price", mk(g, l))
line("mean of guidance (last year's split) and last half", mk(gs, l))
line("mean of guidance, last half, year ago", mk(g, l, y))
line("mean of both guidance forms and last half", mk(g, gs, l))
line("mean of guidance and last half x usual season", mk(g, "last half x usual season + price"))
line("two parts guidance, one part last half", {t: (2 * R[t][g] + R[t][l]) / 3 for t in T})
line("one part guidance, two parts last half", {t: (R[t][g] + 2 * R[t][l]) / 3 for t in T})
line("middle value of all 22 frozen rivals", {t: st.median(R[t].values()) for t in T})
line("middle value of the 13 frozen rivals with a price step", {t: st.median(v for k, v in R[t].items() if "+ price" in k) for t in T})
print("\n2. Output instead of sales (the same report's tonnes made)")
def made_fc(t):
    k = s.HALVES[s.IX[t] - 1]; b = lambda h: sum(s.Q.get((t, h, n, m), 0) * s.P(m, h) for n in s.MAIN_METAL if s.counted_in_revenue(n, h) for m in ("copper", "zinc", "lead"))
    return s.REV[k] * b(t) / b(k) if b(k) else float("nan")
line("last revenue x value of copper, zinc and lead made", {t: made_fc(t) for t in T})
print("\n3. Second half of 2018 with Dugald River's tonnes before 1 May 2018 taken out of the base")
z0 = s.metal_fc("2018H2", "zinc"); old = main["2018H2"]; keep = dict(s.ACC)
DR = {"zinc": (55022, 28737)}                                # half-year, June quarter (June 2018 report); May and June taken as 2/3 of the quarter
for m, (h, q) in DR.items(): s.ACC["2018H1", m] = keep["2018H1", m] - h + q * 2 / 3
new = s.ours("2018H2"); z1 = s.metal_fc("2018H2", "zinc"); s.ACC.update(keep)
act = s.REV["2018H2"]
print(f"  first score: total {old:,.0f} v {act:,.0f} ({100*(old/act-1):+.1f}%), zinc {z0:.1f} v {s.RM['2018H2']['zinc']:.1f}")
print(f"  repaired:    total {new:,.0f} v {act:,.0f} ({100*(new/act-1):+.1f}%), zinc {z1:.1f}; average miss over 19 {st.mean([ms(main[t], t) for t in cnt if t != '2018H2'] + [ms(new, '2018H2')]):.2f}%; still a win: {ms(new, '2018H2') < ms(R['2018H2']['mean of guidance and last half + price'], '2018H2')}")
print("\n4. Signed misses, US$ million, and what the hedges explain")
for t in cnt:
    act = sum(s.hedge_actual(t, m) for m in s.METALS); pub = s.H1(t)
    if act or pub: print(f"  {t}: forecast {main[t]:8.1f} actual {s.REV[t]:8.1f} miss {main[t]-s.REV[t]:7.1f}; hedge result in revenue {act:7.1f}, published by the forecast date {pub:6.1f}")
print("\n5. Timing"); import datetime as dt
D = {r["name"]: r["filed_hk_time"][:10] for r in s.read("documents.csv")}
iso = lambda x: dt.datetime.strptime(x, "%d/%m/%Y").date()
for t in cnt:
    p, r = iso(D[f"p_{t[:4]}Q{2 if t.endswith('H1') else 4}"]), iso(D["r_" + (t if t.endswith("H1") else t[:4] + "FY")])
    print(f"| {t} | {p} | {r} | {(r-p).days} | {main[t]:,.0f} | {s.REV[t]:,.0f} | {100*(main[t]/s.REV[t]-1):+.1f}% | {100*(R[t]['mean of guidance and last half + price']/s.REV[t]-1):+.1f}% | {'yes' if ms(main[t],t)<ms(R[t]['mean of guidance and last half + price'],t) else 'no'} |")

print("\n6. Direction from the half before (right calls)"); k = lambda t: s.HALVES[s.IX[t] - 1]
print("  main", sum((main[t] > s.REV[k(t)]) == (s.REV[t] > s.REV[k(t)]) for t in cnt), "of 19; hardest rival", sum((R[t]["mean of guidance and last half + price"] > s.REV[k(t)]) == (s.REV[t] > s.REV[k(t)]) for t in cnt), "of 19")
print("  chance of 13 or more wins out of 19 by coin toss:", round(sum(__import__("math").comb(19, i) for i in range(13, 20)) / 2 ** 19, 3))
M = [ms(main[t], t) for t in cnt]; print("  main formula, last 8:", round(st.mean(M[-8:]), 2), "hardest rival, last 8:", round(st.mean(ms(R[t]["mean of guidance and last half + price"], t) for t in cnt[-8:]), 2), "one basket, last 8:", round(st.mean(ms(s.one_basket(t), t) for t in cnt[-8:]), 2))
print("  main formula within 5%:", sum(x < 5 for x in M), "of 19; largest", round(max(M), 1))
