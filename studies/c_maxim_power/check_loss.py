"""After the score: the same formula with the grid operator's published loss factor and quarterly correction (see frozen_amendment.json).
Reads the numbers from the saved AESO files (local). Rivals are shown as frozen and again with the same loss step given to all of them."""
import datetime as dt, glob, re, subprocess
import score as S
from score import Q, num, back
txt = lambda f: subprocess.run(["pdftotext", "-raw", f, "-"], capture_output=True).stdout.decode("utf8", "replace")
val = lambda s: (-1 if "(" in s else 1) * float(re.sub(r"[()%\s]", "", s)) / 100
def plant(f): return val(re.search(r"HRM H\. R\. Milner.*?(\(?\d+\.\d+%\)?)\s*$", txt(f), re.M)[1])
F = "data/loss/"
LF = [(dt.date(2018, 1, 1), F + "2018-Loss-Factors-Effective-1-Jan-2018-2018-04-24.pdf"), (dt.date(2019, 1, 1), F + "2019-Loss-Factors-Effective-1-Jan-2019-2020-05-05.pdf"),
      (dt.date(2023, 6, 1), F + "2023-Loss-Factors-Effective-1-Jun-2023-2023-05-30.pdf"), (dt.date(2024, 1, 1), F + "2024-Loss-Factors-Effective-1-Jan-2024-2024-05-17.pdf"),
      (dt.date(2024, 9, 1), F + "2024-Loss-Factors-Effective-1-Sep-2024.pdf"), (dt.date(2025, 1, 1), F + "2025-Loss-Factors-Effective-1-Jan-2025.pdf"),
      (dt.date(2026, 1, 1), F + "2026-Loss-Factors-Effective-1-Jan-2026-2025-12-16.pdf")]
LF = [(d, plant(f)) for d, f in LF]
RE = {}
for f in glob.glob(F + "*ider-E*.pdf"):
    m = re.search(r"Rider E Calibration Factor Q(\d) (\d{4})\s*(\(?\d+\.\d+%\)?)", txt(f)); RE[f"{m[2]}Q{m[1]}"] = val(m[3])
lf = lambda d: [v for a, v in LF if a <= d][-1]
print("quarters with Rider E:", sorted(RE))
gross = {q: S.H[q] for q in S.H if q in RE}
net = lambda q, rider: [(d, p * (1 - lf(d) - (RE[q] if rider else 0)), m) for d, p, m in gross[q]]
A = {q: num(q, "revenue_kcad") for q in Q}; miss = lambda f, q: (f / A[q] - 1) * 100
R0 = {q: S.rivals(q) for q in Q}
f0 = {q: S.main(q) for q in Q}
a2 = {q: sum((m or 0) * p for _, p, m in net(q, False)) / 1000 for q in Q}
for q in gross: S.H[q] = net(q, True)
a1 = {q: S.main(q) for q in Q}; R1 = {q: S.rivals(q) for q in Q}; a3 = {q: a1[q] + (num(back(q), "mustrun_kcad") or 0) for q in Q}
avg = lambda f, T: sum(abs(miss(f[q], q)) for q in T) / len(T)
def hardest(R, T): k = min(R[Q[0]], key=lambda k: avg({q: R[q][k] for q in T}, T)); return k, {q: R[q][k] for q in Q}
k0, h0 = hardest(R0, Q); k1, h1 = hardest(R1, Q)
print(f"hardest rival as frozen: {k0} {avg(h0, Q):.2f}%; with the loss step given to every rival: {k1} {avg(h1, Q):.2f}%\n")
print("quarter  main%   A1%    A1 gap, thousand   must-run printed   rival with loss step%")
for q in Q: print(q, f"{miss(f0[q], q):+7.2f} {miss(a1[q], q):+7.2f} {A[q] - a1[q]:8.0f} {S.C[q]['mustrun_kcad'] or '-':>8} {miss(h1[q], q):+8.1f}")
w = lambda f, h, T: sum(abs(miss(f[q], q)) < abs(miss(h[q], q)) for q in T)
G = {"all 17": Q, "last 8": Q[-8:], "without the 2 lined up": [q for q in Q if q not in ("2025Q3", "2026Q3")], "old plant": S.OLD, "new plant": S.NEW}
print("\nform, group: miss, wins against the frozen hardest, wins against the hardest with the loss step (its miss)")
for n, f in (("main", f0), ("A2 no Rider E", a2), ("A1", a1), ("A3 with last must-run", a3)):
    for g, T in G.items(): print(f"  {n:22s} {g:24s} {avg(f, T):6.2f}  {w(f, h0, T):2d} of {len(T)}   {w(f, h1, T):2d} of {len(T)} ({avg(h1, T):.2f})")
print("\nhardest within each group, loss step given:", {g: (lambda k, h: (k, round(avg(h, T), 2), w(a1, h, T)))(*hardest(R1, T)) for g, T in G.items()})
