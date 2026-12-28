"""Checks after the first score (list fixed in frozen_choices.json, the last three added when the inputs were collected). They do not change the verdict."""
import numpy as np, score as s
cl, ix, nm = s.load(); rows = s.table(cl, ix, nm); c = s.counted(rows)
def line(t, rs, **k):
    if len(rs) < 2: print(t, "too few"); return
    g = s.grade(rs, show=False, **k); print(f"{t}: n={g['n']} won {g['w']}, miss {g['m']:.2f} against {g['h']} {g['r']:.2f} ({(1-g['m']/g['r'])*100:+.0f}%)")
print("Hardest rival is picked again in each line, which is hard on us in small groups.\n")
line("all counted", c)
big = max(c, key=lambda r: r["S"]); line(f"without the biggest storm quarter ({big['p']})", [r for r in c if r is not big])
by = sorted(c, key=lambda r: r["S"]); k = len(c) // 3
line("lowest third by storm index", by[:k]); line("middle third", by[k:-k]); line("highest third", by[-k:])
line("without the rain term", c, get=lambda r: r["B"]["storm_only"]); line("without the storm term", c, get=lambda r: r["B"]["rain_only"])
line("cube", c, get=lambda r: r["B"]["cube"]); line("plain fitted line", c, get=lambda r: r["B"]["plain_fit"])
line("2018-2019", [r for r in c if r["p"] < "2020"]); line("2024-2026", [r for r in c if r["p"] > "2023Q4"])
line("without the quarter I had read about before (2026Q2)", [r for r in c if r["p"] != "2026Q2"])
for q in "1234": line(f"quarter {q} of the year", [r for r in c if r["p"][5] == q])
g = [(s.grade([x for x in c if x is not r], show=False), r["p"]) for r in c]
print("leave one out, miss smaller by:", f"{min(100*(1-a['m']/a['r']) for a,_ in g):+.0f}% (without {min(g,key=lambda t:1-t[0]['m']/t[0]['r'])[1]}) to {max(100*(1-a['m']/a['r']) for a,_ in g):+.0f}% (without {max(g,key=lambda t:1-t[0]['m']/t[0]['r'])[1]})")
g = s.grade(c, show=False); print("one win flipped:", s.verdict(g["n"], g["w"] - 1, g["w8"] - (1 if any(g["win"][-8:]) else 0), g["m"], g["r"]))
d = [np.sign(r["main"] - r["A"]["avg8"]) == np.sign(r["y"] - r["A"]["avg8"]) for r in c]; print(f"right side of the average of the last 8: {sum(d)} of {len(d)}")
for n, rs in (("all quarters", sorted(set(cl) & set(ix))), ("2020-2023 left out", [p for p in sorted(set(cl) & set(ix)) if not "2020" <= p[:4] <= "2023"])):
    y = [cl[p] for p in rs]; print(f"correlation with the figure, {n} ({len(rs)}): " + ", ".join(f"{t} {np.corrcoef(y, [ix[p][k] for p in rs])[0,1]:.2f}" for t, k in (("storm", "S"), ("rain", "R"), ("cube", "C"))))
for t, ch in (("2022 with Alm. Brand alone", {"2022Q2": 1.3, "2022Q3": 2.5, "2022Q4": 1.0}), ("2023 to March 2024 as restated later", {"2023Q1": 2.4, "2023Q2": .6, "2023Q3": 5.0, "2023Q4": 8.6, "2024Q1": 4.7})):
    line(t, s.counted(s.table({**cl, **ch}, ix, nm)))
