"""After the score: the main formula worked out again by separate code, notices before results, one lost quarter more, rivals that nearly
tie, signed misses, brokers' average. Prints no revenue figure."""
import csv, datetime as dt, statistics as st
import score as S
D = dt.date.fromisoformat; qi, qs = S.qi, S.qs
rd = lambda f: list(csv.DictReader(open("data/" + f, encoding="utf8")))
own, rev = {}, {r["quarter"]: (float(r["revenue"]), r["results_date"]) for r in rd("revenue.csv")}
for r in rd("counts.csv"): own.setdefault(r["quarter"], []).append((r["printed"], int(r["total"]) - int(r["echo"]), r["kind"]))
bad = 0; F = rd("forecasts.csv")
for r in F:
    q = r["quarter"]; day = max(x for x in own[q] if x[2] == "notice" and (D(rev[q][1]) - D(x[0])).days >= 5)
    past = [k for k in sorted(rev, reverse=True) if rev[k][1] < day[0]][:4]
    base = sum(rev[k][0] for k in past) / sum(max(x for x in own[k] if x[0] <= day[0])[1] for k in past)
    bad += abs(day[1] * base - float(r["ours"])) > .02 or day[0] != r["notice"] or qi(past[0]) - qi(past[3]) != 3
print(len(F), "forecasts worked out again by separate code;", bad, "differ")
C = [r for r in S.cases() if S.out23(r["q"])]
print("shortest time from notice to results, counted quarters:", min(r["lead"] for r in C), "days; notices not before results:", sum(r["lead"] <= 0 for r in C))
m = {qs(r["q"]): r["ours"] / r["a"] - 1 for r in C}
print(f"signed miss: average {st.mean(m.values()):+.1%}; 2017 to 2019 {st.mean(v for k, v in m.items() if k < '2020'):+.1%}; since 2024 {st.mean(v for k, v in m.items() if k > '2023'):+.1%}")
print("largest misses:", [(k, f"{v:+.0%}") for k, v in sorted(m.items(), key=lambda x: -abs(x[1]))[:6]], "; within 10%:", sum(abs(v) <= .1 for v in m.values()), "of", len(m))
avg = st.mean(r["a"] for r in C)
print("\nevery rival graded alone, both measures (lower grade); those that would not give 'worth building':")
for nm in dict.fromkeys(k for r in C for k in r["simple"]):
    use = [r for r in C if r["simple"].get(nm) is not None]
    if len(use) < .9 * len(C): continue
    w = [abs(r["ours"] - r["a"]) < abs(r["simple"][nm] - r["a"]) for r in use]; o, s = sum(w), sum(w[-8:])
    if o / len(use) < .7 or s < 5: print(f"   {nm}: won {o} of {len(use)}, last 8 {s}; its miss {st.mean(abs(r['simple'][nm] - r['a']) for r in use) / avg:.1%} of the average quarter; lost {[qs(r['q']) for x, r in zip(w, use) if not x]}")
print("\nleaving one quarter out:")
for x in C:
    k = [r for r in C if r is not x]; g = S.table(k, "", quiet=True)
    if g != "worth building": print("  without", qs(x["q"])); S.table(k, "", show=False)
print("\nbrokers' average (PAP) in print shortly before the results, taken from the company's slides, millions of zloty:")
for q, c in ((r["quarter"], float(r["average"])) for r in rd("brokers.csv")):   # moved to data/ by the review
    r = next(r for r in C if qs(r["q"]) == q); print(f"   {q}: brokers' miss {abs(c / r['a'] - 1):.1%}, ours {abs(m[q]):.1%}")
k = [r for r in C if r["q"] != qi("2025Q1")]; print("\nwithout 2025Q1 (5 own flats):", end=""); S.table(k, "", show=False)
print("\nharder guesses tried only after the score (not in the verdict): half plan or target, half average of last m")
avg8 = lambda r, m: r["simple"][f"average of last {m}"]
for m in (3, 5, 6, 8):
    for nm, pick in (("plan or target", lambda r: r["simple"]["plan for the quarter, else target (even split), else last quarter"] if r["simple"]["half plan or target, half average of last 4"] != r["simple"]["average of last 4"] else None),
                     ("target", lambda r: r["target"].get("even split"))):
        g = [(pick(r) + avg8(r, m)) / 2 if pick(r) else avg8(r, m) for r in C]
        w = [abs(r["ours"] - r["a"]) < abs(x - r["a"]) for r, x in zip(C, g)]
        print(f"   {nm}, last {m}: won {sum(w)} of {len(w)}, last 8 {sum(w[-8:])}; its miss {st.mean(abs(x - r['a']) for r, x in zip(C, g)) / avg:.1%} of the average quarter, {st.mean(abs(x / r['a'] - 1) for r, x in zip(C, g)):.1%} of the quarter itself")
print(f"ours: {st.mean(abs(r['ours'] - r['a']) for r in C) / avg:.1%}")
