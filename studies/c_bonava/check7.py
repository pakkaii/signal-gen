"""Thought of AFTER the scores: the best shorter form (homes due x revenue per home by country) against the hardest rivals without the calendar."""
import statistics as st, io, contextlib
from score import F, COUNT, ACT, misses, qi, qs, X
g = lambda f: f["B"]["only country"]
for t, ks in (("all 20", COUNT), ("2016 to 2019", [q for q in COUNT if q < qi("2020Q1")]), ("2024 on", [q for q in COUNT if q > qi("2020Q1")])):
    for h in (1, 2):
        o = misses(ks, g, h); L = sorted((st.mean(misses(ks, lambda f: f["A"][a], h)), a) for a in F[ks[0]]["A"]); m, a = L[0]; e = misses(ks, lambda f: f["A"][a], h); w = [x < y for x, y in zip(o, e)]
        print(f"{t}, measure {h}: {st.mean(o):.1f}% against {m:.1f}% ({a}); closer in {sum(w)} of {len(ks)}, last 8 {sum(w[-8:])}")
print("its misses, % of the quarter:", ", ".join(f"{qs(q)} {(g(F[q]) / ACT[q] - 1) * 100:+.0f}" for q in COUNT))
