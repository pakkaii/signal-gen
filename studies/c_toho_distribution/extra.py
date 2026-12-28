"""extra.py: checks after the first score. Changes nothing in the verdict. Percent only."""
import contextlib, io, itertools, datetime as dt, sys
import score as s
from score import mean
with contextlib.redirect_stdout(io.StringIO()): R = s.run(True)
C = [r for r in R if r["kind"] == "counted"]; size = mean([r["act"] for r in C]); RIV = [n for n in C[0]["f"] if n not in s.OUR]
def e(r, x, ms): return abs((r["f"][x] if isinstance(x, str) else x(r)) - r["act"]) / (r["act"] if ms == "own" else size) * 100
def word(S, a, h, ms):
    w = sum(e(r, a, ms) < e(r, h, ms) for r in S); l = sum(e(r, a, ms) < e(r, h, ms) for r in S[-8:]); A, B = mean([e(r, a, ms) for r in S]), mean([e(r, h, ms) for r in S])
    return s.grade(len(S), w, l, A, B), w, l, A, B
print("1. Where the miss comes from (share of the average quarter):")
rows = []
for r in C:
    i = r["i"]; cut = s.REL[i] - dt.timedelta(days=5); W = s.seen(i); B = range(i - 4, i)
    d = s.tak(i, cut) * sum(s.D0[j] for j in B) / sum(s.tak(j, cut) for j in B); q = mean([W[j] - s.D0[j] for j in B]); rows.append((r, d - s.D0[i], q - (r["act"] - s.D0[i])))
for tag, S in (("all", rows), ("2013-19", rows[:28]), ("2024-26", rows[28:])):
    print(f"   {tag:8s} cinema part {mean([abs(x[1]) for x in S]) / size * 100:.1f}, the rest {mean([abs(x[2]) for x in S]) / size * 100:.1f}, together {mean([abs(x[1] + x[2]) for x in S]) / size * 100:.1f} | signed: cinema part {mean([x[1] for x in S]) / size * 100:+.1f}, rest {mean([x[2] for x in S]) / size * 100:+.1f}")
print("   five largest misses:", [(x[0]["name"], f"cinema part {x[1] / size * 100:+.0f}, rest {x[2] / size * 100:+.0f}") for x in sorted(rows, key=lambda x: -abs(x[1] + x[2]))[:5]])
print("   share of the rest in W, average quarter: 2013-19 %.0f%%, 2024-26 %.0f%%" % tuple(100 * mean([1 - s.D0[x[0]["i"]] / x[0]["act"] for x in S]) for S in (rows[:28], rows[28:])))
print("2. Word against every named rival:")
for ms in ("own", "avg"):
    ws = [word(C, "M", n, ms)[0] for n in RIV]; print("  ", ms, {k: ws.count(k) for k in sorted(set(ws))})
print("3. Best half-and-half of ANY two rivals, picked with hindsight:")
one = [n for n in RIV if "&" not in n]
for ms in ("own", "avg"):
    a, b = min(itertools.combinations(one, 2), key=lambda p: mean([e(r, lambda r, p=p: (r["f"][p[0]] + r["f"][p[1]]) / 2, ms) for r in C]))
    print("  ", ms, a, "&", b, "-> %s, won %d, last 8 %d, ours %.1f, theirs %.1f" % word(C, "M", lambda r: (r["f"][a] + r["f"][b]) / 2, ms))
print("4. Same comparison without some quarters (hardest chosen again):")
tests = {"without the first four (base from the three-year table)": C[4:], "without Jun-Nov 2025 (biggest film)": [r for r in C if r["name"][:7] not in ("2025-06", "2025-09")], "without Sep 2016-Feb 2017 (biggest film of 2016)": [r for r in C if r["name"][:7] not in ("2016-09", "2016-12")],
         "without all four": [r for r in C if r["name"][:7] not in ("2025-06", "2025-09", "2016-09", "2016-12")], "without the regrouped year": [r for r in C if not s.I0 <= r["i"] < s.I0 + 4], "without Mar 2024-Feb 2026": [r for r in C if not s.I0 - 4 <= r["i"] < s.I0 + 4], "2013-19 only": C[:28], "2024-26 only": C[28:]}
for t, S in tests.items():
    for ms in ("own", "avg"):
        h = min(RIV, key=lambda n: mean([e(r, n, ms) for r in S])); print(f"   {t:55s} {ms}  n {len(S)}  %s, won %d, last 8 %d, ours %.1f, {h} %.1f" % word(S, "M", h, ms))
print("5. The scouts' one-rate form B1 as main (for information):")
for ms in ("own", "avg"):
    h = min(RIV, key=lambda n: mean([e(r, n, ms) for r in C])); print("  ", ms, "%s, won %d, last 8 %d, ours %.1f, theirs %.1f" % word(C, "B1", h, ms))
