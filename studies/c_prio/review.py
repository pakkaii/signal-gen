"""Independent review of c_prio, written from frozen_choices.json with own code (score.py is not imported).
Prints scores only: no barrel count, no quarterly ratio. Run: python -X utf8 review.py > out_review.txt

EXTRA RIVALS, listed here and committed BEFORE any of them was scored (28 December 2026). None uses barrels sold in the quarter forecast.
P = production of the quarter, U = what last quarter produced and did not sell, r4 = ratio of the last four quarters.
 1. "no ratio" (the step nobody took out on the rivals' side, though our own shorter form had it): P, P + half U, P + all U,
    last quarter's production + all U, average sales of the last four + all U; each x Brent and nothing else.
 2. gap in dollars, as in our shorter form: (P + 0, half, all U) x (Brent less last quarter's gap); the same with the average gap of the last four quarters.
 3. production one month earlier (a cargo is loaded after it is produced): last month of the quarter before + first two months, x Brent x r4; and with no ratio.
 4. each month's production x that month's Brent, plus 0, half, all U at the quarter's Brent, x r4; and with no ratio.
 5. ratio of as many past quarters as there are, up to eight: P + 0, half, all U.
 6. average of the two plainest: half [P x Brent x r4], half [P + all U, x Brent x r4], and the same with no ratio.
 7. equal mix of the three rivals that were hardest somewhere in the draft: P + half U, P + all U, average sales of four + all U, all x r4.
SECOND LIST, also committed before scoring, after I saw in the releases that PRIO prints its own closing stock of oil in barrels (nobody had named it; layout seen, only a few stock figures).
 S = stock at the end of last quarter, from the newest release in print on the forecast day; usual = average of the closing stocks of the last four quarters in print (at least two).
 8. P + (S - usual), P + half of that; x Brent x r4, and with no ratio.
 9. the same with usual stock moved with production: P + S - P x average of (closing stock / production) of the last four; whole and half; x r4, and with no ratio.
    Where no stock is in print the form falls back on P + half U. If more than two quarters need that, the form is shown for 2024 on only and does not judge.
THIRD LIST, committed before scoring but after the second list was scored. The second list, with its fall-back, beat us in 9 of 17 quarters ("skip"), but that is two different rivals
 joined at 2019, and by the rule above it does not judge. The clean way to ask the same question is one rule for all quarters:
 10. forms 8 and 9 with one change: where a release prints no stock, the stock is the last printed one plus production less sales since (all in print by then). No fall-back, all 17 quarters. These judge.
Rule: a rival counts if it exists in every counted quarter; the hardest of these and the named ones judges; it may only lower the word.
"""
import csv, datetime as dt, itertools, pathlib, statistics as st, sys
D = pathlib.Path(__file__).resolve().parent / "data"
T = lambda f: {r["quarter"]: r for r in csv.DictReader(open(D / f, encoding="utf8"))}
B, R, Z = T("barrels.csv"), T("revenue.csv"), T("prices.csv")
f = lambda x: float(x) if x not in ("", None) else None
def back(q, n=1):
    i = int(q[:4]) * 4 + int(q[5]) - 1 - n; return f"{i // 4}Q{i % 4 + 1}"
