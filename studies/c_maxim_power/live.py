"""October to December 2026 from the files on disk: the frozen formula, and the same with the published loss factor and Rider E (found after the score).
Before running in January: fetch December (get_meter.py) and run make_inputs.py. Nothing here is scheduled."""
import datetime as dt, os, sys
_o = sys.stdout; sys.stdout = open(os.devnull, "w", encoding="utf-8")
import check_loss as K
sys.stdout = _o
q = "2026Q4"; H = K.gross[q]; days = sorted({d for d, _, m in H if m is not None}); T = [(d, p, m or 0) for d, p, m in H if d <= days[-1]]
print("metered to", days[-1], "| days", len(days), "of 92 | output, MWh", round(sum(m for _, _, m in T)))
g = sum(p * m for _, p, m in T) / 1000; n = sum(p * m * (1 - K.lf(d) - K.RE[q]) for d, p, m in T) / 1000
print(f"so far, thousand dollars: frozen formula {g:.0f}; with the loss step {n:.0f}; average pool price {sum(p for _, p, _ in H) / len(H):.2f} over {len(H)} hours")
day = {}
for d, _, m in T: day.setdefault(d, []).append(m)
off = [d for d in day if sum(day[d]) / len(day[d]) < 5]; print("days off:", len(off), ", ".join(f"{d:%d %b}" for d in off))
rest = 92 - len(days); print(f"if the remaining {rest} days earn like the last 28 metered: frozen formula {g + rest * sum(p * m for d, p, m in T if d > days[-1] - dt.timedelta(28)) / 28000:.0f}")
print("last quarter", K.S.C["2026Q3"]["revenue_kcad"], "| year ago", K.S.C["2025Q4"]["revenue_kcad"])
