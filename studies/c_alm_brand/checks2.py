"""Third of the quarters by storm index, always against the rival of the main score (same quarter, all earlier years)."""
import score as s, numpy as np
cl, ix, nm = s.load(); c = s.counted(s.table(cl, ix, nm)); by = sorted(c, key=lambda r: r["S"])
for t, g in (("few storms", by[:6]), ("middle", by[6:13]), ("most storms", by[13:]), ("July-September only", [r for r in c if r["p"][5] == "3"])):
    a = [abs(r["main"] - r["y"]) for r in g]; b = [abs(r["A"]["sameall"] - r["y"]) for r in g]
    print(f"{t}: n={len(g)} won {sum(x < y for x, y in zip(a, b))}, miss {np.mean(a):.2f} against {np.mean(b):.2f}")
