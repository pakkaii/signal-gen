"""After the score, explains only: average price worked out for 2014 to 2015, as a share of the price in the first-half 2016 paper (1.00 = same)."""
import score as s
ref, ra = s.tariffs(s.hi("2016H1"))
for r in ("2014H1", "2014H2", "2015H1", "2015H2"):
    t, a = s.tariffs(s.hi(r)); print(r, f"average {a / ra:.2f}", {p: round(v / ref[p], 2) for p, v in t.items() if p in ref})
