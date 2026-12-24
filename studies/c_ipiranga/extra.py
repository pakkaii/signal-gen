"""Written AFTER the first score, for information only. Changes no forecast and no verdict. Uses score.py as frozen."""
import score as s
rev, V, pr = s.load(); A = [r for r in s.build(rev, V, pr) if r["q"] >= "2024Q1"]
P = [r for r in A if r["q"] >= "2025Q1"]
print("== quarters with a dated by-distributor page before results"); s.line(P, "1Q25-3Q26"); s.line(P, "1Q25-3Q26, Vibra study's rivals", riv=s.RIV_V)
s.line([r for r in P if r["q"] not in s.WARNED], "the same without the warned quarters")
s.line([r for r in A if r["q"] < "2025Q1"], "2024, no dated page")
s.line(P, "1Q25-3Q26 against Vibra's litres", hard="c_vibra_litres")
print("\n== last month missing for the formula AND for the national rival (the frozen line cut it for the formula only)")
a, b = [], []
for r in A:
    q, l = r["q"], s.q_add(r["q"], -1); L = r["f"]["last_quarter"]
    f = [100 * (L * s.base(V[k], pr, q, last=2) / s.base(V[k], pr, l, last=2) / r["actual"] - 1) for k in ("ipiranga", "market")]
    a.append(abs(f[0])); b.append(abs(f[1])); print(q, *(round(x, 2) for x in f))
print("won", sum(x < y for x, y in zip(a, b)), "of", len(a), "miss", round(sum(a) / len(a), 2), "v", round(sum(b) / len(b), 2))
print("\n== regulator's litres of the four products against the volume the company prints, thousand m3 (the company also counts other products)")
co = {"2023Q4": 6099, "2024Q1": 5583, "2024Q2": 5850, "2024Q3": 6123, "2024Q4": 6013, "2025Q1": 5578, "2025Q2": 5733, "2025Q3": 6170, "2025Q4": 6443, "2026Q1": 6021, "2026Q2": 6173, "2026Q3": 6735}
for q, c in co.items(): v = s.volume(V["ipiranga"], q); print(q, round(v), c, f"{100 * (v / c - 1):.1f}%")
print("\n== Ipiranga's share of national litres in value, %"); print({q: round(100 * s.base(V["ipiranga"], pr, q) / s.base(V["market"], pr, q), 1) for q in co})
