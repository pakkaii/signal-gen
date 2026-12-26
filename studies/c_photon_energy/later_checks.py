"""Checks written AFTER the first score. They change no verdict. All forms were already named in frozen_choices.json / score.py."""
import statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
from score import *
cnt = [k for k in ALL if not 2020 <= k[0] <= 2023 and k not in left]
ACT = act; allf = {**{("no sun", n): f for n, f in A.items()}, ("sun", "MAIN"): MAIN, **{("sun", n): f for n, f in B.items()}, **{("sun", n): f for n, f in SIDE.items()}}
C = {q: {k: fc(f, k) for k in ALL} for q, f in allf.items()}
C = {q: v for q, v in C.items() if all(z is not None for z in v.values())}
miss = lambda q, ks: st.mean(abs(C[q][k] / ACT[k] - 1) for k in ks)
wins = lambda q, r, ks: sum(abs(C[q][k] - ACT[k]) < abs(C[r][k] - ACT[k]) for k in ks)
early = [k for k in cnt if k[0] < 2020]; late = [k for k in cnt if k[0] > 2023]; mid = [k for k in ALL if 2020 <= k[0] <= 2023]
def line(t, q, r, ks): print(f"  {t}: closer in {wins(q, r, ks)} of {len(ks)}; miss {miss(q, ks):.1%} against {miss(r, ks):.1%}")
S = ("sun", "all same months x sun, two slopes"); H = min((q for q in C if q[0] == "no sun"), key=lambda q: miss(q, cnt))
print("1. best sunshine form against the hardest rival without sunshine:", S[1], "/", H[1])
for t, ks in (("counted", cnt), ("last 8", cnt[-8:]), ("2016 to 2019", early), ("2024 on", late), ("2020 to 2023, not counted", mid), ("April to September", [k for k in cnt if half(k)]), ("October to March", [k for k in cnt if not half(k)]),
              ("without months partly seen", [k for k in cnt if k not in {key(z) for z in FZ["partly_seen"]}])): line(t, S, H, ks)
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"data","typed_later_checks_1.txt"),encoding="utf-8").read())  # typed figures, kept on our computer
print("  right side of last year's month:", sum((C[S][k] > C[('no sun', 'same month last year')][k]) == (ACT[k] > C[('no sun', 'same month last year')][k]) for k in cnt), "of", len(cnt))
print("2. choose with 2016 to 2019 only, then score 2024 on")
pick = min((q for q in C if q[0] == "sun"), key=lambda q: miss(q, early)); hl = min((q for q in C if q[0] == "no sun"), key=lambda q: miss(q, late))
print("  chosen on 2016 to 2019:", pick[1], f"{miss(pick, early):.1%}"); line(f"2024 on, against the rival that is hardest there ({hl[1]})", pick, hl, late); line("last 8, same rival", pick, hl, cnt[-8:])
print("3. main formula, 2024 on, against the hardest rival there:"); line(hl[1], ("sun", "MAIN"), hl, late)
print("4. nothing learned at all: last year x change in sunshine, textbook slope"); line("counted", ("sun", "last year x change in sunshine, textbook slope"), H, cnt)
print("5. projection of the same month, printed with the result, over last year's: largest change by calendar month, 2020 and 2021:",
      {f"{y}": f"{max(abs(p[(y, m)]/p[(y-1, m)]-1) for m in range(1, 13)):.0%}" for y in (2016, 2017, 2018, 2019, 2020, 2021, 2023, 2024, 2025, 2026) if all((y, m) in p or y == 2026 for m in range(1, 13)) and y != 2026})
q4 = [k for k in cnt if FIG[k]["release"]]; import datetime as dt
print("6. days from the 5th to the report, last 12:", [(dt.date.fromisoformat(FIG[k]["release"]) - dt.date(k[0] + k[1] // 12, k[1] % 12 + 1, 5)).days for k in q4[-12:]])
sn = {key(z) for z in FZ["partly_seen"]}; un = [k for k in cnt if k not in sn and k < (2025, 4)]
print("7. without partly seen months and without April 2025 on (signs visible in the layout check):"); line("fixed formula", ("sun", "MAIN"), H, un); line("simpler form", S, H, un)
