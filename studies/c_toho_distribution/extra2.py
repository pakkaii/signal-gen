"""extra2.py: a few more facts for results.md, after the score. Percent only."""
import contextlib, io, re, unicodedata, sys
import score as s
from score import mean
from masked import text
with contextlib.redirect_stdout(io.StringIO()): R = s.run(True); R2 = s.run(False)
C = [r for r in R if r["kind"] == "counted"]; size = mean([r["act"] for r in C]); RIV = [n for n in C[0]["f"] if n not in s.OUR]
for ms in ("own", "avg"):
    e = lambda r, n: abs(r["f"][n] - r["act"]) / (r["act"] if ms == "own" else size)
    print(ms, "M against each shorter form, won-tied-lost / last 8 won:", {n: (sum(e(r, "M") < e(r, n) - 1e-12 for r in C), sum(abs(e(r, "M") - e(r, n)) <= 1e-12 for r in C), sum(e(r, "M") < e(r, n) - 1e-12 for r in C[-8:])) for n in s.OUR if n != "M"})
    def final(a, h):
        w, l = sum(e(r, a) < e(r, h) for r in C), sum(e(r, a) < e(r, h) for r in C[-8:]); A, B = mean([e(r, a) for r in C]), mean([e(r, h) for r in C]); g = s.grade(38, w, l, A, B)
        return "build with caution" if g == "worth building" and s.grade(38, w - 1, l - 1, A, B) != g else g
    h = min(RIV, key=lambda n: mean([e(r, n) for r in C]))
    print("   with the one-win-flipped rule, against", h, {n: final(n, h) for n in s.OUR}); ws = [final("M", n) for n in RIV]; print("   M against every named rival, same rule:", {k: ws.count(k) for k in sorted(set(ws))})
print("quarters where the rest is below zero:", [s.name(i) for i in s.D0 if i in s.W0 and s.W0[i] < s.D0[i] and i >= 4 * 2012])
q = [1 - s.D0[r["i"]] / r["act"] for r in C]; print("rest as a share of W, smallest and largest counted quarter: %.0f%% to %.0f%%" % (100 * min(q), 100 * max(q)))
G = {}
for y in range(2013, 2027):
    t = unicodedata.normalize("NFKC", text(f"../c_toho_cinema_revenue/data/tanshin/{y}-4.pdf")); i = t.find("連結経営成績"); m = re.search(r"(\d{3},\d{3})\s+(?:△?[\d.]+|―)\s", t[i:i + 1500])
    if m: G[y] = float(m[1].replace(",", ""))
print("share of group revenue, year to February: W", {y: f"{100 * s.CW[4 * y + 3] / g:.1f}" for y, g in G.items()}, "\n   D", {y: f"{100 * s.CD[4 * y + 3] / g:.1f}" for y, g in G.items() if 4 * y + 3 in s.CD})
c = [r for r in C]; b = [sum(s.D0[j] for j in range(r["i"], r["i"] + 1)) / r["tk"] for r in c]
print("change of the cinema rate (D / takings) from one counted quarter to the next: middle %.1f%%, largest %.1f%%" % (sorted(abs(b[k] / b[k - 1] - 1) * 100 for k in range(1, len(b)) if c[k]["i"] == c[k - 1]["i"] + 1)[17], max(abs(b[k] / b[k - 1] - 1) * 100 for k in range(1, len(b)) if c[k]["i"] == c[k - 1]["i"] + 1)))
print("   largest rate / smallest rate: 2013-19 %.3f, 2024-26 %.3f" % (max(b[:28]) / min(b[:28]), max(b[28:]) / min(b[28:])))
