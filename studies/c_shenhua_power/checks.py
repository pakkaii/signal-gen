"""After the score: a second, separate working of the counted quarters, and views chosen after seeing the result (labelled so)."""
import json, pathlib, statistics as st, importlib.util
import pandas as pd
H = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("score", H / "score.py"); S = importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
J = json.load(open(H / "data" / "typed.json", encoding="utf8"))["revenue"]
y = {q: c for q, d, c, p in J}
v = pd.read_csv(H.parent / "c_china_coal" / "volumes.csv"); v = v[(v.company == "shenhua") & (v["product"] == "power")].groupby("month").first()
def vy(q): m = f"{q[:4]}-{int(q[-1]) * 3:02d}"; return v.ytd_volume[m] if m in v.index else v.ytd_volume["2018-07"] - v.month_volume["2018-07"]
def part(f, q): return f(q) - (f(q[:5] + str(int(q[-1]) - 1)) if q[-1] != "1" else 0)
def before(q): return q[:5] + str(int(q[-1]) - 1) if q[-1] != "1" else f"{int(q[:4]) - 1}Q4"
C = [c for c in S.cases() if S.outside(c["q"])]; worst = 0
for c in C:
    q = S.qs(c["q"]); p = before(q); R = y.__getitem__
    if q in ("2016Q3", "2026Q3"): f = R(p) / vy(p) * part(vy, q)
    else: f = part(R, p) / part(vy, p) * part(vy, q)
    worst = max(worst, abs(f / c["ours"] - 1), abs(part(R, q) / c["a"] - 1))
print(f"second working of {len(C)} counted quarters: largest difference {worst:.2e}")
hard = "half year ago, half year ago x latest growth"
print("\nCHOSEN AFTER THE SCORE")
for k in range(4):
    e = [(c["ours"] / c["a"] - 1) * 100 for c in C if c["q"] % 4 == k]; r = [(c["simple"][hard] / c["a"] - 1) * 100 for c in C if c["q"] % 4 == k]
    print(f"quarter {k + 1}: {len(e)} forecasts, ours signed {st.mean(e):+.1f}%, size {st.mean(map(abs, e)):.1f}%, hardest rival {st.mean(map(abs, r)):.1f}%, ours too low in {sum(x < 0 for x in e)}")
S.line("without fourth quarters", [c for c in C if c["q"] % 4 != 3], lambda c: c["ours"], lambda c: c["simple"][hard])
S.line("fourth quarters only", [c for c in C if c["q"] % 4 == 3], lambda c: c["ours"], lambda c: c["simple"][hard])
