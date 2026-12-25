"""Frozen formula for October-December 2026, results expected 21 January 2027. For information: the test ended in 'skip'."""
import importlib.util, os
_s = importlib.util.spec_from_file_location("sc", os.path.join(os.path.dirname(os.path.abspath(__file__)), "score.py"))
sc = importlib.util.module_from_spec(_s); _s.loader.exec_module(sc)
F, R, PD = sc.load(); f, i = sc.forecasts(2026 * 4 + 3, F, R, PD)
for n in sc.OURS + sc.SIMPLE: print(f"{n:18s} {100*f[n]:.1f}%")
print(i)
g, _ = sc.forecasts(2026 * 4 + 3, F, R, PD, lag=-1)
print(f"one more month of delay (picked after the score): {100*g['main']:.1f}%")
