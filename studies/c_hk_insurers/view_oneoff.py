"""Side view fixed before the score (frozen_amendment.json): ZhongAn's year 2023 without the one-off gain of 3,784 million yuan it named itself in
March 2024, as a base for later forecasts, for us and for every rival alike. 2023 itself is not counted. Run after score.py; score.py is not changed."""
import score as s
s.G["za", "Y", 2023] -= 3784; s.PRIOR["za", "Y", 2024] -= 3784
ALL = [f for c, k, y in sorted(s.G, key=lambda t: (t[2], t[1], t[0])) for f in [s.forecast(c, k, y)] if f]
s.YRULES = list(dict.fromkeys(k for r in ALL for k in r["W"])); C = [r for r in ALL if s.out23(r)]; s.SCALE = s.scales(C)
print("======== ZhongAn's year 2023 without the one-off gain, as a base only")
print("\n-------- reading 1"); s.table(C, "all three companies", show=5)
print("\n-------- reading 2"); s.table(C, "all three companies", "A+B", show=3)
print("\n-------- grade B"); s.table(C, "all three companies", "B", show=5)
print("\n-------- ZhongAn alone, reading 1"); s.table([r for r in C if r["co"] == "za"], "ZhongAn", least=1)
