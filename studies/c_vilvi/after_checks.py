"""Checks made AFTER the first score. They do not change the verdict rules; rivals not named beforehand are marked as such."""
import csv, math, sys, statistics as st, datetime as dt
import score as S
sys.stdout.reconfigure(encoding="utf-8")
rows = list(csv.DictReader(open(S.H / "data/margins.csv", encoding="utf-8")))
P = S.P; lab, idx, mean = S.lab, S.idx, S.mean
for co in ("VLP", "PZV"):
    M = {idx(r["quarter"]): float(r["gross"]) / float(r["sales"]) for r in rows if r["company"] == co}
    rel = {idx(r["quarter"]): r["release_date"] for r in rows if r["company"] == co}
    fc = list(csv.DictReader(open(S.H / f"data/forecasts_{co}.csv", encoding="utf-8")))
    C = [idx(r["quarter"]) for r in fc if r["counted"] == "True"]
    main, nop, pri, sh, side = S.make(co, M)
    print("\n####", co, len(C), "counted quarters")
    # 1. second working-out of the main formula, own code
    mx = dict(VLP=(("cheese", .5), ("butter", .25), ("whey", .05)), PZV=(("cheese", .15), ("smp", .05)))[co]
    worst = 0
    for i in C:
        a, b = P[lab(i)], P[lab(i - 1)]; sell = 1.0
        for k, w in mx: sell += w * (a[k] - b[k]) / b[k]
        c0 = 1 - M[i - 1]; c1 = c0 * (1 + .7 * (a["milk_lag"] - b["milk_lag"]) / b["milk_lag"]) / sell
        worst = max(worst, abs((1 - .5 * (c0 + c1)) - main(i)))
    print("largest difference between the two workings, in points:", round(100 * worst, 9))
    # 2. sizes
    print("average margin %.1f%%, median %.1f%%, lowest %.1f%%, highest %.1f%%" % tuple(100 * f([M[i] for i in C]) for f in (st.mean, st.median, min, max)))
    e = {i: 100 * (main(i) - M[i]) for i in C}
    print("bias (forecast less real) %.2f points; forecast error median size %.2f" % (st.mean(e.values()), st.median(map(abs, e.values()))))
    # 3. rivals nobody named beforehand
    def g(i): return M.get(i)
    def dev(i):      # usual gap between this calendar quarter and the average of the four quarters before it
        v = [M[i - 4 * y] - mean(M[i - 4 * y - k] for k in range(1, 5)) for y in range(1, 6) if all(i - 4 * y - k in M for k in range(5))]
        return sum(v) / len(v) if len(v) >= 2 else 0.0
    def seas(i):
        v = [M[i - 4 * y] - M[i - 4 * y - 1] for y in range(1, 6) if i - 4 * y in M and i - 4 * y - 1 in M]
        return sum(v) / len(v) if len(v) >= 2 else 0.0
    def pl(i, lag, w=1.0): return 1 - (1 - M[i - 1]) * (1 - w + w * P[lab(i)]["milk" + lag] / P[lab(i - 1)]["milk" + lag]) / (P[lab(i)]["cheese"] / P[lab(i - 1)]["cheese"])
    def a4(i): return mean([M.get(i - k) for k in range(1, 5)])
    extra = {
        "no price: average of last 4 + usual season": lambda i: a4(i) + dev(i),
        "no price: half (last + season), half average of last 4 + season": lambda i: (M[i - 1] + seas(i) + a4(i) + dev(i)) / 2,
        "no price: last quarter + half the usual season": lambda i: M[i - 1] + seas(i) / 2,
        "no price: half (last + season), half (year ago)": lambda i: (M[i - 1] + seas(i) + M[i - 4]) / 2,
        "no price: half (last + season), half average of last 4": lambda i: (M[i - 1] + seas(i) + a4(i)) / 2,
        "price: half the plain cheese-to-milk change, milk a month late": lambda i: (pl(i, "_lag") + M[i - 1]) / 2,
        "price: whole plain change, milk a month late": lambda i: pl(i, "_lag"),
        "price: half the milk move, milk a month late": lambda i: M[i - 1] - (1 - M[i - 1]) * .35 * (P[lab(i)]["milk_lag"] / P[lab(i - 1)]["milk_lag"] - 1)}
    print("rivals thought of AFTER the score:")
    mm = mean(abs(e[i]) for i in C)
    for n, f in extra.items():
        x = {i: 100 * (f(i) - M[i]) for i in C}; b = mean(abs(v) for v in x.values()); w = [abs(e[i]) < abs(x[i]) - 1e-12 for i in C]
        print(f"  miss {b:.2f}, ours {mm:.2f} ({100 * (1 - mm / b):.0f}% smaller), ours won {sum(w)}/{len(C)}, last 8 {sum(w[-8:])} -> {S.word(len(C), sum(w), sum(w[-8:]), mm, b)} | {n}")
    # 4. how likely is luck
    h = "last quarter + usual season" if co == "VLP" else "last quarter + fitted cheese-to-milk change"
    f = {**nop, **pri}[h]; D = [abs(100 * (f(i) - M[i])) - abs(e[i]) for i in C]
    print("mean gain over the hardest rival %.2f points, standard error %.2f" % (st.mean(D), st.stdev(D) / math.sqrt(len(D))))
    # 5. hardest rival chosen afresh without each era, or without the three quarters that help most
    allr = {**nop, **pri}
    best3 = sorted(C, key=lambda i: -(abs(100 * (f(i) - M[i])) - abs(e[i])))[:3]
    for t, Q in (("without 2008-2009", [i for i in C if i // 4 > 2009]), ("without 2024-2025", [i for i in C if i // 4 < 2024]), ("2010 to 2019 only", [i for i in C if 2010 <= i // 4 <= 2019]), ("without our three best quarters " + str([lab(i) for i in best3]), [i for i in C if i not in best3])):
        ms = {n: mean(abs(100 * (r(i) - M[i])) for i in Q) for n, r in allr.items()}; n = min(ms, key=ms.get)
        w = [abs(e[i]) < abs(100 * (allr[n](i) - M[i])) - 1e-12 for i in Q]; a = mean(abs(e[i]) for i in Q)
        print(f"  {t}: hardest '{n}', won {sum(w)}/{len(Q)}, last 8 {sum(w[-8:])}, ours {a:.2f}, its {ms[n]:.2f} -> {S.word(len(Q), sum(w), sum(w[-8:]), a, ms[n])}")
    # 6. big moves
    big = [i for i in C if abs(M[i] - M[i - 1]) >= .04]
    print("quarters whose margin moved 4 points or more:", len(big), "| direction right", sum((main(i) - M[i - 1]) * (M[i] - M[i - 1]) > 0 for i in big))
    bs = [i for i in big if seas(i)]
    print("  of these, season known for", len(bs), "| season's call right", sum(seas(i) * (M[i] - M[i - 1]) > 0 for i in bs), "| ours right", sum((main(i) - M[i - 1]) * (M[i] - M[i - 1]) > 0 for i in bs))
    strong = [i for i in C if abs(main(i) - M[i - 1]) >= .03]
    print("quarters where we called a move of 3 points or more:", len(strong), "| direction right", sum((main(i) - M[i - 1]) * (M[i] - M[i - 1]) > 0 for i in strong))
    s = [i for i in C if abs(seas(i)) > 0]
    print("direction right, the usual season's own call:", sum(seas(i) * (M[i] - M[i - 1]) > 0 for i in s), "of", len(s), "| ours on the same", sum((main(i) - M[i - 1]) * (M[i] - M[i - 1]) > 0 for i in s))
    # 7. lead
    lead = [(dt.date.fromisoformat(rel[i]) - dt.date.fromisoformat(S.cutoff(i))).days for i in C if rel[i]]
    print("days from cut-off to the file date: median", st.median(lead), "range", min(lead), max(lead), "| known for", len(lead), "of", len(C), "| after quarter end add 30 or 31")

# 9. first look at October to December 2026, prices up to 20 December only (not a saved forecast)
import build_prices as B
w = B.wk[(2026, 4)]
a = dict(cheese=(mean(w["EDAM"]) + mean(w["GOUDA"])) / 2, butter=mean(w["BUTTER"]), whey=mean(w["WHEYPOWDER"]), milk=mean(.8 * B.LT[2026, m] + .2 * B.LV[2026, m] for m in (9, 10, 11)))
b = P["2026Q3"]; r = next(r for r in rows if r["company"] == "VLP" and r["quarter"] == "2026Q3")
m0 = float(r["gross"]) / float(r["sales"])
sell = .2 + .5 * a["cheese"] / b["cheese"] + .25 * a["butter"] / b["butter"] + .05 * a["whey"] / b["whey"]
full = 1 - (1 - m0) * (.3 + .7 * a["milk"] / b["milk_lag"]) / sell
print("\nOct-Dec 2026, weeks so far", len(w["EDAM"]), {k: f"{100 * (a[k] / b['milk_lag' if k == 'milk' else k] - 1):+.1f}%" for k in a}, "last margin %.1f, forecast %.1f, whole move %.1f" % (100 * m0, 50 * (m0 + full), 100 * full))