def days(q):
    y, m = int(q[:4]), int(q[5]) * 3; e = dt.date(y + m // 12, m % 12 + 1, 1)
    return [(b - a).days for a, b in ((dt.date(y, m - 2, 1), dt.date(y, m - 1, 1)), (dt.date(y, m - 1, 1), dt.date(y, m, 1)), (dt.date(y, m, 1), e))], e
brent = lambda q: st.mean(float(Z[q][k]) for k in ("b1", "b2", "b3")); fx = lambda q: st.mean(float(Z[q][k]) for k in ("f1", "f2", "f3"))
price = lambda q: brent(q) * (fx(q) if R[q]["currency"] == "BRL" else 1)
sold = lambda q: (f(B[q]["sold_final"]) or f(B[q]["sold"])) / 1e6
made = lambda q: f(B[q]["oil_per_day"]) * sum(days(q)[0]) / 1e6
rev = lambda q: float(R[q]["revenue"])
MP = T("review_months.csv") if (D / "review_months.csv").exists() else {}          # monthly production read by the reviewer; local only

ST = T("review_stocks.csv") if (D / "review_stocks.csv").exists() else {}             # closing stock as first printed in each release; local only

def when(q): return max(dt.date.fromisoformat(B[q]["printed"]), days(q)[1].replace(day=7))
C = []
for q in sorted(R):
    if q not in B or B[q]["kind"] != "note" or "2020" <= q[:4] <= "2023": continue
    if (dt.date.fromisoformat(R[q]["results_date"]) - when(q)).days >= 5: C.append(q)

def fc(q, text=True):
    """ours, named rivals, extra rivals. text=True: ratio as the rules' words have it (sum of revenue / sum of barrels x price); False: score.py's way."""
    on = when(q); past = [back(q, i) for i in range(1, 9)]; L = past[0]
    for k in past[:4]: assert dt.date.fromisoformat(R[k]["results_date"]) < on and dt.date.fromisoformat(B[k]["printed"]) <= on and R[k]["currency"] == R[q]["currency"]
    p = price(q)
    def ratio(u, ks): return sum(map(rev, ks)) / sum(u(k) * price(k) for k in ks) if text else sum(rev(k) / price(k) for k in ks) / sum(map(u, ks))
    r4, m4, P, U, A4 = ratio(sold, past[:4]), ratio(made, past[:4]), made(q), made(L) - sold(L), st.mean(map(sold, past[:4]))
    a4 = st.mean(rev(k) * p / price(k) for k in past[:4])
    N = {"P x r4": P * p * r4, "P + half U x r4": (P + U / 2) * p * r4, "P + all U x r4": (P + U) * p * r4, "P x its own ratio": P * p * m4, "P x its last ratio": P * p * ratio(made, past[:1]),
         "P + unsold of four x r4": (P + sum(made(k) - sold(k) for k in past[:4])) * p * r4, "sales of four + all U x r4": (A4 + U) * p * r4, "sales of four + half U x r4": (A4 + U / 2) * p * r4,
         "last production + all U x r4": max(made(L) + U, 0) * p * r4, "half P own ratio, half average of four x Brent": (P * p * m4 + a4) / 2, "last quarter x Brent": rev(L) * p / price(L),
         "year ago x Brent": rev(past[3]) * p / price(past[3]), "average of four x Brent": a4}
    c = fx(q) if R[q]["currency"] == "BRL" else 1
    gap = lambda k: brent(k) - rev(k) / sold(k) / (fx(k) if R[k]["currency"] == "BRL" else 1); g1, g4 = gap(L), st.mean(map(gap, past[:4]))
    X = {"1 P": P * p, "1 P + half U": (P + U / 2) * p, "1 P + all U": (P + U) * p, "1 last production + all U": max(made(L) + U, 0) * p, "1 sales of four + all U": (A4 + U) * p}
    for w, n in ((0, "no"), (.5, "half"), (1, "all")):
        X[f"2 P + {n} U, last gap"] = (P + w * U) * (brent(q) - g1) * c; X[f"2 P + {n} U, gap of four"] = (P + w * U) * (brent(q) - g4) * c
        ks = [k for k in past if k in R and k in B and R[k]["currency"] == R[q]["currency"] and dt.date.fromisoformat(R[k]["results_date"]) < on]
        X[f"5 P + {n} U, ratio of up to eight"] = (P + w * U) * p * ratio(sold, ks)
    if q in MP:
        d = days(q)[0]; dl = days(L)[0]; m = [float(MP[q][k]) for k in ("p0", "p1", "p2", "p3")]
        s = (m[0] * dl[2] + m[1] * d[0] + m[2] * d[1]) / 1e6; X["3 production a month earlier x r4"] = s * p * r4; X["3 production a month earlier, no ratio"] = s * p
        e = sum(x * n * float(Z[q][b]) * (float(Z[q][y]) if c != 1 else 1) for x, n, b, y in zip(m[1:], d, ("b1", "b2", "b3"), ("f1", "f2", "f3"))) / 1e6
        for w, n in ((0, "no"), (.5, "half"), (1, "all")): X[f"4 months x own Brent + {n} U x r4"] = (e + w * U * p) * r4; X[f"4 months x own Brent + {n} U, no ratio"] = e + w * U * p
    X["6 half P, half P + all U, x r4"] = N["P + half U x r4"]; X["6 half P, half P + all U, no ratio"] = X["1 P + half U"]      # the same sum as P + half U
    X["7 mix of the three hardest"] = (N["P + half U x r4"] + N["P + all U x r4"] + N["sales of four + all U x r4"]) / 3
    Y, known = {}, [float(ST[k]["stock"]) / 1e6 for k in past[:4] if k in ST]; S = float(ST[L]["stock"]) / 1e6 if L in ST else None; have = S is not None and len(known) >= 2
    if have:
        ex, ex2 = S - st.mean(known), S - P * st.mean(float(ST[k]["stock"]) / 1e6 / made(k) for k in past[:4] if k in ST)
    for n, e in (("8 P + stock over usual", ex), ("9 P + stock over usual share", ex2)) if have else (("8 P + stock over usual", U / 2), ("9 P + stock over usual share", U / 2)):
        for w, m in ((1, "whole"), (.5, "half")):
            z = P + (w * e if have else e)
            Y[f"{n}, {m}, x r4"] = z * p * r4; Y[f"{n}, {m}, no ratio"] = z * p
    def stock(k):
        return float(ST[k]["stock"]) / 1e6 if k in ST else stock(back(k)) + made(k) - sold(k)
    if ST:
        l4 = [stock(k) for k in past[:4]]; e1 = l4[0] - st.mean(l4); e2 = l4[0] - P * st.mean(a / made(k) for a, k in zip(l4, past[:4]))
        for n, e in (("10 P + stock over usual", e1), ("10 P + stock over usual share", e2)):
            for w, m in ((1, "whole"), (.5, "half")):
                X[f"{n}, {m}, x r4"] = (P + w * e) * p * r4; X[f"{n}, {m}, no ratio"] = (P + w * e) * p
    return dict(stock=have, Y=Y, ours=sold(q) * p * r4, plain=sold(q) * p, N=N, X=X)

def grade(w, n, w8, o, r): return "too few" if n < 12 else "worth building" if w / n >= .7 and w8 >= 5 and o < r else "caution" if o <= .9 * r and w / n >= .5 else "skip"
ORDER = ["too few", "skip", "caution", "worth building"]
def score(qs, F, extra=False, only=None, mine="ours", show=True, title=""):
    us = lambda q: rev(q) / (fx(q) if R[q]["currency"] == "BRL" else 1); allm = st.mean(map(us, qs)); words = []; out = []
    for me in ("itself", "own years", "all dollars"):
        den = {q: rev(q) if me == "itself" else st.mean(rev(k) for k in qs if (k < "2020") == (q < "2020")) if me == "own years" else allm * rev(q) / us(q) for q in qs}
        err = lambda g: [abs(g(q) - rev(q)) / den[q] for q in qs]
        o = err(lambda q: F[q][mine]); names = [k for k in {**F[qs[0]]["N"], **(F[qs[0]]["X"] if extra else {})} if all(k in F[q]["N"] or k in F[q]["X"] for q in qs)]
        if only: names = [k for k in names if k in only]
        E = {k: err(lambda q: {**F[q]["N"], **F[q]["X"]}[k]) for k in names}; h = min(names, key=lambda k: st.mean(E[k])); w = [a < b for a, b in zip(o, E[h])]
        g = grade(sum(w), len(qs), sum(w[-8:]), st.mean(o), st.mean(E[h]))
        if g == "worth building" and grade(sum(w) - 1, len(qs), sum(w[-8:]) - 1, st.mean(o), st.mean(E[h])) != g: g = "caution"
        words.append(g); out.append((me, h, st.mean(o), st.mean(E[h]), sum(w), sum(w[-8:]), st.mean(o[-8:]), st.mean(E[h][-8:]), g, E, o))
    low = min(words, key=ORDER.index)
    if show:
        print(f"\n{title}: {len(qs)} quarters -> {low}")
        for t in out: print(f"  {t[0]:12s} ours {t[2]:.1%} v {t[3]:.1%} ({t[1]}); won {t[4]}; last 8 won {t[5]}, {t[6]:.1%} v {t[7]:.1%} -> {t[8]}")
    return low, out

if __name__ == "__main__":
    print("counted:", len(C), C[0], "to", C[-1])
    F, G = {q: fc(q) for q in C}, {q: fc(q, False) for q in C}
    sv = T("forecasts.csv"); n1 = "(PRODUCTION + 0.5 x what last quarter did not sell) x Brent x ratio of barrels sold"; n2 = n1.replace("0.5", "1"); n3 = "PRODUCTION x Brent x ratio of barrels sold"
    for a, b in (("ours", lambda q: G[q]["ours"]), (n1, lambda q: G[q]["N"]["P + half U x r4"]), (n2, lambda q: G[q]["N"]["P + all U x r4"]), (n3, lambda q: G[q]["N"]["P x r4"]), ("barrels sold x Brent, nothing else", lambda q: G[q]["plain"])):
        print(f"  largest gap to the saved forecasts (scorer's reading): {max(abs(b(q) / float(sv[q][a]) - 1) for q in C):.4%}  {a}")
    print(f"  largest gap between the two readings of the ratio: {max(abs(F[q]['ours'] / G[q]['ours'] - 1) for q in C):.2%}")
    print("\n=== 1 and 2. Named rivals"); score(C, F, title="A. ratio as the rules' words have it (ours and rivals alike)"); score(C, G, title="B. ratio as score.py works it out")
    print("\n=== 4. With the extra rivals of the list above")
    W = {}
    for t, H in (("A. words", F), ("B. scorer", G)):
        low, out = score(C, H, True, title=t); W[t] = low
        for me in out:
            print("   ten hardest,", me[0]); E, o = me[9], me[10]
            for k in sorted(E, key=lambda k: st.mean(E[k]))[:10]:
                w = [a < b for a, b in zip(o, E[k])]; print(f"      {st.mean(E[k]):.1%} won {sum(w)} last8 {sum(w[-8:])} -> {grade(sum(w), 17, sum(w[-8:]), st.mean(o), st.mean(E[k]))}  {k}")
        print("   words over the extra rivals alone:", {m[0]: {g: sum(grade(sum(a < b for a, b in zip(m[10], e)), 17, sum(a < b for a, b in zip(m[10][-8:], e[-8:])), st.mean(m[10]), st.mean(e)) == g for k, e in m[9].items() if k[0].isdigit()) for g in ORDER[1:]} for m in out})
    print("\n=== Third list alone (one rule, all 17 quarters)")
    for t, H in (("A. words", F), ("B. scorer", G)):
        low, out = score(C, H, True, only=[k for k in H[C[0]]["X"] if k.startswith("10 ")], title=t)
        for m in out: print("     ", m[0], "; ".join(f"{k} {st.mean(e):.1%} won {sum(a < b for a, b in zip(m[10], e))}/{sum(a < b for a, b in zip(m[10][-8:], e[-8:]))}" for k, e in sorted(m[9].items(), key=lambda t: st.mean(t[1]))[:4]))
    print("\n=== Neighbours of the rival that decides (written after it was scored; they do not judge)")
    def rs(k, own=False): return (float(ST[k]["stock"]) / 1e6 - (float(ST[k]["trading"] or 0) / 1e6 if own and k == "2025Q4" else 0)) if k in ST else rs(back(k)) + made(k) - sold(k)      # own: without the oil held for trading, end of 2025
    def alt(q, n, own):
        ks = [back(q, i) for i in range(1, n + 1)]; return (made(q) + rs(ks[0], own) - made(q) * st.mean(rs(k, own) / made(k) for k in ks)) * price(q)
    for n, own in ((4, False), (4, True), (3, False), (2, False), (1, False)):
        for q in C: F[q]["X"]["alt"] = alt(q, n, own)
        low, out = score(C, F, True, only=["alt"], show=False); print(f"  usual share over last {n}{', without trading oil' if own else ''}: {low};", "; ".join(f"{m[0]} {m[2]:.1%} v {m[3]:.1%} won {m[4]}/{m[5]} {m[8]}" for m in out))
    for q in C: del F[q]["X"]["alt"]
    chk = [(k, abs(rs(back(k)) + made(k) - sold(k) - rs(k)) / made(k)) for k in ST if k in B and back(k) in B and (back(k) in ST or k == "2018Q3")]
    print(f"  rolling the stock forward (stock + production - sales) against the stock printed next: middle gap {st.median(g for _, g in chk):.1%} of the quarter's production, largest {max(g for _, g in chk):.1%}; 2017 and 2018: {max(g for k, g in chk if k < '2019'):.1%}")
    print("\n=== 5. How much single quarters decide")
    for t, H in (("A. words", F), ("B. scorer", G)):
        for ex in (False, True):
            base = score(C, H, ex, show=False)[0]
            one = [f"{q} -> {g}" for q in C for g in [score([k for k in C if k != q], H, ex, show=False)[0]] if g != base]
            two = [(a, b, g) for a, b in itertools.combinations(C, 2) for g in [score([k for k in C if k not in (a, b)], H, ex, show=False)[0]] if g != base]
            print(f"  {t}, extra rivals {'in' if ex else 'out'}: base {base}; one quarter out changes it: {one or 'never'}; two out: {len(two)} of 136 pairs", {g: sum(x[2] == g for x in two) for g in ORDER if any(x[2] == g for x in two)}, "; adjacent pairs:", [f"{a}+{b} {g}" for a, b, g in two if back(b) == a])
    for t, l in (("first Peregrino purchase out", ("2024Q4", "2025Q1")), ("first Peregrino purchase out, only December's quarter", ("2024Q4",)), ("all quarters since the first purchase out", tuple(q for q in C if q >= "2024Q4"))):
        score([q for q in C if q not in l], F, True, title=t + " (words, extra rivals in)")
    score([q for q in C if q > "2024"], F, True, title="2024 on (words, extra rivals in)")
    NP = ["sales of four + all U x r4", "sales of four + half U x r4", "last production + all U x r4", "last quarter x Brent", "year ago x Brent", "average of four x Brent", "1 last production + all U", "1 sales of four + all U"]
    score(C, F, True, only=NP, title="without any rival that uses this quarter's production (words)")
    print("\n=== Second list: PRIO's own printed oil stock. Stock in print for", sum(F[q]["stock"] for q in C), "of 17 quarters, so by the rule above it does not judge")
    for q in C: F[q]["N0"], F[q]["X0"] = F[q]["N"], F[q]["X"]; F[q]["X"] = {**F[q]["X"], **F[q]["Y"]}
    for qs, t in (([q for q in C if q > "2024"], "2024 on, stock forms only"), (C, "all 17, stock forms only, P + half U where no stock is printed")):
        low, out = score(qs, F, True, only=list(F[C[0]]["Y"]), title=t)
        for m in out:
            print("     ", m[0], "; ".join(f"{k} {st.mean(e):.1%} won {sum(a < b for a, b in zip(m[10], e))}/{sum(a < b for a, b in zip(m[10][-8:], e[-8:]))}" for k, e in sorted(m[9].items(), key=lambda t: st.mean(t[1]))[:4]))
    score(C, F, True, title="if they were allowed to judge with everything else")
    for q in C: F[q]["X"] = F[q]["X0"]
    print("\n=== Grade B: plain barrels x Brent as the judge, and as our forecast")
    for q in C: F[q]["X"]["plain"] = F[q]["plain"]
    score(C, F, True, only=["plain"], title="ours against plain barrels x Brent")
    for q in C: del F[q]["X"]["plain"]
    score(C, F, True, mine="plain", title="plain barrels x Brent against the hardest of all rivals")
