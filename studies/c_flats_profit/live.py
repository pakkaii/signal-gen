"""Next live forecast, October to December 2026: million zloty of gross profit per own flat, and the hardest simple forecast of the first score. Prints nothing else."""
import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import score as s
HARD = {"lokum": "target (even split), else last quarter", "atal": "half profit forecast or target, half average of last 3", "archicom": "flats sold 4 to 11 quarters before x profit per flat"}
for c in s.CO:
    f = s.forecasts(c, s.qi("2026Q4"), s.D("2027-01-15"), 1.0, 1.0)
    print(f"{c}: {f['ours']:.4f} million per own flat (last results used {s.qs(f['L'])}); with the margin of the last eight quarters {f['short']['side: our revenue forecast x margin of last 8']:.4f}; to beat: {HARD[c]} = {f['simple'][HARD[c]]:.0f} million")
