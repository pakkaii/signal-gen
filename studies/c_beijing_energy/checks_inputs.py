"""Input checks before the score: only output (the signal) and names, no revenue."""
import score as s
for h in range(s.hi("2014H1"), s.hi("2026H1") + 1):
    m = s.mwh(h); r = h - 1
    t = set(s.T.get(r, {})); miss = {p: round(v / sum(m.values()) * 100, 1) for p, v in m.items() if p not in t and v > 0}
    neg = {p: round(v) for p, v in m.items() if v < 0}
    print(s.hs(h), "output", round(sum(m.values())), "provinces not in the newest paper, % of output:", miss, "negative:" + str(neg) if neg else "", "MW", [s.capm(h, b, h) and round(s.capm(h, b, h)) for b in (0, 1)])
print("days between notice and results:", {s.hs(h): (s.P[h][0] - s.NDATE[f"{h//2}{'Q2' if h%2==0 else 'Q4'}"]).days for h in range(s.hi("2014H1"), s.hi("2026H1") + 1)})
